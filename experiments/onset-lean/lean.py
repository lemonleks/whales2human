"""Does a score read against what the level before predicts keep its rate and its sight under a shared state? T-5080

    python3 -I experiments/onset-lean/lean.py              every cell: 2,000 studies without a response, 5,000 with one
    python3 -I experiments/onset-lean/lean.py --quick      a tenth of the studies; no check on the kept output, no verdict on the level
    python3 -I experiments/onset-lean/lean.py --jobs 4     processes to use (default: all cores)

Standard library only. The worlds and the responses are those of T-5027 (experiments/onset-planted-state), made by
tools/onset_bench.py with the same seeds. The four comparisons H, H2, G2 and G3 are defined in plan.md beside this file
and written here. Reads the tables of T-2038 in experiments/slow-listeners, unchanged, and the kept output of T-5027 to
check itself against. Nothing is written but the output.

Your own study:

    import sys; sys.path.insert(0, "experiments/onset-lean")
    import lean
    print(lean.forecast(study))          # {"H": p, "H2": p, "score H": ..., "score H2": ...} for a study of tools/onset_bench.py
"""
import argparse
import importlib.util
import math
import os
import random
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
for folder in ("onset-planted-state", "onset-shared-state"):
    sys.path.insert(0, str(HERE.parent / folder))
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import onset_bench as ob
import planted                        # T-5027: the worlds, the responses, the count study by study

# extra.py of T-5027, loaded by its path, for the reader of its kept output
_spec = importlib.util.spec_from_file_location("planted_extra", HERE.parent / "onset-planted-state" / "extra.py")
planted_extra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(planted_extra)

state = planted.state
AWAY = 25                             # steps between a moment of G2 and the onset step of every beginning of its recording
NEW = ("H", "H2", "G2", "G3")
BESIDE = ("A", "B+", "D+", "G+")      # of T-5027, from the same studies
NAMES = {"H": "H   score of A against the forecast from the minute before",
         "H2": "H2  the same, from the minute and the 15 s before",
         "G2": "G2  equally busy moments away from every beginning",
         "G3": "G3  moments equally busy in the minute and the 15 s",
         **{k: state.NAMES[k] for k in BESIDE}}
SHORT = {**planted.SHORT, "H": "H", "H2": "H2", "G2": "G2", "G3": "G3"}
ENDS, MINUTES, BEYOND = ("M-", "M+", "Q-", "Q+"), ("M-", "M+"), ("M-1", "M+1")
LEVEL = (80, 140)                     # studies found of 2,000 with nothing there that count as the level, expectation 1
NEAR = 250                            # studies of 5,000: 5 points, expectation 3
BLIND = 400                           # studies of 5,000: 8%, expectation 5
ZERO = 1e-9


# ------------------------------------------------------------------ H and H2
class Line:
    """The least squares of one recording over its whole seconds: C against B, and C against B and Q"""

    def __init__(self, table):
        steps = table.onsets()
        self.n = n = len(steps)
        b, q, c = [table.busy(j) for j in steps], [table.busy(j, 3) for j in steps], [table.change[j] for j in steps]
        self.b, self.q, self.c = sum(b), sum(q), sum(c)
        dot = lambda x, y: sum(u * v for u, v in zip(x, y))
        self.bb, self.bc = n * dot(b, b) - self.b ** 2, n * dot(b, c) - self.b * self.c
        self.qq, self.bq, self.qc = n * dot(q, q) - self.q ** 2, n * dot(b, q) - self.b * self.q, n * dot(q, c) - self.q * self.c
        self.det = self.bb * self.qq - self.bq ** 2
        self.table = table

    def residuals(self, j):
        """The change at step j minus the forecast of H, and minus that of H2"""
        t = self.table
        b, q, c = t.busy(j) - self.b / self.n, t.busy(j, 3) - self.q / self.n, t.change[j] - self.c / self.n
        one = c - (self.bc / self.bb) * b if self.bb else c
        if self.det > 0:
            two = c - (self.bc * self.qq - self.qc * self.bq) / self.det * b - (self.qc * self.bb - self.bc * self.bq) / self.det * q
        else:
            two = one
        return one, two


def line(table):
    if getattr(table, "line", None) is None:
        table.line = Line(table)
    return table.line


def range0(num):
    """p of a range of weeks against zero, as A takes it, with a sum within ZERO of 0 on both sides"""
    below = above = 0
    for count in ob.draws(len(num)):
        s = ob.dot(count, num)
        below += s <= ZERO
        above += s >= -ZERO
    return ob.sided(below, above, ob.REPS)


def forecast(study):
    """H and H2 on one study: p, score and the sums by week"""
    rows = []
    for u in study.units:
        for i in u.marks.at:
            rows.append((u.week, *line(u.table).residuals(i), u.table.cases))
    out = {}
    if not rows:
        return {"H": 1.0, "H2": 1.0, "score H": 0.0, "score H2": 0.0, "weeks H": ([], [], [])}
    one, two, cases = ob.by_weeks(study, rows)
    for key, num in (("H", one), ("H2", two)):
        out[key] = range0(num)
        out["score " + key] = sum(num) / sum(cases) / ob.MINUTE
    out["weeks H"] = (one, two, cases)
    return out


# ------------------------------------------------------------------ G2 and G3
def both(table):
    """For every pair of sums, the minute before and the 15 s before: the onset steps of the seconds that have it"""
    if getattr(table, "alike3", None) is None:
        table.alike3 = {}
        for j in table.onsets():
            table.alike3.setdefault((table.busy(j), table.busy(j, 3)), []).append(j)
    return table.alike3


def far(table, at, i):
    """G2: the onset steps of the seconds as busy as step i in the minute before, AWAY steps or more from every beginning in at"""
    return [j for j in table.equally_busy()[table.busy(i)] if all(abs(j - k) >= AWAY for k in at)]


def matched(study, rng):
    """G2 and G3 on one study, 200 sets each, G2 first"""
    away, near, cases = [], [], 0
    seen = seen2 = cases2 = 0
    for u in study.units:
        t, at = u.table, u.marks.at
        for i in at:
            cases += t.cases
            moments = far(t, at, i)
            if moments:
                away.append([t.change[j] for j in moments])
                seen2 += t.change[i]
                cases2 += t.cases
            near.append([t.change[j] for j in both(t)[t.busy(i), t.busy(i, 3)]])
            seen += t.change[i]
    out = {"left G2": cases2 / cases if cases else 0.0}
    sets = [(sum(v[rng.randrange(len(v))] for v in away), cases2) for _ in range(ob.SETS)]
    out["G2"] = ob.band_one((seen2, cases2), sets)
    sets = [(sum(v[rng.randrange(len(v))] for v in near), cases) for _ in range(ob.SETS)]
    out["G3"] = ob.band_one((seen, cases), sets)
    return out


# ------------------------------------------------------------------ one study
KEPT = planted.JUDGED + NEW + ("score A", "score H", "score H2", "left G2")


def one(job):
    where, how, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=where)
    if how:
        ob.plant(study, how, rng, share)
    out = ob.compare(study, rng, matched=True)        # everything of T-5027 first, so that its numbers come out
    out.update(forecast(study))
    out.update(matched(study, rng))
    return {k: out[k] for k in KEPT}


found, side_by_side, differs = planted.found, planted.side_by_side, planted.differs


def own_cut(none, key):
    return planted.true_cut(none, key)


# ------------------------------------------------------------------ the checks
def identities():
    """Check 3: in every recording of the tables as they are, the residuals sum to 0 over its seconds, and so do
    the residuals times B, and for H2 times Q. Returns the number of recordings and the largest sum off zero."""
    worst, count = 0.0, 0
    for records in ob.RECORDS:
        for rec in ob.records_of(records).values():
            if rec.table is None:
                continue
            count += 1
            t, ln = rec.table, line(rec.table)
            sums = [0.0] * 5
            for j in t.onsets():
                r1, r2 = ln.residuals(j)
                for k, v in enumerate((r1, r1 * t.busy(j), r2, r2 * t.busy(j), r2 * t.busy(j, 3))):
                    sums[k] += v
            worst = max(worst, *(abs(s) for s in sums))
    return count, worst


def kept_output():
    """The studies at p <= .05 of every cell and line in the kept output of T-5027"""
    cells, _ = planted_extra.first((HERE.parent / "onset-planted-state" / "output.txt").read_text().splitlines())
    return {k: v[0] for k, v in cells.items()}


def off_kept(res, kept, where, label=None):
    """Check 2 for one cell: the lines whose studies at p <= .05 are not those of the kept output, with both counts"""
    pairs = [(k, sum(found(res, k)), kept[where, label, k]) for k in planted.JUDGED]
    return [f"{k} here {here}, kept {there}" for k, here, there in pairs if here != there]


def stop_if_off(res, kept, where, label=None):
    off = off_kept(res, kept, where, label)
    if off:
        sys.exit(f"The studies are not those of T-5027: {label or 'nothing there'}, world {where}: {'; '.join(off)}. No table.")


# ------------------------------------------------------------------ the verdicts
def verdict(checks):
    """Of checks that are True, False or None (not judged): False if one is False, else None if one is None, else True"""
    checks = list(checks)
    return False if any(c is False for c in checks) else None if any(c is None for c in checks) else True


# ------------------------------------------------------------------ the reading of the tables as they are
def reading(key):
    lines = []
    for records in ob.RECORDS:
        study = state.own(records)
        got = forecast(study)
        one_, two, cases = got["weeks H"]
        num = one_ if key == "H" else two
        draws = sorted(ob.dot(c, num) / ob.dot(c, cases) / ob.MINUTE for c in ob.draws(len(num)) if ob.dot(c, cases))
        beginnings = sum(len(u.marks.at) for u in study.units)
        a = ob.compare(study, random.Random(0), fair=False)
        lines.append(f"  {records:12s} {key} {100 * got['score ' + key]:+.2f} points ({100 * draws[25]:+.2f} to {100 * draws[974]:+.2f}), p = {got[key]:.3f}, "
                     f"{sum(cases)} cases at {beginnings} beginnings in {len(num)} weeks. A there: {100 * a['score A']:+.2f} points, p = {a['A']:.3f}")
    return lines


# ------------------------------------------------------------------ printing
def options(argv):
    a = argparse.ArgumentParser(description="A score read against what the level before predicts, under a shared state.", allow_abbrev=False)
    a.add_argument("--quick", action="store_true", help="200 studies without a response and 500 with one a cell; the check on the kept output is left out, and nothing is read at the end")
    a.add_argument("--studies", type=int, help="another number of studies without a response; a quarter as many with one, at least four")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    got = a.parse_args(argv)
    if got.jobs < 1:
        a.error("--jobs must be 1 or more")
    if got.studies is not None and got.studies < 1:
        a.error("--studies must be 1 or more")
    return got


def main(argv):
    asked = options(argv)
    ok, lines = ob.published()
    print("The tables as they are\n" + "\n".join(lines))
    if not ok:
        sys.exit("The counts of the pages do not come out. No table.")
    count, worst = identities()
    print(f"\nCheck of the forecast: in {count} recordings of the three years the residuals of H and of H2 sum to 0 over the seconds,\n"
          f"  and so do the residuals times the minute before and, for H2, times the 15 s before. The largest sum off zero: {worst:.1e}")
    if worst > 1e-6:
        sys.exit("The residuals do not sum to zero. No table.")
    places, lines = planted.worlds()
    print("\nThe test set, 2022 with 2024\n" + "\n".join(lines))
    print("The worlds\n" + "\n".join(f"  {w:4s} {what}" for w, what, _, _ in places))
    quiet = asked.studies or (200 if asked.quick else 2000)
    loud = 5000 if quiet == 2000 else max(quiet // 4, 4) if asked.studies else 500
    full = quiet == 2000
    where = {w: st for w, _, st, _ in places}
    kept = kept_output() if full else {}
    none, resp = {}, {}
    keys = BESIDE + NEW

    with Pool(asked.jobs) as pool:
        run = lambda st, how, share, seeds: pool.map(one, [(st, how, share, s) for s in seeds], chunksize=10)
        # ------------------------------------------------------------------ nothing there
        print(f"\n\nNothing there. Studies at p <= .05 of {quiet}, seeds 0 to {quiet - 1}")
        print(f"{'':6s}" + "".join(f"{SHORT[k]:>7s}" for k in keys) + "   cases left for G2   against U study by study, for H, H2, G2, G3: gained, lost, standard errors")
        for w in where:
            none[w] = run(where[w], None, None, range(quiet))
            if full:
                stop_if_off(none[w], kept, w)
            line_ = f"{w:6s}" + "".join(f"{sum(found(none[w], k)):7d}" for k in keys) + f"{100 * sum(r['left G2'] for r in none[w]) / quiet:17.1f}%  "
            if w not in ("R", "U"):
                for k in NEW:
                    g, l, z = side_by_side(found(none[w], k), found(none["U"], k))
                    line_ += f"  {SHORT[k]} {g:3d} {l:3d} {z:+5.1f}{'*' if differs(z) else ' '}"
            print(line_, flush=True)
        print("By side: of the studies found with nothing there, those with the score below 0")
        for w in where:
            print(f"{w:6s}" + "".join(f"  {k} {sum(f and r['score ' + k] < 0 for f, r in zip(found(none[w], k), none[w])):4d} of {sum(found(none[w], k)):4d}" for k in ("A", "H", "H2")))
        cuts = {w: {k: own_cut(none[w], k) for k in ("A", "H", "H2")} for w in where}
        print("The cut-off that gives the world's own 5%")
        for w in where:
            print(f"{w:6s}" + "".join(f"  {k} " + ("    -" if cuts[w][k] is None else f"{cuts[w][k]:5.3f}") for k in ("A", "H", "H2")))

        # ------------------------------------------------------------------ a response
        seeds = range(10000, 10000 + loud)
        for label, how, share in planted.RESPONSES:
            for w in where:
                res = resp[label, w] = run(where[w], how, share, seeds)
                if full:
                    stop_if_off(res, kept, w, label)
                print(f"\n{label}, world {w}: {loud} studies, seeds 10000 to {10000 + loud - 1}. Cases left for G2: {100 * sum(r['left G2'] for r in res) / loud:.1f}%")
                print(f"{'':58s}|{'found at p <= .05':>24s} | mean score | below 0 |  own 5% "
                      + ("" if w in ("R", "U") else "| against U, study by study: gained, lost, standard errors"))
                for k in keys:
                    page = found(res, k)
                    score = f" {100 * sum(r['score ' + k] for r in res) / loud:+7.3f}   " if "score " + k in res[0] else " " * 11
                    low = f"{sum(f and r['score ' + k] < 0 for f, r in zip(page, res)):8d} " if "score " + k in res[0] else " " * 9
                    own = f"{100 * sum(found(res, k, cuts[w][k])) / loud:7.1f} " if k in cuts[w] and cuts[w][k] is not None else " " * 8
                    line_ = f"{NAMES[k]:58s}|{planted.cell(page):>24s} |{score}|{low}|{own}"
                    if w not in ("R", "U"):
                        g, l, z = side_by_side(page, found(resp[label, "U"], k))
                        line_ += f"| {g:4d} {l:4d} {z:+6.1f}{' differs' if differs(z) else ''}"
                    print(line_.rstrip(), flush=True)

    if full:
        print("\n\nCheck against the kept output of T-5027: the studies at p <= .05 of its twelve lines in all 32 cells are the same")
    else:
        print("\n\nNot compared with the kept output of T-5027: fewer studies.")

    # ------------------------------------------------------------------ the summary
    n = loud
    count = lambda label, w, k: sum(found(resp[label, w], k))
    for label, _, _ in planted.RESPONSES:
        print(f"\nSummary, {label}. Per cent of {n} studies found at p <= .05. * differs from U study by study\n{'':58s}" + "".join(f"{w:>8s}" for w in where))
        for k in keys:
            row = ""
            for w in where:
                z = side_by_side(found(resp[label, w], k), found(resp[label, "U"], k))[2] if w not in ("R", "U") else 0.0
                row += f"{100 * count(label, w, k) / n:7.1f}{'*' if differs(z) else ' '}"
            print(f"{NAMES[k]:58s}{row}")

    # ------------------------------------------------------------------ what the plan expected
    print("\n\nWhat the plan expected")
    s10, s5, ex = (r[0] for r in planted.RESPONSES)
    nothing = lambda w, k: sum(found(none[w], k))

    def said(number, text, checks):
        came = {True: "came out", False: "DID NOT COME OUT", None: "not judged, fewer studies"}[verdict(yes for yes, _ in checks)]
        print(f"{number}. {text}: {came}. " + "; ".join(t for _, t in checks))

    def level(k):
        return [(LEVEL[0] <= nothing(w, k) <= LEVEL[1] if full else None, f"{k} in {w} {nothing(w, k)}") for w in ("R", "U")]

    def holds(k, w):
        g, l, z = side_by_side(found(none[w], k), found(none["U"], k))
        yes = verdict((not differs(z), nothing(w, k) <= LEVEL[1] if full else None))
        return yes, f"{k} in {w} {nothing(w, k)} (U {nothing('U', k)}, gained {g}, lost {l}){' NOT SO' if yes is False else ''}"

    def sees(k, w, label):
        a, b = count(label, w, k), count(label, "U", k)
        yes = abs(a - b) * 5000 < NEAR * n
        return yes, f"{k} with the {label} in {w} {100 * a / n:.1f} (U {100 * b / n:.1f}){'' if yes else ' NOT SO'}"

    kept_rate = {"H": MINUTES, "H2": ENDS, "G2": MINUTES, "G3": ENDS}
    good = {}
    good[1] = {k: verdict(y for y, _ in level(k)) for k in NEW}
    said(1, f"With nothing there each of the four is found in {LEVEL[0]} to {LEVEL[1]} of 2,000 studies in R and in U", [c for k in NEW for c in level(k)])
    good[2] = {k: verdict(holds(k, w)[0] for w in kept_rate[k]) for k in NEW}
    said(2, "The rate is kept under a state", [holds(k, w) for k in NEW for w in kept_rate[k]])
    print("   No expectation: " + "; ".join(holds(k, w)[1] for k in ("H", "G2") for w in ("Q-", "Q+")))
    good[3] = {k: all(sees(k, w, label)[0] for w in kept_rate[k] for label in (s5, s10)) for k in ("H", "H2")}
    said(3, "The sight of a silence at an end is within 5 points of that with the onsets placed evenly", [sees(k, w, label) for k in ("H", "H2") for w in kept_rate[k] for label in (s5, s10)])
    print("   No expectation: " + "; ".join(sees(k, w, label)[1] for k, ws in (("H", ("Q-", "Q+")), ("G2", ENDS), ("G3", ENDS)) for w in ws for label in (s5, s10)))
    checks = []
    for k in ("H", "H2"):
        for other in ("G+", "D+"):
            g, l, z = side_by_side(found(resp[s5, "U"], k), found(resp[s5, "U"], other))
            yes = differs(z) and z > 0
            checks.append((yes, f"{k} {100 * count(s5, 'U', k) / n:.1f} against {SHORT[other]} {100 * count(s5, 'U', other) / n:.1f} (found by {k} alone {g}, by {SHORT[other]} alone {l}){'' if yes else ' NOT SO'}"))
    said(4, "In U the silence at 5% is found by H and by H2 in more studies than by G and than by D", checks)
    seen = [f"{k} in {w} {100 * count(ex, w, k) / n:.1f}" for k in NEW for w in where if count(ex, w, k) * 5000 > BLIND * n]
    most = max((count(ex, w, k), k, w) for k in NEW for w in where)
    said(5, "None of the four finds the exchange in more than 8% of studies", [(not seen, "more than 8%: " + (", ".join(seen) or "nowhere") + f"; the most is {most[1]} in {most[2]}, {100 * most[0] / n:.1f}")])
    said(6, "Beyond what the tables allow G2 and G3 keep their rate", [holds(k, w) for k in ("G2", "G3") for w in BEYOND])
    print("   No expectation: " + "; ".join(holds(k, w)[1] for k in ("H", "H2") for w in BEYOND))

    # ------------------------------------------------------------------ usable, and the reading
    usable = {k: verdict(good[x][k] for x in (1, 2, 3)) for k in ("H", "H2")}
    said_so = {True: "yes", False: "no", None: "not judged"}
    print(f"\n\nUsable by the rule of the plan: H2 {said_so[usable['H2']]}, H {said_so[usable['H']]}")
    read = "H2" if usable["H2"] else "H" if usable["H"] else None
    if not full:
        print("Nothing is read on the tables as they are: not the full run.")
    elif read is None:
        print("Neither is usable. Nothing is read on the tables as they are.")
    else:
        print(f"The reading of the tables as they are, {read}" + ("" if read == "H2" else ", against a state of the minute only") + ". Score in points of active steps, with the 26th and the 975th of 1,000 draws of weeks")
        print("\n".join(reading(read)))
        print(f"What {read} could have seen on the test set, per cent of studies found at p <= .05, in " + ", ".join(w for w in where if w not in BEYOND + ('R',)))
        for label in (s5, s10):
            print(f"  {label:16s}" + "".join(f"{100 * count(label, w, read) / n:7.1f}" for w in where if w not in BEYOND + ("R",)))


if __name__ == "__main__":
    main(sys.argv[1:])

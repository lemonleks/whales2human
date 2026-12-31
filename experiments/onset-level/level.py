"""T-5134. A p for the score against the fitted line that is met in 5% of studies with nothing there, and then one
reading of H2. The plan is plan.md beside this file. H and H2 are made by the program of T-5080 unchanged, the worlds
and the responses by that of T-5027.

    python3 -I experiments/onset-level/level.py              every cell, 168,000 studies
    python3 -I experiments/onset-level/level.py --quick      a tenth of the studies; no check on the kept output, no reading

Four ways of taking the p of one of H and H2 in a study, from the sums of its residuals by week:
    P   the range of weeks of T-5080, found at p <= .05
    C   the same p, found at p <= .030
    J   leaving out one week at a time, Student's t
    F   flipping the sign of whole weeks, 999 sets of signs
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
for folder in ("onset-lean", "onset-planted-state", "onset-shared-state", "onset-bench"):
    sys.path.insert(0, str(HERE.parent / folder))
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import onset_bench as ob
import lean                           # T-5080: H and H2
import planted                        # T-5027: the worlds, the responses, the count study by study
import state                          # T-4582: the tables as they are

_spec = importlib.util.spec_from_file_location("lean_extra", HERE.parent / "onset-lean" / "extra.py")
lean_extra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lean_extra)  # its reader of the kept output of T-5080

KEYS = ("H", "H2")
WAYS = ("P", "C", "J", "F")
CUT = {"P": 0.05, "C": 0.030, "J": 0.05, "F": 0.05}
WHAT = {"P": "range of weeks, p <= .05", "C": "range of weeks, p <= .030", "J": "one week left out, t", "F": "signs of weeks flipped"}
ORDER = ("F", "J", "C")               # among ways that find a silence equally often
FLIPS = 999
FRESH = 2_000_000                     # first seed of the studies that were never run
Z99 = 2.5758293035489                 # a 99% interval
NEAR = lean.NEAR                      # 250 studies of 5,000
ZERO = lean.ZERO
ENDS = ("M-", "M+", "Q-", "Q+")
SILENCES = ("silence at 5%", "silence at 10%")
SHORT_BELOW = 400                     # seconds: a recording of 5 minutes has 293, one of 9 minutes 533
SIGNS = {}


# ------------------------------------------------------------------ the ways
def betai(a, b, x):
    """The regularized incomplete beta function, by its continued fraction"""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))

    def fraction(a, b, x):
        tiny = 1e-300
        c, d = 1.0, 1.0 - (a + b) * x / (a + 1)
        d = 1 / (d if abs(d) > tiny else tiny)
        h = d
        for m in range(1, 500):
            for top in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
                d = 1 + top * d
                d = 1 / (d if abs(d) > tiny else tiny)
                c = 1 + top / c
                c = c if abs(c) > tiny else tiny
                step = d * c
                h *= step
            if abs(step - 1) < 1e-15:
                break
        return h

    if x < (a + 1) / (a + b + 2):
        return front * fraction(a, b, x) / a
    return 1 - front * fraction(b, a, 1 - x) / b


def t_p(t, df):
    """Two-sided p of Student's t"""
    return betai(df / 2, 0.5, df / (df + t * t))


def left_out(num, cases):
    """J: (the scores with one week left out, v, t). v and t are None with fewer than 2 weeks or no spread."""
    w, total, k = len(num), sum(num), sum(cases)
    if w < 2:
        return [], None, None
    each = [(total - n) / (k - c) for n, c in zip(num, cases)]
    m = sum(each) / w
    v = (w - 1) / w * sum((e - m) ** 2 for e in each)
    if v <= 0:
        return each, None, None
    return each, v, (total / k) / math.sqrt(v)


def p_left_out(num, cases):
    _, v, t = left_out(num, cases)
    return 1.0 if v is None else t_p(t, len(num) - 1)


def signs(w):
    """F: FLIPS sets of w signs, set after set and week after week, from random.Random(0)"""
    if w not in SIGNS:
        rng = random.Random(0)
        SIGNS[w] = [[1 if rng.getrandbits(1) else -1 for _ in range(w)] for _ in range(FLIPS)]
    return SIGNS[w]


def p_flipped(num):
    least = abs(sum(num)) - ZERO
    k = sum(abs(ob.dot(s, num)) >= least for s in signs(len(num)))
    return (k + 1) / (FLIPS + 1)


def ways(num, cases, p_range):
    """The p of each way; C has the p of P and another cut-off"""
    if not num:
        return {"P": 1.0, "C": 1.0, "J": 1.0, "F": 1.0}
    return {"P": p_range, "C": p_range, "J": p_left_out(num, cases), "F": p_flipped(num)}


def is_found(p, way):
    return p <= CUT[way] + 1e-12


# ------------------------------------------------------------------ one study
def one(job):
    """((p of P, of J, of F, score) for H, the same for H2)"""
    where, how, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=where)
    if how:
        ob.plant(study, how, rng, share)
    got = lean.forecast(study)
    one_, two, cases = got["weeks H"]
    out = []
    for key, num in (("H", one_), ("H2", two)):
        p = ways(num, cases, got[key])
        out.append((p["P"], p["J"], p["F"], got["score " + key]))
    return tuple(out)


def found(res, key, way):
    k, col = KEYS.index(key), {"P": 0, "C": 0, "J": 1, "F": 2}[way]
    return [is_found(r[k][col], way) for r in res]


def below(res, key, way):
    k = KEYS.index(key)
    return sum(f and r[k][3] < 0 for f, r in zip(found(res, key, way), res))


def wilson(k, n, z=Z99):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def level(k, n):
    """'generous', 'strict' or '' for k studies found of n with nothing there"""
    low, high = wilson(k, n)
    return "generous" if low > 0.05 else "strict" if high < 0.05 else ""


# ------------------------------------------------------------------ the checks
def check_t():
    """Check 3: the p of t at four known places, and J on one set of weeks worked out by hand"""
    worst = max(abs(t_p(t, df) - 0.05) for df, t in ((1, 12.7062047), (10, 2.2281389), (53, 2.0057460), (120, 1.9799304)))
    each, v, t = left_out([2, -1, 3], [2, 1, 3])
    by_hand = ([1 / 2, 1.0, 1 / 3], 13 / 81, 6 / math.sqrt(13))
    off = max(max(abs(a - b) for a, b in zip(each, by_hand[0])), abs(v - by_hand[1]), abs(t - by_hand[2]),
              abs(p_left_out([2, -1, 3], [2, 1, 3]) - (1 - t / math.sqrt(t * t + 2))))
    return worst, off


def kept_output():
    """Check 2: the studies found for H and H2 in the 32 cells of T-5080's kept output"""
    cells = lean_extra.first((HERE.parent / "onset-lean" / "output.txt").read_text().splitlines())
    return {k: v for k, v in cells.items() if k[2] in KEYS}


# ------------------------------------------------------------------ the reading
def reading(way):
    """H2 with the chosen way on the tables as they are, whole and by the length of the recording, and H beside it"""
    lines, scores = [], {}
    for records in ob.RECORDS:
        study = state.own(records)
        for part, keep in (("all recordings", lambda u: True), ("5 minutes", lambda u: u.seconds < SHORT_BELOW), ("9 minutes", lambda u: u.seconds >= SHORT_BELOW)):
            rows, beginnings = [], 0
            for u in study.units:
                if keep(u):
                    beginnings += len(u.marks.at)
                    for i in u.marks.at:
                        rows.append((u.week, *lean.line(u.table).residuals(i), u.table.cases))
            if not rows:
                lines.append(f"  {records:12s} {part:15s} no beginning with a listener")
                continue
            one_, two, cases = ob.by_weeks(study, rows)
            for key, num in (("H2", two), ("H", one_)):
                score = sum(num) / sum(cases) / ob.MINUTE
                p_range = lean.range0(num)
                p = ways(num, cases, p_range)[way]
                draws = sorted(ob.dot(c, num) / ob.dot(c, cases) / ob.MINUTE for c in ob.draws(len(num)) if ob.dot(c, cases))
                scores[records, part, key] = (score, p)
                lines.append(f"  {records:12s} {part:15s} {key:3s} {100 * score:+.2f} points, {way}: p = {p:.3f}{' FOUND' if part == 'all recordings' and is_found(p, way) else ''}"
                             f" | P: p = {p_range:.3f}, 95% range {100 * draws[25]:+.2f} to {100 * draws[974]:+.2f}"
                             f" | {sum(cases)} cases at {beginnings} beginnings in {len(num)} weeks")
    return lines, scores


# ------------------------------------------------------------------ printing
def options(argv):
    a = argparse.ArgumentParser(description="A p for H and H2 that keeps 5% with nothing there, and one reading of H2.", allow_abbrev=False)
    a.add_argument("--quick", action="store_true", help="a tenth of the studies; the check on the kept output is left out, and nothing is read at the end")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    got = a.parse_args(argv)
    if got.jobs < 1:
        a.error("--jobs must be 1 or more")
    return got


def main(argv):
    asked = options(argv)
    ok, lines = ob.published()
    print("The tables as they are\n" + "\n".join(lines))
    if not ok:
        sys.exit("The counts of the pages do not come out. No table.")
    worst, off = check_t()
    print(f"\nCheck of the p of t: at four known places it is .05 within {worst:.1e}. J on the weeks worked out by hand: off by {off:.1e}")
    if worst > 1e-6 or off > 1e-9:
        sys.exit("The p of t or the weeks worked out by hand do not come out. No table.")
    places, lines = planted.worlds()
    print("\nThe test set, 2022 with 2024\n" + "\n".join(lines))
    print("The worlds\n" + "\n".join(f"  {w:4s} {what}" for w, what, _, _ in places))
    full = not asked.quick
    n_fresh, n_old, n_resp = (4000, 2000, 5000) if full else (400, 200, 500)
    where = {w: st for w, _, st, _ in places}
    fresh, old, resp = {}, {}, {}

    with Pool(asked.jobs) as pool:
        run = lambda st, how, share, seeds: pool.map(one, [(st, how, share, s) for s in seeds], chunksize=20)
        for w in where:
            old[w] = run(where[w], None, None, range(n_old))
        for label, how, share in planted.RESPONSES:
            for w in where:
                resp[label, w] = run(where[w], how, share, range(10000, 10000 + n_resp))

        # ------------------------------------------------------------------ check 2, before any fresh study
        if full:
            kept, other = kept_output(), []
            for (w, label, key), count in sorted(kept.items(), key=str):
                mine = sum(found(old[w] if label is None else resp[label, w], key, "P"))
                if mine != count:
                    other.append(f"{key} in {w}, {label or 'nothing there'}: here {mine}, kept {count}")
            print(f"\nCheck against the kept output of T-5080: {len(kept)} counts of studies found for H and H2 with P. Not the same: {len(other)}")
            if other or len(kept) != 64:
                sys.exit("\n".join(other) + "\nThe studies are not those of T-5080. No table.")
        for w in where:
            fresh[w] = run(where[w], None, None, range(FRESH, FRESH + n_fresh))

    # ------------------------------------------------------------------ the level
    print(f"\n\nNothing there, fresh: studies found of {n_fresh}, seeds {FRESH} to {FRESH + n_fresh - 1}. In brackets the 99% Wilson limits in per cent.")
    print("'generous': the lower limit is above 5%. 'strict': the upper limit is below 5%. Then, of the studies found, those with the score below 0.")
    kind = {}
    for key in KEYS:
        for way in WAYS:
            print(f"\n{key}, {way}: {WHAT[way]}")
            for w in where:
                k = sum(found(fresh[w], key, way))
                low, high = wilson(k, n_fresh)
                kind[key, way, w] = level(k, n_fresh)
                print(f"  {w:5s}{k:6d}  {100 * k / n_fresh:5.2f}% ({100 * low:4.2f} to {100 * high:4.2f})  {kind[key, way, w]:9s} below 0: {below(fresh[w], key, way):4d}"
                      f"   | old seeds: {sum(found(old[w], key, way)):4d} of {n_old}")
    keeps = {(key, way): not any(kind[key, way, w] == "generous" for w in where) for key in KEYS for way in WAYS}
    print("\nToo generous in, of the eight worlds:")
    for key in KEYS:
        for way in WAYS:
            bad = [w for w in where if kind[key, way, w] == "generous"]
            print(f"  {key:3s} {way}: {len(bad)}  {', '.join(bad) or 'none'}{'   keeps its level' if keeps[key, way] else ''}"
                  + ("   too strict in " + ", ".join(w for w in where if kind[key, way, w] == "strict") if any(kind[key, way, w] == "strict" for w in where) else ""))

    print("\nHow the ways agree, in U with nothing there, fresh: found by both, by the first alone, by the second alone")
    for key in KEYS:
        for i, a in enumerate(WAYS):
            for b in WAYS[i + 1:]:
                fa, fb = found(fresh["U"], key, a), found(fresh["U"], key, b)
                print(f"  {key:3s} {a} and {b}: {sum(x and y for x, y in zip(fa, fb)):4d} {sum(x and not y for x, y in zip(fa, fb)):4d} {sum(y and not x for x, y in zip(fa, fb)):4d}")

    # ------------------------------------------------------------------ the responses
    for label, _, _ in planted.RESPONSES:
        print(f"\n\n{label}: studies found of {n_resp}, seeds 10000 to {10000 + n_resp - 1}, the share, and against U study by study: gained, lost, standard errors (* differs)")
        for key in KEYS:
            for way in WAYS:
                print(f"\n{key}, {way}: {WHAT[way]}")
                for w in where:
                    f = found(resp[label, w], key, way)
                    line_ = f"  {w:5s}{sum(f):6d}  {100 * sum(f) / n_resp:5.1f}%"
                    if w not in ("R", "U"):
                        g, l, z = planted.side_by_side(f, found(resp[label, "U"], key, way))
                        line_ += f"   {g:4d} {l:4d} {z:+5.1f}{'*' if planted.differs(z) else ''}"
                    print(line_)

    # ------------------------------------------------------------------ the chosen way
    count = lambda label, w, key, way: sum(found(resp[label, w], key, way))
    chosen, usable, near = {}, {}, NEAR * n_resp // 5000
    print("\n\nThe chosen way: among J, F and C those that keep their level, the one that finds the silence at 5% in U most often, F before J before C")
    for key in KEYS:
        able = [way for way in ORDER if keeps[key, way]]
        chosen[key] = max(able, key=lambda way: count(SILENCES[0], "U", key, way)) if able else None
        ends = ENDS if key == "H2" else ENDS[:2]
        far = [f"{label} in {w} ({count(label, w, key, chosen[key]) - count(label, 'U', key, chosen[key]):+d})"
               for label in SILENCES for w in ends if abs(count(label, w, key, chosen[key]) - count(label, "U", key, chosen[key])) >= near] if chosen[key] else []
        usable[key] = bool(chosen[key]) and not far
        print(f"  {key:3s} keep their level: {', '.join(able) or 'none'}. Silence at 5% in U: " + ", ".join(f"{way} {count(SILENCES[0], 'U', key, way)}" for way in ORDER)
              + f". Chosen: {chosen[key] or 'none'}.")
        if chosen[key]:
            print(f"      sight at the ends {', '.join(ends)}, both silences, {near} studies or more from U: {', '.join(far) or 'none'}. "
                  + (f"{key} is {'usable' if usable[key] else 'NOT usable'}." if key == "H2" else "Printed only; decides nothing."))
        elif key == "H2":
            print("      H2 is NOT usable.")

    # ------------------------------------------------------------------ the expectations
    gen = {(key, way): sum(kind[key, way, w] == "generous" for w in where) for key in KEYS for way in WAYS}
    fewer = {key: all(sum(found(fresh[w], key, "J")) < sum(found(fresh[w], key, "P")) for w in where) for key in KEYS}
    verdicts = [
        (all(gen[key, "P"] >= 5 for key in KEYS), "P is too generous in at least five of the eight worlds: " + ", ".join(f"{key} in {gen[key, 'P']}" for key in KEYS)),
        (all(keeps[key, "F"] for key in KEYS), "F keeps its level: " + ", ".join(f"{key} too generous in {gen[key, 'F']}" for key in KEYS)),
        (all(fewer[key] and gen[key, "J"] >= 1 for key in KEYS),
         "J finds fewer than P in every world and is too generous in at least one: " + ", ".join(f"{key} fewer in every world {'yes' if fewer[key] else 'no'}, too generous in {gen[key, 'J']}" for key in KEYS)),
        (all(keeps[key, "C"] for key in KEYS), "C keeps its level: " + ", ".join(f"{key} too generous in {gen[key, 'C']}" for key in KEYS)),
    ]
    if chosen["H2"]:
        share = 100 * count(SILENCES[0], "U", "H2", chosen["H2"]) / n_resp
        verdicts.append((34 <= share <= 42 and usable["H2"], f"H2 with {chosen['H2']} finds the silence at 5% in U in 34 to 42% of studies and is usable: {share:.1f}%, {'usable' if usable['H2'] else 'not usable'}"))
    else:
        verdicts.append((False, "H2 has a chosen way, finds the silence at 5% in U in 34 to 42% and is usable: no way keeps its level"))
    print("\n\nWhat the plan expected")
    for k, (came, text) in enumerate(verdicts, 1):
        print(f"  {k}. {'came out        ' if came else 'DID NOT COME OUT'}  {text}")

    # ------------------------------------------------------------------ the reading
    if not full:
        print("\nA quick run: nothing is read on the tables as they are.")
        return
    if not usable["H2"]:
        print("\n  6. no expectation: H2 is not usable, and nothing is read on the tables as they are.")
        return
    way = chosen["H2"]
    lines, scores = reading(way)
    whole = [scores[records, "all recordings", "H2"] for records in ob.RECORDS]
    came = all(not is_found(p, way) and score < 0 for score, p in whole)
    print(f"  6. {'came out        ' if came else 'DID NOT COME OUT'}  H2 with {way} finds nothing in either set and its score is below 0 in both: "
          + ", ".join(f"{records} {100 * score:+.2f} points, p = {p:.3f}" for records, (score, p) in zip(ob.RECORDS, whole)))
    print(f"\n\nThe reading of the tables as they are: H2 with {way} ({WHAT[way]}), and H beside it. 'test' is 2022 with 2024, 'development' is 2023.")
    print("\n".join(lines))
    parts = [scores[records, part, "H2"][0] for records in ob.RECORDS for part in ("5 minutes", "9 minutes") if (records, part, "H2") in scores]
    print("  By the length of the recording the four scores of H2 have " + ("one sign: the two sets are alike." if len(parts) == 4 and (all(s < 0 for s in parts) or all(s > 0 for s in parts)) else "not one sign: the two sets are not alike."))
    print(f"\nWhat it could have seen on the test set, H2 with {way}: per cent of {n_resp} studies")
    for label in SILENCES:
        print(f"  {label:15s}" + "".join(f"  {w} {100 * count(label, w, 'H2', way) / n_resp:.1f}" for w in ("R", "U") + ENDS))


if __name__ == "__main__":
    main(sys.argv[1:])

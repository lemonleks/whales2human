"""Counts made after the first run of lean.py. T-5080. The plan does not have them.

    python3 -I experiments/onset-lean/extra.py                 all parts, 3 minutes on ten cores
    python3 -I experiments/onset-lean/extra.py bands           one of them: bands, away, share, agree, length

bands     Why G2 says "found" in 60% of studies with nothing there. In U, with nobody responding, 500 studies with seeds
          0 to 499: how far the score of A lies from the middle of each band (G, G2, G3), how that distance varies from
          study to study, and how wide the band itself is. A band is a fair measure only if the two are alike. The sets
          are drawn anew, from Random(1,000,000 + seed), so no p of the first run is counted twice.
away      Where the offset of G2 lies. In U, with nobody responding, 120 studies with seeds 0 to 119: the change at the
          onsets that G2 keeps, beside the mean change at the moments it may draw for each, split by the length of
          the recording, by whether the listeners were silent in the minute before, and by whether the moments lie
          before the onset, after it or on both sides. No random number but those that make the study.
share     How much of a silence the line takes with it. In R and in U: the mean score of A, H and H2 with nobody
          responding (seeds 0 to 1,999) and with the silence at 5% and at 10% (seeds 10,000 to 14,999), and what a
          silence moves each score by, and how each score varies from study to study (sd). The studies are those of the
          first run; no band is drawn.
agree     The two programs side by side, from output.txt and recount.txt as they are kept. With the seeds of the plan:
          every count of studies found at p <= .05 for H, H2, G2 and G3 in the 32 cells. With the seeds of the second
          program: its counts with nothing there beside those here, and both together.
length    The reading of the tables as they are, split by the length of the recording: the score of H, its cases and its
          beginnings, for 2022 with 2024 and for 2023. The split was first made by another contributor who recounted the
          reading, after the result was known. No range and no p.
"""
import argparse
import os
import random
import re
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lean
from lean import ob


def bands_one(seed):
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=("minute", 0.0))
    draw = random.Random(1_000_000 + seed)
    lists = {"G": [], "G2": [], "G3": []}
    seen = {"G": 0, "G2": 0, "G3": 0}
    cases = {"G": 0, "G2": 0, "G3": 0}
    steps = []
    for u in study.units:
        t, at = u.table, u.marks.at
        for i in at:
            same = t.equally_busy()[t.busy(i)]
            far = lean.far(t, at, i)
            for key, cand in (("G", same), ("G2", far), ("G3", lean.both(t)[t.busy(i), t.busy(i, 3)])):
                if cand:
                    lists[key].append([t.change[j] for j in cand])
                    seen[key] += t.change[i]
                    cases[key] += t.cases
            if far:
                steps.append((len(set(far)), len(far)))
    out = {}
    for key in lists:
        div = ob.MINUTE * cases[key] / 100
        sets = [sum(v[draw.randrange(len(v))] for v in lists[key]) / div for _ in range(ob.SETS)]
        out[key] = (seen[key] / div - statistics.mean(sets), statistics.pstdev(sets))
    out["steps"] = steps
    return out


def bands(jobs):
    with Pool(jobs) as pool:
        res = pool.map(bands_one, range(500), chunksize=10)
    print("\nbands. U, nobody responding, 500 studies. Points of active steps.")
    print(f"{'':6s}{'score minus the middle of its band':>38s}{'how that varies over studies (sd)':>38s}{'width of the band (mean sd of its sets)':>44s}{'ratio':>8s}")
    for key in ("G", "G2", "G3"):
        off = [r[key][0] for r in res]
        wide = statistics.mean(r[key][1] for r in res)
        print(f"{key:6s}{statistics.mean(off):+38.3f}{statistics.pstdev(off):38.3f}{wide:44.3f}{statistics.pstdev(off) / wide:8.2f}")
    steps = [s for r in res for s in r["steps"]]
    print(f"G2: of {len(steps)} beginnings with a second to draw from, {sum(a == 1 for a, _ in steps)} have all of them in one step and "
          f"{sum(a <= 2 for a, _ in steps)} in two or fewer. Median: {statistics.median(b for _, b in steps):.0f} seconds in {statistics.median(a for a, _ in steps):.0f} steps.")


def away_one(seed):
    study = ob.make_study(ob.records_of("test"), random.Random(seed), "redrawn", state=("minute", 0.0))
    tot = {}
    for u in study.units:
        t, at = u.table, u.marks.at
        for i in at:
            far = lean.far(t, at, i)
            if not far:
                continue
            side = "its moments all later" if all(j > i for j in far) else "all earlier" if all(j < i for j in far) else "on both sides"
            for key in ("all that G2 keeps", f"recordings of {u.seconds} s", "silent in the minute before" if t.busy(i) == 0 else "not silent before", side):
                d = tot.setdefault(key, [0, 0.0, 0.0, 0])
                d[0] += 1
                d[1] += t.change[i]
                d[2] += statistics.mean(t.change[j] for j in far)
                d[3] += t.cases
    return tot


def away(jobs):
    with Pool(jobs) as pool:
        res = pool.map(away_one, range(120), chunksize=5)
    tot = {}
    for r in res:
        for key, d in r.items():
            t = tot.setdefault(key, [0, 0.0, 0.0, 0])
            for k in range(4):
                t[k] += d[k]
    print("\naway. U, nobody responding, 120 studies. Points of active steps.")
    print(f"{'':30s}{'beginnings':>12s}{'change at the onset':>22s}{'mean change at its moments':>30s}{'difference':>12s}")
    for key in ("all that G2 keeps", "recordings of 293 s", "recordings of 533 s", "silent in the minute before", "not silent before",
                "its moments all later", "all earlier", "on both sides"):
        n, a, b, cases = tot[key]
        div = ob.MINUTE * cases / 100
        print(f"{key:30s}{n:12d}{a / div:+22.2f}{b / div:+30.2f}{(a - b) / div:+12.2f}")


def share_one(job):
    where, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=where)
    if share:
        ob.plant(study, "silence", rng, share)
    got = lean.forecast(study)
    change = ob.scores(study)[0]
    return sum(r[1] for r in change) / sum(r[2] for r in change) / ob.MINUTE, got["score H"], got["score H2"]


def share(jobs):
    print("\nshare. Mean score in points of active steps, and what a silence moves it by.")
    print(f"{'':30s}{'A':>9s}{'H':>9s}{'H2':>9s}")
    with Pool(jobs) as pool:
        for name, where in (("R", None), ("U", ("minute", 0.0))):
            mean = {}
            for label, part, seeds in (("nobody responding", None, range(2000)), ("silence at 5%", 0.05, range(10000, 15000)), ("silence at 10%", 0.10, range(10000, 15000))):
                res = pool.map(share_one, [(where, part, s) for s in seeds], chunksize=20)
                mean[label] = [100 * statistics.mean(r[k] for r in res) for k in range(3)]
                spread = [100 * statistics.pstdev(r[k] for r in res) for k in range(3)]
                print(f"{name + ', ' + label:30s}" + "".join(f"{v:+9.3f}" for v in mean[label]) + "   from study to study (sd): " + "".join(f"{v:7.3f}" for v in spread))
            for label in ("silence at 5%", "silence at 10%"):
                moved = [a - b for a, b in zip(mean[label], mean["nobody responding"])]
                print(f"{name + ', moved by the ' + label:30s}" + "".join(f"{v:+9.3f}" for v in moved)
                      + f"   H keeps {100 * moved[1] / moved[0]:.0f}% of what A is moved by, H2 {100 * moved[2] / moved[0]:.0f}%")


LABELS = {"nothing there": None, "silence at 10%": "silence at 10%", "silence at 5%": "silence at 5%", "exchange at 30%": "exchange at 30%"}


def second(lines):
    """One run of recount.txt: {(world, response or None, comparison): studies found at p <= .05}"""
    cells, at = {}, None
    for line in lines:
        m = re.match(r"== ([\w+-]+), ([\w %]+): \d+ studies", line)
        if m and m.group(2) in LABELS:
            at = (m.group(1), LABELS[m.group(2)])
        elif line.startswith("== "):
            at = None
        elif at:
            m = re.match(r"   (H2|H|G2|G3)\s+(\d+)/\d+", line)
            if m:
                cells[at + (m.group(1),)] = int(m.group(2))
    return cells


def first(lines):
    """The same from output.txt"""
    cells, names = {}, {lean.NAMES[k]: k for k in lean.NEW}
    at = None
    for k, line in enumerate(lines):
        m = re.match(r"([\w %]+), world ([\w+-]+): \d+ studies", line)
        if line.startswith("Nothing there."):
            keys = lines[k + 1].split()
            for row in lines[k + 2:]:
                f = row.split()
                if not f or f[0] == "By":
                    break
                for name, v in zip(keys, f[1:9]):
                    if name in lean.NEW:
                        cells[f[0], None, name] = int(v)
        elif m:
            at = (m.group(2), m.group(1))
        elif "|" not in line:
            at = None if not line.strip() else at
        elif at and line.split("|")[0].rstrip() in names:
            cells[at + (names[line.split("|")[0].rstrip()],)] = int(line.split("|")[1].split()[0])
    return cells


def agree():
    theirs = (HERE / "recount.txt").read_text().splitlines()
    cut = [k for k, line in enumerate(theirs) if line.startswith("$ ")]
    mine = first((HERE / "output.txt").read_text().splitlines())
    plan, own = second(theirs[cut[0]:cut[1]]), second(theirs[cut[1]:cut[2]] if len(cut) > 2 else theirs[cut[1]:])
    both = sorted(set(mine) & set(plan), key=str)
    other = [k for k in both if mine[k] != plan[k]]
    print("\nagree. The first program (output.txt) and the second (recount.txt), as they are kept.\n")
    print(f"  With the seeds of the plan: {len(both)} counts of studies found at p <= .05 for H, H2, G2 and G3 in both outputs, "
          f"{sum(k[1] is None for k in both)} of them with nothing there. Not the same: {len(other)}.")
    for k in other[:20]:
        print(f"    {k}: here {mine[k]}, second program {plan[k]}")
    worlds = ("R", "U", "M-", "M+", "Q-", "Q+", "M-1", "M+1")
    print("  With nothing there, studies found of 2,000: seeds of the plan, seeds of the second program, and both as per cent of 4,000")
    print(f"  {'':4s}" + "".join(f"{w:>20s}" for w in worlds))
    for key in ("H", "H2", "G3", "G2"):
        print(f"  {key:4s}" + "".join(f"{mine[w, None, key]:6d}{own[w, None, key]:6d}{100 * (mine[w, None, key] + own[w, None, key]) / 4000:7.2f}%" for w in worlds))
    over = {key: [w for w in worlds if own[w, None, key] > lean.LEVEL[1]] for key in ("H", "H2", "G3")}
    print("  Above 140 with the seeds of the second program: " + "; ".join(f"{key} in {', '.join(ws) or 'no world'}" for key, ws in over.items()))
    for label in ("silence at 5%", "silence at 10%"):
        print(f"  {label}, studies found of 5,000: seeds of the plan, then seeds of the second program")
        for key in ("H", "H2", "G3"):
            print(f"  {key:4s}" + "".join(f"{mine[w, label, key]:10d}{own[w, label, key]:6d}    " for w in worlds))


def length():
    print("\nlength. H on the tables as they are, by the length of the recording. Points of active steps.")
    for records in ob.RECORDS:
        parts = {}
        for u in lean.state.own(records).units:
            for i in u.marks.at:
                for key in (f"recordings of {u.seconds} s", "all"):
                    d = parts.setdefault(key, [0.0, 0, 0])
                    d[0] += lean.line(u.table).residuals(i)[0]
                    d[1] += u.table.cases
                    d[2] += 1
        for key in sorted(parts, reverse=True):
            total, cases, beginnings = parts[key]
            print(f"  {records:12s} {key:20s} H {100 * total / cases / ob.MINUTE:+.2f} points, {cases:4d} cases at {beginnings:3d} beginnings")


def main(argv):
    a = argparse.ArgumentParser(description="Counts made after the first run of lean.py.", allow_abbrev=False)
    a.add_argument("parts", nargs="*", help="which to run, of bands, away, share, agree, length (default: all, in this order)")
    a.add_argument("--jobs", type=int, default=min(os.cpu_count(), 10))
    asked = a.parse_args(argv)
    if any(part not in ("bands", "away", "share", "agree", "length") for part in asked.parts):
        a.error("a part is one of bands, away, share, agree, length")
    print("$ python3 -I experiments/onset-lean/extra.py" + ("" if not asked.parts else " " + " ".join(asked.parts)))
    if not asked.parts or "bands" in asked.parts:
        bands(asked.jobs)
    if not asked.parts or "away" in asked.parts:
        away(asked.jobs)
    if not asked.parts or "share" in asked.parts:
        share(asked.jobs)
    if not asked.parts or "agree" in asked.parts:
        agree()
    if not asked.parts or "length" in asked.parts:
        length()


if __name__ == "__main__":
    main(sys.argv[1:])

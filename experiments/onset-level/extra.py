"""T-5134, counted after the first run. Nothing here was in the plan. pooled, agree and seeds read the kept outputs and
other reads the tables as they are. small, equal and shared make studies: small 36,000 from the tables of 2023,
equal and shared those of the two programs again, with the same seeds.

    python3 -I experiments/onset-level/extra.py            all parts, 3 minutes on eight cores
    python3 -I experiments/onset-level/extra.py pooled     one of them: pooled, agree, seeds, other, small, equal, shared
    python3 -I experiments/onset-level/extra.py --jobs 4   with 4 processes (default: all cores)

pooled    For H and H2 and each way: the fresh studies found with nothing there in the eight worlds together, of 32,000,
          and the same with the old 2,000 a world added, of 48,000. The worlds share their seeds, so this is no test.
agree     The two programs side by side, from output.txt and recount.txt as they are kept: with the seeds of the plan,
          every count of studies found in both outputs.
seeds     The level with the seeds of the second program beside those of the plan, from the kept outputs: the fresh
          studies of each, and all four sets of a world together (4,000 + 2,000 of each program, 12,000), with the
          99% Wilson limits of the plan's rule.
other     The reading of the tables as they are by the ways that the rule did not choose. This part makes no study.
small     The worlds R and U made of the tables of 2023, which have 25 weeks with a beginning where the test set has
          54: the level, and the two silences. The second program ran this first, beside the plan and after its
          reading. Here it is run by the first program with the same seeds, and set beside its counts.
equal     J and F at one level. In U, each way is cut to the largest p at which at most 5% of the 4,000 fresh studies
          with nothing there are found, and the studies with the silence at 5% are counted at that cut. With the seeds
          of the plan and with those of the second program. The second program counted this first, in a scratch script.
shared    How far the worlds are one world. Of the fresh studies that a way finds for H2 in U with nothing there, those
          that it also finds with the same seed in each other world. The second program counted this first.
"""
import argparse
import math
import os
import random
import re
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORLDS = ("R", "U", "M-", "M+", "Q-", "Q+", "M-1", "M+1")
KEYS, WAYS = ("H", "H2"), ("P", "C", "J", "F")
LABELS = ("silence at 10%", "silence at 5%", "exchange at 30%")


def first(lines):
    """output.txt: {(kind, comparison, way, world): studies found}, kind one of 'fresh', 'old' and the three responses"""
    cells, kind, at = {}, None, None
    for line in lines:
        m = re.match(r"(silence at 10%|silence at 5%|exchange at 30%): studies found", line)
        if line.startswith("Nothing there, fresh"):
            kind = "fresh"
        elif m:
            kind = m.group(1)
        elif line.startswith(("Too generous in", "How the ways agree", "The chosen way")):
            kind = None
        m = re.match(r"(H2?), ([PCJF]):", line)
        if m:
            at = m.groups()
            continue
        m = re.match(r"  (R|U|M-|M\+|Q-|Q\+|M-1|M\+1)\s+(\d+)\s", line)
        if m and kind and at:
            cells[(kind,) + at + (m.group(1),)] = int(m.group(2))
            old = re.search(r"old seeds:\s+(\d+) of", line)
            if old:
                cells[("old",) + at + (m.group(1),)] = int(old.group(1))
    return cells


def pooled():
    cells = first((HERE / "output.txt").read_text().splitlines())
    print("\npooled. Studies found with nothing there in the eight worlds together.")
    print(f"{'':8s}{'fresh, of 32,000':>22s}{'fresh and old, of 48,000':>30s}")
    for key in KEYS:
        for way in WAYS:
            fresh = sum(cells["fresh", key, way, w] for w in WORLDS)
            both = fresh + sum(cells["old", key, way, w] for w in WORLDS)
            print(f"{key:4s}{way:4s}{fresh:12d}{100 * fresh / 32000:9.2f}%{both:18d}{100 * both / 48000:11.2f}%")


def second(lines):
    """One run of recount.txt: {(kind, comparison, way, world): (found, of)}"""
    cells, at = {}, None
    names = {"nothing there, fresh": "fresh", "nothing there, old": "old", "nothing there, a second set of seeds": "fresh 2"}
    for line in lines:
        m = re.match(r"== ([\w+-]+), ([\w ,%]+?): \d+ studies", line)
        if m:
            at = (names.get(m.group(2), m.group(2)), m.group(1))
        elif line.startswith("== "):
            at = None
        elif at:
            m = re.match(r"   (H2?)\s+([PCJF])\s+found\s+(\d+)/(\d+)", line)
            if m:
                cells[at[0], m.group(1), m.group(2), at[1]] = (int(m.group(3)), int(m.group(4)))
    return cells


def runs():
    theirs = (HERE / "recount.txt").read_text().splitlines()
    cut = [k for k, line in enumerate(theirs) if line.startswith("$ ")] + [len(theirs)]
    return [second(theirs[a:b]) for a, b in zip(cut, cut[1:])]


def agree():
    mine = first((HERE / "output.txt").read_text().splitlines())
    plan = runs()[0]
    both = sorted(set(mine) & set(plan), key=str)
    other = [k for k in both if mine[k] != plan[k][0]]
    print("\nagree. The first program (output.txt) and the second (recount.txt), as they are kept, with the seeds of the plan.")
    print(f"  Counts of studies found in both outputs: {len(both)}, of them fresh {sum(k[0] == 'fresh' for k in both)}, old {sum(k[0] == 'old' for k in both)}, "
          f"with a response {sum(k[0] in LABELS for k in both)}. Only here: {len(set(mine) - set(plan))}. Only there: {len(set(plan) - set(mine))}. Not the same: {len(other)}.")
    for k in other[:20]:
        print(f"    {k}: here {mine[k]}, second program {plan[k][0]}")


def wilson(k, n, z=2.5758293035489):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def seeds():
    plan, own = runs()[:2]
    print("\nseeds. Studies found with nothing there: fresh with the seeds of the plan, fresh with those of the second program (3,000,000 onward), each of 4,000")
    print("('generous' is of the second: 236 or more), then the two fresh sets together, of 8,000, then the four sets of a world together, of 12,000")
    print("(the old 2,000 of each program added), each in per cent with 99% Wilson limits. * the lower limit is above 5%.")
    for key in KEYS:
        for way in WAYS:
            print(f"\n{key}, {way}")
            for w in WORLDS:
                a, b = plan["fresh", key, way, w][0], own["fresh", key, way, w][0]
                k = a + b + plan["old", key, way, w][0] + own["old", key, way, w][0]
                low, high = wilson(k, 12000)
                low8, high8 = wilson(a + b, 8000)
                print(f"  {w:5s}{a:5d}{b:5d}{'  generous' if wilson(b, 4000)[0] > 0.05 else '          '}{a + b:6d}  {100 * (a + b) / 8000:5.2f}% ({100 * low8:4.2f} to {100 * high8:4.2f}){' *' if low8 > 0.05 else '  '}"
                      f"{k:7d}  {100 * k / 12000:5.2f}% ({100 * low:4.2f} to {100 * high:4.2f}){' *' if low > 0.05 else ''}")
    print("\nThe eight worlds together, which share their seeds and are no eight checks: fresh of both programs, of 64,000, and all sets, of 96,000")
    for key in KEYS:
        for way in WAYS:
            f8 = sum(plan["fresh", key, way, w][0] + own["fresh", key, way, w][0] for w in WORLDS)
            all_ = f8 + sum(plan["old", key, way, w][0] + own["old", key, way, w][0] for w in WORLDS)
            print(f"  {key:3s} {way}: {f8:6d} {100 * f8 / 64000:5.2f}%   {all_:6d} {100 * all_ / 96000:5.2f}%")
    print("\nToo generous with the seeds of the second program, by the rule of the plan (236 or more of 4,000):")
    for key in KEYS:
        for way in WAYS:
            bad = [w for w in WORLDS if own["fresh", key, way, w][0] >= 236]
            print(f"  {key:3s} {way}: {len(bad)}  {', '.join(bad) or 'none'}")
    print("The silence at 5% in U, studies found of 5,000 with the seeds of the second program (800,000 onward): "
          + "; ".join(f"{key} " + ", ".join(f"{way} {own['silence at 5%', key, way, 'U'][0]}" for way in ("J", "F", "C")) for key in KEYS))


def bench():
    sys.path.insert(0, str(HERE))
    import level
    return level


def other():
    level = bench()
    ob, lean, state = level.ob, level.lean, level.state
    print("\nother. The tables as they are, every bout in its own recording: the score and the p by each way. The rule chose J; found is at the way's own cut-off.")
    for records in ob.RECORDS:
        study = state.own(records)
        got = lean.forecast(study)
        one_, two, cases = got["weeks H"]
        for key, num in (("H2", two), ("H", one_)):
            p = level.ways(num, cases, got[key])
            each = level.left_out(num, cases)[0]
            print(f"  {records:12s} {key:3s} {100 * got['score ' + key]:+.2f} points   " + "   ".join(f"{way} p = {p[way]:.3f}{' found' if level.is_found(p[way], way) else ''}" for way in WAYS)
                  + f"   with any one week left out: {100 * min(each) / ob.MINUTE:+.2f} to {100 * max(each) / ob.MINUTE:+.2f}")
    print("  The same reading as the program prints it, with F in the place of J, whole and by the length of the recording:")
    print("\n".join("  " + line for line in level.reading("F")[0]))


def small_one(job):
    level = bench()
    ob, lean = level.ob, level.lean
    where, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("development"), rng, "redrawn", state=where)
    if share:
        ob.plant(study, "silence", rng, share)
    got = lean.forecast(study)
    one_, two, cases = got["weeks H"]
    out = []
    for key, num in (("H", one_), ("H2", two)):
        p = level.ways(num, cases, got[key])
        out.append((p["P"], p["J"], p["F"], got["score " + key]))
    return tuple(out), len(cases)


def small(jobs):
    level = bench()
    theirs = runs()[2]
    print("\nsmall. R and U made of the tables of 2023. Studies found here, and in brackets by the second program with the same seeds.")
    sets = (("fresh", None, range(4000000, 4004000)), ("fresh 2", None, range(4010000, 4014000)),
            ("silence at 5%", 0.05, range(4100000, 4105000)), ("silence at 10%", 0.10, range(4100000, 4105000)))
    same = total = 0
    sums = {}
    with Pool(jobs) as pool:
        for kind, share, seeds_ in sets:
            for w, where in (("R", None), ("U", ("minute", 0.0))):
                got = pool.map(small_one, [(where, share, s) for s in seeds_], chunksize=20)
                res, weeks = [g[0] for g in got], sum(g[1] for g in got) / len(got)
                line = f"  {w} {kind:15s} of {len(res)}, {weeks:.1f} weeks with a beginning on average:"
                for key in KEYS:
                    for way in WAYS:
                        k = sum(level.found(res, key, way))
                        t = theirs.get((kind, key, way, w), (None, None))[0]
                        total += 1
                        same += k == t
                        mark = " generous" if share is None and wilson(k, len(res))[0] > 0.05 else ""
                        if share is None:
                            sums[w, key, way] = sums.get((w, key, way), 0) + k
                            sums[w, key, way, "below"] = sums.get((w, key, way, "below"), 0) + level.below(res, key, way)
                        line += f"  {key} {way} {k} ({t}){mark}"
                print(line)
    print(f"  The same count in both programs: {same} of {total}.")
    print("  With nothing there, the two sets together: of 8,000 in R and in U, of 16,000 in both, per cent with 99% Wilson limits (* lower limit above 5%), and of those found in R the scores below 0")
    for key in KEYS:
        for way in WAYS:
            r, u = sums["R", key, way], sums["U", key, way]
            cell = lambda k, n: f"{k:5d} {100 * k / n:5.2f}% ({100 * wilson(k, n)[0]:4.2f} to {100 * wilson(k, n)[1]:4.2f}){'*' if wilson(k, n)[0] > 0.05 else ' '}"
            print(f"    {key:3s} {way}  R {cell(r, 8000)}  U {cell(u, 8000)}  both {cell(r + u, 16000)}  below 0 in R: {sums['R', key, way, 'below']} of {r}")
    plan = runs()[0]
    print("  The silence at 5% in U made of the test set, for the same ways, from the first run of the second program: "
          + ", ".join(f"H2 {way} {plan['silence at 5%', 'H2', way, 'U'][0]}" for way in WAYS))


def own_cut(ps):
    """The largest p at which at most 5% of the studies are found; None if there is none"""
    best = None
    for c in sorted(set(ps)):
        if sum(q <= c + 1e-12 for q in ps) > 0.05 * len(ps):
            break
        best = c
    return best


def equal(jobs):
    level = bench()
    col = {"P": 0, "J": 1, "F": 2}
    print("\nequal. U, each way cut to the largest p at which at most 5% of the 4,000 fresh studies with nothing there are found; then the studies with the silence at 5%, of 5,000, at p <= .05 and at that cut.")
    with Pool(jobs) as pool:
        for name, fresh, loud in (("seeds of the plan", range(2000000, 2004000), range(10000, 15000)), ("seeds of the second program", range(3000000, 3004000), range(800000, 805000))):
            none = pool.map(level.one, [(("minute", 0.0), None, None, s) for s in fresh], chunksize=20)
            resp = pool.map(level.one, [(("minute", 0.0), "silence", 0.05, s) for s in loud], chunksize=20)
            for k, key in enumerate(KEYS):
                line = f"  {name:28s} {key:3s}"
                for way in ("P", "J", "F"):
                    cut = own_cut([r[k][col[way]] for r in none])
                    line += f"   {way}: {sum(level.found(resp, key, way)):5d}, at p <= {cut:.4f} {sum(r[k][col[way]] <= cut + 1e-12 for r in resp):5d}"
                print(line)


def shared(jobs):
    level = bench()
    places, _ = level.planted.worlds()
    where = {w: st for w, _, st, _ in places}
    print("\nshared. H2, nothing there, the 4,000 fresh studies of the plan: of the studies that a way finds in U, those that it also finds with the same seed in another world.")
    with Pool(jobs) as pool:
        res = {w: pool.map(level.one, [(where[w], None, None, s) for s in range(2000000, 2004000)], chunksize=20) for w in WORLDS}
    for way in ("J", "F"):
        base = level.found(res["U"], "H2", way)
        print(f"  {way}: in U {sum(base)}; also in " + ", ".join(f"{w} {sum(a and b for a, b in zip(base, level.found(res[w], 'H2', way)))}" for w in WORLDS if w != "U"))


def main(argv):
    names = ("pooled", "agree", "seeds", "other", "small", "equal", "shared")
    a = argparse.ArgumentParser(description="Counts made after the first run of level.py.", allow_abbrev=False)
    a.add_argument("parts", nargs="*", help=f"which to run, of {', '.join(names)} (default: all, in this order)")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    asked = a.parse_args(argv)
    if any(part not in names for part in asked.parts):
        a.error("a part is one of " + ", ".join(names))
    if asked.jobs < 1:
        a.error("--jobs must be 1 or more")
    parts, jobs = asked.parts or names, asked.jobs
    print("$ python3 -I experiments/onset-level/extra.py" + "".join(" " + part for part in asked.parts))
    if "pooled" in parts:
        pooled()
    if "agree" in parts:
        agree()
    if "seeds" in parts:
        seeds()
    if "other" in parts:
        other()
    if "small" in parts:
        small(jobs)
    if "equal" in parts:
        equal(jobs)
    if "shared" in parts:
        shared(jobs)


if __name__ == "__main__":
    main(sys.argv[1:])

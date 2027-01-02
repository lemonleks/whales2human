"""Independent raw reader from #5300, run IDs and exact counts without a solver."""
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "still-matches"))
import audit  # independent CSV and MAT reader, with separate fault and tag-end checks
sys.path.pop(0)


def runs(folder, rows):
    """Assign endpoints to runs by counting all earlier interruptions."""
    ids, follow, holes, rises = {}, {}, {}, {}
    faults = audit.read(HERE.parent / "pressure-faults/faults.csv")
    for tag in sorted({x.tag for x in rows.values()}):
        ends = [x for x in rows.values() if x.tag == tag]
        if len({e.flag for e in ends}) < 2:
            continue
        # The two documented clock skips cannot touch a candidate bridge.
        assert tag not in ("sw078c", "sw091a")
        path, = (folder / "S06").glob("sw??_"+tag[2:]+"prh*.mat")
        mat = loadmat(path, squeeze_me=True, variable_names=["fs", "p"])
        fs, z = mat["fs"], mat["p"]
        bad = ~np.isfinite(z)
        for row in faults:
            if row["tag"] == path.name[:9]:
                a, b = (round(fs*float(row[k])) for k in ("start_s", "end_s"))
                bad[max(0, a-round(fs)):b+round(fs)+1] = True
        missing = bad.cumsum()
        shallow = ((~bad) & (z < 10)).cumsum()
        for e in ends:
            i, j = int(fs*e.t), int(fs*(e.t+30))
            assert not bad[i] and z[i] >= 10
            holes[e], rises[e] = missing[i], shallow[i]
            ids[e] = (tag, missing[i], shallow[i])
            follow[e] = (tag, missing[j], shallow[j])
    return ids, follow, holes, rises


def compatible(p, q):
    return all(abs(a.t-b.t) >= 60 for a in p for b in q)


def earlier(p):
    return int(p[0].t > p[1].t)


def values(p):
    r = round(p[0].r*1e6)-round(p[1].r*1e6)
    return (r, -r, -r if earlier(p) else r, r if earlier(p) else -r)


def enumerate_sets(edges):
    """Keep both extrema as minima of signed sums. Each path is one matching.

    Key = counts by order. Value = count of matchings, minima of R, -R,
    order, -order, 0-first R, its negative, 1-first R, its negative,
    then common endpoints, common pairs, and possible later ends.
    """
    pairs = sorted(edges, key=lambda p: min(x.t for x in p))
    n = len(pairs)
    allowed = [sum(1 << j for j in range(i+1, n) if compatible(p, pairs[j]))
               for i, p in enumerate(pairs)]

    @cache
    def visit(mask):
        if not mask:
            return {(0, 0): (1, (0,)*8, set(), set(), set())}
        bit = mask & -mask
        i = bit.bit_length()-1
        p = pairs[i]
        # Exclude the first remaining pair or take it and remove its conflicts.
        choices = visit(mask-bit).copy()
        side = earlier(p)
        v = values(p)
        terms = v + ((0, 0) + v[:2] if side else v[:2] + (0, 0))
        for (x, y), (count, mins, ends, common, later) in visit(mask & allowed[i]).items():
            key = (x+1-side, y+side)
            score = tuple(a+b for a, b in zip(terms, mins))
            ends = ends | set(p)
            common = common | {p}
            later = later | {p[1-side]}
            if key in choices:
                num, old, e, c, l = choices[key]
                count += num
                score = tuple(map(min, score, old))
                ends = ends & e
                common = common & c
                later = later | l
            choices[key] = count, score, ends, common, later
        return choices

    result = visit((1 << n)-1)
    visit.cache_clear()
    return result


def ceiling(ends, edges):
    """Prove unrestricted maxima by the #5159 interval bound and small enumeration."""
    def slots(seq):
        t = float("inf")
        size = 0
        for e in sorted(seq, key=lambda x: -x.t):
            if t-e.t >= 60:
                size += 1
                t = e.t
        return size

    cap = min(slots(ends)//2, *(slots(e for e in ends if e.flag == i) for i in (0, 1)))
    if cap == 3:
        assert not any(audit.check(ps) for ps in combinations(edges, 3))
        cap = 2
    return cap


def flagged():
    suspect = {int(r["line"]) for r in audit.read(HERE.parent / "s19a-rows/rows.csv")}
    for file in ("shared-clicks.csv", "coda-pairs.csv"):
        for r in audit.read(HERE.parents[1] / "tools" / file):
            if r["table"] == "S19A":
                suspect.update([int(r["line"]), int(r["other_line"])])
    return suspect


def verify(label, tag, edges, k, output, rows, bounds=None):
    """Validate the saved capacity and every optimizing witness for this tag."""
    checks = [w for w in output if w[0] in ("max", "witness") and w[1:3] == [label, tag]]
    assert sum(w[0] == "max" for w in checks) == 1
    expected = set()
    if k and bounds is not None:
        expected.update([("R", "min"), ("R", "max")])
        if label == "same-balanced":
            expected.update([("order", "min"), ("order", "max")])
    for w in checks:
        if w[0] == "max":
            assert k == int(w[3])
            locators = w[4:]
        else:
            expected.remove(tuple(w[3:5]))
            locators = w[6:]
        pairs = [tuple(rows[int(i)] for i in s.split("/")) for s in locators if s != "-"]
        assert len(pairs) == k and audit.check(pairs) and set(pairs) <= set(edges)
        if label.endswith("balanced"):
            assert 2*sum(map(earlier, pairs)) == k
        if w[0] == "witness":
            j = (2 if w[3] == "order" else 0) + int(w[4] == "max")
            assert sum(values(p)[j] for p in pairs) == bounds[j] == int(w[5])*(-1)**j
    assert not expected


def leverage(folder, both, fixed, options, gaps):
    """Post-score checks. This one file has no skipped clock or pressure faults."""
    path = folder / "S06/sw15_085aprh10.mat"
    mat = loadmat(path, squeeze_me=True, variable_names=["fs", "p"])
    f, z = mat["fs"], mat["p"]
    minima, durations = [], []
    for p, q in both:
        a, b = min(p+q, key=lambda x: x.t), max(p+q, key=lambda x: x.t)
        assert a.tag == b.tag == "sw085a" and gaps[a] == gaps[b]
        depths = z[int(f*a.t):int(f*b.t)+1]
        minima.append(float(depths.min()))
        durations.append(np.count_nonzero(depths < 10)/f)
    print("largest minimum depth (m)", f"{max(minima):.6f}")
    print("least time shallower than 10 m (s)", f"{min(durations):.1f}")
    pair, = fixed
    assert (pair[0].line, pair[1].line) == (1779, 1805)
    print("forced R (m)", f"{values(pair)[0]/1e6:.6f}")
    count, v, *_ = enumerate_sets([p for p in options if p != pair])[(2, 2)]
    print("balanced four without forced pair", count, f"{v[0]/4e6:.6f}", f"{-v[1]/4e6:.6f}")


def main(folder):
    rows = audit.recount(folder)
    assert len(rows) == 328
    ids, follow, gaps, rises = runs(folder, rows)
    output = [s.split() for s in (HERE / "result.txt").read_text().splitlines()]
    old = [tuple(rows[int(i)] for i in w[3].split("/")) for w in output if w[0] == "pair"]
    assert len(old) == 15 and abs(audit.mean_dates(old)[0]-2.676795463) < 1e-6
    print("original same", *(f"{a.line}/{b.line}" for a, b in old if ids[a] == ids[b]))
    suspect = flagged()
    by = defaultdict(list)
    for row in rows.values():
        by[row.tag].append(row)
    dates = set()
    print("tag candidates 0-first 1-first compatible_opposites within_one_run")
    for tag, ends in sorted(by.items()):
        edges = [(a, b) for a, b in product(ends, repeat=2) if audit.check([(a, b)])]
        cap = ceiling(ends, edges)
        verify("any-free", tag, edges, cap, output, rows)
        verify("any-balanced", tag, edges, 2*(cap//2), output, rows)
        same = [(a, b) for a, b in edges if ids[a] == ids[b]]
        gap = [(a, b) for a, b in edges if gaps[a] != gaps[b]]
        if gap:
            print("gap", tag, len(gap), "valid shallow", sum(rises[a] != rises[b] for a, b in gap))
        first, second = [[p for p in same if earlier(p) == j] for j in (0, 1)]
        both = [(p, q) for p, q in product(first, second) if compatible(p, q)]
        within = sum(ids[p[0]] == ids[q[0]] for p, q in both)
        print(tag, len(same), len(first), len(second), len(both), within)
        if both:
            dates.add(ends[0].day)
        modes = {"same": same, "extended": [p for p in same if ids[p[0]] == follow[p[1-earlier(p)]]],
                 "clear": [p for p in same if all(x.line not in suspect for x in p)]}
        for name, options in modes.items():
            table = enumerate_sets(options)
            for balanced in (False, True):
                label = name + ("-balanced" if balanced else "-free")
                keys = [key for key in table if not balanced or key[0] == key[1]]
                k = max(map(sum, keys))
                top = [table[key] for key in keys if sum(key) == k]
                bounds = tuple(map(min, zip(*(entry[1] for entry in top))))
                verify(label, tag, options, k, output, rows, bounds)
                if balanced and k:
                    (count, v, common, fixed, later), = top
                    print(label, tag, "pairs", k, "schedules", count)
                    for j in (0, 1):
                        print("first", j, *(f"{v[4+2*j+i]*(-1)**i*2/k/1e6:.6f}" for i in (0, 1)))
                    if name == "same":
                        print("common ends", *sorted(x.line for x in common))
                        print("common pairs", *sorted((a.line, b.line) for a, b in fixed))
                        print("later failing extension", *sorted(x.line for x in later if ids[x] != follow[x]))
                        leverage(folder, both, fixed, options, gaps)
    print("both orders on", len(dates), "dates", *sorted(dates))
    print("All capacities, optimization bounds and saved witnesses verified.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(Path(sys.argv[1]))

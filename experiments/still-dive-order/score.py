"""T-5072. Exact capacity and residual ranges for same-tag call pairs."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import floor
from pathlib import Path
from statistics import fmean
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "still-matches"))
import pool  # #5300, including input pins, screening and original matching
sys.path.pop(0)


def bridge(rec, a, b, tail=0):
    start, stop = sorted((a.t, b.t))
    stop += tail
    if not rec.good(start, stop):
        return "gap"
    depths = rec.p[floor(start*rec.fs):floor(stop*rec.fs)+1]
    return "same" if depths.min() >= 10 else "shallow"


def order(pair):
    return 1 if pair[0].t < pair[1].t else -1


def effect(pair, metric):
    a, b = pair
    delta = round(a.r*1e6) - round(b.r*1e6)
    return delta if metric == "R" else order(pair)*delta


def choose(edges, balanced, metric=None, size=None, sign=1):
    """One binary variable per pair. Every half-open minute can hold one end."""
    if not edges:
        return []
    times = sorted({e.t for pair in edges for e in pair})
    matrix = [[int(any(t <= e.t and e.t-t < 60 for e in pair))
               for pair in edges] for t in times]
    lo, hi = [0]*len(times), [1]*len(times)
    if balanced:
        matrix.append(list(map(order, edges)))
        lo.append(0)
        hi.append(0)
    if size is None:
        cost = [-1]*len(edges)
    else:
        matrix.append([1]*len(edges))
        lo.append(size)
        hi.append(size)
        cost = [sign*effect(p, metric) for p in edges]
    fit = milp(cost, integrality=1, bounds=Bounds(0, 1),
               constraints=LinearConstraint(csc_matrix(matrix), lo, hi),
               options={"mip_rel_gap": 0})
    if not fit.success:
        raise RuntimeError(fit.message)
    indices = np.flatnonzero(fit.x > .5)
    value = sum(cost[i] for i in indices)
    assert abs(fit.fun-value) < .5 and abs(fit.mip_dual_bound-value) < .5
    result = [edges[i] for i in indices]
    assert size is None or len(result) == size
    assert not balanced or sum(map(order, result)) == 0
    assert all(pool.compatible(a, b) for a, b in result)
    ends = [e.t for pair in result for e in pair]
    assert all(abs(x-y) >= 60 for x, y in combinations(ends, 2))
    return result


def keys(pairs):
    return " ".join(f"{a.line}/{b.line}" for a, b in pairs)


def grouped(pairs):
    days = defaultdict(lambda: defaultdict(list))
    for a, b in pairs:
        days[a.day][a.tag].append(a.r-b.r)
    return {d: fmean(map(fmean, by.values())) for d, by in days.items()}


def original(slots, records):
    pairs = pool.original(slots)
    reference = (HERE.parent / "still-bouts/verify.txt").read_text().splitlines()
    expected = [k.replace("-", "/") for row in reference if " pairs " in row
                for k in row.split()[2:]]
    assert sorted(keys(pairs).split()) == sorted(expected) and len(pairs) == 15
    assert abs(fmean(grouped(pairs).values())-2.676795463) < 1e-6
    print("parent date tag other/wearer first lag_s R_m bridge through_followup")
    kept = []
    for p in pairs:
        a, b = p
        rec = records[a.tag]
        state = bridge(rec, a, b)
        print("pair", a.day, a.tag, keys([p]), int(a.t > b.t),
              f"{abs(a.t-b.t):.3f}", f"{a.r-b.r:.6f}", state, bridge(rec, a, b, 30))
        if state == "same":
            kept.append(p)
    for name, selected in [("all", pairs), ("same", kept)]:
        for s in [0, 1, -1]:
            subset = [p for p in selected if not s or order(p) == s]
            dates = grouped(subset)
            print("parent", name, {0: "both", 1: "0-first", -1: "1-first"}[s],
                  len(subset), len(dates), f"{fmean(dates.values()):.6f}" if dates else "NA")


def report(name, stats):
    """Per-tag ranges combine independently because endpoints only conflict within tag."""
    for metric, tags in stats.items():
        days = defaultdict(list)
        for day, bounds in tags:
            days[day].append(bounds)
        ranges = {d: tuple(map(fmean, zip(*days[d]))) for d in sorted(days)}
        for day, interval in ranges.items():
            print("date", name, metric, day, *(f"{v:.6f}" for v in interval))
        for omit in [None, *ranges]:
            selected = [x for d, x in ranges.items() if d != omit]
            interval = list(map(fmean, zip(*selected)))
            print("range", name, metric, "all" if omit is None else "omit-"+omit,
                  *(f"{v:.6f}" for v in interval) if interval else ["NA"])


def schedules(name, by_tag, balanced):
    stats = defaultdict(list)
    dates, n, tags = set(), 0, 0
    label = name + ("-balanced" if balanced else "-free")
    for tag, edges in by_tag.items():
        best = choose(edges, balanced)
        k = len(best)
        print("max", label, tag, k, keys(best) or "-")
        if not k:
            continue
        day = best[0][0].day
        dates.add(day)
        n += k
        tags += 1
        if name == "any":
            continue
        for metric in (["R", "order"] if balanced and name == "same" else ["R"]):
            bounds = []
            for sign, side in [(1, "min"), (-1, "max")]:
                picked = choose(edges, balanced, metric, k, sign)
                total = sum(effect(p, metric) for p in picked)
                bounds.append(total/k/1e6)
                print("witness", label, tag, metric, side, total, keys(picked))
            assert bounds[0] <= bounds[1]
            stats[metric].append((day, bounds))
    print("capacity", label, n, tags, len(dates))
    if label == "same-balanced":
        print("below four dates", len(dates) < 4)
    report(label, stats)


def main(folder):
    candidates, slots = pool.load(folder)
    assert Counter(e.role for e in candidates) == {0: 232, 1: 96}
    assert Counter(e.role for e in slots) == {0: 38, 1: 24}
    by_tag = defaultdict(list)
    for e in candidates:
        by_tag[e.tag].append(e)
    meta = {d["tag"]: d for d in pool.rows(HERE.parent / "behaviour-labels/deployments.csv")}
    records = {}
    for path in pool.check(folder, "inputs.sha256"):
        if path.suffix == ".mat" and (tag := "sw"+path.name[5:9]) in by_tag:
            records[tag] = pool.Record(path, meta, pool.constants())
    original(slots, records)
    modes = {m: {} for m in ("any", "same", "extended", "clear")}
    print("candidate mode tag 0-first 1-first")
    for tag, ends in sorted(by_tag.items()):
        rec = records[tag]
        edges = [(a, b) for a, b in product(ends, repeat=2) if pool.compatible(a, b)]
        statuses = [bridge(rec, a, b) for a, b in edges]
        same = [p for p, status in zip(edges, statuses) if status == "same"]
        modes["any"][tag] = edges
        modes["same"][tag] = same
        modes["extended"][tag] = [p for p in same if bridge(rec, *p, 30) == "same"]
        modes["clear"][tag] = [p for p in same if all(e.clear for e in p)]
        print("excluded", tag, "gap", statuses.count("gap"), "shallow", statuses.count("shallow"))
        for name, data in modes.items():
            print("candidate", name, tag, *(sum(order(p) == s for p in data[tag]) for s in (1, -1)))
    for name, data in modes.items():
        for balanced in [False, True]:
            schedules(name, data, balanced)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(Path(sys.argv[1]))

"""Independent prefix, outcome and control matching checks, plus absolute balance."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace


def verify(rows, enumerate_rows=True):
    # Process each control only once. State = occupied cases and excess.
    bits = {k: 1 << i for i, k in enumerate(sorted({r[0] for r in rows}))}
    choices = defaultdict(list)
    for case, control, cost, y, z in rows:
        choices[control].append((bits[case], y-z, cost))
    states = {(0, 0): 0}
    for options in choices.values():
        new = states.copy()
        for (mask, gain), value in states.items():
            for bit, delta, cost in options:
                if not mask & bit:
                    key = mask | bit, gain+delta
                    new[key] = min(new.get(key, value+cost), value+cost)
        states = new
    n = max(mask.bit_count() for mask, _ in states)
    out = {}
    for (mask, gain), value in states.items():
        if mask.bit_count() == n:
            out[gain] = min(out.get(gain, value), value)
    if enumerate_rows:
        assert (n, out) == pace.frontier(rows)[:2]
    return n, out


def rebuild(data, depths, times, graph, mode):
    rows, ratios = [], {}
    dt = {"late": 500, "early": -500}.get(mode, 0)
    for (a, b, rank, j, _), links in graph.items():
        t = data[a][2][rank-1]+dt
        runs = data[b][3]
        for tag_run, *_ in links:
            k = tag_run[1]
            u = t+runs[k-1][0]-runs[j-1][0]
            features, outcomes = [], []
            for r, issue in [(j, t), (k, u)]:
                start, end = runs[r-1]
                if issue < start or issue >= end:
                    break
                origin = depths[b][2]
                cutoff = (issue-origin-5000*(mode == "prior"))*1000
                left = (start-origin)*1000
                clock = times[b]
                prefix = clock[(clock >= left) & (clock < cutoff)][-6:].tolist()
                if len(prefix) != 6:
                    break
                gaps = np.diff(prefix).tolist()
                vec = gaps+[cutoff-prefix[-1]]
                if not all(300000 <= v <= 2000000 for v in gaps) or vec[-1] > np.median(gaps):
                    break
                assert pace.history(prefix+[cutoff, cutoff+1], left, cutoff) == vec
                assert pace.history(prefix, left, cutoff) == vec
                features.append(vec)
                outcomes.append(int(issue < end <= issue+15000))
            if len(features) < 2:
                continue
            x, w = features
            diff = np.abs(np.subtract(x, w)).tolist()
            which = {"gaps": diff[:-1], "elapsed": diff[-1:]}.get(mode, diff)
            row = ((a, b, rank, j), tag_run, sum(which), *outcomes)
            if mode == "full" and outcomes == [1, 0]:
                med = sorted(x[:5])[2]
                print("positive", b, j, k, "case minus control in periods",
                      *[round((u-v)/med, 4) for u, v in zip(x, w)])
            rows.append(row)
            ratios[row] = Fraction(max(diff), sorted(x[:5])[2])
    return rows, ratios


def main(clicks, archive):
    key = ("A", "B", 1, 1)
    x = [(key, ("B", 1), 10, 1, 0), (key, ("B", 2), 20, 1, 1)]
    assert verify(x) == (1, {1: 10, 0: 20})
    assert verify([x[1]]) == (1, {0: 20})
    data, depths, graphs, clocks = pace.inputs(clicks, archive)
    times = {b: np.array(t, dtype=np.int64) for b, t in clocks.items()}
    screens = {}
    for mode in ["full", "gaps", "elapsed", "prior", "early", "late"]:
        combined = []
        for g, graph in graphs.items():
            rows, ratios = rebuild(data, depths, times, graph, mode)
            assert rows == pace.edges(data, depths, clocks, graph, mode)[0]
            combined.append(verify(rows))
            if mode == "full":
                screens[g] = ratios
                for r, ratio in ratios.items():
                    if r[3] > r[4]:
                        print("positive edge", *r[0], r[1][1], round(float(ratio), 5))
        print("verified", mode, *pace.pool(combined))
    all_rows = [r for group in screens.values() for r in group]
    for omit in [None, "pivot", *screens]:
        keep = [r for r in all_rows if r not in screens.get(omit, {}) and
                not (omit == "pivot" and r[0][1:] == ("199c", 7, 153))]
        value = verify(keep, False)
        assert value == pace.pool(verify([r for r in d if r in keep]) for d in screens.values())
        print("joint", omit, *value)
    cuts = {Fraction(1, 4), Fraction(1, 2), Fraction(1)}
    for limit in sorted(cuts.union(*(set(d.values()) for d in screens.values()))):
        parts = []
        for records in screens.values():
            usable = [r for r, v in records.items() if v <= limit]
            parts.append(verify(usable))
            if limit == 1:
                witnesses = pace.frontier(usable)[2]
                chosen = witnesses[min(witnesses)][1]
                print("unit low", *[f"{r[0][1]}-{r[0][-1]}/{r[1][1]}" for r in chosen],
                      "ends", sum(r[3] for r in chosen), sum(r[4] for r in chosen))
        n, costs = pace.pool(parts)
        opt = [k for k in sorted(costs) if costs[k] == min(costs.values())]
        print("cut", str(limit), round(float(limit), 5), "sizes", *[q for q, _ in parts],
              "total", n, "best", opt, "range", min(costs), max(costs))


if __name__ == "__main__":
    main(*sys.argv[1:])

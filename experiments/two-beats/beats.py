"""T-3652. Compare deadlines in the original movement-matched graph."""
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
import sys

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "slow-depth-controls"))
import audit
import score as transit

SHIFTS = (0, -5000, -500, 500)


def inputs(click_file, archive):
    audio, depths = audit.read(archive)
    graphs = {}
    for group in audit.GROUPS:
        raw = audit.graph(audio, depths, group)
        sub = dict(audit.panels(group, raw))["both"]
        graphs[group] = {k: v for k, v in sub.items() if v}
        print("parent", group, "cases", len(raw), "depth", len(graphs[group]),
              "matched", audit.solve(sub, -1)[0])
    tags = {k[1] for g in graphs.values() for k in g}
    names = {n for n in transit.SONAR if n[5:] in tags}
    assert len(names) == len(tags)
    clocks = {n[5:]: sorted({round(t*1e6) for t in data[:, 0]})
              for n, data in transit.clicks(click_file, names)}
    return audio, depths, graphs, clocks


def inspect(times, run, zero, issue, shift):
    start, end = run
    if not start <= issue < end:
        return "outside"
    t = (issue-zero)*1000
    i = bisect_left(times, t)
    if i < 6 or times[i-6] < (start-zero)*1000:
        return "short"
    gaps = sorted(times[j]-times[j-1] for j in range(i-5, i))
    if gaps[0] < 300000 or gaps[-1] > 2000000:
        return "irregular"
    p, last = gaps[2], times[i-1]
    if t-last > p:
        return "overdue"
    if shift == -5000 and 2*last+5*p >= 2*(t+5000000):
        return "late-deadline"
    if i+1 >= len(times) or 2*times[-1] <= 2*last+5*p:
        return "follow"
    first = 2*(times[i]-last) <= 3*p
    late = 2*(times[i+1]-last) > 5*p
    return int(first and late), int(first), int(late)


def bounds(edges):
    n, lo, _ = audit.solve(edges, -1)
    m, hi, _ = audit.solve(edges, 1)
    assert n == m
    return n, lo, hi


def panel(audio, depths, clocks, graph, shift, verbose=False):
    kept, flow = defaultdict(list), Counter()
    for key, candidates in graph.items():
        a, b, rank, j, _ = key
        runs = audio[b][3]
        t = audio[a][2][rank-1]+shift
        age = t-runs[j-1][0]
        for (tag, k), *_ in candidates:
            assert tag == b
            pair = [inspect(clocks[b], runs[m-1], depths[b][2], runs[m-1][0]+age, shift)
                    for m in (j, k)]
            if verbose:
                print("pair", shift, a, rank, b, j, k, *pair)
            if isinstance(pair[0], str):
                flow["case-"+pair[0]] += 1
            elif isinstance(pair[1], str):
                flow["control-"+pair[1]] += 1
            else:
                flow["kept"] += 1
                kept[a, b, rank, j, pair[0][0]].append(((b, k), pair[1][0]))
    return dict(kept), dict(flow)


def main(click_file, archive):
    audio, depths, graphs, clocks = inputs(click_file, archive)
    for shift in SHIFTS:
        total = {}
        for group, graph in graphs.items():
            if not graph:
                continue
            edges, flow = panel(audio, depths, clocks, graph, shift, True)
            total.update(edges)
            print("panel", shift, group, flow, "bounds", *bounds(edges))
            if group.startswith("199"):
                rest = {k: v for k, v in edges.items() if k[1:4] != ("199c", 7, 153)}
                print("omit-pivot", shift, *bounds(rest))
        print("pooled", shift, *bounds(total))
        for group, graph in graphs.items():
            if graph:
                rest = {k: v for k, v in total.items() if k[1] not in group.split()}
                print("omit", shift, group, *bounds(rest))


if __name__ == "__main__":
    main(*sys.argv[1:])

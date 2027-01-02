"""Check local event joins by binary search and bounds by subset DP."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
from check import exact


def check_gap(audio, depths, starts, marks):
    anchor = (audio["199c"][3][152][1]-depths["199c"][2])*1000
    nearby = [t for t in marks if abs(t-anchor) <= 500000]
    left = min(nearby, key=lambda t: abs(t-anchor))
    right = min(t for t in marks if t > left)
    for kind in ("RC", "BUZZ", "btab"):
        times = sorted(t*1000 for t in starts["199c", kind])
        counts = []
        for d in (0, 1000000):
            i = bisect_right(times, left+d)
            j = bisect_left(times, right-d)
            counts.append(max(0, j-i))
            if d == 0:
                for t in times[i:j]:
                    print("interior", kind, "seconds after left and before right",
                          "%.4f %.4f" % ((t-left)/1e6, (right-t)/1e6))
        print("gap", kind, *counts)


def sweep(audio, edges):
    # Each positive contribution can disappear only at its next start.
    def delay(b, j):
        runs = audio[b][3]
        return runs[j][0]-runs[j-1][1] if j < len(runs) else float("inf")

    def limits(graph):
        result = exact(graph)
        assert result == run.bounds(graph)
        return result[1:]

    points = {0, 15000, 60000}
    for (_, b, _, j, y), rows in edges.items():
        if y:
            points.add(delay(b, j))
        for (_, k), z in rows:
            if z:
                points.add(delay(b, k))
    groups = [g.split() for g in run.audit.GROUPS if any(k[1] in g.split() for k in edges)]
    print("ms pooled 199 182 255 trio-without-153 omit-199 omit-182 omit-255")
    for cutoff in sorted(x for x in points if x <= 60000):
        current = {}
        for (a, b, rank, j, y), rows in edges.items():
            outcome = int(y and delay(b, j) > cutoff)
            current[a, b, rank, j, outcome] = [
                ((b, k), int(z and delay(b, k) > cutoff)) for (_, k), z in rows]
        parts = [{k: v for k, v in current.items() if k[1] in group} for group in groups]
        rest = {k: v for k, v in parts[0].items() if k[1:4] != ("199c", 7, 153)}
        omit = [{k: v for k, v in current.items() if k[1] not in group} for group in groups]
        print(cutoff, *map(limits, [current, *parts, rest, *omit]))


def main(*args):
    audio, depths, starts, marks = run.inputs(*args)
    check_gap(audio, depths, starts, marks)
    pools = defaultdict(dict)
    for group in run.audit.GROUPS:
        graph = run.audit.graph(audio, depths, group)
        graph = {key: [r for r in rows if r[2] <= 1 and r[3] <= 1]
                 for key, rows in graph.items()}
        if not any(graph.values()):
            continue
        for source, width in run.PANELS:
            proposed = run.recode(graph, audio, depths, starts, source, width)
            alt = [defaultdict(list) for _ in range(4)]
            for (a, b, rank, j, _), rows in graph.items():
                if not rows:
                    continue
                runs = audio[b][3]
                age = audio[a][2][rank-1]-runs[j-1][0]
                events = sorted(starts[b, "BUZZ"] + (
                    starts[b, "btab"] if source == "union" else []))

                def code(m):
                    start, end = runs[m-1]
                    loc = end-depths[b][2]
                    close = bisect_right(events, loc+width) > bisect_left(events, loc-width)
                    restart = m < len(runs) and runs[m][0] <= end+15000
                    if end-start-age > 15000:
                        return (0, 0, 0, 0)
                    return 1, int(close), int(not close), int(not close and not restart)

                for control, *_ in rows:
                    for g, y, z in zip(alt, code(j), code(control[1])):
                        g[a, b, rank, j, y].append((control, z))
            assert alt[:3] == proposed
            for g in alt:
                assert exact(g) == run.bounds(g)
            print(source, width, group, "verified", *map(exact, alt[:3]))
            if (source, width) == run.PANELS[0]:
                for i, g in enumerate(alt):
                    pools[i].update(g)
                print("without restart", group, exact(alt[-1]))
                if group.startswith("199"):
                    print("without restart or pivot", exact({
                        k: v for k, v in alt[-1].items() if k[1:4] != ("199c", 7, 153)}))
    sweep(audio, pools[2])
    for group in ["none", *run.audit.GROUPS]:
        parts = [{k: v for k, v in g.items() if k[1] not in group.split()}
                 for g in pools.values()]
        if group == "none" or len(parts[0]) < len(pools[0]):
            print("omit", group, *map(exact, parts))


if __name__ == "__main__":
    main(*sys.argv[1:])

"""Slide the first 199c block alone over continuously covered minute starts."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen as s


def blocks(starts):
    out = []
    for x in starts:
        if out and x <= out[-1][1]:
            out[-1][1] = x+60000
        else:
            out.append([x, x+60000])
    return out


def main(path):
    data, depths = s.audit.read(path)
    rows = s.minutes(path, depths)
    group = s.audit.GROUPS[0]
    age = s.audit.graph(data, depths, group)
    graph = {k: v for k, v in dict(s.audit.panels(group, age))["both"].items() if v}
    covered = s.screens(data, rows, group, graph, verbose=False)["covered"]
    z = rows["199c"]
    marks = blocks([x for x, flag, _ in z if flag])
    left, right = marks[0]
    length = right-left
    starts = [x for x, _, _ in z]
    available = blocks(starts)
    eligible = [x for x in starts if any(l <= x and x+length <= r for l, r in available)]
    assert left in eligible
    print("blocks, duration ms, observed start rank, placements", len(marks), length,
          starts.index(left)+1, len(eligible))
    result = {}
    for x in eligible:
        edges = defaultdict(list)
        for key, links in covered.items():
            a, b, rank, j, _ = key
            t = data[a][2][rank-1]
            runs = data[b][3]
            for row in links:
                c = t-runs[j-1][0]+runs[row[0][1]-1][0]
                keep = all(u+15000 < x or u >= x+length for u in (t, c))
                assert keep == (not (t-length < x <= t+15000 or c-length < x <= c+15000))
                if keep:
                    edges[key].append(row)
        result[x] = s.check.verify(edges)
    target = result.pop(left)
    print("observed", *target)
    counts = Counter(result.values())
    for key, n in sorted(counts.items()):
        print("other", *key, n)
    for label, cond in (("all", lambda x: True), ("disjoint", lambda x: abs(x-left) >= length)):
        sub = [(l, h) for x, (n, l, h) in result.items() if cond(x) and n == target[0]]
        print(label, "equal size, allow zero, force zero", len(sub),
              sum(l <= 0 <= h for l, h in sub), sub.count((0, 0)))


if __name__ == "__main__":
    main(sys.argv[1])

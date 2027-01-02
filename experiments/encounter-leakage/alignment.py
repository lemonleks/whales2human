"""Conservative onset links within tag across exports. Count ambiguous matches."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive


def cross(rows, tolerance=D(".100"), shift=0):
    times = defaultdict(list)
    for r in rows:
        if r.source == "S19A":
            times[r.tag].append((r.start, r.line))
    for group in times.values():
        group.sort()
    result = []
    for r in rows:
        if r.source != "S01":
            continue
        candidates = times[r.tag]
        center = r.start + shift
        left = bisect_left(candidates, (center - tolerance,))
        right = bisect_right(candidates, (center + tolerance, float("inf")))
        for _, line in candidates[left:right]:
            result.append((r.key, ("S19A", line)))
    return result


def report(rows):
    print("seconds shift links one-to-one source zero one many")
    for tolerance, shift in [(D(".100"), s) for s in (0, -30, 30)] + [
            (D(".005"), 0), (D(".500"), 0)]:
        edges = cross(rows, tolerance, shift)
        degree = Counter(k for edge in edges for k in edge)
        isolated = sum(degree[a] == degree[b] == 1 for a, b in edges)
        for source in archive.FILES:
            sizes = Counter(min(2, degree[r.key]) for r in rows if r.source == source)
            print(tolerance, shift, len(edges), isolated, source, *(sizes[i] for i in range(3)))


if __name__ == "__main__":
    report([r for r in archive.inventory(sys.argv[1]) if r.block])

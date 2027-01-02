"""Solve the fixed-distance packing problem over all predeclared offsets."""

from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from occupancy import audit, chronological, inventory, d


def maximum(usable):
    conflicts = {
        i: frozenset(j for j, b in usable.items() if not a.isdisjoint(b))
        for i, a in usable.items()
    }

    @cache
    def size(ids):
        if not ids:
            return 0
        # The closed neighborhood includes the vertex itself.
        v = max(ids, key=lambda i: len(conflicts[i] & ids))
        if len(conflicts[v] & ids) == 1:
            return len(ids)
        return max(size(ids - {v}), 1 + size(ids - conflicts[v]))

    return size(frozenset(usable))


def sweep(dates):
    any_distance = {day: set() for day in dates}
    three = replicated = improvements = 0
    print("samples", *dates, "max earliest dates blocks min-per-block")
    for n in range(80, 121):
        by_day = []
        groups = {d.block(day, True): 0 for day in dates}
        earliest = 0
        for day, pairs in dates.items():
            _, feasible = inventory(pairs, n)
            any_distance[day].update(feasible)
            earliest += len(chronological(feasible))
            count = maximum(feasible)
            by_day.append(count)
            groups[d.block(day, True)] += count
        best = sum(by_day)
        assert best >= earliest
        improvements += best > earliest
        blocks = sum(v > 0 for v in groups.values())
        three += blocks >= 3
        replicated += blocks >= 3 and min(groups.values()) >= 2
        print(n, *by_day, best, earliest, sum(v > 0 for v in by_day), blocks, min(groups.values()))
    print("three blocks", three, "also >=2 each", replicated)
    print("larger maximum than earliest", improvements)
    print("eligible at any distance, before mutual exclusions", *map(len, any_distance.values()))


if __name__ == "__main__":
    sweep(audit(*map(Path, sys.argv[1:])))

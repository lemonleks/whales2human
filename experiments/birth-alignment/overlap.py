"""Count reused time in the nominal one-clip windows of T-5552."""
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage as source

WIDTH = source.D + source.AFTER
assert WIDTH == 55


def events(folder):
    rows, clocks = source.inputs(folder)
    placed = {}
    for key, origin in source.ORIGIN.items():
        starts = sorted(b + origin for a, b in pairwise(sorted(rows[key])) if b-a >= 10)
        # Compare each candidate only to immediate neighbours on either side.
        placed[key] = [t for j, t in enumerate(starts)
                       if (j == 0 or t-starts[j-1] >= source.D)
                       and (j+1 == len(starts) or starts[j+1]-t >= source.D)]
    assert sum(map(len, placed.values())) == 40
    return placed, clocks


def select(times):
    # Equal widths imply that earliest onset also means earliest end.
    picked = []
    for t in sorted(times):
        if not picked or t-picked[-1] >= WIDTH:
            picked.append(t)
    return picked


def audit(folder):
    data, clocks = events(folder)
    print("clock raw overlaps cross_file disjoint raw_seconds distinct_seconds")
    for name, clips, expected in zip(("key", "display"), clocks, (13, 12)):
        active = sorted((t, key) for key, times in data.items() for t in times
                        if any(a+source.D <= t <= b-source.AFTER for a,b in clips))
        assert len(active) == expected
        hits = [(i, j) for (a, i), (b, j) in combinations(active, 2) if b-a < WIDTH]
        t = [a for a,_ in active]
        duration = WIDTH + sum(min(WIDTH, b-a) for a,b in pairwise(t))
        print(name, len(t), len(hits), sum(i != j for i,j in hits), len(select(t)),
              int(WIDTH*len(t)), f"{float(duration):.3f}")
    # Exact contact is not reuse. The three windows form two conflicting pairs.
    assert select([Fraction(0), Fraction(30), Fraction(55)]) == [0, 55]


if __name__ == "__main__":
    audit(Path(sys.argv[1]))

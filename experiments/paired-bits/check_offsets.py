"""Verify every support bound by intervals, direct subsets and a second selector."""

from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
from itertools import combinations
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offsets
from occupancy import audit, d, inventory


def windows(pair, shift):
    for mark in pair:
        start = ceil(Decimal(10) * mark.onset) + shift
        for a, b in ((-40, 0), (20, 40)):
            yield mark.tag, start + a, start + b


def conflict(x, y):
    return any(
        tag == other and a < end and b > start
        for tag, a, b in x for other, start, end in y
    )


def exhaustive(pairs, n):
    cues = [list(windows(pair, 0)) for pair in pairs]
    counts = Counter()
    legal = {}
    for i, p in enumerate(pairs):
        left, right = list(windows(p, -n)), list(windows(p, n))
        hits = tuple(any(conflict(side, cue) for cue in cues) for side in (left, right))
        counts[hits] += 1
        if not any(hits):
            legal[i] = left + cues[i] + right
    # Test every subset, including the empty one, against interval overlaps.
    collisions = {
        (i, j) for i, j in combinations(legal, 2) if conflict(legal[i], legal[j])
    }
    sizes = [
        k for k in range(len(legal) + 1) for subset in combinations(legal, k)
        if collisions.isdisjoint(combinations(subset, 2))
    ]
    return counts, set(legal), max(sizes)


def check(table, folder):
    dates = audit(table, folder)
    with redirect_stdout(StringIO()):
        alternative = d.independent.select(table)
    assert [(a.line, b.line, a.onset, b.onset) for pairs in dates.values() for a, b in pairs] == [
        (i, j, s, t) for _, _, _, s, t, i, j in alternative
    ]
    assert not conflict([("a", 0, 40)], [("a", 40, 80)])
    assert conflict([("a", 0, 40)], [("a", 39, 80)])
    assert not conflict([("a", 0, 40)], [("b", 0, 40)])
    # Chronological selection can lose a triplet on different data.
    example = {0: {1, 2}, 1: {1}, 2: {2}}
    assert offsets.chronological(example) == [0] and offsets.maximum(example) == 2
    checks = 0
    for pairs in dates.values():
        for n in range(80, 121):
            counts, usable = inventory(pairs, n)
            assert exhaustive(pairs, n) == (counts, set(usable), offsets.maximum(usable))
            checks += 1
    print("selector, endpoint and greedy counterexample checks passed")
    print(checks, "date-offset checks passed")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))

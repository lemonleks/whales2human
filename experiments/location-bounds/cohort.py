"""Audit every possible triple and retain strict and equality-only cases apart."""

from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from collections import Counter

from inventory import grid
from ranges import extent


def cohorts(w):
    strict, boundary = {}, {}
    counts = Counter()
    for mark in grid(w):
        span = extent(mark, w)
        if span is None:
            counts["impossible"] += 1
        elif span.strict:
            strict[mark] = span
        else:
            boundary[mark] = span
    actual = (counts["impossible"], len(boundary), len(strict))
    expected = (30656, 12, 19847) if w == 30 else (32801, 0, 24945)
    assert actual == expected, actual
    print("w", w/60, "grid", sum(actual), "impossible boundary strict", *actual)
    return strict, boundary


if __name__ == "__main__":
    for w in (30, 36):
        strict, edges = cohorts(w)
        print("strict unbounded", sum(s.far is None for s in strict.values()))
        print("closed only", *edges)

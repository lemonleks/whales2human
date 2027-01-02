"""An arbitrary fair bit per event supplies a negative control without simulation."""

from collections import Counter
from itertools import product
from math import fsum, sqrt
from pathlib import Path
from statistics import mean, pstdev
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel, ALL
from nearest import Lookup


def moments(pairs):
    # Self pairs always match. Distinct unordered edges are pairwise independent.
    return fsum(pairs.values()) / 2, sqrt(fsum(p*p for p in pairs.values())) / 2


def record(pairs, a, b, weight):
    if a != b:
        pairs[tuple(sorted((a, b)))] += weight


def toy():
    edges = [(0, 0), (0, 1), (1, 0), (2, 1), (2, 0)]
    pairs = Counter()
    for a, b in edges:
        record(pairs, a, b, 1 / len(edges))
    values = [mean(bits[a] != bits[b] for a, b in edges) for bits in product((0, 1), repeat=3)]
    expected, sd = moments(pairs)
    assert abs(expected - mean(values)) < 1e-14 and abs(sd - pstdev(values)) < 1e-14


def report(lookup):
    toy()
    panel = lookup.panel
    dates = Counter(r.day for r in panel.queries)
    pairs = {k: Counter() for k in ALL}
    for i, query in enumerate(panel.queries):
        a = panel.groups.event[query.key]
        weight = 1 / (len(dates) * dates[query.day])
        order = lookup.order[i]
        for kind, pool in panel.masks(i).items():
            winner = order[pool[order].argmax()]
            b = panel.groups.event[panel.refs[winner].key]
            record(pairs[kind], a, b, weight)
    print("split unique-nonself-pairs expected-error sd same-event-weight")
    for kind, edges in pairs.items():
        expected, sd = moments(edges)
        if kind in ("event", "scene", "date", "block"):
            assert abs(expected - .5) < 1e-14
        print(kind, len(edges), f"{expected:.9f}", f"{sd:.9f}", f"{1 - 2*expected:.9f}")


if __name__ == "__main__":
    report(Lookup(Panel(Groups(archive.inventory(sys.argv[1])))))

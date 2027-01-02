"""Check partition against the reviewer's CSV and enumerate every distinct panel."""

from csv import DictReader
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import borders
import edges
import run


def partition(keys):
    grouped = {}
    for i, key in enumerate(keys, 2):
        grouped.setdefault(key, []).append(i)
    return {tuple(v) for v in grouped.values()}


def reference_entry(rows, lo, hi):
    starts = [(F(t), role) for t, _, role, *_ in rows if lo < t < hi]
    for t, role in starts:
        others = {r for s, r in starts if 0 < t - s < 2}
        if len(others) == 1 and role not in others:
            return 1
    return 0


def reference_match(x, y):
    return len(x) == len(y) and max(
        abs(a / sum(x) - b / sum(y)) for a, b in zip(x, y)
    ) <= F(1, 20)


def verify(panels, metrics):
    choices = [set(scene) for d, scene in panels]
    observed = [[] for _ in metrics]
    counts = set()
    for panel in product(*choices):
        n = sum(m for m, v in panel)
        assert n > 0
        counts.add(n)
        for j in range(len(metrics)):
            observed[j].append(F(sum(v[j] for m, v in panel), n))
    for j, scores in enumerate(observed):
        assert (min(scores), max(scores), sorted(counts), 0) == edges.bounds(panels, j)
    return len(observed[0])


def check(data, mask, pairs, s19a, reviewer):
    sample = borders.scenes(data, mask, pairs, s19a)
    actual = run.checked(
        reviewer, "dca5ebc2f2956131560067acb0570c209bdcc44c7ebc340b0dfa360eb1b7e03e"
    )
    keys = [r["REC"] for r in DictReader(actual.decode().splitlines())]
    original = Path(data).read_bytes()
    split = borders.recordings(original, s19a, borders.BOTH)
    rows = DictReader(original.decode().splitlines())
    assert partition(keys) == partition(split.get(i, r["REC"]) for i, r in enumerate(rows, 2))
    changes, panels = edges.calculate(sample)
    with patch.object(run, "entry", reference_entry), patch.object(run, "close", reference_match):
        assert edges.calculate(sample) == (changes, panels)
    print("full joint choices", verify(panels, edges.METRICS))
    groups = sorted({run.group(d) for d, s in panels})
    for skip in groups:
        subset = [(d, s) for d, s in panels if run.group(d) != skip]
        verify(subset, edges.METRICS[:4])
    print("partition, alternate entry and match, full and", len(groups), "omissions passed")


if __name__ == "__main__":
    check(*sys.argv[1:])

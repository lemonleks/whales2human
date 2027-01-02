"""Cross-check counts from the audit CSV and try edge cases without any field files."""

import csv
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split
import run
import diagnose


def trials():
    expected = np.arange(10) % 2
    for u in (-2, 2):
        x = np.zeros((6000, 2))
        x[3000, 0] = 1
        x[3000 + u, 1] = 1
        assert np.isclose(split.delay(x, 3000, 60000), 1e6 * u / (60000 * 8))
    # A perfect split can be made from delay alone. Removing it destroys the split.
    d = expected[:, None] * 3.0
    a = split.split(d)
    assert np.array_equal(a, expected)
    assert not split.split(d * 0).any()
    assert not split.split(np.sort(d, axis=0)).any()
    assert (
        run.credit(1 - a, expected) == 10
        and run.credit(np.zeros(10, int), expected) == 5
    )
    assert run.credit(None, expected) == 0 and run.credit(a[1:], expected) == 0
    assert run.credit(np.arange(10), expected) == 2
    assert not split.split(np.array([0, 2, 0, 2, 0, 0])[:, None]).any()
    assert not split.split(expected[:, None] * 0.999).any()
    assert split.split(expected[:, None] * 1.0).sum() == 5
    # Compare one-to-one time matching with exhaustive order-preserving assignments.
    sets = [s for k in range(5) for s in combinations(range(6), k)]
    for t in sets:
        for p in sets:
            n = max(
                k
                for k in range(min(len(t), len(p)) + 1)
                if any(
                    all(abs(a - b) <= 1 for a, b in zip(u, v))
                    for u in combinations(t, k)
                    for v in combinations(p, k)
                )
            )
            assert diagnose.matching(t, p, 1) == n
    print(
        "Signal, split, label, boundary and matching tests passed.",
        len(sets) ** 2,
        "time sets",
    )


def recount(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    counts = Counter()
    for r in rows:
        counts[r["panel"], r["day"], r["key"], r["mode"]] += 1
    assert max(counts.values()) == 1
    for panel, pairs, singles, target, exact, raw, wrong in [
        ("S07", 44, 24, "F", 40, 0, 0),
        ("S130", 27, 13, "F", 1, 0, 2),
        ("S04", 25, 18, "M", 23, 0, 0),
        ("S62R", 166, 154, "M", 112, 7, 5),
    ]:

        def pick(mode, pair):
            return [
                r
                for r in rows
                if r["panel"] == panel and r["mode"] == mode and int(r["pair"]) == pair
            ]

        a, b = pick("marks", 1), pick("detector", 1)
        assert (
            len(a) == len(b) == pairs
            and len(pick("marks", 0)) == len(pick("detector", 0)) == singles
        )
        assert sum(int(r[target + "good"]) == int(r["marks"]) for r in a) == exact
        assert sum(int(r[target + "good"]) == int(r["marks"]) for r in b) == raw
        assert sum(int(r[target]) for r in pick("marks", 0)) == wrong
        assert all(not int(r[target]) or int(r["timing"]) for r in b)
        if target == "F":
            assert all(int(r["marks"]) < int(r["peaks"]) for r in b)
            for k in "LMP":
                wins = sum(int(r["F"]) > int(r[k]) for r in a)
                losses = sum(int(r["F"]) < int(r[k]) for r in a)
                assert wins - losses == exact - sum(int(r[k]) for r in a)
                print(panel, k, "wins losses", wins, losses)
    mix = [r for r in rows if r["panel"] == "mix"]
    assert len(mix) == 36 and [
        sum(int(r["F"]) for r in mix if r["day"] == d)
        for d in ["apart", "same", "collision", "echo"]
    ] == [9, 7, 0, 9]
    print(len(rows), "audit rows checked")


if __name__ == "__main__":
    trials()
    if len(sys.argv) > 1:
        recount(Path(sys.argv[1]))

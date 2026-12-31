"""Independently recount the five-fold synthetic fusion comparison."""
# SPDX-License-Identifier: MIT
from collections import Counter
from heapq import nlargest
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np


def cutoff(cal):
    cells = [cal[p, a, :, k].tolist() for p, a, k in product(range(2), range(2), range(4))]
    cut = max(nlargest(11, row)[-1] for row in cells)
    assert all(sum(x > cut for x in row) <= 10 for row in cells)
    return cut


def reachable(background):
    # First increment giving each count, dropping a whole block of ties at once.
    hist = Counter(x for x in background if x > 0)
    n = hist.total()
    steps = {n: 0.0}
    for margin in sorted(hist):
        n -= hist[margin]
        steps[n] = margin
    assert n == 0
    return steps


def accepted(values, step):
    return {i for i, x in enumerate(values) if x > step}


def matched(g, other):
    left, right = reachable(g[0]), reachable(other[0])
    count = max(left.keys() & right.keys())
    assert len(accepted(g[0], left[count])) == len(accepted(other[0], right[count])) == count
    a = accepted(g[1], left[count])
    b = accepted(other[1], right[count])
    return [count, len(a), len(b), len(a - b), len(b - a)]


def recount(folder):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert reachable([-1, 0, 1, 1, 2]) == {3: 0, 1: 1, 0: 2}
    assert reachable([]) == {0: 0}
    assert matched(([1, 1], [1, 2]), ([1], [2, 1])) == [0, 1, 1, 1, 1]
    with np.load(folder / "fusion-private.npz", allow_pickle=False) as data:
        cal, cuts, scores = (data[key] for key in ("cal", "cuts", "scores"))
    assert cal.shape == (5, 5, 2, 2, 2000, 4)
    assert cuts.shape == (5, 5) and scores.shape == (5, 2, 2, 1000, 2, 4)
    assert all(x.dtype == np.float64 and np.isfinite(x).all() for x in (cal, cuts, scores))
    totals, views, ties, higher, dev_ties = [], [], [], [], []
    for method in range(5):  # C, F0, G, M, P
        thresholds = [cutoff(cell) for cell in cal[method]]
        assert thresholds == cuts[method].tolist()
        atoms = [Counter(row.ravel().tolist()) for row in cal[method]]
        ties.append([atom[t] for atom, t in zip(atoms, thresholds, strict=True)])
        higher.append([sum(n for v, n in atom.items() if v > t)
                       for atom, t in zip(atoms, thresholds, strict=True)])
        margins = scores[method].copy()
        for i in range(1000):
            cut = thresholds[i % 5]
            margins[:, :, i] -= cut
            assert np.array_equal(margins[:, :, i] > 0, scores[method, :, :, i] > cut)
        assert np.isfinite(margins).all()
        dev_ties.append([int(np.count_nonzero(margins[:, :, ::2, j] == 0)) for j in (0, 1)])

        def values(label, start, step):
            return margins[:, :, start::step, label].ravel().tolist()

        bg, weak = values(0, 0, 1), values(1, 0, 2)
        views.append((bg, weak))
        totals.append([sum(x > 0 for x in row)
                       for row in (weak, values(1, 1, 2), bg, values(0, 0, 2))])
    assert totals[0][::2] == [68, 5] and totals[1][::2] == [92, 14]
    return dict(totals=totals, cal_ties=ties, cal_alarms=higher, weak_ties=dev_ties,
                equal=[matched(views[2], views[j]) for j in (0, 3, 1)])


if __name__ == "__main__":
    print(json.dumps(recount(Path(sys.argv[1])), allow_nan=False))

"""Exact group-level oracle for three clocks and an optional full refusal."""
from itertools import combinations

import numpy as np


def _order(stamps):
    values = tuple(map(int, stamps))
    gaps = [b-a for a, b in zip(values, values[1:])]
    return tuple((a > b)-(a < b) for a, b in combinations(gaps, 2))


def _frontier(groups, limit):
    """Use one action per group. Index b allows at most b false reports."""
    previous = np.zeros(limit+1, dtype=np.int64)
    for choices in groups:
        current = previous.copy()  # A full refusal adds neither hits nor errors.
        for cost, hit in choices:
            # Each option extends the previous row, never another clock
            # already taken in this group, even when the cost is zero.
            np.maximum(current[cost:], previous[:limit+1-cost]+hit,
                       out=current[cost:])
        previous = current
    return previous


def audit(y, t, truth):
    """Return all 801 maxima for each physical offset and each family."""
    n = 400
    assert y.shape == (3, n, 3, 30) and t.shape == y.shape+(5,)
    assert truth.shape == (n, 4, 5)
    assert np.isin(y, (-2, -1, 0, 1, 2, 3)).all()
    result = np.empty((3, 2, 2*n+1), dtype=np.int64)
    for actual in range(3):
        for family, omitted in enumerate(((9, 14), (19, 24))):
            forms = (2*family, 2*family+1)
            groups = []
            for i in range(n):
                expected = {f: _order(truth[i, f]) for f in forms}
                choices = []
                for clock in range(3):
                    labels = y[clock, i, actual]
                    times = t[clock, i, actual]
                    cost = sum(int(labels[k] >= 0) for k in omitted)
                    hit = all(labels[f+2] == f and _order(times[f+2]) == expected[f]
                              for f in forms)
                    choices.append((cost, int(hit)))
                groups.append(choices)
            result[actual, family] = _frontier(groups, 2*n)
    assert (np.diff(result, axis=-1) >= 0).all() and result.max() <= n
    return result

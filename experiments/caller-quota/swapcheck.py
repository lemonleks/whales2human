"""Exact integer refits for every unequal-label exchange within date and type."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import lcm

UNIT = 10**12


def fold(rows, keys, day, targets=None):
    """Use all eligible tests for gain, or the supplied certain tests for error."""
    """Training counts are invariant. Scale by their LCM to keep all sums integral."""
    cells = defaultdict(lambda: [0, 0, 0])
    xx = xy = 0
    held = []
    for i, r in enumerate(rows):
        if r.day == day:
            if targets is None or i in targets:
                held.append(i)
            continue
        v = cells[keys[i]]
        v[0] += 1
        v[1] += r.x
        v[2] += r.y
        xx += r.x*r.x
        xy += r.x*r.y
    size = sum(cells[keys[i]][0] >= 2 for i in held)
    if not size:
        return None
    scale = lcm(*(n for n, x, y in cells.values() if n))
    dx, dy = scale*xx, scale*xy
    center = {}
    for k, (n, x, y) in cells.items():
        if n:
            q = scale//n
            center[k] = n, x*q, y*q
            dx -= x*x*q
            dy -= x*y*q

    def score(i=None, j=None):
        a, b = dx, dy
        means = center.copy()
        swap = {}
        if i is not None:
            if rows[i].day == day:
                swap = {i: keys[j], j: keys[i]}
            else:
                # Uncentered totals of x*x and x*y stay unchanged.
                for u, v in ((i, j), (j, i)):
                    k = keys[u]
                    n, x, y = cells[k]
                    X = x + rows[v].x - rows[u].x
                    Y = y + rows[v].y - rows[u].y
                    q = scale//n
                    a += (x*x-X*X)*q
                    b += (x*y-X*Y)*q
                    means[k] = n, X*q, Y*q
        assert a > UNIT*scale
        total = seen = 0
        for h in held:
            n, x, y = means.get(swap.get(h, keys[h]), (0, 0, 0))
            if n >= 2:
                X, Y = rows[h].x*scale-x, rows[h].y*scale-y
                loss = abs(a*Y-b*X)
                total += a*abs(Y)-loss if targets is None else loss
                seen += 1
        assert seen == size
        return F(total, size*UNIT*scale*a)
    return score


def audit(rows, labels, expected):
    keys = [(r.kind, s) for r, s in zip(rows, labels, strict=True)]
    folds = [f for day in sorted({r.day for r in rows}) if (f := fold(rows, keys, day))]
    assert len(folds) == 10
    assert sum(f() for f in folds) == len(folds)*expected
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.day, r.kind].append(i)
    deltas = [sum(f(i, j) for f in folds)/len(folds)-expected
              for group in groups.values() for i, j in combinations(group, 2) if keys[i] != keys[j]]
    print("unequal swaps, strictly better, tied", len(deltas), sum(x < 0 for x in deltas), deltas.count(0))
    assert len(deltas) == 5464 and min(deltas) >= 0

"""Assumption-indexed identification bounds, not sampling intervals."""
import numpy as np


def weights(d):
    n = d.groupby(['block', 'direction']).t.transform('count').to_numpy()
    assert d.groupby(['block', 'direction']).ngroups == 14
    w = 1 / (14 * n)
    assert np.isclose(w.sum(), 1)
    return w


def endpoints(d):
    w = weights(d)
    x, y = d.past.to_numpy(bool), (d.rise.to_numpy() >= 10)
    effects = []
    for missing1 in (0, 1):
        y1 = np.where(x, y, missing1)
        y0 = np.where(x, 1 - missing1, y)
        assert np.array_equal(np.where(x, y1, y0), y)
        effects.append(w @ (y1 - y0))
    assert np.isclose(effects[1] - effects[0], 1)
    print('full bounds %.12f %.12f' % tuple(effects))
    return effects


def support(d, column):
    total = 0
    cells = []
    for _, part in d.assign(w=weights(d)).groupby(['block', 'direction', column]):
        total += 1
        n = len(part)
        m = part.past.to_numpy(bool)
        if not (m.any() and (~m).any()):
            continue
        y = part.rise.to_numpy() >= 10
        cells.append((n, part.w.sum(), m.mean(), y[m].mean(), y[~m].mean()))
    if not cells:
        raise ValueError('no support')
    n, w, p, a, b = np.asarray(cells).T
    print('support', len(cells), total, int(n.sum()),
          'retained %.12f excluded %.12f' % (w.sum(), 1 - w.sum()))
    return w / w.sum(), p, a, b


def interval(cells, delta):
    w, p, a, b = cells
    values = []
    for sign in (-1, 1):
        y1 = p * a + (1 - p) * np.clip(a + sign * delta, 0, 1)
        y0 = (1 - p) * b + p * np.clip(b - sign * delta, 0, 1)
        values.append(w @ (y1 - y0))
    return tuple(values)


def sensitivity(d, column):
    print(column)
    matched = support(d, column)
    grid = [interval(matched, i / 100) for i in range(101)]
    assert np.all(np.diff(np.array(grid), axis=0) * [-1, 1] >= -1e-14)
    first = next(i for i, (l, h) in enumerate(grid) if l <= 0 <= h)
    for i in sorted({0, 5, 10, 100, max(0, first - 1), first}):
        print('sensitivity %.2f %.12f %.12f' % (i / 100, *grid[i]))
    print('first grid value including zero %.2f' % (first / 100))

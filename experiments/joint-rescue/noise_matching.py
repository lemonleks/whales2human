"""Finite development certificate for nine monotone inputs. See noise-matching-plan.md."""
from itertools import product
from pathlib import Path
import hashlib
import sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

DIGEST = '49f7959b168f98d80a63c011b3d0cfe7ece605bd4c9807789f6431bac2b5863c'
SLOTS = (1, 2, 4, 8, 16)
POOLS = ('all', 'weak')
LIMITS = np.array([10, 5])
# Feasible hit counts in the preceding development-only pair analysis.
PAIRS = np.array([65, 67, 77, 71, 42, 39, 41, 39, 30, 33, 29, 30, 22, 24, 22, 21])


def edges(x, y):
    mask = np.ones((len(x), len(y)), dtype=bool)
    for t, b in zip(x.T, y.T, strict=True):
        mask &= t[:, None] <= b[None, :]
    return mask


def assign(x, y, mask, r):
    # A row is a target, a column is a slot belonging to a background.
    graph = csr_matrix(np.repeat(mask, r, axis=1))
    slot = maximum_bipartite_matching(graph, perm_type='column')
    assert slot.shape == (len(x),)
    keep = slot >= 0
    used = slot[keep]
    assert len(used) == len(set(used.tolist()))
    which = used // r
    assert (np.bincount(which, minlength=len(y)) <= r).all()
    assert np.all(y[which] >= x[keep])
    return len(used)


def tests():
    for x, y in [([[1, 2], [1, 2], [2, 1]], [[1, 2], [0, 0]]),
                 ([[1, 2], [1, 2], [1, 2]], [[1, 2]]),
                 ([[1, 2], [2, 1]], [[1, 1], [0, 0]]),
                 ([[2, 2], [1, 3], [3, 1]], [[3, 3], [2, 2]])]:
        x, y = np.array(x), np.array(y)
        mask = edges(x, y)
        for r in SLOTS:
            best = 0
            for ids in product(range(-1, len(y)), repeat=len(x)):
                if any(ids.count(j) > r for j in range(len(y))):
                    continue
                if all(j < 0 or all(y[j] >= x[i]) for i, j in enumerate(ids)):
                    best = max(best, len(x)-ids.count(-1))
            assert assign(x, y, mask, r) == best


def main(folder):
    with np.load(folder/'dev.npz', allow_pickle=False) as data:
        s = data['s']
    assert s.shape == (2, 2, 1000, 2, 4, 9) and s.dtype == np.float64
    assert hashlib.sha256(s.tobytes(order='C')).hexdigest() == DIGEST
    assert np.isfinite(s).all()
    m = np.zeros((16, len(POOLS), len(SLOTS)), int)
    for i, (p, a, k) in enumerate(np.ndindex(2, 2, 4)):
        x, b = s[p, a, ::2, 1, k], s[p, a, :, 0, k]
        for j, y in enumerate((b, b[::2])):
            mask = edges(x, y)
            for h, r in enumerate(SLOTS):
                m[i, j, h] = assign(x, y, mask, r)
    assert (np.diff(m, axis=2) >= 0).all() and (m[:, 0] >= m[:, 1]).all()
    bounds = np.minimum(500, 500 - m + LIMITS[:, None]*SLOTS)
    best = bounds.min(axis=(1, 2))
    assert np.all(best >= PAIRS)
    print('Cell Offset AllM1 M2 M4 M8 M16 WeakM1 M2 M4 M8 M16 AllBound1 BestBound')
    names = ('N-Free', 'N-Double', 'V-Free', 'V-Double')
    for i in range(16):
        print(names[i//4], i%4, *m[i].ravel(), bounds[i, 0, 0], best[i])
    print('Distinct all-background matches', m[:, 0, 0].sum())
    print('Distinct all-background bound', bounds[:, 0, 0].sum())
    print('Strongest bounds by mode', *best.reshape(4, 4).sum(1))
    print('Total upper bound', best.sum(), 'required', 2448)
    np.save(folder/'matched-counts.npy', m, allow_pickle=False)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Run python -IB noise_matching.py DIR with assertions enabled')
    tests()
    main(Path(sys.argv[1]))

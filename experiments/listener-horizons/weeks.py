"""Whole-week, case-weighted percentile intervals. Units are percentage points."""
import numpy as np

STEPS = np.arange(1, 13)


def totals(ids, delta):
    labels, index = np.unique(ids, return_inverse=True)
    net = np.zeros((len(labels), 12), dtype=int)
    np.add.at(net, index, delta)
    return labels, net, np.bincount(index)


def resample(ids, delta, seed=0):
    labels, net, size = totals(ids, delta)
    m = len(labels)
    draws = np.random.default_rng(seed).integers(0, m, size=(4000, m))
    weights = np.array([np.bincount(d, minlength=m) for d in draws])
    samples = (weights @ net) * 100 / ((weights @ size)[:, None] * STEPS)
    return np.percentile(samples, [2.5, 97.5], axis=0).T, samples


def pass_at(bounds, count, blocks):
    return count >= 300 and blocks >= 12 and max(abs(x) for x in bounds) < 4


def frontier(passes):
    last = None
    for k in range(12, 0, -1):
        if not passes[k - 1]:
            break
        last = 5 * k
    return last

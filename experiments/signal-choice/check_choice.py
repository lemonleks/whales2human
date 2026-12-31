"""Scalar audit of reader selection and paired synthetic outcomes."""
from math import isfinite, isnan, nan

import numpy as np

import recount
import spatial_audit


def signal(raw):
    """Return the B, R, S decisions and the rival and target slopes."""
    assert raw.shape == (4, 4096) and raw.dtype == np.float32
    decisions, dr = spatial_audit.read(raw)
    dt = nan
    # Prefer B even when partial. Never pool stamps from different readers.
    for _, stamps, _, _ in decisions[:2]:
        anchors = [stamps[k] for k in (0, 1, 2, 4) if stamps[k] > 0]
        if len(anchors) < 3:
            continue
        data = raw.astype(np.float64)
        cross = 0j
        for t in anchors:
            z = spatial_audit._phasors(data, t, t)[:, 0]
            cross += np.vdot(z[:-1], z[1:])
        if cross != 0:
            dt = float(np.clip(1 - np.angle(cross) / spatial_audit._OMEGA, .65, 1.35))
        break
    return decisions, dr, dt


def choose(method, labels, dr, dt):
    """Select a reader by index in B, R, S order or return -1 for abstention."""
    if method not in ('U25', 'U35', 'U45', 'C25', 'C35', 'C45'):
        raise ValueError('Unknown selector')
    if isnan(dr):
        return 0
    if isfinite(dt) and abs(dt - dr) >= int(method[1:]) / 100:
        return 2
    b, r, s = labels
    if method[0] == 'U' or b < 0 or b == r == s:
        return 0
    return -1


def recount_cell(labels, times, truth):
    """Return tallies and per-group indicators of two correct calls for W2 and P5."""
    n = len(labels)
    assert labels.shape == (n, 30) and times.shape == (n, 30, 5)
    assert truth.shape == (n, 4, 5)
    results = []
    for first in (0, 2):
        counts = {k: 0 for k in recount.HEADER[3:] if k not in ('lost', 'gained')}
        correct = np.zeros(n, dtype=np.int8)
        for i in range(n):
            y = labels[i].tolist()
            counts['background'] += int(y[0] >= 0)
            counts['edges'] += int(y[1] >= 0)
            state = recount.classify(first, 'f', y, times[i], truth[i], counts)
            state += recount.classify(first + 1, 'r', y, times[i], truth[i], counts)
            counts[state] += 1
            counts[recount.CATEGORY.get(state, 'wrong')] += 1
            correct[i] = state == 'CC'
        assert sum(counts[k] for k in recount.HEADER[3:8]) == n
        assert counts['issued_f'] + counts['issued_r'] + counts['abstain'] == 2 * n
        assert counts['pairs'] == counts['CC'] == correct.sum()
        results.append((counts, correct))
    return results


def paired(a, b):
    """Count losses and gains relative to b and return a minus b with 95% limits in pp."""
    diff = np.asarray(a, dtype=np.int8) - np.asarray(b, dtype=np.int8)
    n = len(diff)
    assert diff.shape == (n,) and n > 0 and n % 2 == 0
    lost = int(np.count_nonzero(diff < 0))
    gained = int(np.count_nonzero(diff > 0))
    rng = np.random.Generator(np.random.PCG64(96284501))
    totals = np.zeros(10000, dtype=np.int64)
    for parity in (0, 1):
        ids = 2 * rng.integers(0, n // 2, size=(10000, n // 2)) + parity
        totals += diff[ids].sum(axis=1)
    lo, hi = np.percentile(totals, [2.5, 97.5], method='linear') * 100 / n
    return lost, gained, 100 * (gained - lost) / n, float(lo), float(hi)

"""Independent single-window B reader and paired template effects for T-5146."""
from bisect import bisect_left, bisect_right
from math import inf
from operator import index

import numpy as np

import independent
from recount import relations


def _groups(peaks, shift):
    """Enumerate integer onsets directly while varying the fourth center only."""
    pattern = (0, 656, 1488, 2240+shift, 3200)
    times = sorted(t for t, v in peaks.items() if v >= 3.5)
    groups = {}
    for onset in range(600, 851):
        assigned = []
        for delta in pattern:
            t = onset+delta
            lo, hi = bisect_left(times, t-4), bisect_right(times, t+4)
            assert hi-lo <= 1
            if hi > lo:
                assigned.append(times[lo])
        candidate = tuple(assigned)
        if len(candidate) >= 4 and candidate not in groups:
            score = round(sum(min(10., peaks[t]) for t in candidate)-18, 10)
            if score > 0:
                groups[candidate] = (score, onset, candidate)
    return sorted(groups.values(), key=lambda row: (-row[0], row[1]))


def read(raw, assumed_shift):
    """Apply B4.25 to one window without changing the original module."""
    shift = index(assumed_shift)
    assert shift in (0, -16, 64)
    peaks = independent._peaks(raw)
    groups = _groups(peaks, shift)
    if shift == 0:
        assert groups == independent._competitors(peaks)
    if len(groups) > 1 and round(groups[0][0]-groups[1][0], 10) < .75:
        return independent._REFUSAL
    if groups:
        for t in groups[0][2]:
            del peaks[t]
    fits = {}
    for form, times, points in independent._targets(peaks, 4.25):
        key = form, times
        fits[key] = max(fits.get(key, -inf), points)
    if not fits:
        return independent._REFUSAL
    form, times = max(fits, key=fits.get)
    best = fits.pop((form, times))
    margin = round(best-max(fits.values(), default=-inf), 10)
    if margin < .75 or form >= 4:
        return independent._REFUSAL
    if -1 in times:
        return -2, times, times.index(-1)+1, margin
    return form, times, 0, margin


def audit(y, t, missing, truth):
    """Return six effects by seven summaries in points, with whole-group resampling."""
    n = 400
    assert y.shape == missing.shape == (3, n, 3, 30)
    assert t.shape == y.shape+(5,) and truth.shape == (n, 4, 5)
    assert np.array_equal(y == -2, missing > 0)

    def measures(template, physical, i):
        labels = y[template, i, physical].tolist()
        times = t[template, i, physical]
        wrong_full = int(labels[19] >= 0)+int(labels[24] >= 0)
        pair = all(labels[f+2] == f and
                   relations(times[f+2].tolist()) == relations(truth[i, f].tolist())
                   for f in (2, 3))
        flag = labels[4] == -2 and missing[template, i, physical, 4] == 4
        return wrong_full, int(pair), int(flag)

    # Old minus new for false reports and flags, new minus old for paired recovery.
    # Per background there are two fourth omissions, one pair and one forward input.
    delta = np.empty((n, 6), dtype=np.int8)
    for i in range(n):
        for j, physical in enumerate((1, 2)):
            old = measures(0, physical, i)
            new = measures(physical, physical, i)
            delta[i, 3*j:3*j+3] = old[0]-new[0], new[1]-old[1], old[2]-new[2]
    scale = np.array([50., 100., 100.]*2)
    rng = np.random.Generator(np.random.PCG64(72642291))
    totals = np.zeros((10000, 6), dtype=np.int64)
    for level in (0, 1):
        ids = rng.integers(0, 200, (10000, 200))
        totals += delta[level::2][ids].sum(axis=1)
    totals.sort(axis=0)

    def percentile(q):
        left, part = divmod((len(totals)-1)*q, 40)
        blended = (40-part)*totals[left] + part*totals[left+1]
        return blended*scale/(40*n)

    omitted = np.stack([np.delete(delta, i, axis=0).sum(axis=0) for i in range(n)])
    return np.column_stack((delta.sum(0)*scale/n, percentile(1), percentile(39),
                            delta[::2].sum(0)*scale/200, delta[1::2].sum(0)*scale/200,
                            omitted.min(0)*scale/(n-1), omitted.max(0)*scale/(n-1)))

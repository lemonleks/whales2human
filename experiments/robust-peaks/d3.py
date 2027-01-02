"""D3 candidates. Only four raw channels and frozen method settings enter read()."""
import numpy as np
from scipy.ndimage import maximum_filter1d
from estimate import C, S, P, LENGTH

BASE = np.array([[35, 45, 55, 65], [65, 55, 45, 35],
                 [42, 48, 52, 58], [58, 52, 48, 42]])
OFFSETS = np.vstack([BASE, BASE[:, [0, 2, 1, 3]]]).cumsum(1)[:, :3]
OTHER = np.array([0, 656, 1488, 2240, 3200])
GRID = np.arange(LENGTH)
FLOORS = (3.25, 3.75, 4.25)


def strengths(raw):
    """Signed response at a common reference time, maximizing over beam slope."""
    assert raw.ndim == 3 and raw.shape[1:] == (4, 4096)
    x = raw.astype(float)
    cols = np.arange(4)[:, None]+GRID
    basis = x[:, np.arange(4)[:, None], cols]
    delta = x[:, np.arange(4)[:, None], cols+1]-x[:, np.arange(4)[:, None], np.maximum(cols-1, 0)]
    delta[:, 0, 0] = x[:, 0, 1]
    result = np.zeros((len(raw), LENGTH))
    best = result[:, 7:-7]
    for c, s in zip(C, S):
        y = (c @ basis+s @ delta)*0.5
        scale = np.linalg.norm(y[:, :512], axis=1)*np.linalg.norm(P)/np.sqrt(512.)
        assert np.all(scale > 0) and np.isfinite(scale).all()
        r = np.stack([np.correlate(row, P, 'valid') for row in y])
        np.maximum(best, r/scale[:, None], out=best)
    # Strictly larger than both sets of 20 neighbors. Negative samples cannot qualify.
    left = maximum_filter1d(result, 20, axis=1, origin=9, mode='constant')
    right = maximum_filter1d(result, 20, axis=1, origin=-10, mode='constant')
    peaks = result > 2.5
    peaks[:, 1:] &= result[:, 1:] > left[:, :-1]
    peaks[:, :-1] &= result[:, :-1] > right[:, 1:]
    return np.round(np.where(peaks, result, 0.), 10)


def competitors(peak):
    """Two distinct positive fits to the competing train, plus no intervention."""
    centers = np.arange(600, 851)[:, None]+OTHER
    t = np.where(peak >= 3.5, GRID, 0)
    # A nine-sample interval contains at most one strict peak.
    loc = maximum_filter1d(t, 9, axis=1)[:, centers]
    row = np.arange(len(peak))
    val = peak[row[:, None, None], loc]
    scores = np.minimum(val, 10).sum(2)-18
    scores = np.round(scores, 10)
    scores[(loc > 0).sum(2) < 4] = -np.inf
    scores[scores <= 0] = -np.inf
    assigned = np.zeros((len(peak), 3, 5), int)
    points = np.zeros((len(peak), 3))
    for k in (1, 2):
        j = scores.argmax(1)
        points[:, k] = scores[row, j]
        found = loc[row, j]
        assigned[:, k] = np.where(np.isfinite(points[:, k, None]), found, 0)
        scores[(loc == found[:, None]).all(2)] = -np.inf
    return assigned, points


def options(peak):
    """Build measured and one-end-projected hypotheses. Use zero for absent peaks."""
    n = len(peak)
    def strongest(a, b):
        part = peak[:, a:b+1]
        idx = np.argsort(-part, kind='stable')[:, :3]
        return np.where(np.take_along_axis(part, idx, 1) > 0, idx+a, 0)
    first, last = strongest(600, 750), strongest(3692, 4050)
    s = np.column_stack((first.repeat(3, axis=1), first, last-3200))
    e = np.column_stack((np.tile(last, (1, 3)), first+3200, last))
    span = e-s
    ok = (s >= 600) & (s <= 750) & (e >= 3692) & (e <= 4050) & (span >= 3120) & (span <= 3280)
    mid = s[:, :, None, None]+np.rint(span[:, :, None, None]*OFFSETS/200).astype(int)
    mid = np.where(ok[:, :, None, None], mid, 0)
    # There can be at most two strict peaks in the 41-sample search region.
    ix = np.where(peak > 0, GRID, 0).astype(np.int32)
    hi = maximum_filter1d(ix, 41, axis=1, mode='constant')
    lo = LENGTH-maximum_filter1d(np.where(ix > 0, LENGTH-ix, 0), 41, axis=1, mode='constant')
    lo[lo == LENGTH] = 0
    z = np.arange(n)[:, None, None, None]
    left, right = lo[z, mid], hi[z, mid]
    vl, vr = peak[z, left], peak[z, right]
    chosen = np.where(vl >= vr, left, right)
    valid = ok[:, :, None] & ~((left != right) & (vl == vr)).any(-1)
    times = np.zeros((n, 15, 8, 5), dtype=np.int32)
    times[:, :, :, 1:4] = chosen
    times[:, :12, :, 0] = np.where(ok, s, 0)[:, :12, None]
    times[:, :9, :, 4] = np.where(ok, e, 0)[:, :9, None]
    times[:, 12:, :, 4] = last[:, :, None]
    strength = peak[z, times]
    return times, strength, valid, np.abs(span-3200)/100.


def best_two(bank, floor):
    times, strength, valid, penalty = bank
    threshold = np.maximum(floor, 0.4*np.sort(strength, axis=3)[:, :, :, 2])
    use = strength >= threshold[..., None]
    present = use.sum(3)
    score = np.where(use, np.minimum(strength, 10.), -3.).sum(3)-penalty[:, :, None]
    score = np.round(score, 10)
    score[~valid | (present < 4)] = -np.inf
    n = len(score)
    assignments = np.where(use, times, -1).reshape(n, -1, 5)
    score = score.reshape(n, -1)
    row = np.arange(n)
    first = score.argmax(1)
    best = score[row, first].copy()
    a = assignments[row, first]
    form = first % 8
    # Equal present assignments may result from different virtual endpoints.
    duplicate = (assignments == a[:, None]).all(-1) & (np.arange(120) % 8 == form[:, None])
    score[duplicate] = -np.inf
    return best, score.max(1), form, a


def read(raw, requests):
    """List of (letter, floor) pairs. Output labels, stamps, missing slot, margin and nuisance."""
    peak = strengths(raw)
    n = len(raw)
    row = np.arange(n)
    sets, points = competitors(peak)
    count = 3 if any(m == 'C' for m, f in requests) else 2 if any(m == 'B' for m, f in requests) else 1
    banks = []
    for k in range(count):
        avail = peak.copy()
        avail[row[:, None], sets[:, k]] = 0
        banks.append(options(avail))
    cache = {}
    out = []
    for m, floor in requests:
        assert m in ('A', 'B', 'C') and floor in FLOORS
        if floor not in cache:
            cache[floor] = [np.stack(parts, axis=1) for parts in zip(*(best_two(b, floor) for b in banks))]
        first, second, forms, assignments = cache[floor]
        allowed = np.zeros_like(first, bool)
        if m == 'C':
            allowed[:] = True
        elif m == 'B':
            allowed[row, np.isfinite(points[:, 1]).astype(int)] = True
            too_close = np.isfinite(points[:, 2]) & (np.isfinite(points[:, 1]))
            ix = np.flatnonzero(too_close)
            allowed[ix[np.round(points[ix, 1]-points[ix, 2], 10) < 0.75]] = False
        else:
            allowed[:, 0] = True
        total = np.where(allowed, first+points[:, :count], -np.inf)
        pick = total.argmax(1)
        best = total[row, pick].copy()
        total[row, pick] = second[row, pick]+points[row, pick]
        gap = np.zeros(n)
        eligible = np.isfinite(best)
        gap[eligible] = np.round(best[eligible]-total[eligible].max(1), 10)
        form = forms[row, pick]
        keep = eligible & (gap >= 0.75) & (form < 4)
        t = assignments[row, pick].copy()
        t[~keep] = -1
        missing = np.where(keep & (t < 0).any(1), (t < 0).argmax(1)+1, 0)
        label = np.where(keep, np.where(missing > 0, -2, form), -1)
        nuisance = np.where(keep[:, None], sets[row, pick], 0)
        assert not ((t[:, :, None] == nuisance[:, None, :]) & (t[:, :, None] > 0)).any()
        assert ((t > 0).sum(1) == np.where(label >= 0, 5, np.where(label == -2, 4, 0))).all()
        assert (np.diff(np.sort(np.where(t > 0, t, LENGTH), 1), axis=1)[keep] > 0).all()
        out.append((label, t, missing, gap, nuisance))
    return out

"""Diagnostic intervention on the final onset and/or the fitted span of D2."""
import numpy as np
from scipy.ndimage import maximum_filter1d
from estimate import (T0, P, DELTA, endpoints, choose, graph, corr, beam)


def read(raw, cuts, lock_start=None, lock_span=None):
    """Use only the edited waveform and, optionally, two pre-edit estimates."""
    gate_cut, high, low = cuts
    _, slopes, spans, tie = choose(*endpoints(raw))
    n = len(raw)
    ids = np.arange(n)
    if lock_span is not None:
        spans = np.asarray(lock_span, dtype=int)
        assert spans.shape == (n,) and ((3072 <= spans) & (spans <= 3328)).all()
    y = beam(raw, slopes)
    sigma = np.sqrt((y[:, :512]**2).mean(1))
    norm = sigma*np.linalg.norm(P)
    r = corr(y)
    last = T0+spans[:, None]
    end = r[:, T0-7]+r[ids[:, None], np.minimum(last, 4050)-7]
    end[last > 4050] = -np.inf
    top = np.sort(np.argsort(-end, kind='stable')[:, :3], axis=1)
    starts = T0[top]
    offsets = np.empty((n, 4, 3), int)
    projected = np.empty_like(r)
    for i, span in enumerate(spans):
        d, g, count, den = graph(int(span))
        offsets[i] = d
        projected[i] = np.correlate(np.bincount(g, weights=y[i])[g]/count, P, 'valid')/den
    centers = starts[:, :, None, None]+offsets[:, None, :, :]-7
    ix = ids[:, None, None, None]
    gates = maximum_filter1d(projected, 41, axis=-1)[ix, centers[:, :, ::2]]
    gate = gates.sum(-1).max((1, 2))/sigma > gate_cut
    rolling = maximum_filter1d(r, 41, axis=-1)
    over = rolling[ix, centers]
    objective = end[ids[:, None], top]+over.max(axis=2).sum(axis=2)
    j = objective.argmax(axis=1)
    start = starts[ids, j]
    ambiguous = tie.copy()
    if lock_start is None:
        ambiguous |= (objective == objective[ids, j, None]).sum(1) != 1
        votes = over[ids, j]
    else:
        start = np.asarray(lock_start, dtype=int)
        assert start.shape == (n,) and ((620 <= start) & (start <= 850)).all()
        votes = rolling[ids[:, None, None], start[:, None, None]+offsets-7]
    winners = votes.argmax(axis=1)
    label = np.where((winners == winners[:, :1]).all(1), winners[:, 0], -1)
    amplitudes = votes.max(axis=1)
    ranked = np.sort(amplitudes, axis=1)/norm[:, None]
    q = np.clip((ranked[:, 1]+ranked[:, 2])/4, low, high)
    labels = np.full((n, 2), -1, dtype=np.int8)
    legal = start+spans <= 4050
    keep = (label >= 0) & (ranked[:, 0] > q) & gate & legal
    labels[keep, 0] = label[keep]
    stamps = np.full((n, 5), -1, dtype=np.int16)
    counts = np.zeros(n, dtype=np.int16)
    why = np.select([~legal, ~gate, label < 0, ~keep], [8, 1, 2, 3], 0).astype(np.int8)
    for i in np.flatnonzero(keep):
        s, a = start[i], label[i]
        targets = s+offsets[i, a]
        vals = r[i, targets[:, None]-7+DELTA]
        peaks = targets+DELTA[vals.argmax(1)]
        stamps[i] = [s, *peaks, s+spans[i]]
        tied = (ambiguous[i] or ((votes[i] == amplitudes[i]).sum(0) > 1).any()
                or ((vals == amplitudes[i, :, None]).sum(1) > 1).any())
        mid = s+np.r_[0, offsets[i].ravel(), spans[i]]
        pos = mid[:, None]-7+DELTA
        assert pos.min() >= 0 and pos.max() < r.shape[1]
        local = maximum_filter1d(r[i], 33, mode='nearest')
        mask = (r[i] == local) & (r[i]/norm[i] > q[i])
        candidates = [(v+DELTA)[has] for v, has in zip(mid, mask[pos])]
        count = 0
        for first in candidates[0]:
            for last_peak in candidates[-1]:
                for k in range(1, 13, 3):
                    for left in candidates[k]:
                        for middle in candidates[k+1]:
                            for right in candidates[k+2]:
                                count += len({first, left, middle, right, last_peak}) == 5
        counts[i] = count
        why[i] = 4 if tied else 5 if count > 1 else 6 if count == 0 else 7 if not mask[peaks-7].all() else 0
        if not why[i]:
            labels[i, 1] = a
    return dict(span=spans, beam=slopes, start=start, tie=tie, ambiguous=ambiguous,
                gate=gate, label=labels, time=stamps, num=counts, why=why)

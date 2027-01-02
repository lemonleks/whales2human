"""Single-window D3 audit. No batched reader, generator or scoring imports."""
from bisect import bisect_left, bisect_right
from itertools import accumulate, product
from math import inf, pi, sin
from statistics import median

import numpy as np


_W = pi*17/40
_STEER = np.exp(1j*_W*np.outer([0, -.15, .15, -.30, .30], np.arange(4)-1.5))
_U = np.arange(-7, 8)
_PULSE = np.exp(-_U**2 / 24.5)*np.cos(_W*_U + .012*_U**2)
_GAPS = [(35, 45, 55, 65), (65, 55, 45, 35),
         (42, 48, 52, 58), (58, 52, 48, 42)]
_GAPS += [(a, c, b, d) for a, b, c, d in _GAPS]
_TEMPLATES = [tuple(accumulate(gaps[:3])) for gaps in _GAPS]
_REFUSAL = (-1, (-1,)*5, 0, 0.0)


def _peaks(raw):
    """Use complex steering and explicit strict comparisons on valid support."""
    data = np.asarray(raw, dtype=np.float64)
    assert data.shape == (4, 4096)
    aligned = np.empty((4, 4080), complex)
    for k, channel in enumerate(data):
        t = np.arange(k, k+4080)
        backward = np.where(t > 0, channel[t-1], 0.)
        gradient = (channel[t+1]-backward)/(2*sin(_W))
        aligned[k] = channel[t]-1j*gradient
    beams = np.einsum('bc,ct->bt', _STEER, aligned).real/2
    rms = np.linalg.norm(beams[:, :512], axis=1)/np.sqrt(512.)
    assert np.isfinite(rms).all() and (rms > 0).all()
    segments = np.lib.stride_tricks.sliding_window_view(beams, 15, axis=1)
    signed = np.einsum('btj,j->bt', segments, _PULSE)
    score = (signed/(rms[:, None]*np.linalg.norm(_PULSE))).max(axis=0)
    peaks = {}
    for j in np.flatnonzero(score > 2.5):
        region = score[max(0, j-20):j+21]
        if np.count_nonzero(region >= score[j]) == 1:
            peaks[int(j)+7] = round(float(score[j]), 10)
    return peaks


def _competitors(peaks):
    """Each peak votes for every permissible integer onset of the other train."""
    votes = {}
    for t, amplitude in peaks.items():
        if amplitude < 3.5:
            continue
        for offset in (0, 656, 1488, 2240, 3200):
            nominal = t-offset
            for onset in range(max(600, nominal-4), min(850, nominal+4)+1):
                votes.setdefault(onset, set()).add(t)
    unique = {}
    for onset in sorted(votes):
        group = tuple(sorted(votes[onset]))
        if len(group) < 4 or group in unique:
            continue
        score = sum(min(peaks[t], 10.) for t in group)-18
        score = round(score, 10)
        if score > 0:
            unique[group] = (score, onset, group)
    return sorted(unique.values(), key=lambda item: (-item[0], item[1]))


def _anchors(peaks):
    ordered = sorted(peaks, key=lambda t: (-peaks[t], t))
    left = [t for t in ordered if 600 <= t <= 750][:3]
    right = [t for t in ordered if 3692 <= t <= 4050][:3]
    for a, b in product(left, right):
        if 3120 <= b-a <= 3280:
            yield a, b, a, b
    for a in left:
        if 3692 <= a+3200 <= 4050:
            yield a, a+3200, a, -1
    for b in right:
        if 600 <= b-3200 <= 750:
            yield b-3200, b, -1, b


def _targets(peaks, floor):
    """Enumerate assignments explicitly. Only present positions identify a fit."""
    times = sorted(peaks)
    for a, b, first, last in _anchors(peaks):
        span = b-a
        for form, offsets in enumerate(_TEMPLATES):
            chosen = [first]
            for offset in offsets:
                center = a+round(span*offset/200)
                options = times[bisect_left(times, center-20):bisect_right(times, center+20)]
                if not options:
                    chosen.append(-1)
                    continue
                maximum = max(peaks[t] for t in options)
                best = [t for t in options if peaks[t] == maximum]
                if len(best) != 1:
                    break
                chosen.append(best[0])
            else:
                chosen.append(last)
                strengths = [peaks.get(t, 0.) for t in chosen]
                threshold = max(floor, .4*median(strengths))
                reported = tuple(t if v >= threshold else -1
                                 for t, v in zip(chosen, strengths))
                missing = reported.count(-1)
                if missing > 1:
                    continue
                used = [t for t in reported if t != -1]
                assert len(set(used)) == len(used)
                score = sum(min(peaks[t], 10.) for t in used)-3*missing-abs(span-3200)/100
                yield form, reported, round(score, 10)


def read(raw, method, floor):
    """Return label, five times, one-based missing index (or zero), and margin."""
    if method not in ('A', 'B', 'C'):
        raise ValueError('Specify A, B or C')
    peaks = _peaks(raw)
    alternatives = [(0., None, ())]
    if method != 'A':
        groups = _competitors(peaks)
        if method == 'B' and groups:
            if len(groups) > 1 and round(groups[0][0]-groups[1][0], 10) < .75:
                return _REFUSAL
            alternatives = [(0., groups[0][1], groups[0][2])]
        elif method == 'C':
            alternatives += groups[:2]

    scores = {}
    for bonus, _, removed in alternatives:
        remaining = {t: v for t, v in peaks.items() if t not in removed}
        for form, reported, score in _targets(remaining, floor):
            key = form, reported, removed
            scores[key] = max(scores.get(key, -inf), score+bonus)
    if not scores:
        return _REFUSAL
    winner = max(scores, key=scores.get)
    margin = round(scores.pop(winner)-max(scores.values(), default=-inf), 10)
    form, times, _ = winner
    if margin < .75 or form >= 4:
        return _REFUSAL
    if -1 in times:
        return -2, times, times.index(-1)+1, margin
    return form, times, 0, margin

"""Single-window audit of B and two local spatial readers on synthetic channels."""

from math import inf, nan, pi
from statistics import median

import numpy as np

import independent as scalar


_OMEGA = 17 * pi / 40
_U = np.arange(-7, 8)
# np.correlate conjugates its second argument.
_CHIRP = np.exp(-_U**2 / 24.5) * np.exp(1j * (_OMEGA * _U + .012 * _U**2))
_PULSE_NORM = np.linalg.norm(scalar._PULSE)
_FOURTH = 2240
_RADIUS = 96
_NEIGHBORS = 20
_HALO = _RADIUS + _NEIGHBORS


def _steering(slope):
    return np.exp(-1j * _OMEGA * (slope - 1) * (np.arange(4) - 1.5))


_BANK = tuple(_steering(s) for s in (.70, .85, 1., 1.15, 1.30))


def _phasors(data, first, last):
    """Correlate each aligned channel at every reference time in [first, last]."""
    return np.stack([
        np.correlate(channel[first+c-7:last+c+8], _CHIRP, mode='valid')
        for c, channel in enumerate(data)
    ])


def _estimate(data, onset, group):
    """Estimate timing and phase slope without observing the fourth slot."""
    matched = [(t, offset) for offset in (0, 656, 1488, 3200)
               for t in group if abs(t - onset - offset) <= 4]
    center = _FOURTH + round(median(t - offset for t, offset in matched))
    cross = 0j
    for t, _ in matched:
        z = _phasors(data, t, t)[:, 0]
        cross += np.vdot(z[:-1], z[1:])
    if cross == 0:
        return center, nan
    return center, float(np.clip(1 - np.angle(cross) / _OMEGA, .65, 1.35))


def _response(z, scale, rival=None):
    """For S, project the observations before applying the steering bank."""
    if rival is not None:
        z = z - np.outer(rival, rival.conj() @ z) / 4
    traces = []
    for a in _BANK:
        norm = np.linalg.norm(a)
        if rival is not None:
            norm = np.linalg.norm(a - rival * np.vdot(rival, a) / 4)
            if norm < .25:
                continue
        traces.append((a.conj() @ z).real / (norm * scale))
    return np.maximum.reduce(traces)


def _replace(remaining, center, response):
    """Keep the original exterior peaks, including their exclusion intervals."""
    outside = {t: v for t, v in remaining.items() if abs(t - center) > _RADIUS}
    result = outside.copy()
    for delta in range(-_RADIUS, _RADIUS + 1):
        j = delta + _HALO
        value = response[j]
        if value <= 2.5:
            continue
        neighborhood = response[j-_NEIGHBORS:j+_NEIGHBORS+1]
        if np.count_nonzero(neighborhood >= value) != 1:
            continue
        t = center + delta
        if not any(abs(t - other) <= _NEIGHBORS for other in outside):
            result[t] = round(float(value), 10)
    return result


def _decide(peaks):
    """Apply B's target rule with a fixed competitor and floor of 4.25."""
    scores = {}
    for form, times, score in scalar._targets(peaks, 4.25):
        key = form, times
        scores[key] = max(score, scores.get(key, -inf))
    if not scores:
        return scalar._REFUSAL
    winner = max(scores, key=scores.get)
    margin = round(scores.pop(winner) - max(scores.values(), default=-inf), 10)
    form, times = winner
    if margin < .75 or form >= 4:
        return scalar._REFUSAL
    if -1 in times:
        return -2, times, times.index(-1) + 1, margin
    return form, times, 0, margin


def read(raw):
    """Return [B, R, S] decisions and the estimated rival slope for one window.

    Each decision contains a label, five times, a missing slot and a margin.
    A NaN slope indicates that both spatial readers defaulted to B.
    """
    peaks = scalar._peaks(raw)
    groups = scalar._competitors(peaks)
    if not groups:
        return [_decide(peaks)] * 3, nan
    if len(groups) > 1 and round(groups[0][0] - groups[1][0], 10) < .75:
        return [scalar._REFUSAL] * 3, nan

    _, onset, group = groups[0]
    remaining = {t: v for t, v in peaks.items() if t not in group}
    baseline = _decide(remaining)
    data = np.asarray(raw, dtype=np.float64)
    center, slope = _estimate(data, onset, group)
    if np.isnan(slope):
        return [baseline] * 3, nan

    z = _phasors(data, center - _HALO, center + _HALO)
    scale = _PULSE_NORM * np.sqrt(np.mean(data[:, :512]**2))
    decisions = [baseline]
    for rival in (None, _steering(slope)):
        response = _response(z, scale, rival)
        # A fresh maximum may coincide with the discarded fourth rival peak.
        decisions.append(_decide(_replace(remaining, center, response)))
    return decisions, slope

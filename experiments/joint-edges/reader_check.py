"""Single-window scalar audit of H400, J1, J2, J3 and L on synthetic input."""

from bisect import bisect_left, bisect_right
from math import inf
from statistics import median

import numpy as np

import independent
import peak_audit


_REFUSAL = (-1, (-1,) * 5, 0.)
_SCALE = 10**8


def _bins(raw, peaks):
    """Recompute signed responses only at strict maxima, in units of 1e-8."""
    data = peak_audit._mask(np.asarray(raw, dtype=np.float64))
    y = data.copy()
    y[:, 1:] -= .28 * data[:, :-1]
    rms = np.sqrt(np.mean(y[:, 1:512]**2))
    bins = {}
    for t in peaks:
        patch = np.stack([y[c, t + c - 10:t + c + 11] for c in range(4)])
        # The audit bank orders by frequency first and slope second.
        bins[t] = tuple(round(float(np.sum(patch * h) / (rms * norm)) * _SCALE)
                        for h, norm in peak_audit._BANK)
    return bins


def _anchors(peaks):
    """Enumerate every measured pair and every legal one-ended projection."""
    left = sorted(t for t in peaks if 600 <= t <= 750)
    right = sorted(t for t in peaks if 3692 <= t <= 4050)
    for a in left:
        for b in right:
            if 3120 <= b - a <= 3280:
                yield a, b, a, b
        if 3692 <= a + 3200 <= 4050:
            yield a, a + 3200, a, -1
    for b in right:
        if 600 <= b - 3200 <= 750:
            yield b - 3200, b, -1, b


def _assignments(peaks):
    times = sorted(peaks)
    for a, b, first, last in _anchors(peaks):
        span = b - a
        for form, offsets in enumerate(independent._TEMPLATES):
            chosen = [first]
            for offset in offsets:
                center = a + round(span * offset / 200)
                options = times[bisect_left(times, center - 20):bisect_right(times, center + 20)]
                if not options:
                    chosen.append(-1)
                    continue
                strongest = max(options, key=peaks.get)
                if sum(peaks[t] == peaks[strongest] for t in options) > 1:
                    break
                chosen.append(strongest)
            else:
                chosen.append(last)
                yield form, span, chosen


def _adjusted(chosen, raw, bins):
    if -1 in chosen[1:4]:
        return raw
    sums = [sum(column) for column in zip(*(bins[t] for t in chosen[1:4]))]
    common = sums.index(max(sums))
    effective = raw.copy()
    for index in (0, 4):
        t = chosen[index]
        if t != -1:
            # Average in integer units before one ties-to-even rounding.
            total = round(raw[index] * 10**10) + 100 * bins[t][common]
            effective[index] = round(total / 200) / _SCALE
    return effective


def _record(scores, form, times, score, quality):
    key = form, times
    if key not in scores or score > scores[key][0]:
        scores[key] = score, quality


def _winner(scores):
    if not scores:
        return _REFUSAL
    key = max(scores, key=lambda k: scores[k][0])
    best, quality = scores.pop(key)
    second = max((score for score, _ in scores.values()), default=-inf)
    form, times = key
    if round(best - second, 10) < .75 or form >= 4:
        return _REFUSAL
    if -1 in times:
        return -2, times, 0.
    return form, times, quality


def read(raw):
    """Return the peak dictionary and (label, five times, quality) for each method."""
    peaks = peak_audit.peaks(raw)
    bins = _bins(raw, peaks)
    groups = independent._competitors(peaks)
    if len(groups) > 1 and round(groups[0][0] - groups[1][0], 10) < .75:
        return peaks, [_REFUSAL] * 5
    removed = groups[0][2] if groups else ()
    available = {t: v for t, v in peaks.items() if t not in removed}

    h400, j1, j2, j3, lower = {}, {}, {}, {}, {}
    for form, times, score in independent._targets(available, 4.):
        quality = min(available.get(times[0], 0.), available.get(times[-1], 0.))
        _record(h400, form, times, score, quality)

    for form, span, chosen in _assignments(available):
        strengths = [available.get(t, 0.) for t in chosen]
        relative = .4 * median(strengths)
        interior = max(4., relative)
        if sum(v < interior for v in strengths[1:4]) > 1:
            continue
        adjusted = _adjusted(chosen, strengths, bins)
        top = sorted(strengths[1:4])[1:]
        adaptive = min(4., max(3.25, .55 * (sum(top) / 2)))
        for scores, values, floor in ((j1, strengths, 4.), (j2, adjusted, 3.5),
                                      (j3, adjusted, adaptive), (lower, strengths, 3.5)):
            edge = max(floor, relative)
            cuts = (edge, interior, interior, interior, edge)
            times = tuple(t if v >= cut else -1 for t, v, cut in zip(chosen, values, cuts))
            missing = times.count(-1)
            if missing > 1:
                continue
            total = sum(min(v, 10.) for t, v in zip(times, values) if t != -1)
            score = round(total - 3 * missing - abs(span - 3200) / 100, 10)
            _record(scores, form, times, score, min(values[0], values[-1]))

    return peaks, [_winner(scores) for scores in (h400, j1, j2, j3, lower)]

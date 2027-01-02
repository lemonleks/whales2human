"""Single-window peak and B decision audit for synthetic four-channel input."""

from math import inf, pi

import numpy as np

import independent as scalar


_FIRST, _LAST = 11, 4079


def _pulse(frequency, z):
    phase = 2 * pi * frequency * z / 16000 + .012 * z**2
    return np.exp(-z**2 / 24.5) * np.cos(phase)


def _template(frequency, slope):
    u = np.arange(-10, 11)
    z = u - np.arange(4)[:, None] * (slope - 1)
    h = _pulse(frequency, z) - .28 * _pulse(frequency, z - 1)
    return h, np.linalg.norm(h)


_BANK = tuple(_template(f, slope) for f in (3000, 3400, 3800)
              for slope in (.70, 1., 1.30))


def _mask(data):
    """Test all samples against the original, unmasked neighborhood."""
    limit = 5 * np.sqrt(np.mean(data[:, :512]**2))
    amplitude = np.abs(data)
    padded = np.pad(amplitude, ((0, 0), (4, 4)))
    neighbor = np.maximum.reduce([
        padded[:, k:k + data.shape[1]] for k in range(9) if k != 4
    ])
    discard = (amplitude > limit) & (amplitude > 2 * neighbor)
    return np.where(discard, 0., data)


def peaks(raw, mask=True):
    """Return strict local maxima keyed by reference sample, rounded after selection."""
    data = np.asarray(raw, dtype=np.float64)
    assert data.shape == (4, 4096)
    if mask:
        data = _mask(data)
    y = data.copy()
    y[:, 1:] -= .28 * data[:, :-1]
    rms = np.sqrt(np.mean(y[:, 1:512]**2))
    assert np.isfinite(rms) and rms > 0

    # Each valid correlation starts with u = -10 at reference sample 11.
    channels = [y[c, _FIRST + c - 10:_LAST + c + 11] for c in range(4)]
    best = np.full(_LAST - _FIRST + 1, -inf)
    for template, norm in _BANK:
        response = sum(np.correlate(x, h, mode='valid')
                       for x, h in zip(channels, template))
        np.maximum(best, response / (rms * norm), out=best)

    padded = np.pad(best, 20)
    result = {}
    for j in np.flatnonzero(best > 2.5):
        if np.count_nonzero(padded[j:j + 41] >= best[j]) == 1:
            result[_FIRST + int(j)] = round(float(best[j]), 10)
    return result


def decide(peaks, floor):
    """Apply B at the supplied floor and return label, times, missing slot and margin."""
    groups = scalar._competitors(peaks)
    if len(groups) > 1 and round(groups[0][0] - groups[1][0], 10) < .75:
        return scalar._REFUSAL
    removed = groups[0][2] if groups else ()
    remaining = {t: v for t, v in peaks.items() if t not in removed}
    scores = {}
    for form, times, score in scalar._targets(remaining, floor):
        key = form, times
        scores[key] = max(scores.get(key, -inf), score)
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

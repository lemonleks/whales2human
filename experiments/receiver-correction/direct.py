"""Independent sample selection and explicit Fourier sums, without an FFT."""
from functools import cache
from statistics import median

import numpy as np


@cache
def kernel(h, ms):
    t = np.arange(2 * h)
    w = (1 - np.cos(2 * np.pi * t / (2 * h - 1))) / 2
    return w * np.exp(-2j * np.pi * np.outer(range(4, 40), t) / (4 * ms))


def read(sounds, stamps, x, y, ms):
    channels = [(sounds[0], np.array(stamps[0]), x), (sounds[1], np.array(stamps[1]), y)]
    if min(min(t - 20 * ms, len(signal) - t - 5 * ms) for signal, _, t in channels) < 0:
        return 'boundary', None
    if max(np.count_nonzero(abs(clock - t) <= 20 * ms) for _, clock, t in channels) > 1:
        return 'crowded', None
    peaks, shapes = [], []
    weak = False
    for signal, _, t in channels:
        ix = np.arange(t - 2 * ms, t + 2 * ms + 1)
        v = signal[ix].astype(float)
        levels = abs(v - v.mean())
        at = int(ix[np.argmax(levels)])
        peaks.append(at)
        bg = signal[t - 20 * ms:t - 5 * ms].astype(float)
        noise = np.linalg.norm(bg - bg.mean()) / len(bg) ** .5
        weak |= bool(noise == 0 or max(levels) < 5 * noise)
        both = []
        for h in (int(1.75 * ms), ms):
            z = signal[at - h:at + h].astype(float)
            if signal.dtype.kind == 'i':
                z /= 32768
            if max(abs(z)) >= .999:
                return 'clipped', None
            sums = np.einsum('ij,j->i', kernel(h, ms), z - z.mean())
            db = 20 * np.log10(np.maximum(abs(sums), 1e-10))
            both.append(db - sum(db) / 36)
        shapes.append(np.stack(both))
    if weak:
        return 'weak', None
    return 'accepted', (shapes[1] - shapes[0], abs(peaks[0] - peaks[1]))


def verify_gain(rows, reported):
    if not rows:
        assert reported is None
        return
    assert len(rows) == reported['n']
    for w in range(2):
        gains = []
        for j, d in enumerate(rows):
            later = d[1:, w]
            anchors = np.stack([r[0, w] for r in rows[j:] + rows[:j]])
            raw = np.linalg.norm(later, axis=1).mean() / 6
            fixed = np.linalg.norm(later - anchors[:, None, :], axis=2).mean(axis=1) / 6
            gains.append(raw - fixed)
        med = [median(column) for column in zip(*gains)]
        assert abs(med[0] - reported['medians'][w, 2]) < 1e-7
        assert sum(g[0] > 0 for g in gains) == reported['wins'][w]
        if len(rows) >= 3:
            assert abs(median(med[1:]) - reported['placebo'][w]) < 1e-7
            assert sum(v >= med[0] for v in med) == reported['as_good'][w]

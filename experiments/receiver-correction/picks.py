"""Window eligibility and peak measurements shared across widths."""
from bisect import bisect_left, bisect_right
from collections import Counter

import numpy as np


def locate(x, ms):
    part = x[18 * ms:22 * ms + 1]
    strength = np.abs(part - part.mean())
    k = int(strength.argmax())
    sigma = x[:15 * ms].std()
    center = k + 18 * ms
    half = 7 * ms // 4
    clipped = np.max(np.abs(x[center - half:center + half])) >= .999
    return center, clipped, strength[k] / sigma if sigma else 0


def pick(audio, clocks, pair, ms):
    views = list(zip(audio, clocks, pair, strict=True))
    if any(t < 20 * ms or t + 5 * ms > len(data) for data, _, t in views):
        return 'boundary', None
    if any(bisect_right(ts, t + 20 * ms) - bisect_left(ts, t - 20 * ms) > 1
           for _, ts, t in views):
        return 'crowded', None
    scale = 32768 if ms == 256 else 1
    cuts = [data[t - 20 * ms:t + 5 * ms] / scale for data, _, t in views]
    peaks = [locate(x, ms) for x in cuts]
    if any(clipped for _, clipped, _ in peaks):
        return 'clipped', None
    if min(snr for _, _, snr in peaks) < 5:
        return 'weak', None
    return 'accepted', [(x, k) for x, (k, _, _) in zip(cuts, peaks)]


def screen(panel):
    name, ms, audio, clocks, series = panel
    counts, candidates = Counter(), []
    for scene, key, times in series:
        good = []
        for j, (a, b, order) in enumerate(times, 1):
            status, cuts = pick(audio, clocks, (a, b), ms)
            counts[status] += 1
            if cuts:
                good.append((j, (a, order), cuts))
        candidates.append((scene, key, good))
    return name, ms, counts, candidates

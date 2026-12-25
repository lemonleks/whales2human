"""The rule. Lock = length of the mean unit vector of the phase difference (0 none, 1 perfect)."""
import numpy as np

DAY = 61                       # columns per day
CLEAR = .5                     # a column counts when its dots agree at least this well


def unit(z):
    return np.where(abs(z) > CLEAR, z / np.maximum(abs(z), 1e-9), 0)


def lock(a, b):
    d = a * np.conj(b)
    n = (abs(d) > .5).sum()
    return abs(d.sum()) / n if n >= .5 * len(d) else np.nan


def shifted(a, b, lo, hi):
    """Hold whale a in columns lo..hi, move whale b by whole days. Returns {days: lock}."""
    out = {}
    for k in range(-30, 31):
        if lo + k * DAY >= 0 and hi + k * DAY <= len(b):
            v = lock(a[lo:hi], b[lo + k * DAY:hi + k * DAY])
            if np.isfinite(v):
                out[k] = v
    return out


def rank(v):
    """Place of the true day among all days, 1 = best, ties against the claim."""
    return sum(x >= v[0] - 1e-12 for x in v.values()), len(v)


def joint_p(r):
    """Chance that two independent even ranks have a product of shares as small as seen."""
    (a, n), (b, m) = r
    g = np.outer(np.arange(1, n + 1) / n, np.arange(1, m + 1) / m)
    return (g <= a / n * b / m + 1e-12).mean()


def windows(dist, limit=130.):
    """First stretch from the start and last stretch to the end with the printed distance at or below the limit."""
    far = np.where(np.nan_to_num(dist, nan=0.) > limit)[0]
    return (0, far[0]), (far[-1] + 1, len(dist))


def flat(a, b, band=2.):
    """Longest stretch in days in which the unwrapped difference stays inside a band of two cycles."""
    d = a * np.conj(b)
    pos = np.where(abs(d) > .5)[0]
    u = np.unwrap(np.angle(d[pos])) / 2 / np.pi
    best = i = 0
    for j in range(len(u)):
        while u[i:j + 1].max() - u[i:j + 1].min() > band:
            i += 1
        best = max(best, pos[j] - pos[i])
    return best / DAY

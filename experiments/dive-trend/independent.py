"""Post hoc integer cross-check, no imports from the conditional sampler."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from itertools import accumulate, permutations
from math import prod

import numpy as np
from scipy.stats import binomtest


def slope(r):
    return sum(i*v for i, v in enumerate(r))


def cross(r):
    return sum(a*b for a, b in zip(r, r[1:]))


def exact_pressure(rows):
    """Already screened P rows. Convolve differences in two halves, count all ties."""
    counts = Counter(t[:8] for t, _, _ in rows)
    parts = []
    for t, values, _ in rows:
        r = tuple(sum(int(x > y)-int(x < y) for y in values) for x in values)
        weight = Fraction(len(r), (len(r)-1)*sum(v*v for v in r)*counts[t[:8]])
        parts.append(Counter((cross(p)-cross(r))*weight for p in permutations(r)
                             if slope(p) == slope(r)))

    def combine(parts):
        c = Counter({0: 1})
        for h in parts:
            out = Counter()
            for i, a in c.items():
                for j, b in h.items():
                    out[i+j] += a*b
            c = out
        return c

    halves = [[], []]
    for h in sorted(parts, key=len, reverse=True):
        min(halves, key=lambda hs: prod(map(len, hs))).append(h)
    a, b = map(combine, halves)
    keys = sorted(b)
    cum = list(accumulate((b[k] for k in keys), initial=0))
    hit = sum(m*(cum[-1]-cum[bisect_left(keys, -v)]) for v, m in a.items())
    return Fraction(hit, sum(a.values())*sum(b.values()))


def more():
    """Separate histogram and random stream, larger calibration after seeing 500 trials."""
    r = tuple(range(-7, 9, 2))
    pairs = Counter((slope(x), cross(x)) for x in permutations(r))
    s, a, f = np.array([(u, v, n) for (u, v), n in sorted(pairs.items())]).T
    levels = np.unique(s)
    hist = [np.repeat(a[s == u], f[s == u]).astype(np.int16) for u in levels]
    rng = np.random.Generator(np.random.Philox(2560303))
    for mode, tilt, plant in [("uniform", 0, 0), ("tilt", 8, 0), ("plant", 8, 1.5)]:
        p = f*np.exp(tilt*s/slope(r) + plant*a/21)
        samples = rng.choice(len(s), size=(10000, 12), p=p/p.sum())
        n = 0
        for chunk in np.array_split(samples, 20):
            obs = a[chunk].sum(1)
            null = np.zeros((len(chunk), 1999), dtype=np.int16)
            t = np.searchsorted(levels, s[chunk])
            for j in range(t.shape[1]):
                for u in np.unique(t[:, j]):
                    ii = np.flatnonzero(t[:, j] == u)
                    y = hist[u]
                    null[ii] += y[rng.integers(len(y), size=(len(ii), 1999))]
            n += np.sum((null >= obs[:, None]).sum(1) <= 32)
        print(mode, n, binomtest(n, 10000).proportion_ci())


if __name__ == "__main__":
    more()

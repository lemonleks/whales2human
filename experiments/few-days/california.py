"""A second check of one discovery, without redraws: the three rules of the pace off California. Leaves out each encounter in turn and uses the t
distribution.

  python3 HERE/california.py            in experiments/pacific-pace of a checkout of main, whose reader score.py it uses"""
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, ".")
import score as S

d = S.read(["held-out.csv"])
p = S.pairs(d)
z = S.centred(d, np.unique(p), np.log(d["pace"]))
near = np.full(len(z), np.nan)
for k in np.unique(p):
    near[k] = np.mean([z[a if b == k else b] for a, b in p if k in (a, b)])


def together(m):
    q = p[m]
    return S.score(d["day"][q[:, 0]], None, z[q[:, 0]], z[q[:, 1]], 0)


def lengths(k):
    """slope on the neighbours beyond length, slope on length alone"""
    x = np.log(d["spacing"][k])
    x = x - x.mean()
    i = np.unique(d["day"][k], return_inverse=True)[1]
    n = np.bincount(i)
    w, one = (np.minimum(n, S.FULL) / n)[i], np.ones(len(k))
    return S.fit(z[k], np.c_[near[k], x, x ** 2, one], w)[0], S.fit(z[k], np.c_[x, one], w)[0]


def band(name, value, out):
    """jackknife over encounters"""
    n, out = len(out), np.array(out)
    half = t.ppf(.975, n - 1) * np.sqrt((n - 1) / n * ((out - out.mean()) ** 2).sum())
    print(f"{name}: {value:+.2f}, {n} encounters, {value - half:+.3f} to {value + half:+.3f}, one left out {out.min():+.2f} to {out.max():+.2f}")


e = d["encounter"][p[:, 0]]
band("1. heard together", together(e == e), [together(e != u) for u in np.unique(e)])
k = np.flatnonzero(np.isfinite(near) & np.isfinite(d["spacing"]) & (d["clear"] == 1))
c = d["encounter"][k]
full, out = lengths(k), np.array([lengths(k[c != u]) for u in np.unique(c)])
band("2. neighbours beyond length", full[0], out[:, 0])
band("3. longer whales click more slowly", full[1], out[:, 1])

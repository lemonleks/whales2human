"""A second check of one discovery, without redraws: the forecast from the pace of others (rule C of the pace of the hour) and the likeness of whales
heard at once (rule A). Leaves out each day in turn and uses the t distribution.

  python3 HERE/hour.py            in experiments/gulf-pace of a checkout of main, whose reader pace.py it uses"""
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, ".")
from pace import Gulf

G = Gulf(".", ["rest2018", "canyon2019", "slope2019"])


def forecast(o):
    """weight of the others beside the whale's own past, every whale counted once"""
    i = o[:, 0].astype(int)
    w = np.sqrt(1 / np.bincount(i)[i])
    X = np.column_stack([np.ones(len(o)), o[:, 1:5]])
    return np.linalg.lstsq(X * w[:, None], o[:, 5] * w, rcond=None)[0][-1]


def band(name, value, out):
    """jackknife over days"""
    n, out = len(out), np.array(out)
    half = t.ppf(.975, n - 1) * np.sqrt((n - 1) / n * ((out - out.mean()) ** 2).sum())
    print(f"{name}: {value:+.2f}, {n} days, {value - half:+.3f} to {value + half:+.3f}, one day left out {out.min():+.2f} to {out.max():+.2f}")


o = G.ahead()
d = G.day[o[:, 0].astype(int)]
band("C, 15 minutes ahead", forecast(o), [forecast(o[d != k]) for k in np.unique(d)])
p = G.day[G.I]
band("A, heard at once", G.at_once()[0], [G.at_once(p != k, 10)[0] for k in np.unique(p)])

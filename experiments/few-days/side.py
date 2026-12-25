"""The planned score of "side by side" from its published table of station-days, because the tracks are not here: band as published, fairer band,
and the t band from leaving out each day in turn.

  python3 HERE/side.py            in the root of a checkout of main"""
import csv

import numpy as np
from scipy.stats import norm, t

r = [x for x in csv.DictReader(open("experiments/adeon/formation-days.csv"))]
w = np.array([float(x["weight"]) for x in r])                     # two days with a weight of 0 have no score
s = np.array([float(x["score"] or 0) for x in r])
n = len(r)
f = lambda k: (w[k] * s[k]).sum() / w[k].sum()
draws = [f(k) for k in np.random.default_rng(0).integers(n, size=(20000, n))]
tail = norm.cdf(-(n / (n - 1)) ** .5 * t.ppf(.975, n - 1))
out = np.array([f(np.arange(n) != i) for i in range(n)])
half = t.ppf(.975, n - 1) * np.sqrt((n - 1) / n * ((out - out.mean()) ** 2).sum())
show = lambda a, b: f"{a:+.3f} to {b:+.3f}"
print(f"{f(np.arange(n)):+.3f}, {n} days. Usual band {show(*np.quantile(draws, [.025, .975]))}, fairer {show(*np.quantile(draws, [tail, 1 - tail]))}")
print(f"leaving out each day: {show(f(np.arange(n)) - half, f(np.arange(n)) + half)}, one left out {show(out.min(), out.max())}")

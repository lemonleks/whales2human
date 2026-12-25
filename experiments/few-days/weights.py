"""Shared pace with days that weigh unequally, asked for by @abarsegov in review. Reads only tables of the project:

    cd experiments/adeon && python3 HERE/weights.py

"worth" is (sum of weights)^2 / sum of squared weights: as many equal days would carry as much. Needs numpy and scipy."""
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, ".")
import pace                                                     # noqa: E402

for name, file in (("test 1, Blake Escarpment", "ble"), ("test 2, other sites", "other"), ("test 3, other recorders", "third")):
    d = pace.read([f"pace-test-{file}.csv"])
    p = pace.pairs(d)
    z = pace.centred(d, p)
    s, usual, N, M = pace.score_of(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
    n, worth = len(N), M.sum() ** 2 / (M ** 2).sum()
    out = (N.sum() - N) / (M.sum() - M)                         # each day left out in turn
    half = np.sqrt((n - 1) / n * ((out - out.mean()) ** 2).sum()) * stats.t.ppf(.975, worth - 1)
    flips = np.random.default_rng(1).choice([-1, 1], (200_000, n)) @ N
    k = np.argsort(M)[:-2]                                      # without the two fullest days
    r = np.random.default_rng(0).integers(0, n - 2, (4000, n - 2))
    lo, hi = np.percentile(N[k][r].sum(1) / M[k][r].sum(1), [2.5, 97.5])
    print(f"{name}: {s:+.2f}, usual band {usual[0]:+.2f} to {usual[1]:+.2f}, {n} days worth {worth:.1f} equal ones, {(N > 0).sum()} above 0")
    print(f"    each day left out in turn, t with {worth - 1:.1f} degrees of freedom: {s - half:+.2f} to {s + half:+.2f}")
    print(f"    random signs for the days, two-sided p {(abs(flips) >= abs(N.sum()) - 1e-12).mean():.3f}")
    print(f"    without the two fullest days: {N[k].sum() / M[k].sum():+.2f}, usual band {lo:+.2f} to {hi:+.2f}")

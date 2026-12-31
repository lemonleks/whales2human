"""The reader of T-2560 without the damaged hydrophone at 250 m. Import it and vla.clicks reads three hydrophones.

A click must stand out at 175, 200 and 275 m. The delay at 250 m, which tracks.py expects, is two thirds of the one at 275 m."""
import sys
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gulf-pace"))
import vla


@njit(cache=True)
def sweep(e, noise, pk, delay, tol):
    m, g, n = len(pk), len(delay), len(e)
    best, score, lev = np.zeros(m, np.int64), np.zeros(m, np.float32), np.zeros((m, 4), np.float32)
    for q in range(m):
        p = pk[q]
        s = p // 9766
        if p < 1000 or p > n - 1000:
            continue
        for a in range(g):
            low, tot = 1e9, 0.0
            for c in (0, 3):
                k = p + int(round(delay[a, c]))
                v = e[k - tol:k + tol + 1, c].max() / noise[s, c]
                low = min(low, v)
                tot += np.log(v + 1e-9)
            z = np.log(low + 1e-9) + 0.3 * tot - 0.05 * (a % 9)
            if a == 0 or z > score[q]:
                score[q], best[q] = z, a
        for c in (0, 1, 3):
            k = p + int(round(delay[best[q], c]))
            lev[q, c] = e[k - tol:k + tol + 1, c].max() / noise[s, c]
        lev[q, 2] = max(lev[q, 0], lev[q, 1], lev[q, 3])        # never the weakest
    return best, score, lev


four = vla.clicks


def clicks(x, thr=6.0):
    vla.sweep = sweep
    d, noise = four(x, thr)
    if len(d):
        d[:, 2] = d[:, 3] * 2 / 3
    return d, noise

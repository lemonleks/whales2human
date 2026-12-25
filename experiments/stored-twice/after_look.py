"""CHOSEN AFTER THE SCORE. The size look of plan.md without its break-off: a row of 4 (or 8, or 12) files is looked up only if its own evidence is 1 a file or more."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search as S


def rare_all(v):
    x = np.array([y[1] for y in v], float)
    p, n = np.concatenate([np.full(50, np.nan), x, np.full(50, np.nan)]), len(x)
    w = np.lib.stride_tricks.sliding_window_view(p, 101)
    out = np.empty(n)
    for a in range(0, n, 20000):
        z = w[a:a + 20000]
        out[a:a + 20000] = -np.log10((np.abs(z - x[a:a + 20000, None]) <= S.TOL).sum(1) / (~np.isnan(z)).sum(1))
    return out


def look(d):
    d = S.streams(d)
    n = sum(map(len, d.values()))
    e = {k: rare_all(v) for k, v in d.items()}
    need = 2 * np.log10(n) + 3
    for first in (4, 8, 12):
        r = S.chains(d, 0, first, e, 4000)
        if r is not None:
            break
    else:
        return None, need, 0, [], 0, d
    good = []
    for x in r:
        i = x[2] + np.arange(x[0]), x[4] + x[5] * np.arange(x[0])
        ev = min(e[x[1]][i[0]].sum(), e[x[3]][i[1]].sum())
        if ev >= need and ev >= x[0]:
            good.append(x + (round(float(ev), 1),))
    far = [x for x in good if S.apart(x[6], x[7])]
    return first, need, float(np.mean(np.concatenate(list(e.values())) >= 1)), far, len(good) - len(far), d

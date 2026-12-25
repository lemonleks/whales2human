"""Recovery control: 12-click synthetic trains cut from real loud clicks of a tape, put back at a new delay.
inject.py <cha.wav> <chb.wav> <seed>... ; as in experiments/w01-watkins-gap/inject.py, for one channel pair."""
import sys; from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import separate as P
from collections import Counter
fs, xa = P.pcm(sys.argv[1]); _, xb = P.pcm(sys.argv[2]); n = min(len(xa), len(xb)); X = [np.asarray(x[:n], float) for x in (xa, xb)]
R = P.separate(*X, fs); r, t, amp = R['ref'], R['t'], R['amp']
own = [(amp[i], i, dd) for q, d in R['tracks'] if len(q) >= 5 for i, dd in zip(q, d)]
pre, post = int(.002 * fs), int(.006 * fs); W = []
for _, i, dd in sorted(own, reverse=True)[5:45]:
    p = [0, 0]; p[r] = int(round(t[i] * fs)); p[1 - r] = p[r] + int(round(dd * fs))
    if min(p) > pre and max(p) + post < n: W.append(([X[c][p[c] - pre:p[c] + post] * np.hanning(pre + post) for c in (0, 1)], dd))
tot = Counter()
for seed in map(int, sys.argv[3:]):
    g = np.random.default_rng(seed); Y = [x.copy() for x in X]; T = []
    for s in np.arange(3, n / fs - 5, 6.0):
        s += g.uniform(0, 2); w, d0 = W[g.integers(len(W))]; dd = np.clip(d0 + g.uniform(-.015, .015), -.055, .055)
        pace = g.uniform(.032, .058); ts = s + np.concatenate([[0], np.cumsum(np.maximum(.016, pace * (1 + .05 * g.standard_normal(11))))]); a = np.exp(g.uniform(np.log(.25), 0))
        for u in ts:
            for c in (0, 1):
                p0 = int(round((u + (dd if c != r else 0)) * fs)) - pre
                if 0 <= p0 and p0 + pre + post < n: Y[c][p0:p0 + pre + post] += a * w[c]
        T.append((ts, a))
    R2 = P.separate(*Y, fs, r); t2 = R2['t']
    TR = [t2[q] for _, q, _ in P.trains(t2, R2['tracks'])]; st = np.array([x[0] for x in TR]); en = np.array([x[-1] for x in TR])
    for ts, a in T:
        k = 'loud' if a >= .5 else 'quiet'; tot[k, 'n'] += 1
        tot[k, 'det'] += all(np.min(np.abs(t2 - u)) <= .006 for u in ts)
        best = (0, None)
        for m in np.flatnonzero((st < ts[-1] + .01) & (en > ts[0] - .01)):
            x = TR[m]; e = np.array([x[np.argmin(np.abs(x - u))] - u for u in ts]); off = np.median(e[np.abs(e) < .006]) if np.any(np.abs(e) < .006) else 9
            got = int(np.sum(np.abs(e - off) <= .0015))
            if got > best[0]: best = (got, x)
        got, x = best; tot[k, 'got10'] += got >= 10
        if got == 12: tot[k, 'all12'] += 1
        if got == 12 and len(x) == 12: tot[k, 'exact'] += 1; tot[k, 'elig'] += P.w01_opening(list(np.diff(x[:9])))
        elif got == 12 and abs(x[0] - ts[0]) < .007: tot[k, 'start ok, extra after'] += 1
for k in ('loud', 'quiet'): print(k, {m: int(tot[k, m]) for m in ('n', 'det', 'got10', 'all12', 'exact', 'start ok, extra after', 'elig')})

#!/usr/bin/env python3
"""Third look, after the review: is the review's correction right? Uses the author's scoring (quiet.py), not the reviewer's.   python3 -I recheck.py TABLES

All of it was chosen after the score. A pretended visit is a real pilot whale visit moved by 1, 2 or 3 days either way. It is 'free' if no
real pilot whale clicks fall between 75 min before its start and 75 min after its end. The comparison times of the plan are always free.
"""
import importlib.util, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location('quiet', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quiet.py')); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
D = A.load(sys.argv[1]); S = np.r_[0, np.cumsum(D['p'] > 0)]; N = len(D['p']); s, l = A.pick(D, 'p'); rng = np.random.default_rng(12)


def some(lo, hi): lo, hi = (np.clip(x, 0, N).astype(int) for x in (lo, hi)); return S[hi] - S[lo] > 0


def ranges(parts):
    """missing share of each group and the difference of the first two; whole weeks drawn again together, stretched by 1.25 as in the plan"""
    g = np.zeros((160, 2 * len(parts)))
    for j, t in enumerate(parts):
        for c in (0, 1): np.add.at(g[:, 2 * j + c], t[:, 0].astype(int), t[:, 3 + c])
    g = g[g.sum(1) > 0]
    f = lambda z: np.array([1 - z[..., 2 * j] / z[..., 2 * j + 1] for j in range(len(parts))]); m = f(g.sum(0)); z = f(rng.multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g)
    if len(parts) > 1: m = np.r_[m, m[0] - m[1]]; z = np.vstack([z, z[0] - z[1]])
    return m, np.percentile(m[:, None] + A.WIDE * (z - m[:, None]), [2.5, 97.5], axis=1)


def show(names, parts):
    m, r = ranges(parts)
    for i, n in enumerate(names + ['first minus second'] * (len(parts) > 1)): print(f'    {n:62s} {m[i]:+.3f} ({r[0, i]:+.3f} to {r[1, i]:+.3f})' + (f' {len(parts[i])} visits' if i < len(parts) else ''), flush=True)


real = A.table(D, 'p')[0]; T = []
for h in (-3, -2, -1, 1, 2, 3):
    a, b = s + 288 * h, l + 288 * h; k = (a > 60) & (b < N - 60); T.append(A.table(D, 'p', (a[k], b[k]))[0])
T = np.concatenate(T); a, b = T[:, 5], T[:, 5] + T[:, 6]                # first piece, and one past the last
free = ~some(a - A.GAP, b + A.GAP)
print('1. Pretended visits, split by whether real pilot whales are there')
for d, n in ((1, 'after'), (-1, 'before (mirror)')):
    q = T[:, 1] == d; show([f'{n}: real visits', f'{n}: pretended, free', f'{n}: pretended, not free', f'{n}: pretended, all'], [real[real[:, 1] == d], T[q & free], T[q & ~free], T[q]])
print('2. Pretended visits: real clicks only in the 90 min before the scored hour, or only in the 90 min after it (clock time, in both rows)')
H = []
for d, n in ((1, 'scored hour after the visit'), (-1, 'scored hour before the visit (mirror)')):
    q = T[:, 1] == d; x = np.where(d > 0, b + A.W0, a - A.W1); y = x + A.W1 - A.W0; e, i, f = some(x - 18, x), some(x, y), some(y, y + 18)
    show([f'{n}: clicks only earlier', f'{n}: clicks only later', f'{n}: none in either'], [T[q & e & ~i & ~f], T[q & ~e & ~i & f], T[q & ~e & ~i & ~f]]); H += [T[q & e & ~i & ~f], T[q & ~e & ~i & f]]
g = np.zeros((160, 8))
for j, t in enumerate(H):
    for c in (0, 1): np.add.at(g[:, 2 * j + c], t[:, 0].astype(int), t[:, 3 + c])
f = lambda z: ((z[..., 2] / z[..., 3] - z[..., 0] / z[..., 1]) + (z[..., 6] / z[..., 7] - z[..., 4] / z[..., 5])) / 2; g = g[g.sum(1) > 0]; m = f(g.sum(0)); z = f(rng.multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g); r = np.percentile(m + A.WIDE * (z - m), [2.5, 97.5])
print(f'    {"mean of the two: only earlier minus only later":62s} {m:+.3f} ({r[0]:+.3f} to {r[1]:+.3f}). A reaction to a visit that is over would make this positive')
print('3. By deployment: visits, after, before; dolphins not matched')
Q = A.table(D, 'd')[0]; L = lambda t: 1 - t[:, 3].sum() / t[:, 4].sum()
for x in range(1, 6): print(f'    {x}: ' + ' | '.join(f'{len(t)} visits {L(t):+.3f}' for t in (P[(P[:, 2] == x) & (P[:, 1] == d)] for P in (real, Q) for d in (1, -1))))

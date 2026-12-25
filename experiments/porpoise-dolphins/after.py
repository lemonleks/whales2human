#!/usr/bin/env python3
"""Checks chosen after the score of T-2822. Uses visitors.py.

  python3 -I after.py DATA RULES
"""
import os, runpy, sys
import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visitors.py'))
M, S = g['rules'](sys.argv[2]), g['load'](sys.argv[1]); N, runs, real, keep, RULES, run, curve, missing, line = (g[k] for k in 'N runs real keep RULES run curve missing line'.split()); seed = lambda: np.random.default_rng(1)


def full(name, Q): return keep(real(Q, RULES[name][3]), name, M)


print('1. Dolphin clicks taken for porpoises just before a visit? Only visits with porpoises heard more than 15 minutes before the first dolphin click')
for name in RULES: V = {l: np.array([v for v in full(name, S)[l] if S[l]['p'][max(v[0] - 24, 0):v[0] - 3].any()], int).reshape(-1, 3) for l in S}; print('  ' + line(name, run(M, name, S, V, seed())))
print('   the same, porpoise pieces that touch dolphins (15 min either side) struck out of the table')
Q = {l: dict(q, p=q['p'] & ~(np.convolve(q['d'], np.ones(7), 'same') > 0)) for l, q in S.items()}
for name in RULES: print('  ' + line(name, run(M, name, Q, None if name in ('T-2672', 'T-2757') else full(name, S), seed())))

print('2. The mirror hour by hour. T-2752, missing after the last click and, with time turned round, before the first')
m = M['arrivals']; D = {l: dict(c=np.where(q['rec'], q['p'] * 1., np.nan), dep=g['dep'](q) * (1 + (np.arange(N) > N // 2)), v={'x': q['d'] * 1.}) for l, q in S.items()}; m.SITES = {'x': list(S)}
for x, y in ((0, 12), (12, 24), (24, 36)): R = m.table(D, 'x', x=x, y=y)[0]; v = m.verdict(R, seed()); print(f'  {x * 5} to {y * 5} min: after {v[1]:+.3f} ({v[2]:+.3f} to {v[3]:+.3f}, {int((R[:, 2] == 1).sum())} visits), mirror {v[4]:+.3f} ({int((R[:, 2] == -1).sum())} visits)')

print('3. Visits without porpoises before: do fewer come?')
R = m.table(D, 'x', start='without')[0]; v = m.verdict(R, seed()); print(f'  T-2752: {int((R[:, 2] == 1).sum())} visits, missing {v[1]:+.3f} ({v[2]:+.3f} to {v[3]:+.3f}); mirror {v[4]:+.3f}')

print('4. Own curve: the last hour before against the same three hours a day away, and the last hour against the two before it')
T = curve(S); key = np.unique(T[:, 0], return_inverse=True)[1]; G = np.zeros((key.max() + 1, T.shape[1] - 3)); np.add.at(G, key, np.nan_to_num(T[:, 3:])); W = seed().multinomial(len(G), np.full(len(G), 1 / len(G)), 4000) @ G
f = lambda z, c: 1 - z[..., [2 * i for i in c]].sum(-1) / z[..., [2 * i + 1 for i in c]].sum(-1)
for n, a, b in (('-1 to 0 h minus a day away', (4,), (9, 10)), ('-1 to 0 h minus -3 to -1 h', (4,), (2, 3)), ('+1 h minus the last hour before', (5,), (4,)), ('2 h after minus 3 h before', (5, 6), (2, 3, 4))): x = f(G.sum(0), a) - f(G.sum(0), b); r = np.percentile(f(W, a) - f(W, b), [2.5, 97.5]); print(f'  {n}: {x:+.3f} ({r[0]:+.3f} to {r[1]:+.3f})')

print('5. Own curve, 10 minutes at a time in the last hour and the first')
B = [(f'{a * 5:+d} to {(a + 2) * 5:+d} min', a, a + 2) for a in list(range(-24, 0, 2)) + list(range(0, 12, 2))]; T = curve(S, blocks=B); o = np.nansum(T[:, 3:3 + 2 * len(B)], 0); print('  ' + '; '.join(f'{b[0]} {1 - o[2 * i] / o[2 * i + 1]:+.2f}' for i, b in enumerate(B)))

print('6. Single dolphin pieces against longer visits, own curve, 2 h after')
for n, k in (('one piece', lambda v: v[:, 2] == 1), ('2 to 5 pieces', lambda v: (v[:, 2] > 1) & (v[:, 2] < 6)), ('6 pieces or more', lambda v: v[:, 2] >= 6)): x, r = missing(curve(S, {l: v[k(v)] for l, v in real(S, 36).items()}), seed()); print(f'  {n}: 1 h before {x[4]:+.3f} ({r[0, 4]:+.3f} to {r[1, 4]:+.3f}), 3 h before {x[-4]:+.3f} ({r[0, -4]:+.3f} to {r[1, -4]:+.3f}), 2 h after {x[-2]:+.3f} ({r[0, -2]:+.3f} to {r[1, -2]:+.3f})')

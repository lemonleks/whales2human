#!/usr/bin/env python3
"""Second count, written from the text of plan.md with plain loops and without quiet.py. Needs numpy.   python3 -I check.py TABLES"""
import csv, sys
import numpy as np


def read(name):
    with open(f'{sys.argv[1]}/{name}_5minBin.csv') as f: return np.array([float(r['HAT'] or 'nan') for r in csv.DictReader(f)])


def total(x): return np.concatenate([[0], np.cumsum(x)])


whale, pilot, dolphin = read('Cuvier'), read('ShortFinnedPilotWhale'), read('ShortBeakedCommonDolphin'); risso = np.nan_to_num(read('RissoGg1')) + np.nan_to_num(read('RissoGg2'))
known = ~np.isnan(whale); heard = known & (np.nan_to_num(whale) > 0); P, C = np.nan_to_num(pilot) > 0, np.nan_to_num(dolphin) > 0; clean = known & ~P & ~C & ~(risso > 0); N = len(whale)
part = np.zeros(N, int); k = 0; gap = 99
for i in range(N):
    if known[i]:
        if gap >= 12: k += 1
        gap = 0; part[i] = k
    else: gap += 1
swap = (np.datetime64('2018-12-14T14:40') - np.datetime64('2016-05-01T00:00')) // np.timedelta64(5, 'm')
part[(np.arange(N) >= swap) & (part > 0)] += 1


def run(kind, near, turn):
    """one direction of time; turn = True looks backwards"""
    f = (lambda x: x[::-1]) if turn else (lambda x: x)
    K, H, U, V, B, pt = total(f(known)), total(f(heard)), total(f(clean)), total(f(clean & heard)), total(f(near)), f(part)
    other = total(f(P)); t = np.flatnonzero(f(kind)); groups = np.split(t, np.flatnonzero(np.diff(t) > 15) + 1)

    def klass(a):
        out = []
        for x, y in ((a - 12, a), (a - 24, a - 12)):
            if x < 0 or K[y] - K[x] < 9: return None
            v = (H[y] - H[x]) / (K[y] - K[x]); out.append(0 if v == 0 else 1 if v <= .5 else 2)
        return tuple(out)

    def after(last):
        x, y = last + 4, last + 16
        return (V[y] - V[x]) / (U[y] - U[x]) if y <= N and U[y] - U[x] >= 6 else None

    memo = {}; used = n = 0; O = E = 0.
    for g in groups:
        a, b = g[0], g[-1]
        if len(g) < 2 or b - a >= 72 or (kind is C and other[min(b + 16, N)] - other[max(a - 15, 0)]): continue
        used += 1; s, o = klass(a), after(b)
        if s is None or o is None or s == (0, 0): continue
        both, one = {}, {}
        for j in range(-30, 31):
            if abs(j) < 2: continue
            for m in range(-24, 25, 2):
                i = a + 288 * j + m; e = i + b - a
                if i < 24 or e + 16 >= N: continue
                if pt[i - 15] != pt[e + 15] or pt[i] != pt[a] or pt[i - 15] == 0 or B[e + 16] - B[i - 15]: continue
                if i not in memo: memo[i] = klass(i)
                q = memo[i]; z = after(e)
                if q is None or q == (0, 0) or z is None: continue
                if q == s: both.setdefault(j, []).append(z)
                if q[0] == s[0]: one.setdefault(j, []).append(z)
        pool = both if len(both) >= 5 else one if len(one) >= 5 else None
        if pool: x = [v for w in pool.values() for v in w]; O += o; E += sum(x) / len(x); n += 1
    return used, n, 1 - O / E


for name, kind, near in (('pilot whales', P, P), ('common dolphins', C, P | C)):
    for turn in (False, True): print(name, 'before' if turn else 'after', 'visits %d, scored %d, missing %+.3f (dolphins: not weighted)' % run(kind, near, turn), flush=True)
A = np.zeros(4); t = np.flatnonzero(P)       # change at the visit, all pilot whale visits, usual = same clock time 2 to 30 days away
for g in np.split(t, np.flatnonzero(np.diff(t) > 15) + 1):
    if len(g) < 2 or g[-1] - g[0] >= 72: continue
    for c, x in ((0, g[-1] + 4), (2, g[0] - 15)):
        r = [i for i in range(x, x + 12) if 0 <= i < N and clean[i]]; u = []
        for j in range(-30, 31):
            y = x + 288 * j
            if abs(j) >= 2 and 0 <= y < N and part[y] == part[g[0]]: u += [i for i in range(y, min(y + 12, N)) if clean[i]]
        if r and u: A[c] += heard[r].sum(); A[c + 1] += len(r) * heard[u].mean()
print('change at the visit, pilot whales: heard %d, usual %.0f after; heard %d, usual %.0f before; missing %+.3f' % (*A, 1 - A[0] / A[1] / (A[2] / A[3])))

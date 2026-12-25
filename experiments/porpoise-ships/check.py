#!/usr/bin/env python3
"""Independent check of T-2794 by a reviewing agent. Written from the text of plan.md. No code of porpoises.py, after.py or the two rule programs is used. Needs numpy.

  python3 -I check.py DATA        DATA holds the files of Zenodo 5107505 named in inputs.sha256

Part 1 recomputes the planned scores: both rules and the curve. Part 2 asks what the page leaves out.
Details the plan does not give, read in ships.py: the T-2706 classes (thirds of the last hour, none/below/above the median for the one before,
each recorder on its own after the cut at 95%), and comparison hours 2 to 30 days off without a ship or piling within 2 hours.
"""
import csv, datetime as dt, os, sys
from collections import defaultdict
import numpy as np

F = sys.argv[1]; PRE = 'Benhemma-Le_Gall_2021_MMMP_'; NB = 4000
rd = lambda n: csv.DictReader(open(os.path.join(F, PRE + n), encoding='latin-1'), delimiter='\t')
DAYS = [k for k in range(-30, 31) if abs(k) >= 2]
OFF = np.array([24 * k + j for k in DAYS for j in (-1, 0, 1)])


class Set:
    """hours x recorders tables for some years"""
    def __init__(self, years):
        t0 = dt.datetime(int(years[0]), 1, 1); n = int((dt.datetime(int(years[-1]) + 1, 1, 1) - t0).total_seconds() // 3600); self.n, self.t0 = n, t0
        hh = lambda s: int((dt.datetime.strptime(s, '%d/%m/%Y %H:%M') - t0).total_seconds() // 3600)
        boat, mins, near, mean, por, dep = ({} for _ in range(6)); pile = np.zeros(n, bool); has = defaultdict(set)
        for y in years:
            o = (dt.datetime(int(y), 1, 1) - t0).days * 24
            for r in rd(f'Hourly_summary_Buffer_5km_POD_location_{y}.txt'):
                if r['n_boat'] in ('0', 'NA'): continue
                s, h = r['Location.ID'], o + 24 * (int(r['julday']) - 1) + int(r['hour']) - 1; has[y].add(s)
                if h >= n: continue
                for d, v, fill in ((boat, int(r['n_boat']), 0), (mins, float(r['duration_min']), 0.)):
                    x = d.setdefault(s, np.full(n, fill)); x[h] = max(x[h], v)
                x = near.setdefault(s, np.full(n, np.inf)); x[h] = min(x[h], float(r['min_dist'])); mean.setdefault(s, np.full(n, np.nan))[h] = float(r['mean_dist'])
            for r in rd(f'DPM_per_hour_{y}.txt'):
                s = r['Location.ID']
                if s not in has[y] or not r['Date'] or r['tot_min'] != '60': continue
                h, d = hh(r['Date']), int(r['Deployment.no']); p = por.setdefault(s, np.full(n, np.nan)); g = dep.setdefault(s, np.full(n, 10 ** 9))
                if d < g[h]: p[h], g[h] = float(r['porposmin']), d
            for f in {'2017': ['Piling_summary_by_piling_bout_2017.txt'], '2019': ['Piling_summary_by_piling_bout_2019-20.txt']}.get(y, []):
                for r in rd(f):
                    a, b = r.get('start_time') or r.get('sttime'), r.get('end_time') or r.get('endtime')
                    if a not in (None, '', 'NA') and b not in (None, '', 'NA'): pile[max(0, hh(a)):hh(b) + 1] = True
        anyship = np.zeros(n, bool)
        for x in boat.values(): anyship |= x > 0
        k = np.flatnonzero(anyship); lost = np.zeros(n, bool); lost[:k[0]] = lost[k[-1] + 1:] = True
        for a, b in zip(k, k[1:]):
            if b - a > 24: lost[a + 1:b] = True
        for s, p in por.items():
            for d in np.unique(dep[s][dep[s] < 10 ** 9]):
                z = dep[s] == d
                if not (boat[s][z] > 0).any(): p[z] = np.nan
            p[lost] = np.nan
        self.S = [s for s in por if not np.isnan(por[s]).all()]; self.por, self.boat, self.mins, self.near, self.mean, self.pile = por, boat, mins, near, mean, pile
        self.week = (np.arange(n) + int((t0 - dt.datetime(1970, 1, 1)).total_seconds() // 3600)) // 168


def lag(x, j, fill):
    y = np.full(len(x), fill, dtype=float if x.dtype.kind == 'f' else x.dtype)
    if j >= 0: y[:len(x) - j] = x[j:]
    else: y[-j:] = x[:j]
    return y


def around(x, a, b): return np.any([lag(x, j, False) for j in range(a, b + 1)], 0)


def classes(p, c3, c2, d):
    """0 none in the last hour; else 3 x third of the last hour + none, below, above the median in the hour before it; -1 not recorded"""
    a, b = lag(p, -d, np.nan), lag(p, -2 * d, np.nan); bad = np.isnan(a) | np.isnan(b); a, b = np.nan_to_num(a), np.nan_to_num(b)
    st = 3 * (1 + (a > c3[0]).astype(int) + (a > c3[1])) + np.where(b <= 0, 0, 1 + (b > c2)); st[a <= 0] = 0; st[bad] = -1; return st


def match(r, st, free, n):
    i = r + OFF; i = i[(i >= 0) & (i < n)]; i = i[free[i]]
    for div in (1, 3):
        j = i[st[i] // div == st[r] // div]
        if len({int(x) for x in (j - r + 12) // 24}) >= 5: return j


def cuts(p): z = p[p > 0]; return np.percentile(z, [100 / 3, 200 / 3]), np.percentile(z, 50)


def rng_of(T, seed=11, n=NB):
    """T: rows week, heard, expected. Whole weeks drawn again"""
    w = T[:, 0].astype(int); u, k = np.unique(w, return_inverse=True); g = np.zeros((len(u), 2)); np.add.at(g, k, T[:, 1:3]); x = np.random.default_rng(seed).multinomial(len(u), np.full(len(u), 1 / len(u)), n) @ g; return np.nanpercentile(1 - x[:, 0] / x[:, 1], [2.5, 97.5])


def line(name, T): T = np.array(T, float); lo, hi = rng_of(T); print(f'  {name}: {len(T)}, weeks {len(np.unique(T[:, 0]))}, heard {T[:, 1].sum():.0f}, expected {T[:, 2].sum():.0f}, missing {1 - T[:, 1].sum() / T[:, 2].sum():+.3f} ({lo:+.3f} to {hi:+.3f})'); return T


def rule2757(D):
    allp = np.concatenate([D.por[s] for s in D.S]); c3, c2 = cuts(allp[~np.isnan(allp)]); A, Q, M, hours, info = [], [], [], [], []
    for s in D.S:
        p, b = D.por[s], D.boat[s] > 0; full = ~around(np.isnan(p), -4, 4); full[:4] = full[-4:] = False; free = full & ~around(b | D.pile, -4, 4); st = {d: classes(p, c3, c2, d) for d in (1, -1)}
        for r in np.flatnonzero(full & b & ~around(b, -4, -1) & ~around(D.pile, -4, 4)):
            if st[1][r] > 0:
                j = match(r, st[1], free, D.n)
                if j is not None:
                    o = p[r + 1:r + 5]; e = np.array([p[j + x].mean() for x in range(1, 5)]); A.append((D.week[r], o.sum(), e.sum())); info.append((D.near[s][r], D.near[s][r:r + 5].min(), (o > 0).sum(), np.mean([(p[j + x] > 0).mean() for x in range(1, 5)]) * 4, r))
                    hours += [(D.week[r], o[x], e[x], D.mins[s][r + 1 + x], D.mean[s][r + 1 + x]) for x in range(4)]; q = ~b[r + 1:r + 5]
                    if q.any(): Q.append((D.week[r], o[q].sum(), e[q].sum()))
            if st[-1][r] > 0:
                j = match(r, st[-1], free, D.n)
                if j is not None: M.append((D.week[r], p[r - 4:r].sum(), sum(p[j - x].mean() for x in range(1, 5))))
    return [np.array(x, float) for x in (A, Q, M, hours, info)]


def rule2706(D):
    T, M = [], []
    for s in D.S:
        p, k = D.por[s], (D.boat[s] > 0) | D.pile
        if not np.nansum(p) > 0: continue
        p = np.minimum(p, np.nanpercentile(p[p > 0], 95)); c3, c2 = cuts(p[~np.isnan(p)]); free = ~around(k, -2, 2); others = around(k, -2, -1) | around(k, 1, 2)
        for d, out in ((1, T), (-1, M)):
            st = classes(p, c3, c2, d); y = lag(p, d, np.nan); ok = free & (st >= 0) & ~np.isnan(y)
            for r in np.flatnonzero((D.boat[s] == 1) & ~D.pile & ~others):
                if st[r] <= 0 or np.isnan(y[r]): continue
                j = match(r, st, ok, D.n)
                if j is not None: out.append((D.week[r], y[r], y[j].mean()))
    return np.array(T, float), np.array(M, float)


def curve(D):
    allp = np.concatenate([D.por[s] for s in D.S]); c3, c2 = cuts(allp[~np.isnan(allp)]); B = [(1, 1), (2, 2), (3, 3), (4, 6), (7, 12)]; out = [[] for _ in range(6)]; n = 0
    for s in D.S:
        p, b = D.por[s], D.boat[s] > 0; bad = b | D.pile | np.isnan(p); c = np.r_[0, np.cumsum(bad)]; st = classes(p, c3, c2, 1); k = np.flatnonzero(b); gone = D.pile | np.isnan(p); g = np.r_[0, np.cumsum(gone)]; cut = np.flatnonzero(np.diff(k) > 4)
        for a, z in zip(k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]]):
            if z - a >= 12 or a < 4 or z + 13 > D.n or g[z + 1] - g[a - 4] or st[a] <= 0: continue
            L = z - a; i0 = a + OFF; i0 = i0[(i0 >= 4) & (i0 + L + 13 <= D.n)]; any_ = False
            for q, (x, y) in enumerate([(0, L)] + [(L + x, L + y) for x, y in B]):
                if q and c[a + y + 1] - c[z + 1]: break
                i = i0[c[i0 + y + 1] - c[i0 - 4] == 0]; j = None
                for div in (1, 3):
                    m = i[st[i] // div == st[a] // div]
                    if len({int(v) for v in (m - a + 12) // 24}) >= 5: j = m; break
                if j is not None: any_ = True; out[q].append((D.week[a], p[a + x:a + y + 1].sum(), sum(p[j + v].mean() for v in range(x, y + 1))))
            n += any_
    print(f'  visits {n}'); [line(nm, T) for nm, T in zip(('ship there', '+1', '+2', '+3', '+4 to +6', '+7 to +12'), out)]


BIN = [0, 30, 75, 150, 300, 1e9]


def all_hours(D, far1=False):
    """hours with ships against hours without, same recorder, week and 4-hour part of the day, no piling within 24 h: missing share of HOURS with porpoises and of porpoise MINUTES. far1: without hours with a ship under 1 km, as the authors did"""
    pil = around(D.pile, -24, 24); cell = D.week * 6 + np.arange(D.n) % 24 // 4; cell = cell - cell.min(); K = cell.max() + 1; R = {}
    for w, (lo, hi) in enumerate(((0, 3), (3, 5.01))):
        for q in range(5):
            g = np.zeros(5)
            for s in D.S:
                p = D.por[s]; ok = ~np.isnan(p) & ~pil; base = ok & (D.boat[s] == 0); on = ok & (D.mins[s] > BIN[q]) & (D.mins[s] <= BIN[q + 1]) & (D.mean[s] >= lo) & (D.mean[s] < hi)
                if far1: on &= D.near[s] >= 1
                nb = np.bincount(cell[base], minlength=K); no = np.bincount(cell[on], minlength=K); u = nb > 0; g[4] += no[u].sum()
                for i, v in enumerate(((p > 0) * 1., np.nan_to_num(p))): g[2 * i] += np.bincount(cell[on], v[on], K)[u].sum(); g[2 * i + 1] += (no[u] * np.bincount(cell[base], v[base], K)[u] / nb[u]).sum()
            R[w, q] = (1 - g[0] / g[1] if g[1] else np.nan, 1 - g[2] / g[3] if g[3] else np.nan, int(g[4]))
    return R


keep = {}
for years in (['2017'], ['2018', '2019'], ['2017', '2018', '2019']):
    D = Set(years); name = '+'.join(years); print(f'== {name}: recorders {len(D.S)}\n1. PLANNED, recomputed'); A, Q, M, H, I = rule2757(D); keep[name] = A
    line('T-2757, +1 to +4', A); line('T-2757, quiet hours', Q); line('T-2757, mirror', M); T, m = rule2706(D); line('T-2706, hour after', T); line('T-2706, mirror', m); print('  curve'); curve(D)
    print('2. What the page leaves out'); print('  by the nearest ship in the first hour, and never nearer than 3 km up to +4')
    for nm, z in (('under 3 km', I[:, 0] < 3), ('3 to 5 km', I[:, 0] >= 3), ('never nearer than 3 km', I[:, 1] >= 3)): line('  ' + nm, A[z])
    on = H[:, 3] > 0; line('hours +1 to +4 with a ship there', H[on][:, :3]); line('hours +1 to +4 without', H[~on][:, :3]); print(f'  share of the expected minutes that lies in hours with a ship: {H[on, 2].sum() / H[:, 2].sum():.2f}')
    print(f'  same arrivals: missing HOURS with porpoises {1 - I[:, 2].sum() / I[:, 3].sum():+.3f}, missing porpoise MINUTES {1 - A[:, 1].sum() / A[:, 2].sum():+.3f}')
    w = [(1 - A[A[:, 0] != k, 1].sum() / A[A[:, 0] != k, 2].sum()) for k in np.unique(A[:, 0])]; e = np.sort([A[A[:, 0] == k, 2].sum() for k in np.unique(A[:, 0])])[::-1]; print(f'  without any one week {min(w):+.3f} to {max(w):+.3f}; the 7 weeks with most expected minutes hold {e[:7].sum() / e.sum():.2f} of them')
    for far1 in (False, True):
        R = all_hours(D, far1); print('  all hours' + (', without hours with a ship under 1 km as in the paper' if far1 else '') + ': missing hours with porpoises / missing porpoise minutes / number of hours')
        for wd, nm in enumerate(('within 3 km', '3 to 5 km')): print(f'    {nm}: ' + '; '.join(f'{BIN[q]:.0f} to {"more" if q == 4 else BIN[q + 1]} min {R[wd, q][0]:+.2f} / {R[wd, q][1]:+.2f} / {R[wd, q][2]}' for q in range(5)))
        pred = np.zeros((len(H), 2))
        for i in np.flatnonzero(on): q = int(np.searchsorted(BIN, H[i, 3], 'left')) - 1; pred[i] = R[int(H[i, 4] >= 3), q][:2]
        print(f'    these losses put on the ship hours of the scored arrivals (nothing lost once the ship is gone): missing over +1 to +4, by the hours line {(pred[:, 0] * H[:, 2]).sum() / H[:, 2].sum():+.3f}, by the minutes line {(pred[:, 1] * H[:, 2]).sum() / H[:, 2].sum():+.3f}')
print('== Expected loss from the paper, .37 to .02 at 9.8 ship minutes per square km, 2 km: one ship for the whole hour, missing hours with porpoises, by the shape of the line between')
x = 60 / (np.pi * 25)
for nm, f, g in (('logit (the page)', lambda p: np.log(p / (1 - p)), lambda e: 1 / (1 + np.exp(-e))), ('cloglog (a link the paper names)', lambda p: np.log(-np.log(1 - p)), lambda e: 1 - np.exp(-np.exp(e)))): print(f'  {nm}: {1 - g(f(.37) + (f(.02) - f(.37)) * x / 9.8) / .37:+.3f}')

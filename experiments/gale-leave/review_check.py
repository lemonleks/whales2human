"""Reviewer's own count for T-2774, written from plan.md without reading gale.py.
Use: python3 -I review_check.py TABLES WIND"""
import csv, json, sys
from pathlib import Path
import numpy as np
T, W = Path(sys.argv[1]), Path(sys.argv[2])
REC = ['HZ', 'OC', 'NC', 'BC', 'WC', 'NFC', 'HAT']
DOL = ['ShortBeakedCommonDolphin', 'RissoGg1', 'RissoGg2', 'ShortFinnedPilotWhale']
BEA = ['Cuvier', 'Gervais', 'Sowerby', 'True']

def table(name):
    rows = list(csv.reader(open(T / f'{name}_5minBin.csv', newline='')))
    col = [next(i for i, h in enumerate(rows[0]) if h.split('_')[-1] == r) for r in REC]
    return [r[0] for r in rows[1:]], np.array([[float(r[c]) if r[c].strip() not in ('', 'NaN', 'nan') else np.nan for c in col] for r in rows[1:]], np.float32).T

stamp, sperm = table('SpermWhale')
ok, dol = np.isfinite(sperm), np.zeros(sperm.shape, bool)
for n in DOL + BEA:
    s, x = table(n)
    assert s == stamp
    ok &= np.isfinite(x)
    if n in DOL: dol |= np.nan_to_num(x) > 0
near = dol.copy(); near[:, 1:] |= dol[:, :-1]; near[:, :-1] |= dol[:, 1:]
use = ok & ~near
H = sperm.shape[1] // 12
hour = lambda a: a[:, :H * 12].reshape(7, H, 12).sum(2).astype(np.int64)
n, k = hour(use), hour(use & (sperm > 0))
wind = np.zeros((7, H))
for i, r in enumerate(REC):
    j = json.load(open(W / f'{r}.json'))['hourly']
    t0 = j['time'].index('2016-05-01T00:00')
    wind[i] = np.array(j['wind_speed_10m'], float)[t0:t0 + H]
print('pieces', sperm.shape[1], 'first', stamp[0], 'last', stamp[-1], 'missing wind', int(np.isnan(wind).sum()))

def layout(limit):
    """gales; calm hours; hours since the last / to the next gale; class of wind"""
    gales, calm = [], wind < 10
    since, to = np.full((7, H), 10**6), np.full((7, H), 10**6)
    for r in range(7):
        g = []
        for h in np.flatnonzero(wind[r] >= limit):
            if g and h - g[-1][1] <= 24: g[-1][1] = h
            else: g.append([h, h])
        for a, b in g: calm[r, a:b + 1] = False
        for q, (a, b) in enumerate(g):
            end = g[q + 1][0] if q + 1 < len(g) else H
            since[r, b + 1:end] = np.arange(1, end - b)
            beg = g[q - 1][1] + 1 if q else 0
            to[r, beg:a] = np.arange(a - beg, 0, -1)
        gales += [(r, a, b) for a, b in g]
    return gales, calm, since, to, np.digitize(wind, [5, 7.5])

def usual(n, k, calm, base, cls):
    """expected number of whale pieces in every calm hour, NaN where under 144 pieces"""
    e = np.full((7, H), np.nan)
    lo, hi = np.maximum(np.arange(H) - 720, 0), np.minimum(np.arange(H) + 721, H)
    for r in range(7):
        for c in range(3):
            m = base[r] & (cls[r] == c)
            cn = np.r_[0, np.cumsum(n[r] * m)]; ck = np.r_[0, np.cumsum(k[r] * m)]
            N, K = cn[hi] - cn[lo], ck[hi] - ck[lo]
            z = calm[r] & (cls[r] == c) & (N >= 144)
            e[r, z] = n[r, z] * K[z] / N[z]
    return e

def score(n, k, lay, first=1, last=72, need=72):
    gales, calm, since, to, cls = lay
    e = usual(n, k, calm, calm & (since > 72), cls)
    good = np.isfinite(e); out = []
    for r, a, b in gales:
        z = np.zeros(H, bool); z[b + 1:b + 73] = True
        z &= good[r] & (since[r] == np.arange(H) - b)
        if n[r, z].sum() < need: continue
        y = z & (since[r] >= first) & (since[r] <= last)
        out.append((r, a, b, n[r, y].sum(), k[r, y].sum(), e[r, y].sum()))
    return np.array(out)

loss = lambda o: 1 - o[:, 4].sum() / o[:, 5].sum()
steps = [s * d for d in range(14, 61) for s in (1, -1)] + [y + d for y in (365, 730) for d in range(-60, 61)]
rng = np.random.default_rng(1)
for limit in (15, 17.2):
    lay = layout(limit); o = score(n, k, lay)
    st = np.array(sorted({g[1] for g in lay[0]}))
    ev = {}; q = 0
    for i, s in enumerate(st):
        if i and s - st[i - 1] > 48: q += 1
        ev[s] = q
    E = np.array([ev[int(a)] for a in o[:, 1]]); ids = np.unique(E)
    print(f'\n{limit} m/s: gales {len(lay[0])} scored {len(o)} events {q + 1} with scored {len(ids)}')
    print(f'after: pieces {int(o[:, 3].sum())} heard {int(o[:, 4].sum())} usual {o[:, 5].sum():.1f} loss {loss(o):+.4f}')
    A = np.array([[o[E == i, 4].sum(), o[E == i, 5].sum()] for i in ids])
    B = [1 - np.divide(*A[rng.integers(0, len(A), len(A))].sum(0)) for _ in range(2000)]
    M = np.array([loss(score(np.roll(n, d * 24, 1), np.roll(k, d * 24, 1), lay)) for d in steps])
    lo, hi = np.percentile(B, [2.5, 97.5]); s = M.std()
    print(f'events range {lo:+.3f} {hi:+.3f}; moved {len(M)}: mean {M.mean():+.3f} spread {s:.3f}; wider {min(lo, loss(o) - 1.96 * s):+.3f} {max(hi, loss(o) + 1.96 * s):+.3f}')
    for f, l in ((1, 24), (25, 72)): print(f'{f} to {l} h: loss {loss(score(n, k, lay, f, l)):+.4f}')
    print('without recorder', *[f'{REC[r]} {loss(o[o[:, 0] != r]):+.3f}' for r in range(7)])
    print('per recorder', *[f'{REC[r]} {loss(o[o[:, 0] == r]):+.3f}' for r in range(7)])
    print('share heard after', round(o[:, 4].sum() / o[:, 3].sum(), 4), 'top 5 events hold', round(np.sort(A[:, 1])[-5:].sum() / A[:, 1].sum(), 3), 'of the usual number')

if sys.argv[3:] == ['probe']:       # reviewer's questions after the score; exploratory
    lay = layout(15); gales, calm, since, to, cls = lay
    mv = lambda a, d: np.roll(a, d * 24, 1)
    o = score(n, k, lay)
    print('\nA. each recorder: loss, spread over moved records, and in spreads from their mean')
    per = lambda o: np.array([loss(o[o[:, 0] == r]) for r in range(7)])
    M = np.array([per(score(mv(n, d), mv(k, d), lay)) for d in steps]); z = (per(o) - M.mean(0)) / M.std(0)
    for r in range(7): print(f'{REC[r]:4s} {per(o)[r]:+.3f} +- {1.96 * M[:, r].std():.3f}  {z[r]:+.2f}')
    zz = (M - M.mean(0)) / M.std(0)
    print(f'sum of squares {np.sum(z ** 2):.1f}; moved records at least as large {np.mean((zz ** 2).sum(1) >= np.sum(z ** 2)):.2f}')

    print('\nB. absence that lasts longer than the 72 h scored: mean loss found, share with upper end (1.96 x .052) under .20; 100 moves')
    st = np.array(sorted({g[1] for g in gales})); q = np.r_[0, np.cumsum(np.diff(st) > 48)]; ev = dict(zip(st, q))
    pick = np.random.default_rng(5).permutation(steps)[:100]
    for days in (3, 7, 14):
        for kind in ('a fifth of hours silent', 'all gone after a fifth of events'):
            rg = np.random.default_rng(6); L = []
            for d in pick:
                lucky = rg.random(q[-1] + 1) < .2; gone = np.zeros((7, H), bool)
                for r, a, b in gales:
                    if kind[0] == 'a' and kind[1] == ' ' or lucky[ev[a]]: gone[r, a:b + 1 + days * 24] = True
                if kind.startswith('a fifth'): gone &= rg.random((7, H)) < .2
                L.append(loss(score(mv(n, d), np.where(gone, 0, mv(k, d)), lay)))
            L = np.array(L); print(f'{days:2d} days, {kind:34s} {L.mean():+.3f}   {np.mean(L + 1.96 * .052 < .2):.2f}')
    print('share of calm hours in the usual set that lie 73 to 168 h after a gale, by recorder:', np.round([(calm[r] & (since[r] > 72) & (since[r] <= 168)).sum() / (calm[r] & (since[r] > 72)).sum() for r in range(7)], 2))

    print('\nC. single gales: whales in at least 4 of the hours 12 to 36 h before, 72 scored pieces after, and none heard after')
    def emptied(n, k):
        o = score(n, k, lay); c = np.array([(k[int(r), max(a - 36, 0):max(a - 12, 0)] > 0).sum() >= 4 for r, a in zip(o[:, 0], o[:, 1].astype(int))])
        low = o[:, 4] < .25 * o[:, 5]
        return c.sum(), (c & (o[:, 4] == 0)).sum(), (c & low).sum()
    R, S = emptied(n, k), np.array([emptied(mv(n, d), mv(k, d)) for d in steps])
    for i, t in enumerate(('gales with whales before', 'of these, none after', 'of these, under a quarter of usual')):
        print(f'{t:36s} {R[i]}   moved: mean {S[:, i].mean():.1f}, middle 95% {np.percentile(S[:, i], 2.5):.0f} to {np.percentile(S[:, i], 97.5):.0f}')

    print('\nD. usual value only from calm hours more than 168 h after any gale, 45 days either way')
    def far(n, k):
        out = []; hh = np.arange(H); lo, hi = np.maximum(hh - 1080, 0), np.minimum(hh + 1081, H); s = np.zeros((3, 3))
        for r in range(7):
            for c in range(3):
                m = calm[r] & (since[r] > 168) & (cls[r] == c)
                cn = np.r_[0, np.cumsum(n[r] * m)]; ck = np.r_[0, np.cumsum(k[r] * m)]; N = cn[hi] - cn[lo]; K = ck[hi] - ck[lo]
                for i, (f, l) in enumerate(((1, 72), (73, 168))):
                    z = calm[r] & (cls[r] == c) & (N >= 144) & (since[r] >= f) & (since[r] <= l)
                    s[i] += k[r, z].sum(), (n[r, z] * K[z] / N[z]).sum(), z.sum()
        return 1 - s[:2, 0] / s[:2, 1], s[:2, 2]
    p, hrs = far(n, k); F = np.array([far(mv(n, d), mv(k, d))[0] for d in steps])
    for i, t in enumerate(('1 to 72 h', '73 to 168 h')): print(f'{t:12s} {int(hrs[i])} h  loss {p[i]:+.3f} +- {1.96 * F[:, i].std():.3f}  (moved mean {F[:, i].mean():+.3f})')

    print('\nE. would count D see a longer absence? mean loss found at 1 to 72 h, share with upper end under .20, share with lower end above 0; 60 moves')
    s0 = 1.96 * F[:, 0].std()
    for days, kind in ((7, 'hours'), (14, 'hours'), (7, 'events'), (14, 'events')):
        rg = np.random.default_rng(7); L = []
        for d in pick[:60]:
            lucky = rg.random(q[-1] + 1) < .2; gone = np.zeros((7, H), bool)
            for r, a, b in gales:
                if kind == 'hours' or lucky[ev[a]]: gone[r, a:b + 1 + days * 24] = True
            if kind == 'hours': gone &= rg.random((7, H)) < .2
            L.append(far(mv(n, d), np.where(gone, 0, mv(k, d)))[0][0])
        L = np.array(L); print(f'{days:2d} days, a fifth of {kind:6s} silent  {L.mean():+.3f}   {np.mean(L + s0 < .2):.2f}   {np.mean(L - s0 > 0):.2f}')

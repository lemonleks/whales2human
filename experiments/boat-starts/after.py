#!/usr/bin/env python3
"""Checks chosen AFTER the score of boats.py. python3 -I after.py Hourly_sums.xlsx"""
import os, sys
import numpy as np

exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boats.py')).read().rsplit('\nmain()', 1)[0], 'boats.py', 'exec'))
g, t0 = load(sys.argv[1]); boat = np.nan_to_num(g[1] + g[2]) > 0; echo = np.nan_to_num(g[2]) > 0; ves = np.nan_to_num(g[1]) > 0; ua = np.nan_to_num(g[3]) > 0
H = Hours(g[0], boat, echo, ua, t0); ev = events(H); rng = np.random.default_rng(3); A = H.rows(ev)[0]; pc = lambda x: np.nanpercentile(x, [2.5, 97.5])

print('1. What could the real 106 starts detect? Weeks drawn again, minutes taken away after the start; the loss that was measured is put back first or not. 500 draws, each with its own range of 400')
key = np.unique(A[:, 0]); by = [A[A[:, 0] == k] for k in key]
def power(cut, silent, back, lags=range(1, W + 1), n=2000):
    R = H.rows(ev, lags=lags)[0]; f = 1 / (1 - loss(R)) if back else 1.; ans = []
    for _ in range(n):
        X = np.concatenate([np.c_[np.full((R[:, 0] == k).sum(), i), R[R[:, 0] == k, 1:]] for i, k in enumerate(rng.choice(key, len(key)))]); X[:, 2] *= f
        X[:, 2] *= (rng.random(len(X)) >= cut) if silent else 1 - cut
        lo, hi = pc(drawn((X,), rng, 400)[0]); ans.append((lo > 0 and loss(X) >= .08, hi < .2))
    return np.mean(ans, 0)
for c in (0, .12, .2, .23, .3, .4):
    for s in ((False, True) if c else (False,)): a, b = power(c, s, True, n=500), power(c, s, False, n=500); print(f'  {"silent after" if s else "taken from all"} {c:.0%}: range above 0 and loss .08 or more {b[0]:.2f} / {a[0]:.2f}, "no" {b[1]:.2f} / {a[1]:.2f} (as measured / measured loss put back)')
print('   the same for hour +1 alone')
for c in (.3, .4, .5, .7): a = power(c, True, True, [1], 500); print(f'  silent in that hour after {c:.0%}: {a[0]:.2f}, "no" {a[1]:.2f}')

print('2. After against before. Difference between the missing share and the mirror')
M = H.rows(ev, d=-1)[0]; a, m = drawn((A, M), rng); print(f'  difference {loss(A) - loss(M):+.3f} ({pc(a - m)[0]:+.3f} to {pc(a - m)[1]:+.3f})')
V = [verdict(*fake(g, t0, H, ev, rng), rng, 1000) for _ in range(400)]; d = np.array([v['loss'] - v['mirror'] for v in V]); print(f'  400 made-up sets with nothing planted: 5% point above 0 in {np.mean([v["over"] > 0 for v in V]):.3f}, difference {loss(A) - loss(M):.3f} or more in {np.mean(d >= loss(A) - loss(M)):.3f}, missing share {loss(A):.3f} or more in {np.mean([v["loss"] >= loss(A) for v in V]):.3f}')
def plain(evs, lags):
    """all starts, whales before or not, against the same time of day 2 to 30 days off; nothing else matched"""
    off = np.concatenate([24 * k + np.arange(-1, 2) for k in range(-DAYS, DAYS + 1) if abs(k) >= 2]); out = []
    for r in evs:
        i = r + off; i = i[(i >= 0) & (i < H.n)]; i = i[H.free[i]]
        if len(i): out.append((H.week[r], H.month[r], sum(g[0][r + j] for j in lags), sum(g[0][i + j].mean() for j in lags), r))
    return np.array(out)
nosurvey = np.array([r for r in ev if not any(np.datetime64(a) <= H.date[r] < np.datetime64(b) for a, b in SURVEYS)])
for n, e in (('all 194 starts', ev), ('without whale survey dates', nosurvey)):
    b, a = plain(e, range(-W, 0)), plain(e, range(1, W + 1)); x, y = drawn((b, a), rng); print(f'  {n}, whales before or not: hours -4 to -1 missing {loss(b):+.3f} ({pc(x)[0]:+.3f} to {pc(x)[1]:+.3f}), hours +1 to +4 {loss(a):+.3f} ({pc(y)[0]:+.3f} to {pc(y)[1]:+.3f}), difference {loss(a) - loss(b):+.3f} ({pc(y - x)[0]:+.3f} to {pc(y - x)[1]:+.3f})')

print('3. The published comparison on this table: hours with a sound against hours without any, no hull ultrasound')
rec = ~np.isnan(g[0]) & ~ua; none = rec & ~boat; none_far = H.free
for n, x in (('vessel noise only', rec & ves & ~echo), ('echosounder only', rec & echo & ~ves), ('both', rec & ves & echo), ('any', rec & boat)):
    i = np.flatnonzero(x); off = np.concatenate([24 * k + np.arange(-1, 2) for k in range(-DAYS, DAYS + 1) if abs(k) >= 2]); R = []
    for r in i:
        j = r + off; j = j[(j >= 0) & (j < H.n)]; j = j[none_far[j]]
        if len(np.unique((j - r + 12) // 24)) >= MINC: R.append((H.week[r], 0, g[0][r], g[0][j].mean(), r))
    R = np.array(R); q = pc(drawn((R,), rng)[0]); print(f'  {n}: {len(i)} hours, {np.nanmean(g[0][i]):.2f} min; without any sound {none.sum()} hours, {np.nanmean(g[0][none]):.2f} min, missing {1 - g[0][i].mean() / g[0][none].mean():+.3f}. Against the same time of day 2 to 30 days off ({len(R)} hours): {loss(R):+.3f} ({q[0]:+.3f} to {q[1]:+.3f})')
print('   Can the table show anything? Hull ultrasound, 20 July to 1 October, 2019 with it and 2020 without')
for y in (2019, 2020): k = (H.date >= np.datetime64(f'{y}-07-20')) & (H.date < np.datetime64(f'{y}-10-02')); print(f'  {y}: {np.nanmean(g[0][k]):.2f} whale minutes per hour, hull ultrasound in {ua[k].mean():.2f} of hours, boats in {boat[k].mean():.2f}')

print('4. Other settings')
def other(name, **k):
    s = {a: globals()[a] for a in k}; globals().update(k); h = Hours(g[0], boat, echo, ua, t0); e = events(h); R = h.rows(e, lags=range(1, k.get('W', 4) + 1))[0]; show('  ' + name, R, np.random.default_rng(1)); globals().update(s)
other('as planned'); other('2 hours', W=2); other('3 hours', W=3); other('6 hours', W=6); other('8 hours', W=8); other('comparison days up to 14 off', DAYS=14); other('up to 60 off', DAYS=60)
R = A.copy(); R[:, 2] = np.minimum(A[:, 2], 3 * A[:, 3]); show('  one start counts at most 3 times its expected minutes', R, rng)
print('5. Starts with an echosounder, and with 15 minutes or more of sound in the first hour (both picked from 17 lines)')
has = np.array([echo[r:r + W + 1].any() for r in ev]); big = np.nanmax(g[1:3, ev], 0) >= 15
for n, z in (('echosounder', has), ('15 minutes or more', big), ('both', has & big), ('neither', ~has & ~big)):
    show(f'  {n}, all four hours', H.rows(ev[z])[0], rng); show(f'  {n}, hours without boat sound', H.rows(ev[z], quiet=True)[0], rng); show(f'  {n}, mirror', H.rows(ev[z], d=-1)[0], rng)

#!/usr/bin/env python3
"""Checks chosen AFTER the score. Needs numpy and quiet.py beside it.   python3 -I after.py TABLES"""
import importlib.util, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location('quiet', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quiet.py')); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)


def sums(T, d, w=None):
    q = T[:, 1] == d; w = np.ones(len(T)) if w is None else w; return (T[q, 3] * w[q]).sum(), (T[q, 4] * w[q]).sum()


def loss(T, d, w=None): o, e = sums(T, d, w); return 1 - o / e


def quad(P, Q, w=True):
    """missing share: pilot whales after, before; dolphins after, before; and the four-way difference"""
    a, b = A.weigh(P, Q) if w else (None, None); x = [loss(P, 1, a), loss(P, -1, a), loss(Q, 1, b), loss(Q, -1, b)]; return np.array(x + [x[0] - x[1], x[2] - x[3], x[0] - x[1] - x[2] + x[3]])


def spread(P, Q, n=2000, seed=3):
    """whole weeks drawn again, stretched by 1.25 as in the plan"""
    a, b = A.weigh(P, Q); key = np.unique(np.r_[P[:, 0], Q[:, 0]]); g = np.zeros((len(key), 8)); j = 0
    for T, w in ((P, a), (Q, b)):
        for d in (1, -1):
            for c in (3, 4): np.add.at(g[:, j], np.searchsorted(key, T[:, 0]), np.where(T[:, 1] == d, T[:, c] * w, 0)); j += 1
    z = np.random.default_rng(seed).multinomial(len(key), np.full(len(key), 1 / len(key)), n) @ g; x = [1 - z[:, i] / z[:, i + 1] for i in (0, 2, 4, 6)]; x = np.array(x + [x[0] - x[1], x[2] - x[3], x[0] - x[1] - x[2] + x[3]]); m = quad(P, Q); return m, np.percentile(m[:, None] + A.WIDE * (x - m[:, None]), [2.5, 97.5], axis=1)


NAMES = ('pilot whales, after', 'pilot whales, before (mirror)', 'dolphins, after', 'dolphins, before (mirror)', 'pilot whales, after minus before', 'dolphins, after minus before', 'difference of the two')


def four(title, P, Q):
    m, r = spread(P, Q); print(title, f'(pilot whale visits {(P[:, 1] == 1).sum()}, dolphin visits {(Q[:, 1] == 1).sum()})')
    for n, x, lo, hi in zip(NAMES, m, *r): print(f'    {n:36s} {x:+.3f} ({lo:+.3f} to {hi:+.3f})')
    sys.stdout.flush()


def profile(D, arm, edges, vis=None):
    """no condition on beaked whales. Observed and usual share by time before the first and after the last visitor click. Pieces with listed dolphins or pilot whales are left out on both sides"""
    s, l = vis if vis else A.pick(D, arm); any_ = (D['p'] > 0) | (D['d'] > 0) | (D['o'] > 0); use = ~np.isnan(D['c']) & ~any_; hit = use & (np.nan_to_num(D['c']) > 0); n, b = np.r_[0, np.cumsum(use)], np.r_[0, np.cumsum(hit)]; N = len(use); out = []
    J = np.array([j * 288 + i for j in range(-30, 31) if abs(j) >= 2 for i in range(-6, 7, 3)])
    for x, y, side in edges:
        a = (s - y if side < 0 else l + 1 + x); o_, e_, k_ = [], [], []
        def win(a):
            lo, hi = np.clip(a, 0, N), np.clip(a + y - x, 0, N); m = n[hi] - n[lo]; return b[hi] - b[lo], m
        ob, om = win(a); t = a[:, None] + J; cb, cm = win(t); same = (D['dep'][np.clip(t, 0, N - 1)] == D['dep'][s][:, None]); cb, cm = (cb * same).sum(1), (cm * same).sum(1); ok = (cm > 0) & (om > 0); o = ob[ok]; e = om[ok] * cb[ok] / cm[ok]
        w = s[ok] // 2016; key = np.unique(w, return_inverse=True)[1]; g = np.c_[np.bincount(key, o), np.bincount(key, e)]; z = np.random.default_rng(4).multinomial(len(g), np.full(len(g), 1 / len(g)), 1000) @ g; m = 1 - o.sum() / e.sum(); q = m + A.WIDE * (1 - z[:, 0] / z[:, 1] - m); out.append((m, *np.percentile(q, [2.5, 97.5]), o.sum() / om[ok].sum(), e.sum() / om[ok].sum(), int(om[ok].sum())))
    return out


def near(D, s, l, x=A.W0, y=A.W1):
    """pieces heard and counted from x to y after the last and before the first visitor click, and the usual ones at the same clock time 2 to 30 days away. No condition on beaked whales"""
    any_ = (D['p'] > 0) | (D['d'] > 0) | (D['o'] > 0); use = ~np.isnan(D['c']) & ~any_; n, b = np.r_[0, np.cumsum(use)], np.r_[0, np.cumsum(use & (np.nan_to_num(D['c']) > 0))]; N = len(use); J = np.array([j * 288 for j in range(-30, 31) if abs(j) >= 2]); G = []
    for a in (l + 1 + x, s - y):
        f = lambda t: (b[np.clip(t + y - x, 0, N)] - b[np.clip(t, 0, N)], n[np.clip(t + y - x, 0, N)] - n[np.clip(t, 0, N)])
        o, m = f(a); t = a[:, None] + J; h, k = f(t); same = D['dep'][np.clip(t, 0, N - 1)] == D['dep'][s][:, None]; h, k = (h * same).sum(1), (k * same).sum(1); G += [o, np.where(k > 0, m * h / np.maximum(k, 1), 0) * (m > 0), m]
        G[-3] = np.where(k > 0, G[-3], 0)
    return np.array(G, float).T


def change(G, week, n=2000, seed=6):
    """1 - (after / its usual) / (before / its usual); weeks drawn again, stretched by 1.25"""
    f = lambda z: 1 - z[..., 0] / z[..., 1] / (z[..., 3] / z[..., 4]); key = np.unique(week, return_inverse=True)[1]; g = np.array([np.bincount(key, G[:, i]) for i in range(6)]).T
    m = f(g.sum(0)); z = f(np.random.default_rng(seed).multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g); return m, *np.percentile(m + A.WIDE * (z - m), [2.5, 97.5])


def second(D):
    print('5. Change at the visit itself: 15 to 75 min after against 15 to 75 min before, all visits, no condition on beaked whales, each side against its usual')
    for arm, n in (('p', 'pilot whales'), ('d', 'common dolphins')):
        s, l = A.pick(D, arm); v = D[arm]; cv, cn = np.r_[0, np.cumsum(v)], np.r_[0, np.cumsum(v > 0)]; loud = (cv[l + 1] - cv[s]) / (cn[l + 1] - cn[s]); L = l - s; q = np.r_[0, np.cumsum(D['d'] > 0)]; nod = q[np.minimum(l + A.GAP + 1, len(v))] - q[np.maximum(s - A.GAP, 0)] == 0; dep = D['dep'][s]
        rows = [('all', L >= 0)] + ([('no common dolphins near', nod)] if arm == 'p' else []) + [('louder half', loud > np.median(loud)), ('quieter half', loud <= np.median(loud)), ('longer half', L > np.median(L)), ('shorter half', L <= np.median(L))] + [(f'deployment {k}', dep == k) for k in range(1, 6)]
        for name, k in rows:
            G = near(D, s[k], l[k]); m, lo, hi = change(G, s[k] // 2016); t = G.sum(0); print(f'    {n}, {name}: missing {m:+.3f} ({lo:+.3f} to {hi:+.3f}); {k.sum()} visits, heard in {t[0]:.0f} of {t[2]:.0f} pieces after ({t[1]:.0f} usual), {t[3]:.0f} of {t[5]:.0f} before ({t[4]:.0f} usual)')
        for x, y in ((0, 3), (3, 9), (9, 15), (15, 24), (24, 36)): print(f'    {n}, {x * 5} to {y * 5} min after against the same time before: missing %+.3f (%+.3f to %+.3f)' % change(near(D, s, l, x, y), s // 2016), flush=True)
    print('6. Would check 5 see a reaction? 300 shifted tables a row, seed 8. The silence runs from the first pilot whale click to 75 min after the last')
    rng = np.random.default_rng(8)
    for size in (0, .10, .15, .20, .25):
        R = []
        for _ in range(300): E = A.fake(D, rng, 'silent', size); s, l = A.pick(E, 'p'); R.append(change(near(E, s, l), s // 2016, 400))
        R = np.array(R); print(f'    {size:.0%} of visits silence all: found {R[:, 0].mean():+.3f} sd {R[:, 0].std():.3f}; range above 0 in {np.mean(R[:, 1] > 0):.2f}, below 0 in {np.mean(R[:, 2] < 0):.2f}; range ends below .15 in {np.mean(R[:, 2] < .15):.2f}', flush=True)
    print('7. The planned rule against itself one to three days off'); s, l = A.pick(D, 'p'); T = [A.table(D, 'p')[0]]; H = []
    for h in (-72, -48, -24, 24, 48, 72):
        a, b = s + 12 * h, l + 12 * h; k = (a > 60) & (b < len(D['c']) - 60); T.append(A.table(D, 'p', (a[k], b[k]))[0])
    for d, name in ((1, 'after'), (-1, 'before')):
        g = np.zeros((160, 4))
        for i, t in enumerate(T):
            t = t[t[:, 1] == d]; np.add.at(g[:, 2 * (i > 0)], t[:, 0].astype(int), t[:, 3]); np.add.at(g[:, 2 * (i > 0) + 1], t[:, 0].astype(int), t[:, 4])
        f = lambda z: np.array([1 - z[..., 0] / z[..., 1], 1 - z[..., 2] / z[..., 3], z[..., 2] / z[..., 3] - z[..., 0] / z[..., 1]]); m = f(g.sum(0)); z = f(rng.multinomial(160, np.full(160, 1 / 160), 2000) @ g); r = np.percentile(m[:, None] + A.WIDE * (z - m[:, None]), [2.5, 97.5], axis=1)
        print(f'    {name}: real visits {m[0]:+.3f} ({r[0, 0]:+.3f} to {r[1, 0]:+.3f}), 1 to 3 days off {m[1]:+.3f} ({r[0, 1]:+.3f} to {r[1, 1]:+.3f}), difference {m[2]:+.3f} ({r[0, 2]:+.3f} to {r[1, 2]:+.3f})')
    print('8. The planned rule with comparison times on like days: also with a pilot whale visit within 12 h, but none within 75 min'); old = A.View.free; q = np.r_[0, np.cumsum(D['p'] > 0)]
    def free(self, s, l):
        N = len(self.dep); S = self.q; lo, hi = np.clip(s - 144, 0, N), np.clip(l + 145, 0, N); return old(self, s, l) & (S[hi] - S[lo] > 0)
    A.View.free = free; P = A.table(D, 'p')[0]; A.View.free = old; w = np.arange(160); g = np.zeros((160, 4))
    for j, (d, c) in enumerate(((1, 3), (1, 4), (-1, 3), (-1, 4))): np.add.at(g[:, j], P[:, 0].astype(int), np.where(P[:, 1] == d, P[:, c], 0))
    f = lambda z: np.array([1 - z[..., 0] / z[..., 1], 1 - z[..., 2] / z[..., 3]]); m = f(g.sum(0)); z = f(rng.multinomial(160, np.full(160, 1 / 160), 2000) @ g); r = np.percentile(m[:, None] + A.WIDE * (z - m[:, None]), [2.5, 97.5], axis=1)
    print(f'    after {m[0]:+.3f} ({r[0, 0]:+.3f} to {r[1, 0]:+.3f}), before {m[1]:+.3f} ({r[0, 1]:+.3f} to {r[1, 1]:+.3f}); {(P[:, 1] == 1).sum()} visits')
    print('9. How often are beaked whales heard, by the time since the last and until the next pilot whale click? Pieces without listed dolphins or pilot whales')
    p = D['p'] > 0; N = len(p); i = np.arange(N); k = np.flatnonzero(p); j = np.searchsorted(k, i); far = 10 ** 6; since = np.where(j > 0, i - k[np.maximum(j - 1, 0)], far); till = np.where(j < len(k), k[np.minimum(j, len(k) - 1)] - i, far); use = ~np.isnan(D['c']) & ~(p | (D['d'] > 0) | (D['o'] > 0)); hit = np.nan_to_num(D['c']) > 0
    for a, b in ((4, 16), (16, 36), (36, 72), (72, 144), (144, 288), (288, 864)): print(f'    {a * 5 / 60:.1f} to {b * 5 / 60:.1f} h: since {hit[use & (since >= a) & (since < b)].mean():.3f}, until {hit[use & (till >= a) & (till < b)].mean():.3f}')
    print('10. The planned rule with other comparison times, pilot whales'); off, nd, mi = A.OFF, A.ND, A.MIND
    def line(n): T = A.table(D, 'p')[0]; print(f'    {n}: after {loss(T, 1):+.3f}, before {loss(T, -1):+.3f}, {(T[:, 1] == 1).sum()} visits', flush=True)
    for a, b, m in ((1, 4, 3), (2, 14, 5), (15, 30, 5), (30, 60, 5)): A.OFF = np.array([j * 288 + i for j in range(-b, b + 1) if abs(j) >= a for i in range(-24, 25, 2)]); A.ND, A.MIND = 2 * (b - a + 1), m; line(f'{a} to {b} days away')
    A.OFF, A.ND, A.MIND = off, nd, mi
    def anyfree(self, s, l): lo, hi = np.clip(s - A.GAP, 0, self.L - 1), np.clip(l + A.GAP, 0, self.L - 1); return (self.dep[lo] == self.dep[hi]) & (self.dep[lo] > 0)
    A.View.free = anyfree; line('with or without pilot whales'); A.View.free = old
    print('11. Could the planned rule be fooled by days alone? 300 shifted tables, seed 9: pilot whales come on days with few beaked whales, dolphins on days with many, nobody reacts'); rng = np.random.default_rng(9); c = []
    for _ in range(300):
        E = A.fake(D, rng, mode='few'); s, l, _n = A.visits(E['d']); hh = np.r_[0, np.cumsum(hit)]; r = np.r_[0, np.cumsum(~np.isnan(D['c']))]; lo, hi = np.clip(s - 144, 0, N), np.clip(l + 145, 0, N); day = (hh[hi] - hh[lo]) / np.maximum(r[hi] - r[lo], 1) / (hh[-1] / r[-1]); go = rng.random(len(s)) >= day / 1.5
        for a, b in zip(s[go], l[go]): E['d'][a:b + 1] = 0
        c.append(A.verdict(A.table(E, 'p')[0], A.table(E, 'd')[0], rng, 400)['a'])
    print('    ' + ', '.join(f'{k} {c.count(k) / 300:.2f}' for k in ('pilot', 'both', 'more', 'no', 'undecided')))


def main():
    D = A.load(sys.argv[1]); P, Q = A.table(D, 'p')[0], A.table(D, 'd')[0]
    four('1. After against before, for both visitors, alike visits', P, Q)
    rng = np.random.default_rng(5); X = []
    for _ in range(1000): E = A.fake(D, rng); X.append(quad(A.table(E, 'p')[0], A.table(E, 'd')[0]))
    X = np.array(X); m = quad(P, Q)
    for i, n in enumerate(NAMES): print(f'    against 1,000 shifted tables: {n:36s} real {m[i]:+.3f}, shifted {X[:, i].mean():+.3f} sd {X[:, i].std():.3f}, as far from their mean {np.mean(abs(X[:, i] - X[:, i].mean()) >= abs(m[i] - X[:, i].mean())):.3f}')
    f = lambda T: T[T[:, 2] > 1]; four('2. Without the first deployment, which lay 30 km farther south and holds most dolphin visits', f(P), f(Q)); g = lambda T: T[T[:, 2] == 1]; four('   The first deployment alone', g(P), g(Q))
    H = 12; edges = [(x * H, (x + 1) * H, -1) for x in (11, 8, 5, 4, 3, 2, 1, 0)] + [(x * H, (x + 1) * H, 1) for x in (0, 1, 2, 3, 4, 5, 8, 11)]
    for arm, n in (('p', 'pilot whales'), ('d', 'common dolphins')):
        print(f'3. Hour by hour around all visits of {n}, no condition on beaked whales, same hour 2 to 30 days away as the usual')
        for (x, y, side), r in zip(edges, profile(D, arm, edges)): print(f'    {"before" if side < 0 else "after ":6s} {x // H:2d} to {y // H:2d} h: missing {r[0]:+.3f} ({r[1]:+.3f} to {r[2]:+.3f}), heard in {r[3]:.3f} of {r[5]} pieces, usual {r[4]:.3f}', flush=True)
    print('4. The same visits pretended earlier or later, planned rule for pilot whales'); s, l = A.pick(D, 'p')
    for h in (-72, -48, -24, -12, 12, 24, 48, 72):
        a, b = s + 12 * h, l + 12 * h; k = (a > 60) & (b < len(D['c']) - 60); T = A.table(D, 'p', (a[k], b[k]))[0]; print(f'    {h:+d} h: after {loss(T, 1):+.3f}, before {loss(T, -1):+.3f} ({(T[:, 1] == 1).sum()} visits)', flush=True)

    second(D)


if __name__ == '__main__': main()

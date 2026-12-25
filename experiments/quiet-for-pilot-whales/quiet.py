#!/usr/bin/env python3
"""After pilot whales have passed a sea floor recorder, are goose-beaked whale clicks rarer than on nearby days, and rarer than after common dolphins? Needs numpy.

  python3 -I quiet.py TABLES count                 visits and exclusions. Numbers of visits only, nothing on whether beaked whales click during or after a visit
  python3 -I quiet.py TABLES trials N SEED [ROW]   the visitors' tables moved by many days, with and without planted effects
  python3 -I quiet.py TABLES score                 the planned score

TABLES is the folder with the CSV files of https://zenodo.org/records/10017459 . All times in pieces of 5 minutes. Rules: plan.md
"""
import os, sys
import numpy as np

SITES = 'HZ OC NC BC WC NFC HAT GS BP BS JAX'.split()
PILOT, DOLPHIN, OTHER = 'ShortFinnedPilotWhale', 'ShortBeakedCommonDolphin', ['RissoGg1', 'RissoGg2']
GAP = 15                                  # 75 min without the visitor end a visit
MINB, MAXL = 2, 72                        # a visit: at least 2 pieces with visitor clicks, less than 6 h from first to last
HOUR, W0, W1 = 12, 3, 15                  # scored: 15 to 75 min after the last visitor click
DAYS, SHIFT, STEP, MIND = 30, 24, 2, 5    # comparison times 2 to 30 days away, within 2 h of the time of day, on at least 5 days
CLEAN = .5                                # at least half of the scored pieces must be free of dolphin and pilot whale clicks
BOOT, WIDE, NO = 4000, 1.25, .25         # drawn ranges are widened by a quarter, because shifted tables scatter that much more than drawn weeks
SWAP = 957 * 288 + 176                   # 14 December 2018 14:40, end of the fourth recorder at Hatteras (table 1 of Cohen and others 2022)
OFF = np.array([j * 288 + i for j in range(-DAYS, DAYS + 1) if abs(j) >= 2 for i in range(-SHIFT, SHIFT + 1, STEP)]); ND = 2 * (DAYS - 1)


def column(folder, name, site):
    j = SITES.index(site) + 1; out = []
    with open(os.path.join(folder, name + '_5minBin.csv')) as f:
        assert [x.replace('WAT_', '') for x in f.readline().strip().split(',')[1:]] == SITES
        for line in f:
            a = line.rstrip('\r\n').split(',')
            if len(a) == 12: out.append(float(a[j]) if a[j] not in ('', 'NaN') else np.nan)
    return np.array(out)


def load(folder, site='HAT', resident='Cuvier'):
    c = column(folder, resident, site); p, d = column(folder, PILOT, site), column(folder, DOLPHIN, site); o = sum(np.nan_to_num(column(folder, n, site)) for n in OTHER)
    ok = ~(np.isnan(c) | np.isnan(p) | np.isnan(d)); c[~ok] = np.nan; e = np.r_[False, ok, False].astype(int); a = np.flatnonzero(np.diff(e)).reshape(-1, 2); dep = np.zeros(len(c), int); k = 0
    for x, y in a:                        # a hole of an hour or more is a new deployment
        k += not (k and x - last < 12); dep[x:y] = k; last = y
    if site == 'HAT': dep[SWAP:] += dep[SWAP:] > 0                                     # changed without a hole in the table on 14 December 2018
    return dict(c=c, dep=dep, p=np.nan_to_num(p), d=np.nan_to_num(d), o=o)


def visits(v):
    k = np.flatnonzero(v > 0); cut = np.flatnonzero(np.diff(k) > GAP); return k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]], np.diff(np.r_[0, cut + 1, len(k)])


def pick(D, arm):
    """first and last piece of every visit used; dolphin visits only if no pilot whale from 75 min before to 75 min after"""
    s, l, n = visits(D['p'] if arm == 'p' else D['d']); q = np.r_[0, np.cumsum(D['p'] > 0)]; L = len(D['c'])
    g = (n >= MINB) & (l - s < MAXL)
    if arm == 'd': g &= q[np.minimum(l + GAP + 1, L)] - q[np.maximum(s - GAP, 0)] == 0
    return s[g], l[g]


class View:
    """the recorder in one direction of time, for one kind of visitor. Comparison times of pilot whales are free of pilot whales, those of dolphins are free of both"""
    def __init__(self, D, arm, flip):
        f = (lambda x: x[::-1]) if flip else (lambda x: x)
        c, self.dep = f(D['c']), f(D['dep']); any_ = f((D['p'] > 0) | (D['d'] > 0) | (D['o'] > 0)); busy = f((D['p'] > 0) | ((D['d'] > 0) & (arm == 'd')))
        rec = ~np.isnan(c); hit = np.nan_to_num(c) > 0; S = lambda x: np.r_[0, np.cumsum(x)]; self.L = len(c)
        self.n, self.b, self.x = S(rec & ~any_), S(hit & ~any_), S(np.where(any_, 0, np.nan_to_num(c))); self.rn, self.rb, self.q = S(rec), S(hit), S(busy)
        r = np.arange(self.L); g = lambda h: np.where(np.isnan(h), 9, np.where(h <= 0, 0, np.where(h <= .5, 1, 2)))
        a, b = g(self.before(r, -HOUR, 0)), g(self.before(r, -2 * HOUR, -HOUR)); self.st = np.where((a == 9) | (b == 9), -1, 3 * a + b)     # 0: no beaked whale in the two hours before

    def share(self, n, b, r, x, y, least):
        lo, hi = np.clip(r + x, 0, self.L), np.clip(r + y, 0, self.L); m = n[hi] - n[lo]
        with np.errstate(all='ignore'): return np.where((m >= least * (y - x)) & (m > 0), (b[hi] - b[lo]) / np.maximum(m, 1), np.nan)

    def before(self, r, x, y): return self.share(self.rn, self.rb, r, x, y, .75)
    def after(self, r, x, y, what='b'): return self.share(self.n, getattr(self, what), r, x, y, CLEAN)

    def free(self, s, l):
        """same deployment throughout and none of the listed visitors from 75 min before to 75 min after"""
        lo, hi = np.clip(s - GAP, 0, self.L - 1), np.clip(l + GAP, 0, self.L - 1); return (self.q[hi + 1] - self.q[lo] == 0) & (self.dep[lo] == self.dep[hi]) & (self.dep[lo] > 0)


def rows(w, s, l, x=W0, y=W1, what='b', start='with'):
    """observed and expected share of pieces with beaked whale clicks, from x to y pieces after the last visitor piece."""
    o, st = w.after(l + 1, x, y, what), w.st[s]; why = {}; bad = (st < 0) | np.isnan(o); why['not recorded, or other dolphins in more than half of the scored time'] = int(bad.sum())
    no = ~bad & ((st == 0) == (start == 'with')); why['no beaked whale in the 2 h before' if start == 'with' else 'beaked whale before'] = int(no.sum())
    k = np.flatnonzero(~bad & ~no); i = s[k][:, None] + OFF; d = (l - s)[k][:, None]; ok = (i >= 2 * HOUR) & (i + d + GAP + 1 < w.L); i = np.where(ok, i, 0)
    ok &= w.free(i, i + d) & (w.dep[i] == w.dep[s[k]][:, None]); e = w.after(i + d + 1, x, y, what); ok &= ~np.isnan(e); si, sk = w.st[i], st[k][:, None]; ok &= (si > -1) & ((si == 0) == (sk == 0))
    exp = np.full(len(k), np.nan)
    for f in (3, 1):                      # both hours alike; if on fewer than 5 days, the last hour alone. The second overwrites nothing
        m = ok & (si // (1 if f == 3 else 3) == sk // (1 if f == 3 else 3)); days = m.reshape(len(k), ND, -1).any(2).sum(1); u = np.isnan(exp) & (days >= MIND)
        exp[u] = np.where(m[u], e[u], 0).sum(1) / m[u].sum(1)
    why['too few comparison days'] = int(np.isnan(exp).sum()); g = ~np.isnan(exp); return k[g], o[k][g], exp[g], why


def table(D, arm, vis=None, **kw):
    """columns: week, direction (1 forward, -1 mirror), deployment, observed, expected, first piece, length, visitor clicks per piece with clicks"""
    s, l = vis if vis else pick(D, arm); v = D[arm]; L = len(v) - 1; cv, cn = np.r_[0, np.cumsum(v)], np.r_[0, np.cumsum(v > 0)]; T = []; W = {}
    for dr in (1, -1):
        w = View(D, arm, dr < 0); k, o, e, W[dr] = rows(w, s, l, **kw) if dr > 0 else rows(w, L - l, L - s, **kw); a, b = s[k], l[k]
        size = (cv[b + 1] - cv[a]) / np.maximum(cn[b + 1] - cn[a], 1)
        T.append(np.c_[a // 2016, np.full(len(k), dr), D['dep'][a], o, e, a, b - a + 1, size])
    return np.concatenate(T), W


def weigh(P, Q):
    """weights that make the two kinds of visits alike in length (3 classes) and loudness (4 classes). In a class with a pilot whale and b dolphin visits
    a pilot whale visit weighs b/(a+b) and a dolphin visit a/(a+b), so both kinds get the same total in every class. Done in each direction"""
    out = np.zeros(len(P)), np.zeros(len(Q))
    for d in (1, -1):
        p, q = P[:, 1] == d, Q[:, 1] == d
        if not p.any() or not q.any(): continue
        le, se = np.percentile(P[p, 6], [100 / 3, 200 / 3]), np.percentile(P[p, 7], [25, 50, 75]); f = lambda t: 4 * np.searchsorted(le, t[:, 6], 'left') + np.searchsorted(se, t[:, 7], 'left')
        a, b = np.bincount(f(P[p]), minlength=12), np.bincount(f(Q[q]), minlength=12); t = np.maximum(a + b, 1); out[0][p], out[1][q] = (b / t)[f(P[p])], (a / t)[f(Q[q])]
    return out


def verdict(P, Q, rng, n=BOOT):
    """whole calendar weeks drawn again, both kinds of visitor together"""
    wp, wq = weigh(P, Q); key = np.unique(np.r_[P[:, 0], Q[:, 0]]); g = np.zeros((len(key), 12)); j = 0
    for T, w in ((P, np.ones(len(P))), (P, wp), (Q, wq)):
        for d in (1, -1):
            for c in (3, 4): np.add.at(g[:, j], np.searchsorted(key, T[:, 0]), np.where(T[:, 1] == d, T[:, c] * w, 0)); j += 1
    def f(z):
        with np.errstate(all='ignore'): return np.array([1 - z[..., i] / z[..., i + 1] for i in range(0, 12, 2)])       # pilot whales, mirror; the same weighted; dolphins weighted, mirror
    m = f(g.sum(0)); b = f(rng.multinomial(len(key), np.full(len(key), 1 / len(key)), n) @ g); b = m[:, None] + WIDE * (b - m[:, None]); r = np.nanpercentile(b, [2.5, 97.5], axis=1); mir = np.nanpercentile(b[0] - b[1], [5, 95]); dol = np.nanpercentile(b[2] - b[4], [5, 95]); F = P[P[:, 1] == 1]
    one = [1 - F[F[:, 2] != x, 3].sum() / F[F[:, 2] != x, 4].sum() for x in np.unique(F[:, 2])]; lo, hi = r[:, 0]
    if lo > 0 and m[0] >= .10 and mir[0] > 0 and min(one) >= .05: a = 'undecided' if r[1, 1] < 0 else 'pilot' if dol[0] > 0 else 'both' if r[0, 4] > 0 and m[4] >= .10 else 'undecided'
    elif hi < 0 and m[0] <= -.10 and mir[1] < 0 and max(one) <= -.05: a = 'more'
    elif lo > -NO and hi < NO: a = 'no'
    else: a = 'undecided'
    return dict(a=a, loss=m, range=r, mirror=mir, dolphin=dol, one=(min(one), max(one)))


def show(name, P, Q, seed=1):
    if min((P[:, 1] == 1).sum(), (Q[:, 1] == 1).sum()) < 10: print(f'{name}: too few visits', flush=True); return
    v = verdict(P, Q, np.random.default_rng(seed)); m, r = v['loss'], v['range']; c = lambda T, d: int((T[:, 1] == d).sum())
    print(f'{name}: {v["a"]}\n    pilot whales: {c(P, 1)} visits in {len(np.unique(P[P[:, 1] == 1, 0]))} weeks, clicks in {P[P[:, 1] == 1, 3].mean():.3f} of the pieces, {P[P[:, 1] == 1, 4].mean():.3f} expected. Missing {m[0]:+.3f} ({r[0, 0]:+.3f} to {r[1, 0]:+.3f}); mirror {m[1]:+.3f} ({r[0, 1]:+.3f} to {r[1, 1]:+.3f}, {c(P, -1)} visits); forward minus mirror, 5 and 95% points {v["mirror"][0]:+.3f} {v["mirror"][1]:+.3f}; '
          f'without one deployment {v["one"][0]:+.3f} to {v["one"][1]:+.3f}\n    common dolphins: {c(Q, 1)} visits (mirror {c(Q, -1)}). With length and loudness made alike: after pilot whales {m[2]:+.3f} ({r[0, 2]:+.3f} to {r[1, 2]:+.3f}), after dolphins {m[4]:+.3f} ({r[0, 4]:+.3f} to {r[1, 4]:+.3f}), dolphin mirror {m[5]:+.3f}\n    pilot whales minus dolphins {m[2] - m[4]:+.3f}, 5 and 95% points {v["dolphin"][0]:+.3f} {v["dolphin"][1]:+.3f}', flush=True)


# ---------- made-up visits ----------
def fake(D, rng, plant='', size=0., mode='', both=False):
    """the three visitor tables moved together by 14 to 1,081 whole days, round the end. Visits keep their clusters, lengths, hours and company, but have no link with the beaked whales. Then something is planted"""
    j = 288 * int(rng.integers(14, 1082)); E = {k: np.where(D['dep'] > 0, np.roll(D[k], j), 0) for k in 'pdo'}; E['dep'] = D['dep']; c = D['c'].copy(); N = len(c); ok = D['dep'] > 0
    S = np.r_[0, np.cumsum(np.nan_to_num(c) > 0)]; R = np.r_[0, np.cumsum(ok)]; base = S[-1] / R[-1]
    near = lambda a, b: (S[np.clip(b, 0, N)] - S[np.clip(a, 0, N)]) / np.maximum(R[np.clip(b, 0, N)] - R[np.clip(a, 0, N)], 1)
    for arm in ('p', 'd') if both else ('p',):
        s, l, _ = visits(E[arm])
        if mode:                          # some visits do not take place
            day, u = near(s - 144, l + 145) / base, rng.random(len(s)); go = {'few': u * (.3 + day) < .5, 'many': u < day / 1.5, 'fade': u < .6 + (near(s - 72, s) - near(l + 1, l + 73)) / base / 2, 'taken': u < .3 + 1.5 * near(s, l + 1)}[mode]
            for a, b in zip(s[~go], l[~go]): E[arm][a:b + 1] = 0
        for a, b in zip(s, l) if plant else ():
            r = rng.random() < size
            if plant == 'during': c[a:b + 1] *= 0                           # hidden from the first to the last visitor click
            if plant == 'tail': c[a:b + 1 + 6] *= 0                         # and until 30 min after it
            if plant == 'silent' and r: c[a:b + 1 + W1] *= 0                # quiet from the first visitor click to the end of the scored time
            if plant == 'short' and r: c[a:b + 1 + 6] *= 0                  # clicks back 30 min after the last visitor click
            if plant == 'hide' and r: c[max(a - 2 * HOUR, 0):b + 1 + W1] *= 0       # hidden before, during and after alike
            if plant == 'come' and r: z = c[a:b + 1 + W1]; c[a:b + 1 + W1] = np.where(np.isnan(z), np.nan, np.where(rng.random(len(z)) < .4, 50, z))
    E['c'] = c; return E


WORLDS = [('nothing', '', 0, '', False), ('visitors hide all clicks while they click', 'during', 1, '', True), ('and for 30 min after their last click heard', 'tail', 1, '', True),
          ('both visitors come on days with few beaked whales', '', 0, 'few', True), ('both come on days with many', '', 0, 'many', True), ('pilot whales alone come on days with few', '', 0, 'few', False), ('pilot whales alone come on days with many', '', 0, 'many', False),
          ('both come as beaked whales fade over 6 h', '', 0, 'fade', True), ('pilot whales alone come as they fade', '', 0, 'fade', False), ('beaked whale clicks taken for pilot whales', '', 0, 'taken', False),
          ('30% of pilot visits: hidden before and after alike', 'hide', .3, '', False), ('10% of pilot visits silence all', 'silent', .10, '', False), ('15% of pilot visits silence all', 'silent', .15, '', False), ('20% of pilot visits silence all', 'silent', .20, '', False),
          ('25% of pilot visits silence all', 'silent', .25, '', False), ('35% of pilot visits silence all', 'silent', .35, '', False), ('50% of pilot visits, clicks back after 30 min', 'short', .5, '', False), ('30% of visits of both kinds silence all', 'silent', .30, '', True),
          ('25% of pilot visits bring clicking beaked whales', 'come', .25, '', False)]


def main():
    folder, cmd = sys.argv[1:3]; D = load(folder)
    if cmd == 'count':
        c = D['c']; r = ~np.isnan(c); print(f'Hatteras: {r.sum() / 288:.0f} days recorded, pieces with clicks: beaked whales {np.mean(c[r] > 0):.3f}, pilot whales {np.mean(D["p"][r] > 0):.3f}, common dolphins {np.mean(D["d"][r] > 0):.3f}')
        for arm, name in (('p', 'pilot whales'), ('d', 'common dolphins')):
            s, l, n = visits(D[arm]); g = n >= MINB; h = l - s < MAXL; a, b = pick(D, arm); w = View(D, arm, False); st = w.st[a]; o = View(D, 'd', False); q = np.r_[0, np.cumsum(D['d'] > 0)]
            m = w.n[np.minimum(b + 1 + W1, w.L)] - w.n[b + 1 + W0]; rec = w.rn[np.minimum(b + 1 + W1, w.L)] - w.rn[b + 1 + W0]; good = (st > 0) & (m >= CLEAN * (W1 - W0))
            print(f'{name}: visits {len(s)}, one piece only {(~g).sum()}, 6 h or longer {(g & ~h).sum()}, pilot whales near {(g & h).sum() - len(a)}, left {len(a)} | 2 h before not recorded {(st < 0).sum()}, no beaked whale before {(st == 0).sum()}, beaked whale before {(st > 0).sum()}; '
                  f'of these time after not recorded {((st > 0) & (rec < CLEAN * (W1 - W0))).sum()}, other dolphins in more than half of it {((st > 0) & (rec >= CLEAN * (W1 - W0)) & ~good).sum()}, left {good.sum()} on {len(np.unique(a[good] // 288))} days in {len(np.unique(a[good] // 2016))} weeks'
                  f' | length in minutes, quarters {(np.percentile(b[good] - a[good] + 1, [25, 50, 75]) * 5).astype(int).tolist()} | by deployment {np.bincount(D["dep"][a[good]]).tolist()[1:]}' + (f' | no common dolphin from 75 min before to 75 min after {(q[np.minimum(b + GAP + 1, w.L)] - q[a - GAP] == 0)[good].sum()}' if arm == 'p' else ''))
            T, W = table(D, arm); f = T[:, 1] == 1; print(f'  with enough comparison days, so scored: {f.sum()} on {len(np.unique(T[f, 5] // 288))} days in {len(np.unique(T[f, 0]))} weeks (by deployment {np.bincount(T[f, 2].astype(int)).tolist()[1:]}); mirror {(~f).sum()}')
    elif cmd == 'trials':
        n, rng = int(sys.argv[3]), np.random.default_rng(int(sys.argv[4])); names = ('pilot', 'both', 'more', 'no', 'undecided'); print(f'{n} made-up sets a row, seed {sys.argv[4]}\n{"":52s}' + ''.join(f'{x:>10s}' for x in names) + ' | missing, sd; mirror; dolphins, sd; range off 0: pilot, dolphins; visits', flush=True)
        for name, plant, size, mode, both in [w for w in WORLDS if len(sys.argv) < 6 or sys.argv[5] in w[0]]:
            res = [];
            for _ in range(n): E = fake(D, rng, plant, size, mode, both); P, Q = table(E, 'p')[0], table(E, 'd')[0]; res.append((verdict(P, Q, rng, 400), (P[:, 1] == 1).sum(), (Q[:, 1] == 1).sum()))
            c = [r[0]['a'] for r in res]; x = np.array([r[0]['loss'] for r in res]); m, sd = x.mean(0), x.std(0); off = np.mean([(r[0]['range'][0] > 0) | (r[0]['range'][1] < 0) for r in res], 0)
            print(f'{name:52s}' + ''.join(f'{c.count(k) / n:10.2f}' for k in names) + f' | {m[0]:+.3f} {sd[0]:.3f}; {m[1]:+.3f}; {m[4]:+.3f} {sd[4]:.3f}; {off[0]:.2f} {off[4]:.2f}; {np.mean([r[1] for r in res]):.0f} {np.mean([r[2] for r in res]):.0f}', flush=True)
    else:
        P, W = table(D, 'p'); Q, U = table(D, 'd'); show('PLANNED, 15 to 75 min after the last visitor click', P, Q); print('  pilot whale visits left out', W[1], ' mirror', W[-1]); print('  dolphin visits left out', U[1], ' mirror', U[-1])
        for x in np.unique(P[:, 2]):
            a = [(T[(T[:, 2] == x) & (T[:, 1] == d)]) for T, d in ((P, 1), (P, -1), (Q, 1))]; print(f'  deployment {int(x)}: ' + ', '.join(f'{k} {len(t)} visits, missing {1 - t[:, 3].sum() / t[:, 4].sum():+.3f}' for k, t in zip(('pilot whales', 'mirror', 'dolphins, not matched'), a) if len(t)))
        print('Reported only; the word is what the same rule would print')
        show('  number of clicks instead of pieces', *(table(D, k, what='x')[0] for k in 'pd'))
        for x, y in ((0, 3), (3, 9), (9, 15)): show(f'  {x * 5} to {y * 5} min after', *(table(D, k, x=x, y=y)[0] for k in 'pd'))
        show('  no beaked whale in the 2 h before: do fewer arrive?', *(table(D, k, start='without')[0] for k in 'pd'))
        s, l = pick(D, 'p'); q = np.r_[0, np.cumsum(D['d'] > 0)]; g = q[np.minimum(l + GAP + 1, len(D['d']))] - q[s - GAP] == 0; show('  pilot whale visits without common dolphins', table(D, 'p', (s[g], l[g]))[0], Q)
        rng = np.random.default_rng(2); X = []
        for _ in range(1000): E = fake(D, rng); p, q = table(E, 'p')[0], table(E, 'd')[0]; wp, wq = weigh(p, q); L = lambda T, w: 1 - (T[:, 3] * w).sum() / (T[:, 4] * w).sum(); X.append((L(p, p[:, 1] == 1), L(p, p[:, 1] == -1), L(p, wp * (p[:, 1] == 1)) - L(q, wq * (q[:, 1] == 1))))
        X = np.array(X); v = verdict(P, Q, np.random.default_rng(1))['loss']
        for k, o, x in (('pilot whales', v[0], X[:, 0]), ('mirror', v[1], X[:, 1]), ('forward minus mirror', v[0] - v[1], X[:, 0] - X[:, 1]), ('pilot whales minus dolphins', v[2] - v[4], X[:, 2])): print(f'  against 1,000 shifts of the visitor tables, {k}: real {o:+.3f}, shifted {x.mean():+.3f} sd {x.std():.3f}, at least as far from their mean in {np.mean(abs(x - x.mean()) >= abs(o - x.mean())):.3f}')
        G = load(folder, 'GS', 'Gervais'); show("  Gervais' beaked whales at the Gulf Stream site", table(G, 'p')[0], table(G, 'd')[0])


if __name__ == '__main__': main()

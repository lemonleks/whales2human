#!/usr/bin/env python3
"""Do goose-beaked whales click less in the hours after a boat is first heard than at like hours without a boat? Needs numpy.

  python3 -I boats.py Hourly_sums.xlsx count            starts and exclusions; whales are read only in hours before a start
  python3 -I boats.py Hourly_sums.xlsx trials N SEED    made-up starts at hours without man-made sound
  python3 -I boats.py Hourly_sums.xlsx score            the planned score
"""
import re, sys, warnings, zipfile
import xml.etree.ElementTree as ET
import numpy as np

warnings.simplefilter('ignore', RuntimeWarning)          # means of hours that were not recorded
W = 4                                  # hours scored after the start hour, and hours without boat sound before it
DAYS, MINC = 30, 5                     # comparison hours 2 to 30 days away, within 1 h of the time of day, on at least 5 days
BOOT = 4000
SURVEYS = [('2019-04-17', '2019-04-29'), ('2019-05-07', '2019-05-16'), ('2019-07-09', '2019-07-16'), ('2020-09-10', '2020-09-26')]   # whale surveys by boat, table S3 of the paper
EPOCH = np.datetime64('1899-12-30T00')


def load(path):
    """whale, vessel, echosounder and hull ultrasound minutes for every hour; nan where nothing was recorded"""
    z = zipfile.ZipFile(path); n = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; rows = []
    for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(n + 'row'):
        d = {re.match('[A-Z]+', c.get('r')).group(): c.find(n + 'v').text for c in r if c.find(n + 'v') is not None and c.get('t') != 's'}
        if 'A' in d: rows.append([float(d.get(k, 'nan')) for k in 'ABCDE'])
    a = np.array(rows); t = np.round(a[:, 0] * 24).astype(int); g = np.full((4, t[-1] - t[0] + 1), np.nan); g[:, t - t[0]] = a[:, 1:].T
    return g, t[0]


def shift(x, j):
    """x at hour r + j for every r; nan outside"""
    y = np.full(len(x), np.nan); r = np.arange(len(x)) + j; ok = (r >= 0) & (r < len(x)); y[ok] = np.asarray(x, float)[r[ok]]; return y


def around(x, a, c):
    """is x true anywhere from hour r - a to r + c"""
    return np.nansum([shift(x, j) for j in range(-a, c + 1)], 0) > 0


class Hours:
    def __init__(self, whale, boat, echo, ua, t0):
        self.b, self.boat, self.echo, self.ua, self.n = whale, boat, echo, ua, len(whale)
        t = np.arange(self.n) + t0; self.week = t // 168; self.date = EPOCH + t; self.month = self.date.astype('datetime64[M]').astype(int)
        z = whale[whale > 0]; self.cut = np.percentile(z, [100 / 3, 200 / 3]), np.percentile(z, [50])
        rec = ~np.isnan(whale); self.full = np.all([shift(rec, j) == 1 for j in range(-W, W + 1)], 0)
        self.free = self.full & ~around(boat | ua, W, W)                                    # comparison hours: no man-made sound within W hours
        self.start = boat & self.full & ~(around(boat, W, -1)); self.st = {d: self.state(d) for d in (1, -1)}

    def state(self, d):
        """0: no whales in the last hour. Else 3 classes of minutes in that hour times 3 of the hour before it (none, below or above the median). d -1 turns time round"""
        p, q = shift(self.b, -d), shift(self.b, -2 * d); bad = np.isnan(p + q); p, q = np.nan_to_num(p), np.nan_to_num(q)
        return np.where(bad, -1, np.where(p <= 0, 0, 3 * (1 + np.searchsorted(self.cut[0], p)) + np.where(q <= 0, 0, 1 + np.searchsorted(self.cut[1], q))))

    def rows(self, ev, d=1, lags=range(1, W + 1), quiet=False, begin=False, ua=False, any_=False):
        """for each start: week, month, minutes heard and minutes expected, summed over the lags, and the start. quiet: only hours without boat sound"""
        out = []; why = dict(no_whales=0, few_days=0, no_quiet_hour=0); st = self.st[d]; L = list(lags); Y = np.array([shift((self.b > 0) * 1. if any_ else self.b, d * j) for j in L])
        if any_: Y[np.isnan([shift(self.b, d * j) for j in L])] = np.nan
        N = np.array([shift(self.boat, d * j) for j in L]); off = np.concatenate([24 * k + np.arange(-1, 2) for k in range(-DAYS, DAYS + 1) if abs(k) >= 2])
        free = self.full & ~around(self.boat, W, W) & around(self.ua, W, W) if ua else self.free
        for r in ev:
            if (st[r] == 0) != begin: why['no_whales'] += 1; continue
            k = N[:, r] == 0 if quiet else np.ones(len(L), bool)
            if not k.any(): why['no_quiet_hour'] += 1; continue
            i = r + off; i = i[(i >= 0) & (i < self.n)]; i = i[free[i]]
            for f in (lambda z: z, lambda z: z // 3):                                       # the full class, else the class of the last hour alone
                j = i[f(st[i]) == f(st[r])]
                if len(np.unique((j - r + 12) // 24)) >= MINC: out.append((self.week[r], self.month[r], Y[k, r].sum(), Y[np.ix_(k, j)].mean(1).sum(), r)); break
            else: why['few_days'] += 1
        return np.array(out, float).reshape(-1, 5), why


def loss(R): return 1 - R[:, 2].sum() / R[:, 3].sum() if len(R) and R[:, 3].sum() > 0 else np.nan


def drawn(sets, rng, n=BOOT):
    """whole calendar weeks drawn again, the same weeks for all sets"""
    key = np.unique(np.concatenate([R[:, 0] for R in sets])); w = rng.multinomial(len(key), np.full(len(key), 1 / len(key)), n); out = []
    for R in sets:
        g = np.zeros((len(key), 2)); np.add.at(g, np.searchsorted(key, R[:, 0]), R[:, 2:4]); x = w @ g
        with np.errstate(all='ignore'): out.append(1 - x[:, 0] / x[:, 1])
    return out


def verdict(H, ev, rng, n=BOOT):
    A, Q, M = H.rows(ev)[0], H.rows(ev, quiet=True)[0], H.rows(ev, d=-1)[0]; a, q, m = drawn((A, Q, M), rng, n); r = dict(n=len(A), nq=len(Q), nm=len(M), weeks=len(np.unique(A[:, 0])))
    r['loss'], r['lo'], r['hi'] = loss(A), *np.nanpercentile(a, [2.5, 97.5]); r['quiet'], r['qlo'], r['qhi'] = loss(Q), *np.nanpercentile(q, [2.5, 97.5]); r['mirror'] = loss(M); r['over'] = np.nanpercentile(a - m, 5)
    r['less'] = min(loss(A[A[:, 1] != k]) for k in np.unique(A[:, 1]))
    fall = r['lo'] > 0 and r['loss'] >= .08 and r['over'] > 0 and r['less'] >= .04
    r['answer'] = ('yes' if r['qlo'] > 0 else 'fewer, perhaps hidden') if fall else 'no' if r['hi'] < .20 else 'undecided'
    return r


def events(H): return np.flatnonzero(H.start & ~around(H.ua, W, W))


# ---------- made-up starts ----------
def fake(g, t0, H, ev, rng, plant='', size=0., mode=''):
    """every real start moves by whole days to an hour without man-made sound and takes its boat sound of hours 0 to W along. Whale minutes stay as recorded except for what is planted"""
    w = g[0].copy(); new = np.zeros(H.n, bool); taken = np.zeros(H.n, bool); at = []; lev = np.nanmean([shift(H.b, j) for j in range(-W, W + 1)], 0) if mode else None
    for r in ev:
        for _ in range(200):
            k = r + 24 * int(rng.integers(1, 41)) * (1 if rng.random() < .5 else -1)
            if not 0 <= k < H.n or not H.free[k] or taken[k]: continue
            if mode == 'few' and rng.random() < min(.9, lev[k] / 12): continue
            taken[max(0, k - 2 * W):k + 2 * W + 1] = True; pat = H.boat[r:r + W + 1]; new[k:k + W + 1] = pat; at.append(k); i = np.arange(k + 1, k + W + 1)
            if plant == 'thin': w[i] *= 1 - size
            if plant == 'silent' and rng.random() < size: w[i] = 0
            if plant == 'one' and rng.random() < size: w[i[:1]] = 0
            if plant == 'hide': j = np.arange(k, k + W + 1)[pat]; w[j] *= 1 - size
            break
    F = Hours(w, H.boat | new, H.echo, H.ua, t0); F.cut = H.cut; F.st = {d: F.state(d) for d in (1, -1)}
    return F, np.array(sorted(at))


ROWS = [('nothing', '', 0, ''), ('boats come where whales are few', '', 0, 'few'), ('noise hides half of the minutes while it lasts', 'hide', .5, ''), ('noise hides all while it lasts', 'hide', 1., '')]
ROWS += [(f'{int(s * 100)}% of minutes gone for 4 h', 'thin', s, '') for s in (.12, .2, .23, .3, .4)] + [(f'all silent for 4 h after {int(s * 100)}% of starts', 'silent', s, '') for s in (.2, .3, .4)] + [('all silent for 1 h after every start', 'one', 1., '')]


def show(name, R, rng):
    if not len(R): print(f'{name}: no starts'); return
    x = np.nanpercentile(drawn((R,), rng)[0], [2.5, 97.5]); print(f'{name}: {len(R)} starts, {len(np.unique(R[:, 0]))} weeks, heard {R[:, 2].sum():.0f}, expected {R[:, 3].sum():.0f}, missing {loss(R):+.3f} ({x[0]:+.3f} to {x[1]:+.3f})')


def main():
    g, t0 = load(sys.argv[1]); cmd = sys.argv[2]; boat = np.nan_to_num(g[1] + g[2]) > 0; echo = np.nan_to_num(g[2]) > 0; ua = np.nan_to_num(g[3]) > 0
    H = Hours(g[0], boat, echo, ua, t0); ev = events(H); every = np.flatnonzero(H.start); uaev = np.setdiff1d(every, ev); rng = np.random.default_rng(1)
    run = np.array([np.argmin(np.r_[boat[r:r + 200], False]) for r in ev]); has = lambda x, r: np.nan_to_num(x[r:r + W + 1]).any()
    sub = {'with an echosounder in hours 0 to 4': np.array([has(echo, r) for r in ev]), 'without an echosounder in hours 0 to 4': np.array([not has(echo, r) for r in ev]),
           'boat sound in one hour only': run == 1, 'boat sound for 2 hours or more': run >= 2, '15 minutes or more in the start hour': np.nanmax(g[1:3, ev], 0) >= 15,
           'no boat sound for 48 hours before': np.array([not boat[max(0, r - 48):r].any() for r in ev]),
           'without the whale survey dates': np.array([not any(np.datetime64(a) <= H.date[r] < np.datetime64(b) for a, b in SURVEYS) for r in ev])}
    if cmd == 'count':
        rec = ~np.isnan(g[0]); print(f'hours recorded {rec.sum()}, from {H.date[0]} to {H.date[-1]}; with whales {np.mean(g[0][rec] > 0):.3f}; vessel {np.nansum(g[1] > 0)}, echosounder {echo.sum()}, hull ultrasound {ua.sum()}; comparison hours {H.free.sum()}')
        b0 = boat & ~np.r_[False, boat[:-1]]; print(f'boat sound begins {b0.sum()} times; fewer than {W} quiet hours before, or not recorded from -{W} to +{W} h: {b0.sum() - len(every)}; left {len(every)}; hull ultrasound within {W} h {len(uaev)}; left {len(ev)}')
        st = H.st[1]; k = st[ev] > 0; print(f'whales in the hour before: {k.sum()} of {len(ev)} on {len(np.unique((ev[k] + t0) // 24))} days in {len(np.unique(H.week[ev[k]]))} weeks and {len(np.unique(H.month[ev[k]]))} months; with hull ultrasound {np.sum(st[uaev] > 0)} of {len(uaev)}')
        q = np.array([[not boat[r + j] for j in range(1, W + 1)] for r in ev]); print(f'of these with a quiet hour in +1 to +{W}: {np.sum(q[k].any(1))}; quiet hours at +1, +2, +3, +4: {q[k].sum(0)}')
        for n, z in sub.items(): print(f'  {n}: {np.sum(z & k)} with whales before')
        for n, a in (('planned', {}), ('quiet hours', dict(quiet=True))): R, y = H.rows(ev, **a); print(f'{n}: scored {len(R)}, left out {y}')
    if cmd == 'trials':
        n = int(sys.argv[3]); rng = np.random.default_rng(int(sys.argv[4])); print(f'{n} made-up sets a row; answers: yes / fewer, perhaps hidden / no / undecided')
        for name, p, s, m in ROWS:
            V = [verdict(*fake(g, t0, H, ev, rng, p, s, m), rng, 1000) for _ in range(n)]; f = lambda a: np.mean([v['answer'] == a for v in V]); mean = lambda k: np.mean([v[k] for v in V])
            print(f'{name}: {f("yes"):.2f} / {f("fewer, perhaps hidden"):.2f} / {f("no"):.2f} / {f("undecided"):.2f} | starts {mean("n"):.0f}, missing {mean("loss"):+.3f} (sd {np.std([v["loss"] for v in V]):.3f}), quiet hours {mean("quiet"):+.3f}, mirror {mean("mirror"):+.3f}, range above 0 {np.mean([v["lo"] > 0 for v in V]):.2f}', flush=True)
    if cmd == 'score':
        v = verdict(H, ev, rng); print(f'PLANNED: {v["answer"]}. starts {v["n"]} (quiet hours {v["nq"]}, mirror {v["nm"]}), weeks {v["weeks"]}. missing {v["loss"]:+.3f} ({v["lo"]:+.3f} to {v["hi"]:+.3f}); quiet hours {v["quiet"]:+.3f} ({v["qlo"]:+.3f} to {v["qhi"]:+.3f}); '
                                       f'mirror {v["mirror"]:+.3f}; difference, 5% point {v["over"]:+.3f}; smallest without one month {v["less"]:+.3f}')
        print('left out:', H.rows(ev)[1], 'quiet:', H.rows(ev, quiet=True)[1]); print('reported only:')
        for j in range(0, W + 1): show(f'  hour +{j}', H.rows(ev, lags=[j])[0], rng)
        show('  hours +1 and +2', H.rows(ev, lags=[1, 2])[0], rng); show('  share of hours with any whale', H.rows(ev, any_=True)[0], rng); show('  no whales in the hour before', H.rows(ev, begin=True)[0], rng)
        show('  mirror, hours -1 to -4', H.rows(ev, d=-1)[0], rng); show('  hull ultrasound around, start and comparison', H.rows(uaev, ua=True)[0], rng)
        for n, z in sub.items(): show('  ' + n, H.rows(ev[z])[0], rng)


main()

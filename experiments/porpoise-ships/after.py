#!/usr/bin/env python3
"""Checks chosen AFTER the score. Needs numpy and porpoises.py beside it.

  python3 -I after.py DATA RULES clock      ship tables and pile driving against the sound recorder beside recorder 164 (needs Location164_hourly_Broadband_SPL.txt). No porpoises
  python3 -I after.py DATA RULES known      is the published fall of porpoises with ship time in each year of the table, and how much of it would our arrivals carry?
  python3 -I after.py DATA RULES piling     the T-2757 rule by year, with pile driving kept farther away
  python3 -I after.py DATA RULES years      does 2017 differ from 2018 and 2019 by more than chance, and is it the choice of recorders?
  python3 -I after.py DATA RULES dose       the scored arrivals of T-2757, hour by hour, by the ship minutes in that hour
"""
import datetime as dt, importlib.util, os, sys
import numpy as np
sp = importlib.util.spec_from_file_location('porpoises', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'porpoises.py')); P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
AREA = np.pi * 25                        # square km within 5 km
BINS = [(0, 0), (1e-9, 30), (30, 75), (75, 150), (150, 300), (300, 1e9)]


def minutes(folder, D, years):
    """ship minutes and mean distance per recorder and hour"""
    out = {s: (np.zeros(D['n']), np.full(D['n'], np.nan)) for s in D['S']}
    for y in years:
        o = int((dt.datetime(int(y), 1, 1) - D['y0']).total_seconds()) // 3600
        for r in P.rows(folder, f'Hourly_summary_Buffer_5km_POD_location_{y}.txt'):
            if r['Location.ID'] in out: h = o + (int(r['julday']) - 1) * 24 + int(r['hour']) - 1; m, d = out[r['Location.ID']]; m[h] = max(m[h], float(r['duration_min'])); d[h] = float(r['mean_dist'])
    return out


def clock(folder):
    for y in ('2017', '2018', '2019'):
        D = P.load(folder, [y]); n = np.full(D['n'], np.nan)
        for r in P.rows(folder, 'Location164_hourly_Broadband_SPL.txt'):
            if r['Date'][6:10] == y and r['broadband_SPL'][:1].isdigit(): n[int((dt.datetime.strptime(r['Date'], '%d/%m/%Y %H:%M') - D['y0']).total_seconds() // 3600)] = float(r['broadband_SPL'])
        q = D['S']['164']; near = np.convolve(D['pile'], np.ones(7), 'same') > 0; m = n.copy(); m[near] = np.nan
        hp = np.array([m[i] - np.nanmedian(m[max(0, i - 12):i + 13]) if not np.isnan(m[i]) else np.nan for i in range(len(m))]); lag = range(-4, 5)
        for name, x, z in (('ship within 1 km', q['km'] < 1, hp), ('ship within 1.5 km', q['km'] < 1.5, hp), ('pile driving', D['pile'], n)):
            print(y, name, int((x & ~np.isnan(z)).sum()), 'hours; louder than usual by (dB), from 4 hours earlier to 4 hours later', [round(float(np.nanmean(np.roll(z, -l)[x]) - np.nanmean(z)), 1) for l in lag] if (x & ~np.isnan(z)).any() else 'none', flush=True)


def known(folder):
    """hours with ship minutes against hours without a ship at the same recorder, in the same week and the same 4 hours of the day. No pile driving within 24 h. Weeks drawn again"""
    for years in (['2017'], ['2018'], ['2019']):
        D = P.load(folder, years); M = minutes(folder, D, years); pil = np.convolve(D['pile'], np.ones(49), 'same') > 0; t = np.arange(D['n']); wk = (t + D['hours0']) // 168; cell = wk * 6 + t % 24 // 4; W = np.unique(wk)
        for lo, hi in ((0, 3), (3, 5.01)):
            res = []
            for a, b in BINS[1:]:
                g = np.zeros((len(W), 2)); n = 0
                for s, q in D['S'].items():
                    p = (q['p'] > 0) * 1.; m, d = M[s]; ok = ~np.isnan(q['p']) & ~pil; base = ok & (q['ships'] == 0); on = ok & (m > a) & (m <= b) & (d >= lo) & (d < hi); c = cell - cell[0]; k = c.max() + 1
                    nb, sb, no, so = (np.bincount(c[z], v, k) for z, v in ((base, None), (base, p[base]), (on, None), (on, p[on]))); u = nb > 0; n += int(no[u].sum()); w = np.searchsorted(W, np.arange(k) // 6 + wk[0])[u]; np.add.at(g[:, 0], w, so[u]); np.add.at(g[:, 1], w, no[u] * sb[u] / nb[u])
                x = np.random.default_rng(1).multinomial(len(W), np.full(len(W), 1 / len(W)), 2000) @ g; r = np.nanpercentile(1 - x[:, 0] / x[:, 1], [2.5, 97.5]); res.append(f'{int(a)} to {"more" if b > 1e8 else int(b)} min: {1 - g[:, 0].sum() / g[:, 1].sum():+.2f} ({r[0]:+.2f} to {r[1]:+.2f}, {n} h)')
            print(years[0], f'mean distance {lo} to {min(hi, 5)} km, hours with porpoises missing by ship minutes in the hour:', '; '.join(res), flush=True)
    print('What the published model gives for our arrivals (at 2 km: .37 without ships, .02 at 9.8 ship minutes per square km; straight line in log odds between them)')
    s = (np.log(.02 / .98) - np.log(.37 / .63)) / 9.8; f = lambda x: 1 / (1 + np.exp(-(np.log(.37 / .63) + s * x))); print('  one ship within 5 km for the whole hour, at 2 km: hours with porpoises %.3f, missing %+.3f' % (f(60 / AREA), 1 - f(60 / AREA) / .37))
    for years in (['2017'], ['2018', '2019']):
        D = P.load(folder, years); m = P.rules(sys.argv[2])[1]; R = P.Row(D, m); X = R.H.rows(R.ev)[0][:, 4].astype(int); M = minutes(folder, D, years); long = np.concatenate([np.r_[M[k][0], np.zeros(P.PAD)] for k in D['S']]); z = np.array([long[X + j] for j in range(5)])
        print(' ', '+'.join(years), 'ship minutes in hours 0 to +4 of the scored arrivals, mean', np.round(z.mean(1), 0).tolist(), '; missing by the model if every ship were at 2 km', np.round(1 - f(z / AREA).mean(1) / .37, 3).tolist(), 'mean of +1 to +4 %.3f' % (1 - f(z[1:] / AREA).mean() / .37))


def piling(folder):
    for years in (['2017'], ['2018'], ['2019'], ['2018', '2019']):
        for h in (0, 24, 48):
            D = P.load(folder, years)
            if h: D['pile'] = np.convolve(D['pile'], np.ones(2 * h + 1), 'same') > 0
            elif years == ['2018']: pass
            if years == ['2018'] and h: continue
            m = P.rules(sys.argv[2])[1]; R = P.Row(D, m); print(P.say(f'{"+".join(years)}, no pile driving within {h + 4} h', m.verdict(R.H, R.ev, np.random.default_rng(1))), flush=True)
            if years == ['2017'] and not h:
                X = R.H.rows(R.ev)[0]; e = R.hour[X[:, 4].astype(int)]; first = int(np.flatnonzero(D['pile'])[0]); x = np.flatnonzero(D['pile']); gap = np.array([np.min(np.abs(x - i)) for i in e]); after = np.array([(x[x > i][0] - i) if (x > i).any() else 9999 for i in e]); before = np.array([(i - x[x < i][-1]) if (x < i).any() else 9999 for i in e]); g = np.random.default_rng(1)
                for n, z in (('before the first pile of the year', e < first - 24), ('later, pile driving 5 to 24 h away', (e >= first - 24) & (gap <= 24)), ('later, none within 24 h', (e >= first - 24) & (gap > 24)), ('last pile driving 5 to 24 h before', before <= 24), ('next pile driving 5 to 24 h after, none 24 h before', (after <= 24) & (before > 24))): m.show('    ' + n, X[z], g)


def dose(folder):
    for years in (['2017'], ['2018', '2019'], ['2017', '2018', '2019']):
        D = P.load(folder, years); m = P.rules(sys.argv[2])[1]; R = P.Row(D, m); M = minutes(folder, D, years); z = np.zeros(P.PAD); long = np.concatenate([np.r_[M[k][0], z] for k in D['S']]); far = np.concatenate([np.r_[M[k][1], z + np.nan] for k in D['S']]); A = []
        for j in range(5): X = R.H.rows(R.ev, lags=[j])[0]; i = X[:, 4].astype(int) + j; A.append(np.c_[X[:, :5], long[i], far[i]])
        A = np.concatenate(A); g = np.random.default_rng(1); print('+'.join(years), 'hours 0 to +4 of the scored arrivals')
        for lo, hi in ((0, 5.01), (0, 3), (3, 5.01)):
            for a, b in BINS if hi > 5 and lo == 0 else BINS[1:]:
                k = (A[:, 5] >= a) & (A[:, 5] <= b) & ((A[:, 5] == 0) | ((A[:, 6] >= lo) & (A[:, 6] < hi))) if a else A[:, 5] == 0
                if k.sum() >= 20: m.show(f'  mean distance {lo} to {min(hi, 5)} km, ship minutes {int(a)} to {"more" if b > 1e8 else int(b)}, {k.sum()} hours', A[k, :5], g)


def years(folder):
    out = {}
    for y in (['2017'], ['2018', '2019']): D = P.load(folder, y); m = P.rules(sys.argv[2])[1]; R = P.Row(D, m); X = R.H.rows(R.ev)[0]; out[y[0]] = X, np.array(list(D['S']))[R.rec[X[:, 4].astype(int)]], R.hour[X[:, 4].astype(int)] // 24, R.area[X[:, 4].astype(int)]
    a, b = out['2017'], out['2018']; g = np.random.default_rng(1); d = m.drawn((a[0],), g, 20000)[0] - m.drawn((b[0],), g, 20000)[0]; print(f'2017 minus 2018 and 2019: {m.loss(a[0]) - m.loss(b[0]):+.3f}, range {np.percentile(d, 2.5):+.3f} to {np.percentile(d, 97.5):+.3f}, 0 or less in {np.mean(d <= 0):.4f} of the draws')
    both = np.intersect1d(a[1], b[1]); print('recorders scored in both sets', len(both))
    for n, x in (('2017', a), ('2018 and 2019', b)):
        m.show(f'  {n}, these recorders only', x[0][np.isin(x[1], both)], g); m.show(f'  {n}, at the wind farms only', x[0][x[3] < 4], g)
        for lo, hi, w in ((0, 91, 'January to March'), (91, 182, 'April to June'), (182, 273, 'July to September'), (273, 366, 'October to December')): k = (x[2] % 365 >= lo) & (x[2] % 365 < hi); m.show(f'  {n}, {w}', x[0][k], g)


dict(years=years, dose=dose, clock=clock, known=known, piling=piling)[sys.argv[3]](sys.argv[1])

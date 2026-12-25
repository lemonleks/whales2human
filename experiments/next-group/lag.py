"""After the score: is it the distance or the time since the first meeting? And do other big whales show the same?
usage: lag.py FOLDER_WITH_NPZ noaa_10km_1986_2020.rda"""
import sys, os, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
from after import ratio, f
import rread
from prepare import xyz, move, seaclass

H = [0, 1, 2, 4, 15]; W = ((5, 10), (10, 20), (20, 50), (50, 100))
for name in ('pacific', 'atlantic'):
    d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S = attach(sea, pick(d, 1)); r = sea.rate(S, d['sea']); key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64)
    ci = np.searchsorted(sea.crus, S['cru']); Y = np.zeros((len(sea.crus), 4, 5)); E = Y * 0.; both = C.Counter()
    off = (d['kind'] == 1) & (d['son'] == 0); okey = d['scru'].astype(np.int64) * 100000 + d['sday'].astype(np.int64); near_off = C.Counter()
    for i in range(len(key)):
        a, b = np.searchsorted(sea.skey, [key[i], key[i] + 1]); q = sea.order[a:b]; h = (d['T'][q] - S['T'][i]) / 3600; x = chord(S['X'][i], d['Q'][q])
        j = np.flatnonzero((key == key[i]) & ((S['T'] > S['T'][i]) | ((S['T'] == S['T'][i]) & (np.arange(len(key)) > i)))); hj = (S['T'][j] - S['T'][i]) / 3600; y = chord(S['X'][i], S['X'][j]); m = chord(S['P'][i], S['P'][j])
        for w, (lo, hi) in enumerate(W):
            k = (x >= lo) & (x < hi) & (h > 0); np.add.at(E[ci[i], w], np.searchsorted(H, h[k], 'right') - 1, r[q][k]); k = (y >= lo) & (y < hi); np.add.at(Y[ci[i], w], np.searchsorted(H, hj[k], 'right') - 1, 1)
        both['whales 5-20 km apart'] += ((y >= 5) & (y < 20)).sum(); both['of these the ship moved under 5 km'] += ((y >= 5) & (y < 20) & (m < 5)).sum()
        both['whales 10-20 km apart'] += ((y >= 10) & (y < 20)).sum(); both['of these the ship moved 10 km or more'] += ((y >= 10) & (y < 20) & (m >= 10)).sum()
        z = chord(S['X'][i], d['sX'][off & (okey == key[i]) & (d['sT'] > S['T'][i])]); near_off['meetings logged while not searching, 0-5, 5-20, 20-200 km'] += np.array([(z < 5).sum(), ((z >= 5) & (z < 20)).sum(), (z >= 20).sum()])
    print('=====', name.upper(), '| found / expected from other years, by hours since the first meeting'); print('  %-10s' % 'km', *['%-26s' % ('%d-%d h' % (H[q], H[q + 1])) for q in range(4)])
    for w, (lo, hi) in enumerate(W): print('  %-10s' % ('%d-%d' % (lo, hi)), *['%-26s' % ('%d/%.1f = %s' % (Y[:, w, q].sum(), E[:, w, q].sum(), f(ratio(Y[:, w], E[:, w], [q], None))) if E[:, w, q].sum() > .3 else '-') for q in range(4)])
    print('  ', {k: int(v) for k, v in both.items()}); print('  ', {k: list(map(int, v)) for k, v in near_off.items()}, flush=True)

d = dict(np.load(os.path.join(sys.argv[1], 'pacific.npz'))); sea = Sea(d); S = attach(sea, pick(d, 1)); s = rread.load(sys.argv[2])['noaa_10km_1986_2020']['cohorts']['all']['sightings']
code = np.array([str(c) for c in s['species'][2]])[s['species'][1]]; print('===== PACIFIC: other kinds after a sperm whale meeting, rate over that at 100-200 km')
for label, codes in (('big baleen whales', {'070', '071', '072', '073', '074', '075', '076', '099'}), ('beaked whales', {'049', '051', '061'} | {'%03d' % q for q in range(52, 61)})):
    a = np.isin(code, list(codes)) & (s['OnEffort'] == 1); b, D = (s['Bearing'] + s['Course'])[a], s['DistNm'][a] * 1.852; P = xyz(s['Lat'][a], s['Lon'][a]); k = ~np.isnan(b) & ~np.isnan(D); X = P.copy(); X[k] = move(P[k], b[k] % 360, D[k])
    O = attach(sea, dict(X=X, P=P, T=s['DateTime'][a], day=s['DateTime'][a] // 86400, year=s['year'][a], cru=(s['Cruise'] * 10000 + s['year'])[a], sea=seaclass(s['Bft'][a])))
    r = sea.rate(O, d['sea']); key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64); ok = O['cru'].astype(np.int64) * 100000 + O['day'].astype(np.int64); ci = np.searchsorted(sea.crus, S['cru']); Y = np.zeros((len(sea.crus), NR + 1)); E = Y * 0.
    for i in range(len(key)):
        p, q = np.searchsorted(sea.skey, [key[i], key[i] + 1]); q = sea.order[p:q]; q = q[d['T'][q] > S['T'][i]]; j = np.flatnonzero((ok == key[i]) & (O['T'] > S['T'][i]))
        np.add.at(E[ci[i]], ring(chord(S['X'][i], d['Q2'][q])), r[q]); np.add.at(Y[ci[i]], ring(chord(S['X'][i], O['X'][j])), 1)
    print('  %-18s %d sightings |' % (label, a.sum()), ' | '.join('%s: %d/%.1f %s' % (n, Y[:, c].sum(), E[:, c].sum(), f(ratio(Y, E, c, [5]))) for n, c in (('5-20', [1, 2]), ('20-50', [3]), ('50-100', [4]))), '| 100-200: %d/%.1f' % (Y[:, 5].sum(), E[:, 5].sum()))

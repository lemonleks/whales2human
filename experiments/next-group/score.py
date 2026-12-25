"""The planned score. usage: score.py FOLDER_WITH_NPZ"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *

RINGS = ['0-5', '5-10', '10-20', '20-50', '50-100', '100-200']
f = lambda c: '%.2f (%.2f-%s)' % (c[0], c[1], '%.2f' % c[2] if c[2] < 1e8 else 'none')

def along(sea, S):
    """share of meetings followed by another within the next X km of searched track that day; expected share if meetings lay by chance"""
    d = sea.d; r = sea.rate(S, d['sea']); key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64); out = []
    for X in (5, 10, 20, 50, 100):
        n = hit = 0; e = 0.
        for i in range(len(key)):
            a, b = np.searchsorted(sea.skey, [key[i], key[i] + 1]); q = sea.order[a:b]; q = q[d['T'][q] > S['T'][i]]
            c = np.cumsum(d['w'][q])
            if not len(c) or c[-1] < X: continue
            end = d['T'][q][np.searchsorted(c, X)]; k = c <= X; j = np.flatnonzero(key == key[i])
            n += 1; hit += bool(((S['T'][j] > S['T'][i]) & (S['T'][j] <= end)).any()); e += 1 - np.exp(-r[q][k].sum())
        out.append((X, n, hit, e))
    return out

for name in ('pacific', 'atlantic'):
    d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2))
    o = count(sea, S, O); ci, V = verdict(o, np.random.default_rng(7), 1000)
    print('\n=====', name.upper(), '| meetings', len(S['T']), '| others', len(O['T']), '| surveys', len(sea.crus))
    print('PLANNED  near:', 'yes' if V['yes'] else 'no' if V['no'] else 'undecided', '| two groups:', V['two groups'], '| steep:', V['steep'], '| wide clump:', V['wide clump'], '| separate from km:', V['apart'] or 'none')
    for k in ('N', 'M', 'P', 'N other species', 'N/other', 'N fixed place', 'N/fixed', 'N not the same group', 'M other species', 'M/other', 'M fixed place', 'M/fixed', 'M - half N'): print('  %-22s %s' % (k, f(ci[k])))
    print('found / expected and rate over that at 100-200 km, by ring')
    for k, t in (('own', 'later the same day'), ('far_from_reach', 'the same, not one group'), ('own_before', 'before, the same day'), ('nextday', 'next day'), ('other', 'other kinds, later'), ('fixed', 'other years')):
        Y, E = o[k][0].sum(0), o[k][1].sum(0); print('  %-24s' % t, ' | '.join('%s: %d/%.1f %s' % (RINGS[q], Y[q], E[q], f(ci[k, q])) for q in range(NR)))
    print('against the same waters in other years: 0-50, 50-100, 100-200 km')
    for k in ('own', 'nextday'): print('  %-10s' % k, *[f(ci[k, 'level%s' % q]) for q in ('050', '50', '100')])
    print('next X km of track: X, meetings with that much track left, followed by another, expected by chance')
    for X, n, h, e in along(sea, S): print('  %3d km %4d  %3d = %4.1f%%   %4.1f%%' % (X, n, h, 100 * h / n, 100 * e / n))
    tot = o['own'][0][:, NEAR].sum(1); big = np.argsort(-tot)[:3]; print('surveys with most near pairs', [(int(sea.crus[q]), int(tot[q])) for q in big])
    for q in big[:2]:
        o2 = {k: [a[np.arange(len(a)) != q] for a in v] for k, v in o.items()}; c2, V2 = verdict(o2, np.random.default_rng(8), 1000)
        print('  without', int(sea.crus[q]), 'N', f(c2['N']), 'M', f(c2['M']), 'P', f(c2['P']), 'near', 'yes' if V2['yes'] else 'no' if V2['no'] else 'undecided', 'steep', V2['steep'], 'wide', V2['wide clump'], 'separate from', V2['apart'] or 'none')

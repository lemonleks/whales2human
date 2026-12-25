"""After the score: hold the time still. Of the meetings 1 to 2 hours after the first one, is the rate at 5-20 km higher than at 20-50 km?
Sight that comes and goes with time cannot make that difference. usage: samehour.py FOLDER_WITH_NPZ TRIALS"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
from after import ratio, f
from synthetic import invent, WORLDS

def held(sea, S, lo=1, hi=2):
    d = sea.d; r = sea.rate(S, d['sea']); key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64); ci = np.searchsorted(sea.crus, S['cru']); Y = np.zeros((len(sea.crus), 2)); E = Y * 0.
    for i in range(len(key)):
        a, b = np.searchsorted(sea.skey, [key[i], key[i] + 1]); q = sea.order[a:b]; j = np.flatnonzero(key == key[i])
        for M, h, x, v in ((E, d['T'][q], chord(S['X'][i], d['Q'][q]), r[q]), (Y, S['T'][j], chord(S['X'][i], S['X'][j]), np.ones(len(j)))):
            h = (h - S['T'][i]) / 3600; k = (h >= lo) & (h < hi); M[ci[i], 0] += v[k & (x >= 5) & (x < 20)].sum(); M[ci[i], 1] += v[k & (x >= 20) & (x < 50)].sum()
    return Y, E

for name in ('pacific', 'atlantic'):
    d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); Y, E = held(sea, S)
    print(name, '| 1 to 2 hours later: 5-20 km %d found, %.1f expected; 20-50 km %d, %.1f | first over second %s' % (Y[:, 0].sum(), E[:, 0].sum(), Y[:, 1].sum(), E[:, 1].sum(), f(ratio(Y, E, [0], [1]))), flush=True)
    r, r2 = sea.rate(S, d['sea']), sea.rate(O, d['sea'])
    for w in ('independent', 'the same, three times stronger on sperm whales', 'fixed good spots, 25 km', 'clumps, 40 km, x3'):
        rng = np.random.default_rng(11); v = np.array([ratio(*held(sea, invent(sea, r, r2, (len(S['T']), len(O['T'])), WORLDS[w], rng)[0]), [0], [1], B=300) for _ in range(int(sys.argv[2]))])
        print('  made-up sea: %-48s median %.2f, lower limit above 1 in %d%%' % (w, np.median(v[:, 0]), round(100 * (v[:, 1] > 1).mean())), flush=True)

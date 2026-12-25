"""Reviewer's planted artefact: no link between groups at all, but one group is spread over some km and written down as several rows.
Uses the author's own invent(), count() and verdict() on purpose, to see what his rule says. usage: review_spread.py FOLDER_WITH_NPZ TRIALS"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
from prepare import move
from synthetic import invent
def spread(sea, S, sd, mean, rng):
    """every meeting is one whale of a group; Poisson(mean) further whales lie round it (sd km each way) and are met where the ship passes within 5 km of them, within 3 h"""
    d = sea.d; out = {k: list(v) for k, v in S.items()}
    for i in range(len(S['T'])):
        for _ in range(rng.poisson(mean)):
            to = move(S['X'][i][None], rng.uniform(0, 360, 1), np.array([sd * np.sqrt(-2 * np.log(rng.random()))]))[0]; k = int(S['cru'][i]) * 100000 + int(S['day'][i]); a, b = np.searchsorted(sea.skey, [k, k + 1]); q = sea.order[a:b]
            x = chord(d['P'][q], to); ok = (x < 5) & (np.abs(d['T'][q] - S['T'][i]) < 3 * 3600)
            if not ok.any() or chord(S['X'][i], to) < 2: continue
            p = q[ok][x[ok].argmin()]
            for n, v in dict(X=to, P=d['P'][p], T=d['T'][p], day=d['day'][p], year=d['year'][p], cru=d['cru'][p], sea=d['sea'][p], piece=p).items(): out[n].append(v)
    return {k: np.array(v) for k, v in out.items()}
for name in ('atlantic', 'pacific'):
    d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); r, r2 = sea.rate(S, d['sea']), sea.rate(O, d['sea']); n = len(S['T'])
    for sd, mean in ((3, 1), (5, 1), (5, 2)):
        rng = np.random.default_rng(42); H = np.zeros(4); X = []; T = int(sys.argv[2])
        for _ in range(T):
            s, o = invent(sea, r, r2, (int(n / (1 + .8 * mean)), len(O['T'])), {}, rng); s = spread(sea, s, sd, mean, rng); ci, V = verdict(count(sea, s, o), rng, 300)
            H += [V['yes'], V['two groups'], V['steep'], V['wide clump']]; X.append([ci['N'][0], ci['N not the same group'][0], ci['M'][0], len(s['T'])])
        print('%-8s spread %d km, %d more whales a group on average | rows %d | N %.2f, N not one group %.2f, M %.2f | near: yes %d%%, two groups %d%%, steep %d%%, wide clump %d%%' % (name, sd, mean, np.median(X, 0)[3], *np.median(X, 0)[:3], *(100 * H / T)), flush=True)
# does the author's later check (one meeting kept per 10 km, rate at 10-20 km) see through it? Real data: Pacific 4.34 (2.63-8.33), Atlantic 2.04 (1.55-3.25)
from after import pairs, ratio, thin
for name in ('atlantic', 'pacific'):
    d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); r, r2 = sea.rate(S, d['sea']), sea.rate(O, d['sea']); n = len(S['T'])
    for sd, mean in ((3, 1), (5, 1), (5, 2)):
        rng = np.random.default_rng(43); X = []
        for _ in range(int(sys.argv[2])):
            s, o = invent(sea, r, r2, (int(n / (1 + .8 * mean)), len(O['T'])), {}, rng); X.append(ratio(*pairs(sea, thin(spread(sea, s, sd, mean, rng), 10)), [2], [5], B=300))
        X = np.array(X); print('%-8s spread %d km, %d more | one meeting per 10 km, rate at 10-20 km: median %.2f (10 to 90%%: %.2f-%.2f), lower limit above 1 in %d%%, as high as the real one in %d%%' % (name, sd, mean, *np.percentile(X[:, 0], [50, 10, 90]), 100 * (X[:, 1] > 1).mean(), 100 * (X[:, 0] >= dict(atlantic=2.04, pacific=4.34)[name]).mean()), flush=True)

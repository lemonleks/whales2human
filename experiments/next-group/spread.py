"""After the review of 25 December 2026: can ONE spread-out group, written as several rows, make the result? Groups here have no link to each other.
Built apart from review_spread.py: every group is a disc, its whales lie evenly in it, and the ship writes each whale down where it passes
nearest, if that is within SEE km and within HOURS of the group's own moment. Counted and judged by the rule of the plan (near.py).
usage: spread.py FOLDER_WITH_NPZ TRIALS"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
from prepare import move
from synthetic import invent
from after import thin, pairs
SEE, HOURS = 5.0, 3.0

def split(sea, S, radius, mates, rng):
    """S: one whale of each group. mates: average number of further whales. The disc's centre is drawn round the first whale."""
    d = sea.d; new = {k: list(v) for k, v in S.items()}
    for i in range(len(S['T'])):
        n = rng.poisson(mates)
        if not n: continue
        k = int(S['cru'][i]) * 100000 + int(S['day'][i]); a, b = np.searchsorted(sea.skey, [k, k + 1]); q = sea.order[a:b]; q = q[np.abs(d['T'][q] - S['T'][i]) < HOURS * 3600]
        mid = move(S['X'][i][None], rng.uniform(0, 360, 1), radius * np.sqrt(rng.random(1)))
        for to in move(np.repeat(mid, n, 0), rng.uniform(0, 360, n), radius * np.sqrt(rng.random(n))):
            x = chord(d['P'][q], to)
            if not len(x) or x.min() > SEE: continue
            p = q[x.argmin()]
            for c, v in dict(X=to, P=d['P'][p], T=d['T'][p], day=d['day'][p], year=d['year'][p], cru=d['cru'][p], sea=d['sea'][p], piece=p).items(): new[c].append(v)
    new = {k: np.array(v) for k, v in new.items()}; keep = np.ones(len(new['T']), bool); last = None         # rows within 2 km of the last kept one are one meeting, as in the plan
    for i in np.lexsort((new['T'], new['day'], new['cru'])):
        if last is not None and new['cru'][i] == new['cru'][last] and new['day'][i] == new['day'][last] and chord(new['X'][i], new['X'][last]) < 2: keep[i] = False
        else: last = i
    return {k: v[keep] for k, v in new.items()}

if __name__ == '__main__':
    B = int(sys.argv[2]); q3 = lambda v: '%.2f (%.2f-%.2f)' % tuple(np.percentile(v, [50, 10, 90]))
    for name in ('pacific', 'atlantic'):
        d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); r, r2 = sea.rate(S, d['sea']), sea.rate(O, d['sea']); n = len(S['T'])
        real, _ = verdict(count(sea, S, O), np.random.default_rng(7), 300); W = [('real data', [real[k][0] for k in ('N', 'M', 'P')])]
        Y, E = pairs(sea, thin(S, 10)); lv = lambda Y, E, k: Y[:, k].sum() / E[:, k].sum() / (Y[:, 5].sum() / E[:, 5].sum()); t10 = lv(Y, E, 2)
        print('=====', name.upper(), '| meetings %d | real: 5-20 km %.2f, 20-50 km %.2f, 50-100 km %.2f; one meeting per 10 km, 10-20 km %.2f' % (n, *W[0][1], t10))
        for radius, mates in ((2, 1), (5, 1), (10, 1), (10, .5), (20, 1), (20, .5), (20, 2)):
            rng = np.random.default_rng(int(1000 * radius + 10 * mates)); m = n
            for _ in range(4): m = int(round(m * n / len(split(sea, invent(sea, r, r2, (m, 1000), {}, rng)[0], radius, mates, rng)['T'])))      # so many groups that the rows come out as many as in the real table
            X = []; H = np.zeros(4); T = []
            for _ in range(B):
                s, o = invent(sea, r, r2, (m, len(O['T'])), {}, rng); s = split(sea, s, radius, mates, rng); ci, V = verdict(count(sea, s, o), rng, 300); H += [V['yes'], V['two groups'], V['steep'], V['wide clump']]
                X.append([ci[k][0] for k in ('N', 'M', 'P')]); T.append(lv(*pairs(sea, thin(s, 10)), 2))
            X = np.array(X); T = np.array(T); T = np.where(np.isfinite(T), T, 1e3)
            print('  radius %2d km, %.1f more whales a group | 5-20 km %s | 20-50 km %s | 50-100 km %s | near yes %d%%, "two groups" %d%%, steep %d%%, wide clump %d%% | 20-50 km as high as real in %d%% | thinned, 10-20 km %s'
                  % (radius, mates, *(q3(X[:, k]) for k in range(3)), *np.round(100 * H / B), round(100 * (X[:, 1] >= W[0][1][1]).mean()), q3(T)), flush=True)

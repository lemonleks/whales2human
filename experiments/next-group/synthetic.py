"""Made-up seas on the real tracks. usage: synthetic.py FOLDER SAMPLE TRIALS [world ...]
Real things kept: every km searched, sea state, the broad map of rich and poor waters (300 km, other years), number of meetings,
angle and distance of sightings. The places and times of the meetings are invented. No real distance between meetings is used."""
import sys, os, time, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
from prepare import merge, move
WORLDS = {
 'independent':                       {},
 'days differ (x2)':                  dict(day=.7),
 'sight comes and goes within hours': dict(vis=.7),
 'the same, three times stronger on sperm whales': dict(vis=.35, vism=3),
 'fixed good spots, 25 km':           dict(fixed=(12, 1.1)),
 'one group logged twice (15%)':      dict(twice=.15),
 'islands, 10 km':                    dict(clump=(6, 1.5)),
 'clumps, 40 km, x3':                 dict(clump=(20, 1.1)),
 'clumps, 40 km, x5':                 dict(clump=(20, 1.6)),
 'clumps, 70 km, x3':                 dict(clump=(35, 1.1)),
 'regions, 550 km, x3':               dict(clump=(275, 1.1))}

def field(P, L, block, rng, K=48):
    """smooth random field, one sd = 1, correlation exp(-x^2/2L^2); a new one for every block"""
    k = rng.normal(0, R / L, (K, 3)); u, b = np.unique(block, return_inverse=True); ph = rng.uniform(0, 2 * np.pi, (len(u), K)); f = np.zeros(len(P))
    for j in range(K): f += np.cos(P @ k[j] + ph[b, j])
    return f * np.sqrt(2 / K)

def invent(sea, r, r2, real, W, rng):
    d = sea.d; n = len(r); g = np.zeros(n); g2 = np.zeros(n); u, day = np.unique(sea.key, return_inverse=True)
    if 'day' in W: v = rng.normal(0, W['day'], len(u))[day]; g += v; g2 += v
    if 'vis' in W: v = field(np.stack([d['T'] / 3600 * 18, 0 * d['T'], 0 * d['T']], 1) / R, 25, day, rng); g += v * W['vis'] * W.get('vism', 1); g2 += v * W['vis']
    if 'fixed' in W: g += W['fixed'][1] * field(d['P'], W['fixed'][0], np.zeros(n, int), rng)
    if 'clump' in W: g += W['clump'][1] * field(d['P'], W['clump'][0], (d['day'] // 10).astype(int) * 100 + d['cru'].astype(int) % 100, rng)
    new = {}; S = []
    for kind, lam, lg, N in ((1, r, g, real[0]), (2, r2, g2, real[1])):
        q = lam * np.exp(lg); q *= N / q.sum(); p = np.flatnonzero(rng.poisson(q)); a = np.flatnonzero((d['kind'] == kind) & (d['son'] == 1)); e = rng.choice(a, len(p))
        X = move(d['P'][p], (d['H'][p] + d['rel'][e]) % 360, d['dist'][e])
        if kind == 1 and 'twice' in W:
            ex = []; ey = []
            for i in np.flatnonzero(rng.random(len(p)) < W['twice']):
                h = rng.uniform(.5, 3); to = move(X[i][None], rng.uniform(0, 360, 1), np.array([rng.uniform(3, 5.5) * h]))[0]
                a_, b_ = np.searchsorted(sea.skey, [sea.key[p[i]], sea.key[p[i]] + 1]); c = sea.order[a_:b_]; c = c[(np.abs(d['T'][c] - d['T'][p[i]] - h * 3600) < 1800) & (chord(d['P'][c], to) < 8)]
                if len(c): ex.append(rng.choice(c)); ey.append(to)
            if ex: p = np.r_[p, ex]; X = np.r_[X, np.array(ey)]
        S.append(dict(sX=X, sP=d['P'][p], sT=d['T'][p] + rng.random(len(p)), sday=d['day'][p], syear=d['year'][p], scru=d['cru'][p], ssea=d['sea'][p], kind=np.full(len(p), kind), son=np.ones(len(p), int), rel=np.zeros(len(p)), dist=np.zeros(len(p)), piece=p))
    m = {k: np.concatenate([s[k] for s in S]) for k in S[0]}; p = m.pop('piece'); m['rel'] = p.astype(float)          # 'rel' carries the piece through merge()
    m, _ = merge(m); out = []
    for kind in (1, 2):
        a = m['kind'] == kind; out.append(dict(X=m['sX'][a], P=m['sP'][a], T=m['sT'][a], day=m['sday'][a], year=m['syear'][a], cru=m['scru'][a], sea=m['ssea'][a], piece=m['rel'][a].astype(int)))
    return out

if __name__ == '__main__':
    d = dict(np.load(os.path.join(sys.argv[1], sys.argv[2] + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); r, r2 = sea.rate(S, d['sea']), sea.rate(O, d['sea'])
    TT = [int(q) for q in sys.argv[3].split(',')]; names = sys.argv[4:] or list(WORLDS); print('sample', sys.argv[2], '| trials', TT, '(first five worlds, others)', flush=True)
    print('%-48s %-20s %-20s %-20s | near yes no steep wide clump two groups | sight place alone | apart from 10 20 50 none' % ('world', 'N 5-20', 'M 20-50', 'P 50-100'))
    for w, name in enumerate(WORLDS):
        if name not in names: continue
        T = TT[0 if w < 5 else -1]; rng = np.random.default_rng(100 + w); H = C.Counter(); X = []; t0 = time.time()
        for _ in range(T):
            s, o = invent(sea, r, r2, (len(S['T']), len(O['T'])), WORLDS[name], rng); ci, V = verdict(count(sea, s, o), rng, 300)
            H.update(k for k, v in V.items() if v and k != 'apart'); H['a%d' % V['apart']] += 1; X.append([ci[k][0] for k in ('N', 'M', 'P')])
        q = np.percentile(np.array(X), [10, 50, 90], axis=0)
        print('%-48s' % name, *['%.2f (%.2f-%.2f)   ' % (q[1, i], q[0, i], q[2, i]) for i in range(3)], '|', *['%3d%%' % round(100 * H[k] / T) for k in ('near', 'yes', 'no', 'steep', 'wide clump', 'two groups')], '|', *['%3d%%' % round(100 * H[k] / T) for k in ('not sight', 'not place')], '|', *['%3d%%' % round(100 * H[k] / T) for k in ('a10', 'a20', 'a50', 'a0')], ' %.1f s a trial' % ((time.time() - t0) / T), flush=True)

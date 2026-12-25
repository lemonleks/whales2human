"""Checks chosen AFTER the score. python3 -I after.py PHOTOS FAMILIES. Needs numpy and neighbour.py beside it."""
import sys, os, importlib.util, collections as C
import numpy as np
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('neighbour', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'neighbour.py')); m = importlib.util.module_from_spec(_s); _s.loader.exec_module(m)
X = m.Data(*sys.argv[1:3]); rng = np.random.default_rng(4); N = 400; F = m.F_
tab = m.tables(X.day, X.times, X.fam); Q = {k: m.cases(tab, *w) for k, w in m.WINDOWS.items()}
only = lambda r, f: [x[:5]+[x[5], x[6]] for x in r if f(x)]
def vote(r):
    c = C.Counter(x[0] for x in r); return [x[:5]+[1/c[x[0]], x[6]] for x in r]
def both(r, B=4000):
    """weeks and families drawn at once"""
    W = {k: i for i, k in enumerate(sorted({m.week(x) for x in r}))}; G = {k: i for i, k in enumerate(sorted({x[2] for x in r}))}
    a = np.array([W[m.week(x)] for x in r]); b = np.array([G[x[2]] for x in r]); w = np.array([x[5] for x in r]); y = np.array([x[3]-x[4] for x in r]); out = []
    for _ in range(B):
        k = w*rng.multinomial(len(W), np.full(len(W), 1/len(W)))[a]*rng.multinomial(len(G), np.full(len(G), 1/len(G)))[b]
        if k.sum() > 0: out.append((k*y).sum()/k.sum())
    return np.quantile(out, [.0125, .9875])
def by(r, unit, B=10000):
    U = {k: i for i, k in enumerate(sorted({unit(x) for x in r}, key=str))}; g = np.array([U[unit(x)] for x in r]); w = np.array([x[5] for x in r]); y = np.array([x[3]-x[4] for x in r])
    A, Z = np.bincount(g, w*y), np.bincount(g, w); k = rng.multinomial(len(U), np.full(len(U), 1/len(U)), size=B); return np.quantile((k@A)/(k@Z), [.0125, .9875])

print('A. Ranges of near minus far by unit, 97.5%, chance not taken off')
for k in Q: r = m.focal(Q[k]); print(k, 'weeks', F(by(r, m.week)), '| families', F(by(r, lambda x: x[2])), '| both at once', F(both(r)), '| whales A', F(by(r, lambda x: x[1])))

print('\nB. One family at a time, over chance; each first day of the family one vote; one family left out')
Z = C.defaultdict(list)
for i in range(N):
    t = m.tables(m.world(X, 'deal', np.random.default_rng([98, i])), X.times, X.fam)
    for k, w in m.WINDOWS.items():
        r = m.focal(m.cases(t, *w))
        for f in {x[2] for x in r}: Z[k, f].append(m.estimate(vote([x for x in r if x[2] == f]))[0])
        for f in 'FATJRNUSV': Z[k, 'without '+f].append(m.estimate(vote([x for x in r if x[2] != f]))[0])
for k in Q:
    r = m.focal(Q[k])
    for f in 'FATJRNUSV':
        for lab, v in ((f, vote([x for x in r if x[2] == f])), ('without '+f, vote([x for x in r if x[2] != f]))):
            d, n, g = m.estimate(v); z = np.array(Z[k, lab]); print(f"{k}, {lab}: {len(v)} cases, {len({x[0] for x in v})} dates, near {100*n:.0f}%, far {100*g:.0f}%, over chance {100*(d-np.nanmean(z)):+.1f}, p {(1+(z >= d).sum())/(1+len(z)):.3f}")

print('\nC. One whale left out altogether (as A, B and C)')
W = sorted({w for d in X.days for c in X.day[d] for w in c[0]})
for k, w in m.WINDOWS.items():
    out = []
    for v in W:
        t = m.tables({d: [[c[0]-{v}, *c[1:]] for c in L] for d, L in X.day.items()}, X.times, X.fam); out.append(100*m.estimate(m.focal(m.cases(t, *w)))[0])
    print(k, 'least', '%+.1f' % min(out), 'most', '%+.1f' % max(out))

print('\nD. The whole planned rule with whales of the published list only')
Y = m.Data(*sys.argv[1:3]); Y.day = {d: [[c[0] & X.listed, *c[1:]] for c in L if c[0] & X.listed] for d, L in X.day.items()}; Y.days = sorted(Y.day)
m.show(m.rule(m.parts(Y.day, Y), m.deals(Y, N, 1), 10000))

print('\nE. Was the pair beside each other before? Only near pairs whose first shared cluster on record is on the first day, later days only')
for k, w in m.WINDOWS.items():
    first = {}
    for d in X.days:
        for c in X.day[d]:
            for a in c[0]:
                for b in c[0]:
                    if a != b: first.setdefault((a, b), d)
    q = []
    for d, f, V, K, G, S, M, E in Q[k]:
        new = np.array([[first.get((a, b)) == d or not K[i, j] for j, b in enumerate(V)] for i, a in enumerate(V)], float); q.append((d, f, V, K*new, G, S, M, E))
    m.row(k, q, rng, .025)

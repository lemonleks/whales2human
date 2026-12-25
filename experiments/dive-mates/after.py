"""Checks chosen AFTER the score.  python3 -I after.py PHOTOS FAMILIES"""
import sys, os, importlib.util as iu, collections as C, datetime as D
import numpy as np
q = iu.spec_from_file_location('mates', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mates.py')); m = iu.module_from_spec(q); q.loader.exec_module(m)
P, F = sys.argv[1:3]; S = m.load(P, F); rng = np.random.default_rng(11); f = [x for x in m.table(S) if x[4]]; r = m.table(S)

def span(v, w, B=10000):
    y = np.array([x[5] for x in v], float); a = np.array([x[3] for x in v]); w = np.array(w, float); o = []
    for col in (0, 8):
        u = {k: i for i, k in enumerate(sorted({x[col] for x in v}))}; g = np.array([u[x[col]] for x in v]); n = len(u); k = rng.multinomial(n, np.full(n, 1/n), size=B)
        s = [k@np.bincount(g, w*z*t, n) for z in (a, ~a) for t in (y, 1)]
        with np.errstate(all='ignore'): e = 100*(s[0]/s[1]-s[2]/s[3])
        o.append(np.quantile(e[np.isfinite(e)], [.025, .975]))
    p, z = 100*(w*y)[a].sum()/w[a].sum(), 100*(w*y)[~a].sum()/w[~a].sum(); return f'mates {p:.0f}, non-mates {z:.0f}, difference {p-z:+.1f}, dates drawn {m.R_(o[0])}, families drawn {m.R_(o[1])}'
cnt = C.Counter((x[0], x[3]) for x in f); ca = C.Counter((x[0], x[3]) for x in r)
print('1. Votes. A, both seen again\n   each date one vote (planned):', span(f, m.weigh(f)), '\n   each pair of dives one vote:', span(f, [1]*len(f)), '\n   root of the number of pairs:', span(f, [cnt[x[0], x[3]]**-.5 for x in f]))
print('   B, the first seen again\n   each date one vote (planned):', span(r, m.weigh(r)), '\n   each pair of dives one vote:', span(r, [1]*len(r)))
print('\n2. Other limits, each date one vote | each pair one vote')
keep = m.SPLIT, m.NEAR
for sp in (10., 15., 20.):
    m.SPLIT = sp; T = m.load(P, F)
    for same in (3., 5., 7., 10.):
        for near in (10., 20., 30.):
            v = [x for x in m.table(T, same=same, near=near) if x[4]]; print(f'   pause {sp:.0f}, tails {same:.0f}, back within {near:.0f}:', m.count(v), '|', '%.0f %.0f %+.0f' % m.gap(v), m.R_(m.ranges(v, 4000, rng)), '|', '%.0f %.0f %+.0f' % m.gap(v, w=np.ones(len(v))))
m.SPLIT, m.NEAR = keep
print('\n3. Minutes between the tails, both seen again: pairs, together again (each pair one vote, each date one vote)')
for mate in (True, False):
    for lo, hi in ((0, 1), (1, 2), (2, 5), (5, 10), (10, 15), (15, 20), (20, 30), (0, 5)):
        v = [x for x in m.table(S, same=hi, atleast=lo) if x[4] and x[3] == mate]
        if v: w = m.weigh(v); print('  ', 'mates' if mate else 'non-mates', f'{lo} to {hi} min: {len(v)} on {len({x[0] for x in v})} dates, {100*np.mean([x[5] for x in v]):.0f}%, {100*sum(a*x[5] for a, x in zip(w, v))/w.sum():.0f}%')
print('\n4. How sure is the NO? Real pairs, dates and families, outcome made up: the two whales of a date share luck, non-mates 40% together')
for d in (0, .1, .15, .2, .25, .3):
    no = up = 0
    for i in range(400):
        luck = {k: rng.normal() for k in {x[0] for x in f}}; y = np.array([(.7*luck[x[0]]+.714*rng.normal()) < Z for x in f for Z in [m.math.sqrt(2)*0+__import__('statistics').NormalDist().inv_cdf(.4+d*x[3])]], float)
        g = m.ranges(f, 400, rng, y); no += g[1] < m.MATTERS; up += g[0] > 0
    print(f'   true difference {100*d:.0f} points: upper end below 25 in {no/4:.0f}%, lower end above 0 in {up/4:.0f}%')
print('\n5. Is the cluster number to be trusted? Number of grown whales noted at the tail, by pair')
A = {}
for z in m.xlsx(P):
    i = (z.get('IDN') or '').strip()
    if z.get('Adults') and z.get('Cluster'): A[int(z['Date'])+m.X0, i, z['Cluster']] = z['Adults']
for mate in (True, False):
    c = C.Counter()
    for x in f:
        if x[3] != mate: continue
        for a in (1, 2):
            v = min((v for v in S.days[x[0]][x[a]] if v[1] is not None), key=lambda v: abs(v[1]-x[6])); c[A.get((x[0], x[a], v[2][0]), '?')] += 1
    print('  ', 'mates' if mate else 'non-mates', dict(sorted(c.items())))
print('\n6. Dates that weigh: pairs, together, on the ten dates with most pairs')
for d, n in C.Counter(x[0] for x in f).most_common(10): print('  ', D.date.fromordinal(d).isoformat(), {k: f'{sum(x[5] for x in f if x[0] == d and x[3] == mm)}/{sum(x[0] == d and x[3] == mm for x in f)}' for k, mm in (('mates', True), ('non-mates', False))}, C.Counter(x[8] for x in f if x[0] == d))
print('\n7. Each pair of dives one vote, the other comparisons')
k, y = m.off_own(S, f, m.allmoments(S)); w = np.ones(len(k)); a = np.array([x[3] for x in k]); print(f"   C, less the pair's share on other dates: mates {100*y[a].mean():+.1f}, non-mates {100*y[~a].mean():+.1f}, difference {100*(y[a].mean()-y[~a].mean()):+.1f}")
u = {t: i for i, t in enumerate(sorted({x[0] for x in k}))}; g = np.array([u[x[0]] for x in k]); K = rng.multinomial(len(u), np.full(len(u), 1/len(u)), size=10000); s = [K@np.bincount(g, z*t, len(u)) for z in (a, ~a) for t in (y, 1)]; print('   dates drawn', m.R_(np.quantile(100*(s[0]/s[1]-s[2]/s[3]), [.025, .975])))
G = []; R2 = np.random.default_rng(5)
base = {d: [(d,)+c+('',) for c in m.cases(S.days[d])] for d in S.days}; live = {d for d in S.days if m.deal(S.days[d], S.fam, R2) is not None}
for i in range(1000):
    v = [x for d in S.days for x in (base[d] if d not in live else [(d,)+c+('',) for c in m.cases(m.deal(S.days[d], S.fam, R2))]) if x[4]]; G.append(m.gap(v, w=np.ones(len(v))))
G = np.array(G); o = m.gap(f, w=np.ones(len(f)))[2]; print('   D, dealt again: mates %.0f, non-mates %.0f, difference %+.1f' % tuple(G.mean(0)), f'against {o:+.1f}, p {(1+(G[:, 2] >= o-1e-9).sum())/1001:.3f}')

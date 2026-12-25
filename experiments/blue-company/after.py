"""Checks chosen after the score of T-2857.   python3 -I after.py BLUE SPERM   (numpy)"""
import sys, os, json, importlib.util, collections as C
import numpy as np
s = importlib.util.spec_from_file_location('blue', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blue.py')); b = importlib.util.module_from_spec(s); s.loader.exec_module(b); y, c = b.y, b.c
S, B = b.table('sperm', sys.argv[2]), b.table('blue', sys.argv[1]); rng = np.random.default_rng(21)
b.use('sperm'); XS = c.Data(S); fs = c.families(XS); RS = {(w, g): c.focal(c.build(XS, {w: b.WINS[w]}, g), w) for w in b.WINS for g in (1, -1)}; SHORT = c.focal(c.build(XS, {'x': (251, 800)}), 'x')
DS = {d: v for d, v in XS.dates.items()}
def again_only(X, lo, hi, kind=None):
    """only B and C that were themselves seen on some date of the window after the first day"""
    k0 = kind or (lambda d, u, v: X.kind(X.day[d][u], X.day[d][v]))
    return y.cases(X, lo, hi, kind=lambda d, u, v: k0(d, u, v) if c.inwin(X.arr[v], d, lo, hi, 1) else None)
AS = {w: again_only(XS, *b.WINS[w]) for w in b.WINS}
b.use('blue'); X = c.Data(B); f = c.families(X)
print('Blue whale less sperm whale, points, 97.5%, all near')
for w in b.WINS:
    r = y.cases(X, *b.WINS[w]); e, q = y.against(r, f, RS[w, 1], fs, 10000, rng, y.points); print(f'  {w}: {100*e:+.1f} ({100*q[0]:+.1f} to {100*q[1]:+.1f})')
    m = y.cases(X, *b.WINS[w], sign=-1); print(f'  {w}, mirror in time against the mirror of sperm whales {100*c.estimate(RS[w, -1])[0]:+.1f}:', b.reading(m, f, RS[w, -1], fs, 10000, rng))
print('Years, both whales had to be seen again in the window'); q = again_only(X, *b.WINS['years']); y.line('blue whales', q, f, rng); b.use('sperm'); y.line('sperm whales', AS['years'], fs, rng); print('  ', b.reading(q, f, AS['years'], fs, 10000, rng))
y.line('sperm whales, 251 to 800 days', SHORT, fs, rng); b.use('blue'); y.line('blue whales, 251 to 800 days', y.cases(X, 251, 800), f, rng)
placed = lambda a, d, e: (a, e) in X.pos; one = lambda x, u, e: u in X.day[e] and b.same(X.day[e][x], X.day[e][u])
print("In one sighting with A again: whales of A's own first sighting (as near) against neighbours (as far)")
for n, (lo, hi) in (('days', (1, 14)), ('1 day', (1, 1)), ('2 to 3', (2, 3)), ('4 to 7', (4, 7)), ('8 to 14', (8, 14)), ('15 to 60', (15, 60)), ('years', (251, 99999))):
    r = y.cases(X, lo, hi, kind=b.mates(X), keep=placed, seen=one); y.line(n, r, f, rng); g = b.pick(X, True); y.line(n+', own sighting against far whales', y.cases(X, lo, hi, kind=g, keep=placed, seen=one), f, rng)
r = y.cases(X, 1, 14, kind=b.mates(X), keep=placed, seen=one); print('  days, 99% range by the widest unit', y.wide(r, f, 10000, rng, y.points, .01)[:2])
r = y.cases(X, 1, 14, kind=b.mates(X), keep=lambda a, d, e: X.moved(a, d, e), seen=one); y.line('days, A 8 km or more away', r, f, rng)
# one whale under two names: first sightings with more names than whales counted, or no count
n = C.defaultdict(set); cnt = {}
for l in open(sys.argv[1]):
    r = json.loads(l); k = r['eventDate'], r['decimalLatitude'], r['decimalLongitude']; n[k].add(r['organismID']); cnt[k] = r['individualCount']
bad = {(k[0][:10], k[1], round(k[2], 2), k[0][11:16]) for k in n if cnt[k] is None or cnt[k] < len(n[k])}
def shaky(d, u, v):
    for h, p, *_ in X.day[d][u]:
        if any(j[0] == h and j[1] == p for j in X.day[d][v]) and (c.D.date.fromordinal(d).isoformat(), p[0], round(p[1], 2), f'{int(h):02d}:{round(h*60)%60:02d}') in bad: return True
    return False
g = b.pick(X, True); print('Own sightings only where at least as many whales were counted as named')
for w in b.WINS: y.line(w, y.cases(X, *b.WINS[w], kind=lambda d, u, v: None if (q := g(d, u, v)) == 'near' and shaky(d, u, v) else q), f, rng)
P = C.defaultdict(set)
for d, v in X.day.items():
    W = sorted(v)
    for i in range(len(W)):
        for j in range(i):
            if b.same(v[W[i]], v[W[j]]): P[W[j], W[i]].add(d)
gap = lambda D, lo, hi: any(lo <= e-d <= hi for d in D for e in D)
print('Pairs ever in one sighting', len(P), 'of them again in one sighting after 1 to 14 days', sum(gap(D, 1, 14) for D in P.values()), 'after 15 to 60', sum(gap(D, 15, 60) for D in P.values()), 'after 251 or more', sum(gap(D, 251, 99999) for D in P.values()), 'first and last date of one season farthest apart, days', sorted((max(D)-min(D) for D in P.values() if 0 < max(D)-min(D) < 200), reverse=True)[:8])
r = y.cases(X, 1, 14, kind=g); print('Days, own sighting: cases with at least one near whale there again', sum(x[2] > 0 for x in r), 'far', sum(x[3] > 0 for x in r), 'of', len(r)); r = y.cases(X, 251, 99999); print('Years, all near: cases near', sum(x[2] > 0 for x in r), 'far', sum(x[3] > 0 for x in r), 'of', len(r))
big = C.Counter(f(x[1]) for x in y.cases(X, 1, 14)); print('Days: cases of the largest family', big.most_common(1)[0][1], 'families', len(big))

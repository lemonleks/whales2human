"""Checks chosen AFTER the score. python3 -I after.py FOLDER [RUNS]"""
import sys, os, collections as C, itertools as I
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import apart as A
from apart import compare, km, row, ci, boot, draws, Table

folder = sys.argv[1]; runs = int(sys.argv[2]) if len(sys.argv) > 2 else 400
E, lost, P, doubles, R, drop = A.prepare(folder)
st = np.array([e['s'] for e in E]); rng = np.random.default_rng(1)
gap = lambda r: abs((E[r[0]]['t']-E[r[1]]['t']).total_seconds())/60
print(f"{'':44s}  pairs dates weeks   alike  other   excess  95% range\n1. Is the ceiling low because time passes, or because of the place?")
S = R['same place']
row('same place, starts within 15 min', E, S, st, rng, lambda r: gap(r) <= 15)
row('same place, 15 to 60 min', E, S, st, rng, lambda r: 15 < gap(r) <= 60)
row('same place, 60 to 120 min', E, S, st, rng, lambda r: gap(r) > 60)
close = lambda e, f: km(e['p'], f['p']) < 5
row('same place, others met within 5 km of it', E, compare(E, P['same place'], P['waters'], extra=close)[0], st, rng)
row('same place, resting or socialising or not', E, S, (st >= 2).astype(int), rng)
row('near, others from near pairs only', E, compare(E, P['near'], P['near'])[0], st, rng)
row('near, others met within 5 km of each place', E, compare(E, P['near'], P['waters'], extra=close)[0], st, rng)

print('\n2. One firm with itself: two different trips on one day')
by = C.defaultdict(list)
for n, e in enumerate(E): by[e['firm'], e['day']].append(n)
def own(lo, hi, kmlo, kmhi):
    out = []
    for v in by.values():
        for a, b in I.combinations(v, 2):
            if E[a]['trip'] != E[b]['trip'] and lo <= abs(E[a]['h']-E[b]['h']) < hi and kmlo <= km(E[a]['p'], E[b]['p']) < kmhi: out.append((a, b))
    return out
allown = own(0, 24, 0, 400)
for name, q in (('one firm, two trips, under 1 km, within 2 h', own(0, 2, 0, 1)), ('one firm, two trips, 3 to 30 km, within 2 h', own(0, 2, 3, 30)), ('one firm, morning and afternoon, 3 to 8 h', own(3, 8, 0, 400))):
    row(name, E, compare(E, q, allown)[0], st, rng)
row('one trip, two encounters', E, compare(E, [(a, b) for v in by.values() for a, b in I.combinations(v, 2) if E[a]['trip'] == E[b]['trip']], allown)[0], st, rng)

print('\n3. Does the sea change what is written? Share of each state, rough minus calm, within firm and month')
g = C.defaultdict(lambda: ([], []))
for n, e in enumerate(E):
    if e['sea'] >= 0: g[e['firm'], e['t'].year, e['t'].month][int(e['sea'] >= 3)].append(n)
for k, name in enumerate(A.STATES):
    d = [((st[r] == k).mean()-(st[c] == k).mean(), min(len(r), len(c))) for c, r in g.values() if len(c) >= 5 and len(r) >= 5]
    x, w = np.array(d).T; b = [np.average(x[i], weights=w[i]) for i in rng.integers(0, len(x), (2000, len(x)))]
    print(f'   {name:12s} {100*np.average(x, weights=w):+5.1f} points ({100*ci(b)[0]:+.1f} to {100*ci(b)[1]:+.1f}), {len(x)} firm-months')

print('\n4. Counted in other ways: every pair weighs the same, or every date and pair of firms')
def weigh(c, how):
    T = Table(E, R[c]); same, exp = T.each(st); x = same-exp; wk = T.week[T.di]
    if how == 'pair': w = np.ones(T.n)
    else:
        n = C.Counter(zip(T.di, T.firms)); w = np.array([1/n[k] for k in zip(T.di, T.firms)])
    return x, w, wk
for how in ('pair', 'date and two firms'):
    res = {c: weigh(c, how) for c in ('same place', 'near', 'far')}
    weeks = np.unique(np.concatenate([v[2] for v in res.values()])); M = rng.multinomial(len(weeks), np.full(len(weeks), 1/len(weeks)), 2000)
    b = {}
    for c, (x, w, wk) in res.items():
        k = np.searchsorted(weeks, wk); num, den = (np.bincount(k, v, len(weeks)) for v in (x*w, w)); b[c] = (M @ num)/(M @ den)
        print(f'   each {how}: {c:11s} {100*np.average(x, weights=w):+5.1f} points ({100*ci(b[c])[0]:+.1f} to {100*ci(b[c])[1]:+.1f})')
    q = b['far']/b['same place']; print(f'   each {how}: far as a share of same place, 95% range {100*ci(q)[0]:+.0f} to {100*ci(q)[1]:+.0f}%')

print(f'\n5. How much common cause could hide behind crews this bad? {runs} made-up tables a row.')
print('   Share of far days = days on which the whales at both places are in one state by a common cause')
W = A.World(E); K = {c: Table(E, R[c]) for c in ('same place', 'near', 'far')}; seen = np.subtract(*K['far'].daily(st)).mean()
for crew in (.25, .35, .42):
    for sea in (0, .3, .4, .5, .6, .7, 1.):
        v, no, tr = [], 0, []
        for _ in range(runs):
            s = W.draw(rng, sea=sea, crew=crew); r, w = A.judge(K, s, rng, 300)
            v.append((r['same place'][0], r['far'][0])); no += w.startswith('NO SHARED')
        v = np.array(v)
        print(f'   crew writes the true state in {crew:.2f}, common cause {sea:.2f} (both places {sea*sea:.2f}): same place {100*v[:,0].mean():5.1f}, far {100*v[:,1].mean():5.1f} points; as low as seen ({100*seen:+.1f}) in {100*(v[:,1] <= seen).mean():5.1f}%; verdict no in {100*no/runs:5.1f}%', flush=True)

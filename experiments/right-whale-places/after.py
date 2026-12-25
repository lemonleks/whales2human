"""Checks chosen after the score of places.py.  python3 -I after.py WORK"""
import datetime as D, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places as p
W = sys.argv[1]; HELD, CHOSE = [2007, 2008, 2011, 2013], [2009, 2010, 2012]; rng = np.random.default_rng(7)

def show(nm, w, M, cut=None, crowded=2, **k):
    def f(v):
        a = v.calls(crowded)
        if cut is not None: q = cut(v, crowded); a = tuple(c[q] for c in a)
        return p.tally(*a, wins=(p.WIN, p.LONG), **k)
    u, n, r = f(w); N = [f(m) for m in M]; out = []
    for c, win in enumerate((p.WIN, p.LONG)):
        z = np.mean([p.ratio(b[:, c], q, win) for _, b, q in N]); a, b = p.spread(u, n[:, c], r * z, win, rng); s = r.sum() * z * (win[1] - win[0]); out.append(f'{n[:, c].sum():5.0f} seen {s:6.1f} due  {n[:, c].sum() / s:.2f} ({a:.2f} to {b:.2f})')
    print(f'{nm:44s} 10-30 s: {out[0]} | 30-90 s: {out[1]}', flush=True)
order = lambda v, c: np.flatnonzero(v.base() & (v.crowd() <= c))[np.argsort(v.o[v.base() & (v.crowd() <= c), 0])]
many = lambda k: lambda v, c: v.o[order(v, c), 3] >= k
steady = lambda yes: lambda v, c: p.steady(*v.calls(c)) == yes

print('--- 1. size of a hidden answer: made-up seasons with a ratio as low as the real 1.108')
T = np.load(os.path.join(W, 'trials.npy'))
for k, nm in enumerate(p.KINDS):
    if 'answers' in nm or nm == 'no link': a = T[T[:, 0] == k, 1]; print(f'   {nm:18s} ratio 1.108 or less in {np.mean(a <= 1.108):.0%} of {len(a)}, 1.108 or more in {np.mean(a >= 1.108):.0%}')
print('--- 2. all years, and years apart')
w = p.load(W, HELD); M = [w.moved(rng) for _ in range(200)]; show('four scored years', w, M)
for y in HELD[1:] + CHOSE: v = p.load(W, [y]); show(str(y), v, [v.moved(rng) for _ in range(200)])
a = p.load(W, HELD + CHOSE); A = [a.moved(rng) for _ in range(200)]; show('all seven years', a, A); show('all seven years, both places steady', a, A, steady(True))
print('--- 3. where does the small excess sit?')
v = p.load(W, [2008]); V = [v.moved(rng) for _ in range(200)]
for nm, x, X in (('four years', w, M), ('2008', v, V)):
    show(nm + ', both places steady', x, X, steady(True)); show(nm + ', neither place steady', x, X, steady(False))
    for k in (6, 7) if nm != '2008' else (6,): show(nm + f', {k} or more recorders', x, X, many(k))
    for lo, hi in ((5, 10), (10, 15), (15, 30)): show(nm + f', {lo} to {hi} km', x, X, lo=lo, hi=hi)
print('--- 4. the nine days of T-2761, 2 to 10 April 2010, our places')
o = p.load(W, [2010]); e = lambda s: D.datetime.fromisoformat(s + 'T05:00+00:00').timestamp(); k = (o.o[:, 0] >= e('2010-04-02')) & (o.o[:, 0] < e('2010-04-11')); new = np.cumsum(k) - 1
o = p.World(o.o[k], o.ta, o.ra, np.where((o.ca >= 0) & k[o.ca], new[o.ca], -1)); O = [o.moved(rng) for _ in range(200)]; b = o.base()
print('   calls', b.sum(), 'crowded at 3 or more recorders', (o.crowd()[b] > 2).sum()); show('nine days, no crowding rule', o, O, crowded=99); show('nine days, with it', o, O)

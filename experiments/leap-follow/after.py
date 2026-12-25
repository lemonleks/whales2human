"""Checks chosen AFTER the score.  python3 -I after.py leaps.py DATA.csv"""
import sys, importlib.util, collections, numpy as np
sp = importlib.util.spec_from_file_location('leaps', sys.argv[1]); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
rng = np.random.default_rng(3); base = {k: getattr(L, k) for k in ('NEAR', 'FAR', 'LAGS', 'Q', 'LQ', 'GAP')}
def show(name, q): print(f"{name:74s} chances {q['n']:4d} days {q['days']:2d}  started {q['seen']:.3f}  expected {q['expected']:.3f}  extra {q['extra']:+.3f} ({q['lo']:+.3f} to {q['hi']:+.3f})  p {q['p']:.3f}", flush=True)
def run(name, G=None, **s):
    kw = s.pop('kw', {})
    for k, v in {**base, **s}.items(): setattr(L, k, v)
    if 'Q' in s: L.LQ = s['Q'] // 10
    H = L.prepare(L.load(sys.argv[2]))[0]; M, C = L.measure(H, {g.name: (g.ev, g.kd) for g in H}, **{'dist': (0, L.FAR), **kw}); show(name, L.judge(M, rng)); return M
M = run('as planned')
d = M[:, 0] - M[:, 1]; n = M[:, 2]; j = [(d.sum() - d[i]) / (n.sum() - n[i]) for i in range(len(d))]; print(f'  one day left out at a time: extra from {min(j):+.3f} to {max(j):+.3f}; largest day has {int(n.max())} of {int(n.sum())} chances')
run('quiet for 5 min instead of 10', Q=300); run('quiet for 15 min', Q=900); run('quiet for 20 min', Q=1200)
run('comparison minutes 12 to 30 min away', LAGS=np.r_[np.arange(-1800, -719, 60), np.arange(720, 1801, 60)])
run('comparison minutes 20 to 75 min away', LAGS=np.r_[np.arange(-4500, -1199, 60), np.arange(1200, 4501, 60)])
run('only comparison minutes before', LAGS=np.arange(-2700, -1199, 60)); run('only comparison minutes after', LAGS=np.arange(1200, 2701, 60))
run('neighbours 1 to 4 km away', kw=dict(dist=(0, 4))); run('with the pairs that came within 1 km', NEAR=0.)
run('leap answered by leap', kw=dict(trigger='B', answer='B')); run('slap answered by slap', kw=dict(trigger='S', answer='S'))
run('neighbour with a calf', kw=dict(want=lambda a, b: b.calf)); run('neighbour without a calf', kw=dict(want=lambda a, b: not b.calf))
run('wind 18 km/h or more at the first group', kw=dict(want=lambda a, b: a.wind >= 18)); run('wind under 18 km/h', kw=dict(want=lambda a, b: a.wind < 18))

print('\nREAL POSITIVE CONTROL: the same whales noted by two teams. The second record must start when the first does')
for k, v in base.items(): setattr(L, k, v)
G = L.load(sys.argv[2]); _, drop, _ = L.prepare(G); by = {g.name: g for g in G}
for g in G: g.pairs = []
for a, b in drop.items():
    A, B = by[a], by[b]; dd = np.nan_to_num(L.km(A.pos, B.pos), nan=np.inf); A.pairs, B.pairs = [(B, dd)], [(A, dd)]
M, C = L.measure([by[x] for p in drop.items() for x in p], {g.name: (g.ev, g.kd) for g in G}); print('  starts used', C['A: starts with at least one usable neighbour'], ' started', M[:, 0].sum(), ' expected', round(M[:, 1].sum(), 2), ' chances', M[:, 2].sum())

print('\nARE GROUPS ACTIVE TOGETHER AT ALL? pair-minutes in which both had acted in the last 10 min, against 999 worlds with every series turned round')
H = L.prepare(L.load(sys.argv[2]))[0]
def both(ev, lo, hi):
    act = {}
    for g in H:
        c = np.cumsum(np.r_[0, np.bincount(ev[g.name][0] // 10, minlength=L.N)[:L.N]]); act[g.name] = (c[L.I + 1] - c[np.maximum(L.I - 60, 0)] > 0) & g.before
    return sum(float((act[a.name] & act[b.name] & (dd >= lo) & (dd < hi)).sum()) / 6 for a in H for b, dd in a.pairs if a.name < b.name)
real = {g.name: (g.ev, g.kd) for g in H}; W = [{g.name: L.turned(g, rng) for g in H} for _ in range(999)]
for lo, hi in ((1, 5), (5, 10), (1, 10), (10, 30)):
    r = both(real, lo, hi); w = np.array([both(x, lo, hi) for x in W]); print(f'  {lo} to {hi} km: {r:.0f} min, by chance {w.mean():.0f} ({np.quantile(w, .025):.0f} to {np.quantile(w, .975):.0f}), p {(1 + (w >= r).sum()) / 1000:.3f}', flush=True)

"""Checks chosen AFTER the score. python -I after.py INPUTS"""
import importlib.util, os, sys, numpy as np, collections as C
sp = importlib.util.spec_from_file_location('grunt', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grunt.py'))
G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
rows = G.chacma(sys.argv[1]); t = G.Table(rows); Y = G.ys(rows)
p2 = lambda v: f'{100 * v:+.2f}'
def odds_range(t, y, B=4000, keep=None):
    keep = np.ones(len(y), bool) if keep is None else keep
    s = t.stratum[t.row][keep]; n = np.zeros((2, t.S)); k = np.zeros((2, t.S)); np.add.at(n, (t.g[keep], s), 1); np.add.at(k, (t.g[keep], s), y[keep])
    N = np.maximum(n.sum(0), 1); a = k[1] * (n[0] - k[0]) / N; b = k[0] * (n[1] - k[1]) / N
    c = G.females(t, np.random.default_rng(1), B); W = c[:, t.sa] * c[:, t.sb]
    with np.errstate(all='ignore'): q = np.nanpercentile((W @ a) / (W @ b), [2.5, 97.5])
    return a.sum() / b.sum(), q
print('1. odds in the same situation, females drawn again')
for l in Y:
    o, q = odds_range(t, Y[l]); print(f'  {l}: x{o:.2f} ({q[0]:.2f} to {q[1]:.2f}); acts {Y[l].sum()}, in mixed situations {int(Y[l][np.isin(t.stratum[t.row], [i for i in range(t.S) if len(set(t.g[t.stratum[t.row] == i])) == 2])].sum())}')
print('2. does the caller only take the turn? friendly act of the other, approaches in which neither the caller acted friendly nor the other gave way')
k = (Y['caller'] == 0) & (Y['gives way'] == 0); d = G.same_pair(t, Y['friendly'], keep=k); o, q = odds_range(t, Y['friendly'], keep=k)
print(f'  {100*d["silent"]:.2f}% without, {100*d["grunt"]:.2f}% with ({p2(d["lo"])} to {p2(d["hi"])}), p {d["p"]:.4f}, odds x{o:.2f} ({q[0]:.2f} to {q[1]:.2f}), {d["rows"]} rows')
k = Y['gives way'] == 0; d = G.same_pair(t, Y['caller'], keep=k)
print(f'   caller, only if the other did not give way: {100*d["silent"]:.1f}% without, {100*d["grunt"]:.1f}% with ({p2(d["lo"])} to {p2(d["hi"])}), p {d["p"]:.4f}')
print('3. each kind of friendly act')
for nm, c in (('caller, friendly to the other', 'NICE_1'), ('caller, handles the infant', 'BABY_1'), ('other, friendly to the caller', 'NICE_2'), ('other, handles the infant', 'BABY_2'), ('other, grunts back', 'GRUNT2'), ('other, threatens', 'AGGR_2'), ('caller threatens', 'AGGR_1')):
    y = np.array([(r['n'] if r['g'] else r['f']) == c for r in rows], int); d = G.same_pair(t, y); u = G.gain(t, y)
    print(f'  {nm}: {y.sum()} acts; same pair {100*d["silent"]:.2f} to {100*d["grunt"]:.2f}%, {p2(d["lo"])} to {p2(d["hi"])}, p {d["p"]:.4f}; unseen pairs {p2(u["gain"])}% ({p2(u["ci"][0])} to {p2(u["ci"][1])})')
print('4. without any one female: gain on unseen pairs, lowest and highest (forecasts not fitted again)')
for l in Y:
    u = G.gain(t, Y[l], B=0); a, b = u['l']; v = [1 - b[(t.fa != i) & (t.fb != i)].sum() / a[(t.fa != i) & (t.fb != i)].sum() for i in range(len(t.fem))]
    fa = [(a[t.fa == i].sum(), b[t.fa == i].sum()) for i in range(len(t.fem)) if a[t.fa == i].sum() > 0]
    print(f'  {l}: {p2(u["gain"])}%, {p2(min(v))} to {p2(max(v))}%; every caller weighted alike {p2(1 - np.mean([y / max(1e-9, x) for x, y in fa]))}% (median {p2(np.median([1 - y / x for x, y in fa]))}%)')
print('5. would the test have noticed at the real, lower rate of friendly acts? 200 made-up tables each')
old = G.made_up; src = open(G.__file__).read()
low = src.replace('fr = L(.02,', 'fr = L(.0065,').replace("ca = L(.05,", "ca = L(.05 * (1 + CALLER * 0),"); assert low != src
ns = {'__name__': 'low', '__file__': G.__file__, 'CALLER': 0}; exec(compile(low, 'low', 'exec'), ns)
for f in (1., 1.5, 2., 3., 5.):
    s = []; rate = []; od = []
    for i in range(200):
        g, y = ns['made_up'](t, np.random.default_rng([7, i]), f=f); y0 = y['friendly']; stay = y['gives way'] == 0
        d = G.same_pair(t, y0, g, B=400, R=999); e = G.same_pair(t, y0, g, B=400, R=999, keep=stay)
        s.append(G.shown(d) and G.shown(e) and d['D'] * e['D'] > 0); rate.append(y0.mean()); od.append(d['odds'])
    print(f'  friendly acts x{f}: SHOWN {100*np.mean(s):.1f}%, friendly acts {100*np.mean(rate):.1f}% of approaches, odds in the same situation x{np.median(od):.2f}, as low as the real one in {100*np.mean(np.array(od) <= G.same_pair(t, Y["friendly"], B=10, R=9)["odds"]):.1f}%', flush=True)
print('6. the published odds for a friendly act of the other in olive baboons (x1.59) at the base rate of each whale test')
import csv
T = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'noes.csv')))); r = np.random.default_rng(3); out = {}
for o in (1.59, 2.89, 1 / .30, 4.53):
    v = []
    for x in T:
        n1, n0 = int(x['with_cue']), int(x['without_cue']); p0 = max(float(x['without_cue_yes']), .5) / n0; q = p0 / (1 - p0) * o; p1 = q / (1 + q)
        k1, k0 = r.binomial(n1, p1, 20000), r.binomial(n0, p0, 20000); f = (k1 + k0) / (n1 + n0)
        v.append(((k1 / n1 - k0 / n0) / np.sqrt(np.maximum(f * (1 - f) * (1 / n1 + 1 / n0), 1e-12)) > 1.645).mean())
    print(f'  odds x{o:.2f}: 80% or more in {sum(a >= .8 for a in v)} of {len(T)}, median {100*np.median(v):.0f}%')
print('7. what gain on unseen pairs can so rare an act give? 8 made-up tables each at the real rate')
for f in (1., 1.5, 2., 3., 5.):
    v = []
    for i in range(8):
        g, y = ns['made_up'](t, np.random.default_rng([7, i]), f=f); v.append(G.gain(t, y['friendly'], g, B=0)['gain'])
    print(f'  friendly acts x{f}: {p2(np.mean(v))}% ({p2(min(v))} to {p2(max(v))})', flush=True)

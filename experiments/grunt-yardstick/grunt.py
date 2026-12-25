"""How much does a baboon's grunt tell about the other's next act?

python -I grunt.py INPUTS --check      layout and counts, no outcome against grunts (chacma)
python -I grunt.py INPUTS --build      olive baboons, the species used to build the method
python -I grunt.py INPUTS --made-up N  whole rule on made-up chacma approaches
python -I grunt.py INPUTS --score      chacma baboons, once
python -I grunt.py INPUTS --thin NOES  the yardstick (after --score)
INPUTS holds silk-2016-chacma-grunts/ and silk-2018-olive-grunts/.
"""
import csv, hashlib, math, os, re, sys, zipfile
import collections as C
import xml.etree.ElementTree as ET
import numpy as np

SEED = 20261225
CH = 'silk-2016-chacma-grunts/Dryad data.txt'
OL = 'silk-2018-olive-grunts/Dryad.xlsx'
SHA = {CH: 'cd0194439e3ab51ad8a5d5f43bf7b8aff10a83483e45ba3d81f8631936922978',
       OL: 'e4f0af8af40dc9cd30aa5e23020144ae598d5b35d32317f7f82ab7bbe00ae327'}
FRIEND = ('NICE_', 'BABY_')
LINES = {'friendly': 'the other does something friendly',
         'gives way': 'the other gives way or submits',
         'caller': 'the caller herself does something friendly'}

# ---------- reading ----------
def path(root, name):
    p = os.path.join(root, name)
    assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == SHA[name], 'other version of ' + name
    return p

def rel(a, b):
    if 9.99 in (a, b): return 'unknown'
    return 'above' if a > b else 'below' if a < b else 'unknown'

def acts(code):
    """What a chacma code says: (friendly act by the other, other gives way, friendly act by the caller)."""
    return (code in ('NICE_2', 'BABY_2'), code in ('DISP_1', 'SUBM_2', 'SUBMV2'), code in ('NICE_1', 'BABY_1'))

def chacma(root):
    rows = []
    for x in csv.DictReader(open(path(root, CH), encoding='latin-1'), delimiter='\t'):
        f, n = x['firstact'], x['nextact']
        if f in ('GRUNT3', 'GRUNT4', 'GRUNTS'): continue            # who grunted is not clear
        g = f == 'GRUNT1'
        k = x['kinship']
        kin = 'mother-daughter' if k in ('KID/MO', 'MOM/KI') else 'sister' if k == 'SIBLIN' else 'none' if k == 'NONKIN' else 'other kin'
        rows.append(dict(a=x['bab1'], b=x['bab2'], ia=x['actorrepro'], ib=x['prtrepro'],
                         rank=rel(float(x['actrank']), float(x['prtrank'])),
                         drank=0. if '9.99' in (x['actrank'], x['prtrank']) else float(x['actrank']) - float(x['prtrank']),
                         kin=kin, dsi=float(x['dsi'] or 0), agg=float(x['aggr_rate'] or 0),
                         g=int(g), next=acts(n if g else f), second=acts(n), f=f, n=n))
    return rows

def olive(root):
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    z = zipfile.ZipFile(path(root, OL))
    ss = [''.join(t.text or '' for t in s.iter(ns + 't')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    out = []
    for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(ns + 'row'):
        d = {}
        for c in r:
            v = c.find(ns + 'v')
            if v is not None: d[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
        out.append(d)
    head, rows = out[0], []
    for d in out[1:]:
        x = {h: d.get(c, '') for c, h in head.items()}
        if '' in (x['actorinfcat'], x['recipinfcat']): continue     # infant not known
        y = tuple(any(x[k] == '1' for k in ks) for ks in
                  (('act2affil_2', 'act2baby_2'), ('act2aggr_1',), ('act2affil_1', 'act2baby_1')))
        rows.append(dict(a=x['actor_id'], b=x['recip_id'], ia=x['actorinfcat'], ib=x['recipinfcat'],
                         rank='above' if x['rankdiffcat'] == '1' else 'below', drank=0.,
                         kin='mother-daughter' if x['kintype'] == '1' else 'none', dsi=1., agg=1.,
                         g=int(x['apprcall']), next=y, second=y, f='', n=x['timeact2']))
    return rows

# ---------- model ----------
class Table:
    """Unique situations (pair, infants, rank, kin, bond) with a design matrix, and the row counts of grunt and act."""
    def __init__(s, rows, g=None):
        key = lambda r: (r['a'], r['b'], r['ia'], r['ib'], r['rank'], r['drank'], r['kin'], r['dsi'], r['agg'])
        s.keys = sorted({key(r) for r in rows}); ix = {k: i for i, k in enumerate(s.keys)}
        s.row = np.array([ix[key(r)] for r in rows]); s.m = len(s.keys)
        s.g = np.array([r['g'] for r in rows])
        s.fem = sorted({f for k in s.keys for f in k[:2]}); fi = {f: i for i, f in enumerate(s.fem)}
        s.fa = np.array([fi[k[0]] for k in s.keys]); s.fb = np.array([fi[k[1]] for k in s.keys])
        cols, pen = [np.ones(s.m)], [0.]
        def add(v, p=1.):
            v = np.asarray(v, float)
            if v.std() > 0: cols.append(v); pen.append(p)
        A = lambda j: np.array([k[j] for k in s.keys])
        ia, ib, rk, kin = A(2), A(3), A(4), A(6)
        s.inf = ~np.isin(ib, ('OTHER', '0'))
        for u in sorted(set(ia))[:-1]: add(ia == u)
        for u in sorted(set(ib))[:-1]: add(ib == u)
        for u in sorted(set(ia))[:-1]:
            for v in sorted(set(ib))[:-1]: add((ia == u) & (ib == v))
        s.above = rk == 'above'
        add(s.above); add(rk == 'unknown'); add(A(5)); add(s.above & s.inf)
        for u in ('mother-daughter', 'sister', 'other kin'): add(kin == u)
        for j in (7, 8):
            v = np.log(A(j).astype(float) + .05); add((v - v.mean()) / (v.std() or 1))
        s.nfix = len(cols)
        for i in range(len(s.fem)): add(s.fa == i, LAMBDA)
        for i in range(len(s.fem)): add(s.fb == i, LAMBDA)
        s.X = np.array(cols).T; s.pen = np.array(pen)
        s.G = np.array([np.ones(s.m), s.inf, s.above], float).T      # the grunt, alone and by infant and rank
        pairs = [tuple(sorted(k[:2])) for k in s.keys]; up = sorted(set(pairs))
        r = np.random.default_rng(SEED); f = r.permutation(len(up)) % 10; pf = dict(zip(up, f))
        s.fold = np.array([pf[p] for p in pairs])
        half = r.permutation(len(s.fem)) % 5; s.ga, s.gb = half[s.fa], half[s.fb]
        st = [(k[0], k[1], k[2], k[3], k[4], k[7]) for k in s.keys]; us = {k: i for i, k in enumerate(sorted(set(st)))}
        s.stratum = np.array([us[k] for k in st]); s.S = len(us)
        s.sa = np.zeros(s.S, int); s.sb = np.zeros(s.S, int); s.sa[s.stratum] = s.fa; s.sb[s.stratum] = s.fb

    def count(s, y, g=None):
        g = s.g if g is None else g
        n = np.zeros((2, s.m)); k = np.zeros((2, s.m))
        np.add.at(n, (g, s.row), 1); np.add.at(k, (g, s.row), y)
        return n, k

LAMBDA = 30.                             # chosen on the olive baboons

def newton(X, n, k, pen, w=None, it=25):
    w = np.zeros(X.shape[1]) if w is None else w.copy()
    if not w.any(): w[0] = math.log((k.sum() + .5) / (n.sum() - k.sum() + .5))
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        g = X.T @ (k - n * p) - pen * w
        H = (X * (n * p * (1 - p))[:, None]).T @ X + np.diag(pen + 1e-9)
        d = np.linalg.solve(H, g); m = np.abs(d).max()
        w += d * min(1., 3. / m if m else 1.)
        if m < 1e-5: break
    return w

def forecasts(t, n, k, told, split='pair', start=None):
    """Held-out chance of the act in every situation, with and without a grunt. Pairs (or females) of the test part are never trained on."""
    P = np.full((2, t.m), np.nan); ws = {}
    parts = [(t.fold == f, t.fold != f) for f in range(10)] if split == 'pair' else \
            [((t.ga == a) & (t.gb == b), ~np.isin(t.ga, (a, b)) & ~np.isin(t.gb, (a, b))) for a in range(5) for b in range(5)]
    for i, (te, tr) in enumerate(parts):
        if not te.any(): continue
        if told:
            X = np.vstack([np.hstack([t.X[tr], 0 * t.G[tr]]), np.hstack([t.X[tr], t.G[tr]])])
            pen = np.concatenate([t.pen, np.ones(3)]); nn, kk = n[:, tr].ravel(), k[:, tr].ravel()
        else:
            X, pen, nn, kk = t.X[tr], t.pen, n[:, tr].sum(0), k[:, tr].sum(0)
        ok = nn > 0
        w = ws[i] = newton(X[ok], nn[ok], kk[ok], pen, None if start is None else start[i])
        for g in (0, 1):
            e = t.X[te] @ w[:t.X.shape[1]] + (g * (t.G[te] @ w[-3:]) if told else 0)
            P[g, te] = 1 / (1 + np.exp(-e))
    return P, ws

def loss(n, k, P):                       # summed squared error of every situation
    return (k * (1 - P) ** 2 + (n - k) * P ** 2).sum(0)

def logloss(n, k, P):
    P = np.clip(P, 1e-6, 1 - 1e-6); return -(k * np.log(P) + (n - k) * np.log(1 - P)).sum(0)

def females(t, r, B):                    # how often every female is drawn, all dyads kept
    return r.multinomial(len(t.fem), np.ones(len(t.fem)) / len(t.fem), size=B)

def gain(t, y, g=None, split='pair', B=2000, start=(None, None)):
    n, k = t.count(y, g)
    P0, w0 = forecasts(t, n, k, False, split, start[0]); P1, w1 = forecasts(t, n, k, True, split, start[1])
    l0, l1 = loss(n, k, P0), loss(n, k, P1)
    out = dict(gain=1 - l1.sum() / l0.sum(), brier0=l0.sum() / n.sum(), brier1=l1.sum() / n.sum(), w=(w0, w1),
               bits=(logloss(n, k, P0).sum() - logloss(n, k, P1).sum()) / n.sum() / math.log(2),
               log=1 - logloss(n, k, P1).sum() / logloss(n, k, P0).sum(), l=(l0, l1))
    if B:
        c = females(t, np.random.default_rng(SEED + 1), B); W = c[:, t.fa] * c[:, t.fb]
        q = 1 - (W @ l1) / (W @ l0); out['ci'] = np.percentile(q, [2.5, 97.5])
        fa = np.array([[l0[t.fa == i].sum(), l1[t.fa == i].sum()] for i in range(len(t.fem))]); nf = np.array([n[:, t.fa == i].sum() for i in range(len(t.fem))])
        ok = nf >= 20; out['better'] = ((fa[ok, 1] < fa[ok, 0]).sum(), ok.sum())
    return out

def same_pair(t, y, g=None, B=2000, R=9999, keep=None):
    """Same caller, same listener, same infants, rank and bond period: share of the act with less without a grunt."""
    g = t.g if g is None else g; s = t.stratum[t.row]
    if keep is not None: g, s, y = g[keep], s[keep], y[keep]
    n = np.zeros((2, t.S)); k = np.zeros((2, t.S)); np.add.at(n, (g, s), 1); np.add.at(k, (g, s), y)
    ok = (n > 0).all(0); n, k = n[:, ok], k[:, ok]; N = n.sum(0); K = k.sum(0)
    w = n[0] * n[1] / N; d = k[1] / n[1] - k[0] / n[0]; D = (w * d).sum() / w.sum()
    r = np.random.default_rng(SEED + 2)
    h = r.hypergeometric(K.astype(int), (N - K).astype(int), n[1].astype(int), size=(R, len(N)))
    q = ((h / n[1] - (K - h) / n[0]) * w).sum(1) / w.sum()
    e = 1e-12; p = min(1, 2 * min((1 + (q >= D - e).sum()) / (R + 1), (1 + (q <= D + e).sum()) / (R + 1)))
    c = females(t, r, B); W = c[:, t.sa[ok]] * c[:, t.sb[ok]]
    with np.errstate(all='ignore'): b = (W @ (w * d)) / (W @ w)
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    base = (w * k[0] / n[0]).sum() / w.sum()
    odds = (k[1] * (n[0] - k[0]) / N).sum() / max((k[0] * (n[1] - k[1]) / N).sum(), 1e-9)
    vy = (K * (N - K) / N).sum(); vg = w.sum(); cv = (w * d).sum()
    return dict(D=D, p=p, lo=lo, hi=hi, silent=base, grunt=base + D, odds=odds, r=cv / math.sqrt(max(vy, 1e-9) * vg),
                strata=int(ok.sum()), rows=int(N.sum()), grunts=int(n[1].sum()))

def shown(d): return d['p'] <= .025 and (d['lo'] > 0 or d['hi'] < 0)

def verdict(d, q, e=None):
    if not shown(d) or (e and not (shown(e) and e['D'] * d['D'] > 0)): return 'NOT SHOWN'
    if q['ci'][0] >= .01: return 'REAL AND LARGE (range of the gain above 1%)'
    if q['ci'][1] < .01: return 'REAL BUT UNDER THE LINE (range of the gain below 1%)'
    return 'REAL, SIZE OPEN'

pc = lambda v: f'{100 * v:+.2f}%'
def tell(name, t, y, stays=None):
    g = None; q, d = gain(t, y, g), same_pair(t, y, g)
    n, k = t.count(y, g)
    print(f'{name}: {int(n.sum())} approaches, {int(n[1].sum())} with a grunt; the act {k[1].sum()/n[1].sum():.3f} with, {k[0].sum()/n[0].sum():.3f} without')
    print(f'  unseen pairs: squared error {q["brier0"]:.5f} to {q["brier1"]:.5f}, taken off {pc(q["gain"])} ({pc(q["ci"][0])} to {pc(q["ci"][1])}); log loss {pc(q["log"])}, {q["bits"]:.4f} bits an approach; better for {q["better"][0]} of {q["better"][1]} callers')
    print(f'  same pair: {d["silent"]:.3f} without, {d["grunt"]:.3f} with, {100*d["D"]:+.2f} points ({100*d["lo"]:+.2f} to {100*d["hi"]:+.2f}), p {d["p"]:.4f}, odds x{d["odds"]:.2f}, r {d["r"]:+.3f}; {d["strata"]} situations, {d["rows"]} rows, {d["grunts"]} grunts')
    e = None if stays is None else same_pair(t, y, keep=stays)
    if e: print(f'  same pair, only if the other did not give way: {e["silent"]:.3f} without, {e["grunt"]:.3f} with, {100*e["D"]:+.2f} points ({100*e["lo"]:+.2f} to {100*e["hi"]:+.2f}), p {e["p"]:.4f}; {e["rows"]} rows')
    print('  verdict:', verdict(d, q, e) if e else 'no vote, ' + verdict(d, q), flush=True)
    return q, d

def ys(rows, which='next'): return {l: np.array([r[which][i] for r in rows], int) for i, l in enumerate(LINES)}

# ---------- mirror ----------
def two_acts(rows):
    empty = ('------', 'LEAVE4', 'LEAVE5', 'LEAVE8', '>30__-')
    return [r for r in rows if r['f'] not in empty and r['n'] not in empty]

def mirror(rows):
    r = [dict(x) for x in two_acts(rows)]
    print(f'mirror: {len(r)} approaches with two acts')
    for name, cue, act in (('grunt first, act after', 'f', 'n'), ('act first, grunt after', 'n', 'f')):
        q = [dict(x, g=int(x[cue] == 'GRUNT1')) for x in r if x[act] != 'GRUNT1']; t = Table(q)      # one other act on each side
        for i, l in enumerate(LINES):
            y = np.array([acts(x[act])[i] for x in q], int); d = same_pair(t, y); u = gain(t, y)
            print(f'  {name:24s} {l:10s} {t.g.sum():5d} grunts; same pair {100*d["D"]:+.2f} points ({100*d["lo"]:+.2f} to {100*d["hi"]:+.2f}) p {d["p"]:.4f}; unseen pairs {pc(u["gain"])} ({pc(u["ci"][0])} to {pc(u["ci"][1])})', flush=True)

# ---------- made-up approaches ----------
def made_up(t, r, f=1., w=1., habit=0., early=False, mood=0., clump=0.):
    """Every approach is a race between a grunt, a friendly act of the other, her giving way, the caller's act and nothing.
    f, w: the grunt multiplies the pace of friendly acts and of giving way. habit: pairs that grunt more are friendlier.
    early: giving way is six times quicker at first and slows to a third every unit of time (a grunt comes later). mood: a hidden mood of the moment
    drives grunts and friendly acts. clump: grunts and acts each come in runs, without a link."""
    N = len(t.row); P = {}
    fem = r.normal(0, .5, (4, len(t.fem))); par = {k: r.normal(0, .6, 3) for k in {tuple(x[:2]) for x in t.keys}}
    pe = np.array([par[tuple(k[:2])] for k in t.keys]); c = t.row
    lat = r.normal(0, 1, N) * mood
    def runs():                          # runs of about three neighbouring rows of one situation
        o = np.argsort(c + r.random(N) * .5, kind='stable'); new = r.random(N) < 1 / 3; new[0] = True
        z = r.normal(0, 1, N)[np.cumsum(new) - 1]; v = np.empty(N); v[o] = z; return v * clump
    L = lambda base, *a: np.exp(math.log(base) + sum(a))
    inf = t.inf[c]; up = t.above[c]
    gr = L(.05, 2.2 * inf, .3 * up, fem[0][t.fa[c]], pe[c, 0], lat, runs())
    fr = L(.02, .2 * inf, fem[1][t.fb[c]], pe[c, 1] * (1 - habit) + pe[c, 0] * habit, lat, runs())
    wa = L(.12, 1.5 * up - 1.2 * (~up), fem[2][t.fb[c]], pe[c, 2], -lat, runs())
    ca = L(.05, .8 * inf, fem[3][t.fa[c]]); no = np.full(N, .16)
    E = lambda rate: r.exponential(1, N) / rate
    def race(fr, wa, t0):
        tw = E(wa)
        if early:
            H = wa * np.exp(-t0) * 6; u = r.exponential(1, N); v = np.divide(u, H, out=np.full(N, 2.), where=H > 1e-9); tw = np.where(v < 1, -np.log(np.clip(1 - v, 1e-12, 1)), np.inf)
        return np.vstack([E(fr), tw, E(ca), E(no)])
    T0 = race(fr, wa, np.zeros(N)); tg = E(gr); g = (tg < T0.min(0)).astype(int)
    T1 = race(fr * f, wa * w, tg); first = np.where(g == 1, T1.argmin(0), T0.argmin(0))
    return g, {'friendly': (first == 0).astype(int), 'gives way': (first == 1).astype(int)}

WORLDS = [('no link', {}), ('no link, friendly pairs grunt more', dict(habit=1.)), ('no link, grunts and acts in runs', dict(clump=1.)),
          ('trap: giving way comes before a grunt can', dict(early=True)), ('trap: hidden mood of the moment', dict(mood=.7)),
          ('friendly x1.5, giving way x0.67', dict(f=1.5, w=1 / 1.5)), ('friendly x2, giving way x0.5', dict(f=2., w=.5)), ('friendly x3, giving way x0.33', dict(f=3., w=1 / 3))]

def trials(t, N, only=None):
    print(f'{N} made-up tables for the same-pair rule, {max(4, N // 40)} of them with the forecast')
    for name, kw in WORLDS:
        S = C.defaultdict(list); Q = C.defaultdict(list)
        for i in range(N):
            r = np.random.default_rng([SEED, i]); g, y = made_up(t, r, **kw)
            for l in y:
                d = same_pair(t, y[l], g, B=400, R=999); e = same_pair(t, y[l], g, B=400, R=999, keep=y['gives way'] == 0) if l == 'friendly' else d; S[l].append((shown(d) and shown(e) and d['D'] * e['D'] > 0, d['D'], d['p'] <= .025, d['r'], g.mean(), y[l].mean()))
                if i < max(4, N // 40):
                    q = gain(t, y[l], g, B=0); Q[l].append(q['gain'])
        for l in S:
            a = np.array(S[l], float)
            print(f'  {name:44s} {l:10s} shown {100*a[:,0].mean():5.1f}% (chance test alone {100*a[:,2].mean():5.1f}%)  {100*a[:,1].mean():+.2f} points  r {a[:,3].mean():+.3f}  gain {100*np.mean(Q[l]):+.2f}% ({100*min(Q[l]):+.2f} to {100*max(Q[l]):+.2f})  grunts {a[:,4].mean():.2f} acts {a[:,5].mean():.3f}', flush=True)

# ---------- yardstick ----------
def thin(rows, y, sizes, draws=2000):
    """Draw real approaches in the numbers of an earlier test, none twice. Pairs come in random order, each gives grunts and
    silent approaches in the ratio of that test, until both numbers are reached. Then a one-sided test inside pairs at .05.
    Second number: the same draw with the grunts dealt anew inside each pair, so nothing is there to find."""
    d = C.defaultdict(lambda: np.zeros((2, 2), int))
    for i, r in enumerate(rows): d[r['a'], r['b']][r['g'], y[i]] += 1
    T = np.array([v for v in d.values() if v.sum(1).min() > 0]); av0, av1 = T[:, 0].sum(1), T[:, 1].sum(1); s0, s1 = T[:, 0, 1], T[:, 1, 1]
    r = np.random.default_rng(SEED + 3); out = []
    def z(k1, k0, a, b):
        K, N = k1 + k0, a + b; v = (a * b * K * (N - K) / (N * N * np.maximum(N - 1, 1))).sum()
        return SIGN * (k1 - a * K / N).sum() / math.sqrt(v) if v > 0 else 0.
    for n1, n0 in sizes:
        q = n0 / n1; a = np.maximum(1, np.floor(np.minimum(av1, av0 / q))).astype(int); b = np.clip(np.round(a * q), 1, av0).astype(int); hit = np.zeros(2); used = []; got = []
        for _ in range(draws):
            o = r.permutation(len(T)); m = min(len(T), 1 + max(np.searchsorted(np.cumsum(a[o]), n1), np.searchsorted(np.cumsum(b[o]), n0))); o = o[:m]
            x, w = a[o], b[o]; used.append(m); got.append((x.sum(), w.sum()))
            hit[0] += z(r.hypergeometric(s1[o], av1[o] - s1[o], x), r.hypergeometric(s0[o], av0[o] - s0[o], w), x, w) > 1.645
            e = r.hypergeometric(s1[o] + s0[o], av1[o] + av0[o] - s1[o] - s0[o], x + w); f = r.hypergeometric(e, x + w - e, x)
            hit[1] += z(f, e - f, x, w) > 1.645
        out.append((hit[0] / draws, hit[1] / draws, int(np.median(used)), int(np.median([g[0] for g in got])), int(np.median([g[1] for g in got]))))
    return out
SIGN = 1

def main():
    global LAMBDA, SIGN
    root, mode = sys.argv[1], sys.argv[2]
    if mode == '--check':
        for nm, rows in (('olive', olive(root)), ('chacma', chacma(root))):
            t = Table(rows); s = np.zeros((2, t.S)); np.add.at(s, (t.g, t.stratum[t.row]), 1); ok = (s > 0).all(0)
            print(nm, len(rows), 'approaches', t.g.sum(), 'grunts', len({r['a'] for r in rows}), 'callers', len(t.fem), 'females', len({(r['a'], r['b']) for r in rows}), 'directed pairs', len({tuple(sorted((r['a'], r['b']))) for r in rows}), 'pairs;',
                  'same situation with and without:', ok.sum(), 'situations', int(s[:, ok].sum()), 'rows', int(s[1, ok].sum()), 'grunts;', t.m, 'x', t.X.shape[1], 'design;', 'two acts', len(two_acts(rows)) if nm == 'chacma' else '-')
    if mode == '--build':
        rows = olive(root); Y = ys(rows)
        for LAMBDA in (3., 10., 30., 100.):
            t = Table(rows); print('penalty', LAMBDA, {l: round(float(gain(t, Y[l], B=0)['brier0']), 6) for l in Y})
        LAMBDA = 30.; t = Table(rows)
        for l in Y: tell('olive, ' + LINES[l], t, Y[l], Y['gives way'] == 0 if l == 'friendly' else None)
        print('\nonly approaches with a second event within 30 s, as in the paper')
        sub = [r for r in rows if r['n'] and float(r['n']) < 30]; t = Table(sub); Y = ys(sub)
        for l in Y: tell('olive, ' + LINES[l], t, Y[l], Y['gives way'] == 0 if l == 'friendly' else None)
    if mode == '--made-up': trials(Table(chacma(root)), int(sys.argv[3]))
    if mode == '--score': score(chacma(root))
    if mode == '--thin':
        rows = chacma(root); Y = ys(rows); T = list(csv.DictReader(open(sys.argv[3])))
        N = [(int(x['units']), int(x['with_cue']), int(x['without_cue'])) for x in T]
        grid = [(round(.28 * n), n - round(.28 * n)) for n in (30, 50, 100, 200, 300, 500, 700, 1000, 1500, 2000, 3000, 4000)]
        res = {}
        for l, SIGN in (('friendly', 1), ('gives way', -1), ('caller', 1)):
            res[l] = [thin(rows, Y[l], z) for z in ([(a, b) for _, a, b in N], grid)]
        t = Table(rows); r = np.random.default_rng(SEED + 6)
        print('found in draws of the size of each whale test / with the grunts dealt anew / with the same odds at the base rate of the whale test')
        print('| Test | Page | Units | With cue | Without | Pairs drawn | ' + ' | '.join(res) + ' |')
        own = {}
        for l in res:                     # cases taken as independent, 20,000 draws, one-sided .05
            o = same_pair(t, Y[l], B=10, R=9)['odds']; own[l] = []
            for x, (u, n1, n0) in zip(T, N):
                p0 = max(float(x['without_cue_yes']), .5) / n0; q = p0 / (1 - p0) * o; p1 = q / (1 + q)
                k1, k0 = r.binomial(n1, p1, 20000), r.binomial(n0, p0, 20000); f = (k1 + k0) / (n1 + n0)
                z = (k1 / n1 - k0 / n0) / np.sqrt(np.maximum(f * (1 - f) * (1 / n1 + 1 / n0), 1e-12)); own[l].append(((z if o > 1 else -z) > 1.645).mean())
            print(f'(odds used, {l}: x{o:.2f})')
        for i, x in enumerate(T): print('|', x['test'], '|', x['page'], '|', x['units'], '|', x['with_cue'], '|', x['without_cue'], '|', res['friendly'][0][i][2], '|', ' | '.join(f'{100*res[l][0][i][0]:.0f} / {100*res[l][0][i][1]:.0f} / {100*own[l][i]:.0f}%' for l in res), '|')
        for l in res: print(f'{l}: 80% or more in {sum(v[0] >= .8 for v in res[l][0])} of {len(T)} by draws (median {100*np.median([v[0] for v in res[l][0]]):.0f}%, by chance {100*np.median([v[1] for v in res[l][0]]):.0f}%), in {sum(v >= .8 for v in own[l])} of {len(T)} at the own base rate (median {100*np.median(own[l]):.0f}%)')
        print('approaches needed, 28% with a grunt')
        for i, (a, b) in enumerate(grid): print('  ', a + b, 'asked,', sum(res['friendly'][1][i][3:]), 'drawn from', res['friendly'][1][i][2], 'pairs:', {l: f'{100*res[l][1][i][0]:.0f}% (chance {100*res[l][1][i][1]:.0f}%)' for l in res}, flush=True)

def score(rows):
    print('PLANNED SCORE, chacma baboons'); Y = ys(rows); t = Table(rows); keep = {}
    for l in LINES: keep[l] = tell(LINES[l], t, Y[l], Y['gives way'] == 0 if l == 'friendly' else None)
    print('\nPLANNED ROWS WITHOUT A VOTE')
    mirror(rows)
    r = np.random.default_rng(SEED + 4); s = t.stratum[t.row]; o = np.argsort(s, kind='stable')
    for l in LINES:                       # grunts dealt anew among the approaches of the same situation
        G = []
        for _ in range(40):
            g = np.empty_like(t.g); k = np.lexsort((r.random(len(s)), s)); g[o] = t.g[k]
            G.append(gain(t, Y[l], g, B=0, start=keep[l][0]['w'])['gain'])
        print(f'grunts dealt anew within the same situation, {l}: gain {pc(np.mean(G))} (largest {pc(max(G))}), real {pc(keep[l][0]["gain"])}', flush=True)
    for l in LINES:
        q = gain(t, Y[l], split='female'); print(f'neither female seen before, {l}: {pc(q["gain"])} ({pc(q["ci"][0])} to {pc(q["ci"][1])})', flush=True)
    sets = {'second act for all, as in the olive table (fakes a gain, see plan)': (rows, 'second'),
            'no infant with the other': ([x for x in rows if x['ib'] == 'OTHER'], 'next'), 'infant with the other': ([x for x in rows if x['ib'] != 'OTHER'], 'next'),
            'caller ranks above': ([x for x in rows if x['rank'] == 'above'], 'next'), 'caller ranks below': ([x for x in rows if x['rank'] == 'below'], 'next'),
            'not kin': ([x for x in rows if x['kin'] == 'none'], 'next'), 'kin': ([x for x in rows if x['kin'] != 'none'], 'next')}
    for nm, (q, w) in sets.items():
        tt = Table(q); y = ys(q, w)
        for l in LINES:
            d = same_pair(tt, y[l]); u = gain(tt, y[l])
            print(f'{nm}, {l}: {len(q)} rows; unseen pairs {pc(u["gain"])} ({pc(u["ci"][0])} to {pc(u["ci"][1])}); same pair {100*d["silent"]:.1f} to {100*d["grunt"]:.1f}%, {100*d["lo"]:+.2f} to {100*d["hi"]:+.2f}, p {d["p"]:.4f}', flush=True)
    joint = [dict(x, next=tuple(v or (i != 1 and (x['n'] if x['g'] else x['f']) in ('NICE_3', 'BABY_3')) for i, v in enumerate(x['next']))) for x in rows]
    back = [dict(x, next=(x['next'][0] or (x['n'] if x['g'] else x['f']) == 'GRUNT2',) + x['next'][1:]) for x in rows]
    for nm, q in (('joint friendly acts counted', joint), ('a grunt back counted as friendly', back)):
        y = ys(q)['friendly']; d = same_pair(t, y); u = gain(t, y)
        print(f'{nm}: unseen pairs {pc(u["gain"])} ({pc(u["ci"][0])} to {pc(u["ci"][1])}); same pair {100*d["silent"]:.1f} to {100*d["grunt"]:.1f}%, p {d["p"]:.4f}')
    q = [r for r in rows if r['g'] or r['f'] in ('NICE_1', 'BABY_1')]; q = [dict(r, next=acts(r['n'])) for r in q]; tt = Table(q); d = same_pair(tt, ys(q)['gives way'])
    print(f'gives way after a grunt or after a friendly act of the caller: {100*d["silent"]:.1f}% after the act, {100*d["grunt"]:.1f}% after a grunt ({100*d["lo"]:+.2f} to {100*d["hi"]:+.2f}), p {d["p"]:.4f}, {d["rows"]} rows')
    # how many of the silent givings-way would have to be too early for any grunt
    y = Y['gives way']; full = same_pair(t, y, B=10, R=9); r = np.random.default_rng(SEED + 5)
    for q in (.1, .2, .3, .4, .5, .6, .7, .8, .9):
        cut = np.array([not (x['g'] == 0 and v and r.random() < q) for x, v in zip(rows, y)]); sub = [x for x, c in zip(rows, cut) if c]
        d = same_pair(Table(sub), y[cut], B=200, R=999); print(f'without {100*q:.0f}% of the silent givings-way: {100*d["D"]:+.2f} points, p {d["p"]:.3f}')
    print('acts after a grunt', C.Counter(x['n'] for x in rows if x['g']).most_common(12)); print('first acts without', C.Counter(x['f'] for x in rows if not x['g']).most_common(14))

if __name__ == '__main__': main()

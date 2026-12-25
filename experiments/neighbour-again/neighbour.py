"""Does today's neighbour tell tomorrow's neighbour? Named sperm whales off Dominica.

  python3 -I neighbour.py supply PHOTOS FAMILIES              counts only, never who is beside whom on the later day
  python3 -I neighbour.py worlds PHOTOS FAMILIES NAMES N SEED who is beside whom is made up, the rest is real; whole rule N times
  python3 -I neighbour.py score  PHOTOS FAMILIES              the one score
PHOTOS  Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx, FAMILIES  GeneticData_byInd.xlsx. Needs numpy.
"""
import sys, re, math, zipfile, collections as C, datetime as D
import xml.etree.ElementTree as ET
import numpy as np

WINDOWS = {'days': (1, 14), 'years': (251, 99999)}                       # tested; two of them, so 97.5% ranges
CURVE = {'1 to 3': (1, 3), '4 to 14': (4, 14), '15 to 120': (15, 120), '251 to 800': (251, 800), 'over 800': (801, 99999)}
LEVEL, TIMES, LOW, KEEP, SPLIT_H, ALLY_H, REACH_H = 0.025, 1.5, 1.3, 0.5, 2.0, 2.0, 1.0
X0 = D.date(1899, 12, 30).toordinal()

# ------------------------------------------------------------------ reading
def xlsx(path):
    N = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; z = zipfile.ZipFile(path)
    ss = [''.join(t.text or '' for t in si.iter(N+'t')) for si in ET.parse(z.open('xl/sharedStrings.xml')).getroot()] if 'xl/sharedStrings.xml' in z.namelist() else []
    rows = []
    for _, el in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if el.tag != N+'row': continue
        r = {}
        for c in el:
            v = c.findtext(N+'v')
            if v is None: v = ''.join(t.text or '' for t in c.iter(N+'t')) or None
            if v is not None: r[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v)] if c.get('t') == 's' else v
        rows.append(r); el.clear()
    h = rows[0]; return [{h[k]: v for k, v in r.items() if k in h} for r in rows[1:]]

class Data:
    """day -> clusters of grown whales; family of each whale; hours at which each whale was photographed."""
    def __init__(self, photos, families):
        R = xlsx(photos); self.fam = {r['ID#']: r['Social Unit'] for r in xlsx(families) if r.get('Social Unit')}
        self.listed = set(self.fam); rows = []; calf = set()
        for r in R:
            i = (r.get('IDN') or '').strip(); d = int(r['Date'])+X0; t = float(r['TrueTime'])*24; c = r.get('Cluster') or None
            k = (r.get('Class') or '-')[0].upper(); rows.append((i if i.isdigit() and i != '0' else None, d, t, c, k, r.get('Calves') or '', r.get('Organization') or ''))
        self.rows = rows; kind = C.defaultdict(C.Counter)
        for i, d, t, c, k, *_ in rows:
            if i: kind[i, D.date.fromordinal(d).year][k] += 1
        self.grown = {w for w, n in kind.items() if 2*n['C'] <= sum(n.values()) and 2*n['M'] <= sum(n.values())}
        self.team = {}; g = C.defaultdict(list)
        for r in rows:
            if r[6]: self.team[r[1]] = r[6]
            if r[3]: g[r[1], r[3]].append(r)
        self.times = C.defaultdict(lambda: C.defaultdict(list))
        for i, d, t, *_ in rows:
            if i: self.times[d][i].append(t)
        self.extend()
        self.day = C.defaultdict(list)                                   # clusters: [set of whales, first hour, last hour, calf there]
        self.split = 0
        for (d, _), v in sorted(g.items()):
            v.sort(key=lambda r: r[2]); parts = [[v[0]]]
            for a, b in zip(v, v[1:]):
                if b[2]-a[2] > SPLIT_H: parts.append([]); self.split += 1  # a number used again later that day
                parts[-1].append(b)
            for p in parts:
                y = D.date.fromordinal(d).year; W = {r[0] for r in p if r[0] and (r[0], y) in self.grown and r[0] in self.fam}
                if W: self.day[d].append([W, p[0][2], p[-1][2], any(re.search('[1-9]', r[5]) or r[4] == 'C' for r in p)])
        self.days = sorted(self.day)

    def extend(self):
        """a whale not on the published list joins the family with whose listed members it was photographed within 2 h in most years, two at least."""
        al = C.defaultdict(lambda: C.defaultdict(set))
        for d, v in self.times.items():
            for i in v:
                if i in self.listed: continue
                for j in v:
                    if j in self.listed and min(abs(a-b) for a in v[i] for b in v[j]) <= ALLY_H: al[i][self.fam[j]].add(D.date.fromordinal(d).year)
        for i, u in al.items():
            s = sorted((len(y) for y in u.values()), reverse=True)
            if s[0] >= 2 and (len(s) == 1 or s[0] > s[1]): self.fam[i] = max(u, key=lambda k: len(u[k]))

# ------------------------------------------------------------------ matrices of one family on one day
def tables(day, times, fam, nocalf=False, whole=False, reach=False):
    """(day, family) -> whales, together 0/1, known 0/1 (pair can be judged), within reach 0/1."""
    out = {}
    for d, cl in day.items():
        by = C.defaultdict(set)
        for c in cl:
            for w in c[0]: by['all' if whole else fam[w]].add(w)
        for f, W in by.items():
            W = sorted(W); n = len(W)
            if n < 3: continue
            ix = {w: i for i, w in enumerate(W)}; T = np.zeros((n, n)); Z = np.zeros((n, n))
            for c in cl:
                I = [ix[w] for w in c[0] if w in ix]
                for i in I:
                    for j in I:
                        if i != j: (Z if nocalf and c[3] else T)[i, j] = 1
            ok = 1-np.eye(n)
            if nocalf: ok[(Z > 0) & (T == 0)] = 0                          # beside each other only with a calf: neither
            near = np.ones((n, n)) if not reach else np.array([[min(abs(a-b) for a in times[d][x] for b in times[d][y]) <= REACH_H for y in W] for x in W], float)
            out[d, f] = (W, T, ok, near)
    return out

def cases(tab, lo, hi, own=False, reach=False, sign=1, keep=lambda d, e, f: True):
    """per first day and family: whales, K near, ok pairs, S[e] together later, M[e] judged later."""
    byf = C.defaultdict(list)
    for d, f in tab: byf[f].append(d)
    out = []
    for f, ds in sorted(byf.items()):
        ds.sort()
        for d in ds:
            W, K, ok, near = tab[d, f]; ok = ok*near if reach else ok; ix = {w: i for i, w in enumerate(W)}; n = len(W); S, M, E = [], [], []
            for e in ds:
                if not lo <= sign*(e-d) <= hi or not keep(d, e, f): continue
                V, T, o, r = tab[e, f]; m = len(V); a = [i for i, v in enumerate(V) if v in ix]
                if len(a) < 3 or own and m < 4: continue
                L = T
                if own: L = T-(T.sum(0)[None, :]-T)/(m-3)                  # minus B's share with the others; exact in the difference B minus C
                o = o*r if reach else o; b = [ix[V[i]] for i in a]; s, k = np.zeros((n, n)), np.zeros((n, n))
                s[np.ix_(b, b)] = L[np.ix_(a, a)]; k[np.ix_(b, b)] = o[np.ix_(a, a)]; S.append(s*k); M.append(k); E.append(e)
            if S: out.append((d, f, W, K*ok, (1-K)*ok, np.array(S), np.array(M), E))
    return out

def shares(N, F, S, M):
    """N, F: (..., n, n). Per whale A: mean over later days (with a mate and a non-mate there) of near share, far share; nan if none; number of days."""
    kn, kf = np.einsum('pij,eij->pei', N, M), np.einsum('pij,eij->pei', F, M)
    sn, sf = np.einsum('pij,eij->pei', N, S), np.einsum('pij,eij->pei', F, S); ok = (kn > 0) & (kf > 0); q = ok.sum(1)
    with np.errstate(all='ignore'):
        a = np.where(ok, sn/np.where(ok, kn, 1), 0).sum(1)/q; b = np.where(ok, sf/np.where(ok, kf, 1), 0).sum(1)/q
    return a, b, q

def focal(Q):
    """rows (first day, whale A, family, near share, far share, weight, later days). Every first day weighs one."""
    r = []
    for d, f, W, N, F, S, M, E in Q:
        a, b, q = shares(N[None], F[None], S, M)
        r += [[d, W[i], f, a[0, i], b[0, i], 1.0, int(q[0, i])] for i in range(len(W)) if q[0, i]]
    c = C.Counter(x[0] for x in r)
    for x in r: x[5] = 1/c[x[0]]
    return r

def estimate(r):
    if not r: return np.nan, np.nan, np.nan
    w = np.array([x[5] for x in r]); n, f = (sum(w*np.array([x[k] for x in r]))/w.sum() for k in (3, 4)); return n-f, n, f

week = lambda x: (x[0]-1)//7
def interval(r, B, rng, level, what='diff'):
    """the wider of two ranges: weeks of the first day drawn again, or families drawn again."""
    y = np.array([{'diff': x[3]-x[4], 'low': x[3]-LOW*x[4], 'near': x[3], 'far': x[4]}[what] for x in r]); w = np.array([x[5] for x in r]); best = None
    for u in (week, lambda x: x[2]):
        U = {k: i for i, k in enumerate(sorted({u(x) for x in r}, key=str))}; m = len(U)
        if m < 3: continue
        g = np.array([U[u(x)] for x in r]); A, Z = np.bincount(g, w*y, m), np.bincount(g, w, m); k = rng.multinomial(m, np.full(m, 1/m), size=B)
        q = np.quantile((k@A)/(k@Z), [level/2, 1-level/2])
        if best is None or q[1]-q[0] > best[1]-best[0]: best = q
    return best if best is not None else np.array([-np.inf, np.inf])

def exchange(Q, B, rng):
    """names of the first day exchanged within the family of that day, B times; the later days stay."""
    obs = estimate(focal(Q))[0]; tot = np.zeros(B); cnt = np.zeros(B); by = C.defaultdict(list)
    for q in Q: by[q[0]].append(q)
    for d, L in by.items():
        s, k = np.zeros(B), np.zeros(B)
        for _, f, W, N, F, S, M, E in L:
            p = np.argsort(rng.random((B, len(W))), 1); I, J = p[:, :, None], p[:, None, :]; a, b, q = shares(N[I, J], F[I, J], S, M)
            ok = q > 0; s += np.where(ok, np.nan_to_num(a-b), 0).sum(1); k += ok.sum(1)
        tot += np.where(k > 0, s/np.maximum(k, 1), 0); cnt += k > 0
    z = tot/np.maximum(cnt, 1); return (1+(z >= obs-1e-12).sum())/(B+1), z.mean()

PARTS = (('main', {}), ('own', dict(own=True)), ('nocalf', {}))
def parts(day, X):
    """the three comparisons of the rule for both windows: all company, minus B's share with the others, only company without a calf."""
    tab, tabc = tables(day, X.times, X.fam), tables(day, X.times, X.fam, nocalf=True)
    return {(k, l): cases(tabc if l == 'nocalf' else tab, *w, **kw) for k, w in WINDOWS.items() for l, kw in PARTS}

def deals(X, n, seed):
    """what chance gives: whales of a family dealt again among the clusters of the day, n times. (window, part) -> n rows of difference, near, far"""
    Z = C.defaultdict(list)
    for i in range(n):
        for key, Q in parts(world(X, 'deal', np.random.default_rng([99, seed, i])), X).items(): Z[key].append(estimate(focal(Q)))
    return {k: np.array(v) for k, v in Z.items()}

def rule(Q, null, B=1000, seed=1):
    rng = np.random.default_rng(seed); out = {}
    for k in WINDOWS:
        o = out[k] = {}
        for l, _ in PARTS:
            r = focal(Q[k, l]); d, n, f = estimate(r); z = null[k, l]; c = np.nanmean(z, 0)
            o[l] = dict(r=r, near=n, far=f, chance=c, over=d-c[0], ci=interval(r, B, rng, LEVEL)-c[0] if r else np.array([-np.inf, np.inf]), dates=len({x[0] for x in r}), p=(1+(z[:, 0] >= d-1e-12).sum())/(1+len(z)))
        m = o['main']; m['low'] = interval(m['r'], B, rng, LEVEL, 'low')
        link = m['ci'][0] > 0 and m['p'] <= LEVEL and o['own']['ci'][0] > 0 and o['own']['p'] <= LEVEL and o['own']['over'] >= KEEP*m['over']
        o['verdict'] = ('no' if m['low'][1] < 0 and not link else 'undecided' if not link else 'yes, but small' if m['near'] < TIMES*m['far'] else
                        'yes' if o['nocalf']['ci'][0] > 0 else 'yes, shared calf not excluded')
    return out

# ------------------------------------------------------------------ made-up company on the real days
def world(X, name, rng):
    """Real days, whales, clusters, sizes, hours and calves. Whales of one family change places between clusters of one day until who is
    beside whom follows the named world only. Each whale keeps its number of clusters."""
    kind, _, g = name.partition(':'); g = float(g or 1); out = {}
    trait = C.defaultdict(lambda: rng.normal()); pair = C.defaultdict(lambda: rng.normal()); minder = C.defaultdict(lambda: float(rng.random() < .35))
    for d in X.days:
        cl = [[set(c[0]), *c[1:]] for c in X.day[d]]; out[d] = cl; by = C.defaultdict(list)
        for k, c in enumerate(cl):
            for w in sorted(c[0]): by[X.fam[w]].append((k, w))               # sorted since 25 December 2026, after the score: a set's order changes with every start, so chance moved by some tenths of a point
        key = {'fixed': 0, 'week': d//7, 'month': d//30, 'day': d, 'onefamily': 0}.get(kind)
        close = [[m for m, c in enumerate(cl) if m != k and c[1]-a[2] < .25 and a[1]-c[2] < .25] for k, a in enumerate(cl)]
        def pull(w, c):                                                      # how much whale w likes cluster c without itself
            if key is not None:
                if kind == 'onefamily' and X.fam[w] != 'F': return 0.0
                return g*sum(pair[key, min(w, v), max(w, v)] for v in sorted(c[0]) if v != w and X.fam[v] == X.fam[w])
            if kind == 'sociable': return g*trait[w]*len(c[0]-{w})
            if kind == 'calf': return g*minder[w]*c[3]
            return 0.0
        for f, L in by.items():
            if len({w for _, w in L}) < 2 or len({k for k, _ in L}) < 2: continue
            clash = lambda w, k: sum(w in cl[m][0] for m in close[k])
            for step, (i, j) in enumerate(rng.integers(0, len(L), (40*len(L), 2)).tolist()):   # the first 15 rounds are free, so that nothing real is left
                (k, x), (l, y) = L[i], L[j]
                if k == l or x == y or y in cl[k][0] or x in cl[l][0]: continue
                a, b = cl[k], cl[l]; free = step < 15*len(L)
                old = 0 if free else pull(x, a)+pull(y, b); was = 0 if free else clash(x, k)+clash(y, l)
                a[0].remove(x); b[0].remove(y); a[0].add(y); b[0].add(x)
                if not free:                                                 # a whale is not put in two clusters within 15 minutes, unless it was
                    new = pull(y, a)+pull(x, b)
                    if clash(y, k)+clash(x, l) > was or new < old and rng.random() >= math.exp(new-old):
                        a[0].remove(y); b[0].remove(x); a[0].add(x); b[0].add(y); continue
                L[i], L[j] = (k, y), (l, x)
    return out

# ------------------------------------------------------------------ the project's score for forecasts
def logit(A, y, it=40):
    b = np.zeros(A.shape[1])
    for _ in range(it):
        p = 1/(1+np.exp(-np.clip(A@b, -30, 30))); H = (A*(p*(1-p))[:, None]).T@A+1e-2*np.eye(A.shape[1]); s = np.linalg.solve(H, A.T@(y-p)-1e-2*b); b += s
        if abs(s).max() < 1e-7: break
    return b

def skill(tab, lo, hi, rng, B=4000):
    """Every pair photographed on both days: beside each other on the later one? Known: days gone by, size of the family that day, how
    often each of the two was beside others and how often this pair was together before the first day. Then: were they together on it?"""
    hist = C.defaultdict(lambda: [0, 0]); rows = []; byf = C.defaultdict(list)
    for d, f in tab: byf[f].append(d)
    for f, ds in byf.items():
        ds.sort(); snap = {}
        for d in ds:
            W, K, *_ = tab[d, f]; n = len(W); s = lambda k: (hist[k][0]+.3)/(hist[k][1]+2)
            snap[d] = {(W[i], W[j]): (s(W[i])+s(W[j]), s((W[i], W[j])), K[i, j]) for i in range(n) for j in range(i+1, n)}
            for i in range(n):
                hist[W[i]][0] += K[i].sum()/(n-1); hist[W[i]][1] += 1
                for j in range(i+1, n): hist[W[i], W[j]][0] += K[i, j]; hist[W[i], W[j]][1] += 1
        for d in ds:
            for e in ds:
                if lo <= e-d <= hi:
                    for p, (own, past, near) in snap[d].items():
                        if p in snap[e]: rows.append((d, e, math.log(e-d), math.log(len(tab[e, f][0])), own, past, near, snap[e][p][2]))
    Z = np.array(rows, float); w = 1/np.array([C.Counter(Z[:, 0])[d] for d in Z[:, 0]]); yr = np.array([D.date.fromordinal(int(e)).year for e in Z[:, 1]]); y = Z[:, 7]
    one = np.ones(len(Z)); mods = {'base': np.c_[one, Z[:, 2:5]], 'near': np.c_[one, Z[:, 2:5], Z[:, 6]], 'past': np.c_[one, Z[:, 2:6]], 'both': np.c_[one, Z[:, 2:7]]}; err = {}
    for m, A in mods.items():
        q = np.zeros(len(Z))
        for t in np.unique(yr): b = logit(A[yr != t], y[yr != t]); te = yr == t; q[te] = (y[te]-1/(1+np.exp(-np.clip(A[te]@b, -30, 30))))**2
        err[m] = q*w
    U, g = np.unique(Z[:, 0]//7, return_inverse=True); k = rng.multinomial(len(U), np.full(len(U), 1/len(U)), size=B); res = {}
    for a, b in (('base', 'near'), ('base', 'past'), ('past', 'both')):
        s0, s1 = np.bincount(g, err[a]), np.bincount(g, err[b]); res[a+' -> '+b] = (1-s1.sum()/s0.sum(), *np.quantile(1-(k@s1)/(k@s0), [.025, .975]))
    return res, len(Z), len(U)

# ------------------------------------------------------------------ printing
F_ = lambda v: ' to '.join(f'{100*x:+.1f}' for x in v)
def show(o):
    for k, r in o.items():
        m = r['main']; print(f"{k}: whale-days A {len(m['r'])}, whales A {len({x[1] for x in m['r']})}, first dates {m['dates']}, A with one later day {sum(x[6] for x in m['r'])}, by family {dict(C.Counter(x[2] for x in m['r']).most_common())}\n   near over far {m['near']/m['far']:.2f}, near minus {LOW} far ({F_(m['low'])})")
        for l, t in (('main', 'all company'), ('own', "beyond B's share with the others"), ('nocalf', 'only company without a calf')):
            q = r[l]; print(f"   {t}: {len(q['r'])} whale-days, {q['dates']} dates" + ('' if l == 'own' else f", near {100*q['near']:.1f}%, far {100*q['far']:.1f}% (dealt again {100*q['chance'][1]:.1f}% and {100*q['chance'][2]:.1f}%)") + f", difference {100*(q['near']-q['far']):+.1f}, dealt again {100*q['chance'][0]:+.1f}, over chance {100*q['over']:+.1f} ({F_(q['ci'])}), p {q['p']:.4f}")
        print(f"   VERDICT {k}: {r['verdict']}")

def supply(X):
    print('rows', len(X.rows), 'named', sum(r[0] is not None for r in X.rows), 'cluster numbers split', X.split, 'grown whales with a family', len({w for d in X.days for c in X.day[d] for w in c[0]}), 'days', len(X.days))
    print('families', dict(C.Counter(X.fam[w] for w in sorted({w for d in X.days for c in X.day[d] for w in c[0]})).most_common()), 'of them on the published list', len({w for d in X.days for c in X.day[d] for w in c[0]} & X.listed))
    print('days by team', dict(C.Counter(X.team.get(d, '?') for d in X.days)))
    for lab, kw in (('family', {}), ('all whales', dict(whole=True)), ('company without a calf', dict(nocalf=True))):
        tab = tables(X.day, X.times, X.fam, **kw)
        for k, (lo, hi) in {**WINDOWS, **CURVE}.items():
            for own, reach in ((0, 0), (1, 0), (0, 1)):
                if (own or reach) and (lab != 'family' or k not in WINDOWS): continue
                r = focal(cases(tables(X.day, X.times, X.fam, reach=True) if reach else tab, lo, hi, own=own, reach=reach)); print(lab, k, 'own share' if own else 'within reach' if reach else '', '| whale-days', len(r), 'whales', len({x[1] for x in r}), 'first dates', len({x[0] for x in r}), 'weeks', len({week(x) for x in r}), 'A with a later day', sum(x[6] for x in r), dict(C.Counter(x[2] for x in r).most_common()))

def row(lab, Q, rng, level=.05):
    r = focal(Q)
    if len({x[0] for x in r}) < 5: print(f"{lab}: only {len({x[0] for x in r})} dates"); return
    d, n, f = estimate(r); print(f"{lab}: {len(r)} whale-days, {len({x[0] for x in r})} dates, near {100*n:.1f}%, far {100*f:.1f}%, difference {100*d:+.1f} ({F_(interval(r, 4000, rng, level))}), near over far {n/f if f else np.inf:.2f}")

def score(X):
    show(rule(parts(X.day, X), deals(X, 1000, 0), 10000)); tab = tables(X.day, X.times, X.fam); rng = np.random.default_rng(2)
    for k, w in WINDOWS.items(): print(k, 'names of the first day exchanged, as in T-2799: difference %+.3f, p %.4f' % exchange(cases(tab, *w), 4999, rng)[::-1])
    print('\nCurve, 95% ranges')
    for k, w in CURVE.items(): row(k, cases(tab, *w), rng)
    print('\nOther planned rows, 95% ranges'); yr = lambda d: D.date.fromordinal(d).year; allw = tables(X.day, X.times, X.fam, whole=True)
    for k, w in WINDOWS.items():
        row(k+', all three within an hour of each other on both days', cases(tables(X.day, X.times, X.fam, reach=True), *w, reach=True), rng)
        row(k+', all families mixed', cases(allw, *w), rng)
        row(k+', without family F', [q for q in cases(tab, *w) if q[1] != 'F'], rng); row(k+', family F alone', [q for q in cases(tab, *w) if q[1] == 'F'], rng)
        row(k+', only whales on the published list', cases(tables({d: [[c[0] & X.listed, *c[1:]] for c in v] for d, v in X.day.items()}, X.times, X.fam), *w), rng)
        row(k+', without grown young whose number begins with that of another whale (mother and young)', cases(tables({d: [[{w for w in c[0] if len(w) < 5}, *c[1:]] for c in v] for d, v in X.day.items()}, X.times, X.fam), *w), rng)
        row(k+', first day 2005 to 2012 (team DAL)', [q for q in cases(tab, *w) if yr(q[0]) < 2013], rng); row(k+', first day 2014 to 2016 (team AU)', [q for q in cases(tab, *w) if yr(q[0]) > 2013], rng)
        row(k+', backwards in time', cases(tab, *w, sign=-1), rng)
        res, n, m = skill(tab, *w, rng)
        for a, (s, lo, hi) in res.items(): print(f"{k}, squared error taken off, {a}: {100*s:+.1f}% ({100*lo:+.1f} to {100*hi:+.1f}), {n} pairs of days, {m} weeks")

if __name__ == '__main__':
    cmd = sys.argv[1]; X = Data(*sys.argv[2:4])
    if cmd == 'supply': supply(X)
    elif cmd == 'score': score(X)
    elif cmd == 'worlds':
        N, seed = int(sys.argv[5]), int(sys.argv[6]); null = deals(X, 400, seed)
        for name in sys.argv[4].split(','):
            V = C.defaultdict(C.Counter); Z = C.defaultdict(list)
            for i in range(N):
                o = rule(parts(world(X, name, np.random.default_rng([seed, i])), X), null, 600, i)
                for k, r in o.items():
                    m, w, c = r['main'], r['own'], r['nocalf']; V[k][r['verdict']] += 1
                    Z[k].append((m['near'], m['far'], m['over'], m['ci'][0] > 0, m['p'] <= LEVEL, w['over'], w['ci'][0] > 0, w['p'] <= LEVEL, c['over'], c['ci'][0] > 0, w['over'] >= KEEP*m['over'], m['low'][1] < 0))
            for k in V: print(name, k, N, 'runs', dict(V[k]), '| near %.3f far %.3f over chance %+.3f range %.2f p %.2f | own share %+.3f range %.2f p %.2f | no calf %+.3f range %.2f | half left %.2f | below limit %.2f' % tuple(np.nanmean(np.array(Z[k], float), 0))); sys.stdout.flush()

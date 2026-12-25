"""When one named sperm whale is seen again, is the companion of the first day seen on that day too?

  python3 -I comeback.py supply FILE         counts only, never looks at the second whale
  python3 -I comeback.py worlds NAME N SEED  made-up whales, whole rule N times
  python3 -I comeback.py score FILE          the one score
FILE is the Happywhale table read through GBIF, one JSON row per line. Needs numpy.
"""
import sys, json, re, math, collections as C, datetime as D
import numpy as np

NEAR_KM, NEAR_H, FAR_KM = 3.0, 0.5, 8.0
WINDOWS = {'days': (1, 14), 'months': (15, 250), 'years': (251, 99999)}
CURVE = [(1, 1), (2, 3), (4, 7), (8, 14), (15, 60), (61, 250), (251, 800), (801, 1600), (1601, 99999)]
TIMES, LEVEL = 2.0, 0.025     # near must be twice far to count (a ratio does not hang on how many tails get photographed); two windows, so 97.5% ranges

def island(lon):
    return 'SM' if lon > -26.4 else 'TE' if lon > -27.7 else 'CE' if lon > -29.5 else 'WE'

def km(a, b):
    return 111.2 * math.hypot(b[0]-a[0], (b[1]-a[1]) * math.cos(math.radians((a[0]+b[0])/2)))

def source(s):
    s = s.lower()
    for k in ('steiner', 'rita.ferreira', 'quaresma', 'filipa', 'ines clara', 'dbuac'):
        if k in s: return k
    return 'none' if 'no remarks' in s else 'other'

def read(path):
    """(whale, day number, hour or None, (lat, lon), source) for every named row off the Azores."""
    out = []
    for l in open(path):
        r = json.loads(l); j = r['occurrenceRemarks'] or ''
        m = re.search(r'"organism_id":"([^"]*)"', j); o = m and m.group(1)
        a, b = r['decimalLatitude'], r['decimalLongitude']
        if a is None or not (36 <= a <= 40.5 and -32 <= b <= -24) or not o or o == '(unknown)': continue
        m = re.search(r'"occurrence_remarks":"(.*)"\}?$', j)
        t = r['eventDate']; h = None
        if 'T' in t:
            T = D.datetime.fromisoformat(t[:19]); h = T.hour + T.minute/60 + T.second/3600
        out.append((o.split('/')[-1], D.date.fromisoformat(t[:10]).toordinal(), h, (a, b), source(m.group(1) if m else '')))
    return out

class Data:
    def __init__(self, rows):
        pd = C.defaultdict(set)
        for w, d, h, p, s in rows: pd[p].add(d)
        self.dates = C.defaultdict(set)           # whale -> days with any named photograph
        self.effort = C.defaultdict(set)          # (source, island) -> days with any named photograph
        self.named = C.defaultdict(set)           # (day, island) -> whales
        self.day = C.defaultdict(lambda: C.defaultdict(list)); self.pos = C.defaultdict(list)
        for w, d, h, p, s in rows:
            i = island(p[1]); self.dates[w].add(d); self.effort[s, i].add(d); self.named[d, i].add(w)
            if h is not None and len(pd[p]) == 1:  # a place used on two dates or more is a stand-in place
                self.day[d][w].append((h, p, s, i)); self.pos[w, d].append(p)
        self.arr = {w: np.array(sorted(v)) for w, v in self.dates.items()}
        self.eff = {k: np.array(sorted(v)) for k, v in self.effort.items()}

    def kind(self, u, v, cross=False, strict=False):
        """near, far or None for two whales of one day; same source unless cross."""
        S = {x[2] for x in u} & {x[2] for x in v}
        if not S and not cross: return None
        ps = [(abs(x[0]-y[0]), km(x[1], y[1])) for x in u for y in v]
        if any(t <= NEAR_H and k <= NEAR_KM for t, k in ps): return 'near'
        if {x[3] for x in u} == {x[3] for x in v} and all(k >= FAR_KM and (not strict or k >= 3+5*t) for t, k in ps): return 'far'
        return None

    def moved(self, a, d, e):
        P, Q = self.pos.get((a, d)), self.pos.get((a, e))
        return bool(P and Q) and min(km(p, q) for p in P for q in Q) >= FAR_KM

def inwin(arr, d, lo, hi, sign):
    if sign > 0: i, j = np.searchsorted(arr, d+lo), np.searchsorted(arr, d+hi, 'right')
    else: i, j = np.searchsorted(arr, d-hi), np.searchsorted(arr, d-lo, 'right')
    return arr[i:j].tolist()

def build(X, wins, sign=1, cross=False, strict=False, only_moved=False, lift=False, anysource_far=True):
    """Per first day: whales, matrix near/far, and for each window the share of A's later days on which B is seen."""
    out = []
    for d in sorted(X.day):
        v = X.day[d]; W = sorted(v); n = len(W)
        if n < 3: continue
        K = np.zeros((n, n), int)
        for i in range(n):
            for j in range(i+1, n):
                k = X.kind(v[W[i]], v[W[j]], cross, strict); K[i, j] = K[j, i] = {'near': 1, 'far': 2}.get(k, 0)
        if not (((K == 1).any(1)) & ((K == 2).any(1))).any(): continue
        P = {}
        for name, (lo, hi) in wins.items():
            M = np.full((n, n), np.nan)
            for i, a in enumerate(W):
                L = inwin(X.arr[a], d, lo, hi, sign)
                if only_moved: L = [e for e in L if X.moved(a, d, e)]
                if not L: continue
                if lift:
                    s = v[a][0]; E = inwin(X.eff[s[2], s[3]], d, lo, hi, sign); Es = set(E)
                    L = [e for e in L if e in Es]; O = [e for e in E if e not in X.dates[a]]
                    if not L or not O: continue
                for j, b in enumerate(W):
                    if j == i: continue
                    B = X.dates[b]; q = sum(e in B for e in L)/len(L)
                    if lift: q -= sum(e in B for e in O)/len(O)
                    M[i, j] = q
            P[name] = M
        cl = [(v[a][0][2], v[a][0][3]) for a in W]
        out.append((d, W, K, P, cl))
    return out

def focal(T, name, perm=None):
    """rows (first day, whale A, near share, far share, weight) for every A with a near and a far whale.
    Weight: one over the number of whales of that day that are seen again, whether or not they have a near and a far one.
    (Dividing by the number with both kinds leans against "near": found on made-up whales.)"""
    r = []
    for t, (d, W, K, P, cl) in enumerate(T):
        M = P[name]
        if perm is not None: K = K[np.ix_(perm[t], perm[t])]
        N, F = K == 1, K == 2; ok = np.isnan(M).sum(1) <= 1
        for i in np.nonzero(N.any(1) & F.any(1))[0]:
            if ok[i]: r.append((d, W[i], M[i][N[i]].mean(), M[i][F[i]].mean(), 1/ok.sum()))
    return r

def estimate(r):
    if not r: return (np.nan,)*3
    w = np.array([x[4] for x in r]); a = np.array([[x[2], x[3]] for x in r])
    n, f = (w[:, None]*a).sum(0)/w.sum(); return n-f, n, f

def families(X):
    """whales joined by being near each other on two dates or more; the wider unit for the ranges."""
    c = C.Counter()
    for d, v in X.day.items():
        W = sorted(v)
        for i in range(len(W)):
            for j in range(i+1, len(W)):
                if X.kind(v[W[i]], v[W[j]]) == 'near': c[W[i], W[j]] += 1
    up = {}
    def f(x):
        while up.get(x, x) != x: x = up[x]
        return x
    for (a, b), k in c.items():
        if k >= 2: up[f(a)] = f(b)
    return f

def spread(r, unit, B, rng, col=None):
    """draws of near minus far when whole units are drawn again."""
    if len(r) < 5: return np.array([np.nan]*3)
    w = np.array([x[4] for x in r]); y = np.array([x[2]-x[3] if col is None else x[2]-TIMES*x[3] if col == 'twice' else x[col] for x in r])
    U = {u: i for i, u in enumerate(sorted({unit(x) for x in r}, key=str))}; g = np.array([U[unit(x)] for x in r]); m = len(U)
    A, Z = np.bincount(g, w*y, m), np.bincount(g, w, m)
    k = rng.multinomial(m, np.full(m, 1/m), size=B); z = k@Z
    return (k@A)[z > 0]/z[z > 0]

def interval(r, fam, B, rng, level, col=None):
    """the wider of two ranges: whole weeks of the first day, or whole families of whale A."""
    best = None
    for u in (lambda x: D.date.fromordinal(x[0]).isocalendar()[:2], lambda x: fam(x[1])):
        q = np.quantile(spread(r, u, B, rng, col), [level/2, 1-level/2])
        if best is None or q[1]-q[0] > best[1]-best[0]: best = q
    return best

def shuffle_p(T, name, B, rng):
    """names of the day exchanged among the places of that day (same source, same island)."""
    obs = estimate(focal(T, name))[0]; ge = 0; tot = []
    G = [[np.array([i for i, c in enumerate(cl) if c == k]) for k in sorted(set(cl))] for *_, cl in T]   # sorted since 25 December, after the score: a plain set has another order in each run
    for _ in range(B):
        ps = []
        for (d, W, K, P, cl), g in zip(T, G):
            p = np.arange(len(W))
            for ix in g: p[ix] = ix[rng.permutation(len(ix))]
            ps.append(p)
        e = estimate(focal(T, name, ps))[0]; tot.append(e); ge += e >= obs-1e-12
    return (ge+1)/(B+1), float(np.nanmean(tot))

def rule(X, B=2000, S=999, seed=1):
    rng = np.random.default_rng(seed); fam = families(X); out = {}
    w2 = {k: WINDOWS[k] for k in ('days', 'years')}
    T, L, M = build(X, w2), build(X, w2, lift=True), build(X, w2, only_moved=True)
    for k in w2:
        r = focal(T, k); s, n, f = estimate(r); o = dict(focal=len(r), dates=len({x[0] for x in r}), near=n, far=f, diff=s)
        if len({x[0] for x in r}) < 20: out[k] = dict(o, verdict='too few'); continue
        o['ci'] = interval(r, fam, B, rng, LEVEL); o['p'], o['by_shuffle'] = shuffle_p(T, k, S, rng)
        l = focal(L, k); o['lift'] = estimate(l); o['lift_ci'] = interval(l, fam, B, rng, LEVEL)
        m = focal(M, k); o['moved'] = estimate(m); o['moved_n'] = (len(m), len({x[0] for x in m})); o['moved_ci'] = interval(m, fam, B, rng, LEVEL)
        o['twice_ci'] = interval(r, fam, B, rng, LEVEL, 'twice')
        a = n >= TIMES*f and o['ci'][0] > 0 and o['p'] <= LEVEL and o['lift_ci'][0] > 0
        o['verdict'] = ('yes' if o['moved_ci'][0] > 0 else 'yes, place not excluded') if a else 'no' if o['twice_ci'][1] < 0 else 'undecided'
        out[k] = o
    return out

# ---------------------------------------------------------------- forecast score, squared error taken off
def logit(A, y, it=30):
    b = np.zeros(A.shape[1])
    for _ in range(it):
        p = 1/(1+np.exp(-np.clip(A@b, -30, 30))); H = (A*(p*(1-p))[:, None]).T@A + 1e-3*np.eye(A.shape[1])
        step = np.linalg.solve(H, A.T@(y-p)-1e-3*b); b += step
        if abs(step).max() < 1e-7: break
    return b

def cases(X, kind, lo, hi, every=1):
    """each photographed later day of the same islands: is B there? Known: lag, whales named that day, B's days so far, A there."""
    out = []
    byisl = C.defaultdict(set)
    for d, i in X.named: byisl[i].add(d)
    byisl = {i: np.array(sorted(v)) for i, v in byisl.items()}
    for d in sorted(X.day):
        v = X.day[d]; W = sorted(v)
        for a in W:
            for b in W:
                if a == b or X.kind(v[a], v[b]) != kind: continue
                i = v[b][0][3]; past = np.searchsorted(X.arr[b], d)
                for e in inwin(byisl[i], d, lo, hi, 1):
                    if every > 1 and e % every: continue
                    N = X.named[e, i]; A = e in X.dates[a]
                    out.append((d, e, math.log(e-d), math.log1p(len(N)-(a in N)-(b in N)), math.log1p(past), A, e in X.dates[b]))
    return np.array(out, float)

def skill(Z, B, rng):
    """leave one later year out; squared error taken off by knowing whether A is there."""
    yr = np.array([D.date.fromordinal(int(e)).year for e in Z[:, 1]]); y = Z[:, 6]
    base = np.c_[np.ones(len(Z)), Z[:, 2:5]]; full = np.c_[base, Z[:, 5], Z[:, 5]*Z[:, 2]]
    e0, e1 = np.zeros(len(Z)), np.zeros(len(Z))
    for t in np.unique(yr):
        te = yr == t
        for A, e in ((base, e0), (full, e1)):
            b = logit(A[~te], y[~te]); e[te] = (y[te]-1/(1+np.exp(-np.clip(A[te]@b, -30, 30))))**2
    wk = np.array([D.date.fromordinal(int(d)).isocalendar()[0]*100+D.date.fromordinal(int(d)).isocalendar()[1] for d in Z[:, 0]])
    U, g = np.unique(wk, return_inverse=True); m = len(U); s0, s1 = np.bincount(g, e0), np.bincount(g, e1)
    k = rng.multinomial(m, np.full(m, 1/m), size=B); q = 1-(k@s1)/(k@s0)
    return 1-e1.sum()/e0.sum(), np.quantile(q, [.025, .975]), len(Z), y.mean(), Z[:, 5].mean(), m

# ---------------------------------------------------------------- made-up whales
def world(name, rng):
    """Seasons, boats and photographs like the real ones; what links two whales is set by the name of the world."""
    q = {'company': 1.0, 'company-photo': 1.0, 'half': 0.5, 'third': 0.33, 'fifth': 0.2}.get(name, 0.0); fixed = name in ('place', 'residents'); rows = []
    see = {'null': .22, 'names': .30, 'company-photo': .30, 'place': .20, 'residents': .18, 'half': .21, 'third': .22, 'fifth': .22}.get(name, .13)
    nw, k = 7000, (10 if q or name == 'visit' else 1); area = lambda n: np.c_[38.3+rng.random(n)*.36, -28.9+rng.random(n)*.75]
    spots = area(7); home = rng.integers(0, 7, nw)
    often = lambda n: .07+(rng.random(n) < .03)*rng.uniform(.5, 4, n)            # visits a season: three whales or groups in a hundred come often
    rate = often(nw)
    if name == 'residents': rate = np.where(home < 2, rate*3, rate*.4)
    ur = often(nw//k+1); unit = np.arange(nw)//k
    for y in range(2008, 2026):
        t0 = D.date(y, 4, 5).toordinal(); H = 185; here = np.full((nw, H), -1)      # -1 away, else label of the group it is with
        def visits(r):
            return [(int(s), max(1, int(rng.exponential(13)))) for s in rng.integers(0, H, rng.poisson(r))]
        lab = 0
        if name == 'visit':                                                        # groups made anew for each visit
            pool = [(s, l, w) for w in range(nw) for s, l in visits(rate[w])]; pool.sort()
            for i in range(0, len(pool), k):
                lab += 1; s, l, _ = pool[i]
                for _, _, w in pool[i:i+k]: here[w, s:s+l] = lab
        else:
            for w in range(nw):
                for s, l in visits(rate[w]*(1-q) if q else rate[w]): lab += 1; here[w, s:s+l] = lab
            if q:
                for u in range(nw//k):
                    for s, l in visits(ur[u]):
                        lab += 1; M = np.nonzero(unit == u)[0]; M = M[rng.random(len(M)) < q]; here[M, s:s+l] = lab
        for t in range(H):
            if rng.random() > .52: continue
            P = np.nonzero(here[:, t] >= 0)[0]
            if not len(P): continue
            patches = spots if fixed else area(7); L = np.unique(here[P, t]); of = dict(zip(L, rng.integers(0, 7, len(L))))
            pl = np.array([home[w] if fixed and rng.random() < .85 else of[here[w, t]] for w in P])
            src = rng.choice(['A', 'B']) if name == 'names' else rng.choice(['A', 'B'], p=[.8, .2])
            stops = rng.permutation(np.unique(pl))[:rng.choice([1, 2, 3], p=[.62, .28, .10])]
            for g, sp in enumerate(stops):
                h = 9+2.2*g+rng.random()
                for w in P[pl == sp]:
                    if rng.random() > see: continue
                    s = src if rng.random() < .93 else ('B' if src == 'A' else 'A')
                    p = patches[sp]+rng.normal(0, .006, 2)
                    if rng.random() < .25: p = np.array([38.35, -28.4])       # a stand-in place, as in a quarter of the real rows
                    rows.append((f'{w}{s}' if name == 'names' else str(w), t0+t, h+rng.random()*.4, (float(p[0]), float(p[1])), s))
    return rows

def show(o):
    f = lambda v: ' to '.join(f'{x:+.3f}' for x in v)
    for k, r in o.items():
        print(f"{k}: whale-days {r['focal']}, first dates {r['dates']}, near {r['near']:.3f}, far {r['far']:.3f}, near minus far {r['diff']:+.3f}", end='')
        if 'ci' in r:
            print(f" ({f(r['ci'])}), names exchanged {r['by_shuffle']:+.3f}, p {r['p']:.4f}, near minus twice far {r['near']-TIMES*r['far']:+.3f} ({f(r['twice_ci'])})\n   beyond own rate: near {r['lift'][1]:+.3f}, far {r['lift'][2]:+.3f}, difference {r['lift'][0]:+.3f} ({f(r['lift_ci'])})"
                  f"\n   only when A is 8 km or more from its first place: whale-days {r['moved_n'][0]}, dates {r['moved_n'][1]}, near {r['moved'][1]:.3f}, far {r['moved'][2]:.3f}, difference {r['moved'][0]:+.3f} ({f(r['moved_ci'])})", end='')
        print(f"\n   VERDICT {k}: {r['verdict']}")

def again_today(X, fam, rng):
    """yardstick: A is photographed again an hour or more after the two were near each other; is B, the same day?"""
    r = []
    for d, v in X.day.items():
        for a in v:
            q = []
            for b in v:
                if a == b: continue
                t = [max(x[0], y[0]) for x in v[a] for y in v[b] if abs(x[0]-y[0]) <= NEAR_H and km(x[1], y[1]) <= NEAR_KM]
                if t and any(x[0] >= min(t)+1 for x in v[a]): q.append(any(y[0] >= min(t)+1 for y in v[b]))
            if q: r.append((d, a, float(np.mean(q)), 0.0, 1.0))
    return r

def supply(X, rows):
    print('named rows', len(rows), 'whales', len(X.dates), 'dates', len({r[1] for r in rows}), 'whale-days with own place and time', sum(map(len, X.day.values())))
    c = C.Counter(); dd = C.defaultdict(set)
    for d, v in X.day.items():
        W = sorted(v)
        for i in range(len(W)):
            for j in range(i+1, len(W)): k = X.kind(v[W[i]], v[W[j]]); c[k] += 1; dd[k].add(d)
    print('pairs of one day, same source:', dict(c), 'dates', {k: len(v) for k, v in dd.items()})
    for sign in (1, -1):
        T = build(X, WINDOWS, sign)
        for k in WINDOWS: r = focal(T, k); print('later' if sign > 0 else 'earlier', k, 'whale-days', len(r), 'first dates', len({x[0] for x in r}), 'whales A', len({x[1] for x in r}))

def score(X):
    show(rule(X, 10000, 4999))
    rng = np.random.default_rng(2); fam = families(X); f = lambda v: ' to '.join(f'{x:+.3f}' for x in v)
    r = again_today(X, fam, rng); print(f"\nSame day, A photographed again an hour or more later: {len(r)} whale-days, {len({x[0] for x in r})} dates, B again too {estimate(r)[1]:.3f} ({f(interval(r, fam, 4000, rng, .05, 2))})")
    print('\nCurve: window in days, whale-days, first dates, near, far, difference (95%)')
    W = {f'{a}-{b}': (a, b) for a, b in CURVE}; T, R = build(X, W), build(X, W, -1)
    for lab, Q in (('later', T), ('earlier (mirror)', R)):
        for k in W:
            r = focal(Q, k)
            if len(r) >= 5:
                s, n, g = estimate(r); print(f"{lab} {k}: {len(r)}, {len({x[0] for x in r})}, near {n:.3f} ({f(interval(r, fam, 4000, rng, .05, 2))}), far {g:.3f} ({f(interval(r, fam, 4000, rng, .05, 3))}), {s:+.3f} ({f(interval(r, fam, 4000, rng, .05))})")
    print('\nOther readings, near minus far (95%)')
    for lab, kw in (('main', {}), ('mirror in time', dict(sign=-1)), ('far too far for one moving group', dict(strict=True)), ('any source', dict(cross=True)), ('any source, far strict', dict(cross=True, strict=True))):
        T = build(X, WINDOWS, **kw)
        for k in WINDOWS:
            r = focal(T, k)
            if len(r) >= 5: s, n, g = estimate(r); print(f"{lab}, {k}: {len(r)} whale-days, {len({x[0] for x in r})} dates, near {n:.3f}, far {g:.3f}, {s:+.3f} ({f(interval(r, fam, 4000, rng, .05))})")
    print('\nSquared error taken off the forecast that B is seen, by knowing whether A is')
    for w, ev in (('days', 1), ('years', 10)):
        for kd in ('near', 'far'):
            s, q, n, y, a, m = skill(cases(X, kd, *WINDOWS[w], ev), 4000, rng); print(f"{w}, A was {kd}: {100*s:+.1f}% ({100*q[0]:+.1f} to {100*q[1]:+.1f}), {n} cases, {m} weeks, B seen in {100*y:.2f}%, A in {100*a:.2f}%")

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'worlds':
        name, N, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); V = C.defaultdict(C.Counter); Z = C.defaultdict(list)
        for i in range(N):
            rng = np.random.default_rng([seed, i]); X = Data(world(name, rng)); o = rule(X, 600, 199, i)
            for k, r in o.items(): V[k][r['verdict']] += 1; Z[k].append((r['near'], r['far'], r['diff'], r['dates'], r.get('lift', [np.nan])[0], r.get('moved', [np.nan])[0]))
            if i == 0: supply(X, world(name, np.random.default_rng([seed, i]))); show(o); sys.stdout.flush()
        for k in V: print(name, k, N, 'runs', dict(V[k]), 'mean near %.3f far %.3f diff %.3f dates %.0f lift %.3f moved %.3f' % tuple(np.nanmean(np.array(Z[k], float), 0)))
    else:
        rows = read(sys.argv[2]); X = Data(rows)
        supply(X, rows) if cmd == 'supply' else score(X)

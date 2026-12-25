"""One rule, three species: does the whale photographed near A come back with A, more than one that was far away that day?

The rule is comeback.py, copied byte for byte from T-2799 (plan commit f9dc795d6). This file only reads the two new
tables, names their areas, and puts the three species on one scale.

  python3 -I yard.py supply DIR                    counts only, never looks at the second whale
  python3 -I yard.py worlds DIR SOCIETY N SEED     made-up animals in the real dates, places and name counts of each table
                                                   (SOCIETY of all three, or SPERM/HUMPBACK/KILLER)
  python3 -I yard.py score DIR                     the one score
DIR holds sperm.jsonl, humpback.jsonl, killer.jsonl (GBIF rows, checksums in plan.md). Needs numpy.
"""
import sys, os, json, re, collections as C, datetime as D, importlib.util
import numpy as np
_s = importlib.util.spec_from_file_location('comeback', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'comeback.py'))
c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)

WINS = {k: c.WINDOWS[k] for k in ('days', 'years')}
KINDS = ('sperm', 'humpback', 'killer')
azores = c.island
AREA = {}                                    # longitude -> area; comeback.py asks for the area by longitude only

def hump_area(a, b):
    if 65 <= a <= 67.5 and -20 <= b < -16: return 'north Iceland'
    if 65 <= a <= 67.5 and -25 <= b < -20: return 'Westfjords'
    if 66 <= a <= 71 and 25 <= b <= 42: return 'Barents coast'
    if a >= 74 and 5 <= b <= 35: return 'Svalbard'
    return f'other {round(a/3)} {round(b/8)}'

def killer_area(a, b):
    if a < 31: return 'Baja'
    if a < 35.4: return 'south California'
    if a < 38.5: return 'Monterey'
    if a < 47: return 'outer coast'
    if a < 49.6 and b > -125: return 'Salish Sea'
    if 57.2 <= a < 60 and b > -140: return 'south-east Alaska, north'
    if 54.5 <= a < 57.2 and b > -140: return 'south-east Alaska, south'
    if 58 <= a < 62 and -154 <= b < -146: return 'Kenai'
    return f'other {round(a/2)} {round(b/3)}'

def read(kind, folder):
    path = os.path.join(folder, kind + '.jsonl'); c.island = azores
    if kind == 'sperm': return c.read(path)
    f = hump_area if kind == 'humpback' else killer_area; out = []
    for l in open(path):
        r = json.loads(l); m = re.search(r'"organism_id":"([^"]*)"', r['occurrenceRemarks'] or '')
        a, b = r['decimalLatitude'], r['decimalLongitude']
        if not m or m.group(1) == '(unknown)' or a is None: continue
        t = r['eventDate']; h = None
        if 'T' in t: T = D.datetime.fromisoformat(t[:19]); h = T.hour + T.minute/60 + T.second/3600
        q = f(a, b)
        while AREA.setdefault(b, q) != q: b += 1e-9          # the same longitude in two areas: move it by a tenth of a millimetre
        out.append((m.group(1).split('/')[-1], D.date.fromisoformat(t[:10]).toordinal(), h, (a, b), 'one'))
    c.island = AREA.__getitem__
    return out

def use(kind): c.island = azores if kind == 'sperm' else AREA.__getitem__

# ------------------------------------------------------------------ ranges
def month(x): return D.date.fromordinal(x[0]).strftime('%Y-%m')
def week(x): return D.date.fromordinal(x[0]).isocalendar()[:2]

def draws(r, unit, B, rng):
    """near and far shares when whole units are drawn again"""
    w = np.array([x[4] for x in r]); v = np.array([[x[2], x[3]] for x in r])
    U = {u: i for i, u in enumerate(sorted({unit(x) for x in r}, key=str))}; g = np.array([U[unit(x)] for x in r]); m = len(U)
    k = rng.multinomial(m, np.full(m, 1/m), size=B); z = k @ np.bincount(g, w, m); z[z == 0] = np.nan
    return np.c_[k @ np.bincount(g, w*v[:, 0], m)/z, k @ np.bincount(g, w*v[:, 1], m)/z], m

def units(fam): return {'months': month, 'weeks': week, 'families': lambda x: fam(x[1]), 'whales A': lambda x: x[1]}

SMALL = .01                                  # added to both shares, so that a far share of zero gives no endless ratio
def lr(n, f): return np.log((n+SMALL)/(f+SMALL))

def wide(r, fam, B, rng, f, level):
    """the widest of four ranges for f(near, far)"""
    best = None
    for name, u in units(fam).items():
        d, m = draws(r, u, B, rng); q = np.nanquantile(f(d[:, 0], d[:, 1]), [level/2, 1-level/2])
        if best is None or q[1]-q[0] > best[0][1]-best[0][0]: best = q, name, d
    return best

def points(n, f): return n-f

def against(ra, fa, rb, fb, B, rng, f=lr, level=.025):
    """f(near, far) of a less the same of b; range from independent draws, each species with its own widest unit"""
    ea, eb = f(*c.estimate(ra)[1:]), f(*c.estimate(rb)[1:]); da, db = wide(ra, fa, B, rng, f, level)[2], wide(rb, fb, B, rng, f, level)[2]
    q = np.nanquantile(f(da[:, 0], da[:, 1])-f(db[:, 0], db[:, 1]), [level/2, 1-level/2]); return ea-eb, q

def side(q): return 'LOWER' if q[1] < 0 else 'HIGHER' if q[0] > 0 else 'OPEN'

# ------------------------------------------------------------------ place check: B at A's second place on days without A
def placed(X, lo, hi):
    """As focal(), but: share of A's later placed days on which B is seen, less B's share on the days of the window on which
    somebody was named within 3 km of that same second place and A was not seen."""
    spot = {}
    for e, v in X.day.items():
        for w, u in v.items():
            for h, p, s, i in u: spot.setdefault(i, []).append((e, p[0], p[1]))
    spot = {i: np.array(v) for i, v in spot.items()}; out = []
    for d in sorted(X.day):
        v = X.day[d]; W = sorted(v); K = {(a, b): X.kind(v[a], v[b]) for a in W for b in W if a != b}; got = []
        for a in W:
            nr, fr = [[b for b in W if K.get((a, b)) == k] for k in ('near', 'far')]
            L = [e for e in c.inwin(X.arr[a], d, lo, hi, 1) if (a, e) in X.pos]
            if not L: continue
            Z = spot[v[a][0][3]]; Z = Z[(Z[:, 0] >= d+lo) & (Z[:, 0] <= d+hi)]; use_, off = [], set()
            for e in L:
                P = X.pos[a, e]; ok = np.zeros(len(Z), bool)
                for p in P: ok |= 111.2*np.hypot(Z[:, 1]-p[0], (Z[:, 2]-p[1])*np.cos(np.radians(p[0]))) <= c.NEAR_KM
                o = [int(x) for x in np.unique(Z[ok, 0]) if x not in X.dates[a]]
                if o: use_.append((e, o))
            if not use_: continue
            f = lambda b, use_=use_: np.mean([(e in X.dates[b])-np.mean([x in X.dates[b] for x in o]) for e, o in use_])
            got.append((a, nr, fr, f))
        out += [(d, a, np.mean([f(b) for b in nr]), np.mean([f(b) for b in fr]), 1/len(got)) for a, nr, fr, f in got if nr and fr]
    return out

def cases(X, lo, hi, keep=None, kind=None, seen=None, sign=1):
    """the cases of T-2799 written out, so that single conditions can be changed; with none changed it gives the same rows"""
    keep = keep or (lambda a, d, e: True); kind = kind or (lambda d, a, b: X.kind(X.day[d][a], X.day[d][b])); seen = seen or (lambda a, b, e: e in X.dates[b]); out = []
    for d in sorted(X.day):
        W = sorted(X.day[d]); L = {a: [e for e in c.inwin(X.arr[a], d, lo, hi, sign) if keep(a, d, e)] for a in W}; m = sum(bool(l) for l in L.values())
        for a in W:
            if not L[a]: continue
            K = {'near': [], 'far': []}
            for b in W:
                q = kind(d, a, b) if a != b else None
                if q in K: K[q].append(np.mean([seen(a, b, e) for e in L[a]]))
            if K['near'] and K['far']: out.append((d, a, np.mean(K['near']), np.mean(K['far']), 1/m))
    return out

def apart(X, a, d, b, e):
    P, Q = X.pos.get((a, d)), X.pos.get((b, e)); return min(c.km(p, q) for p in P for q in Q) if P and Q else None

def together(X, a, b, e):
    u, v = (X.day[e].get(w) for w in (a, b)) if e in X.day else (None, None)
    return bool(u and v) and any(abs(x[0]-y[0]) <= c.NEAR_H and c.km(x[1], y[1]) <= c.NEAR_KM for x in u for y in v)

# ------------------------------------------------------------------ made-up animals in the real table
def skeleton(rows):
    """per area and day: groups of names photographed together (30 min, 3 km; without place or time: same place), each name with its rows"""
    S = C.defaultdict(lambda: C.defaultdict(list))
    for w, d, h, p, s in rows: S[c.island(p[1])][d].append((w, h, p, s))
    out = {}
    for i, days in S.items():
        out[i] = {}
        for d, R in days.items():
            up = list(range(len(R)))
            def f(x):
                while up[x] != x: x = up[x]
                return x
            for x in range(len(R)):
                for y in range(x):
                    a, b = R[x], R[y]
                    if a[2] == b[2] if None in (a[1], b[1]) else abs(a[1]-b[1]) <= c.NEAR_H and c.km(a[2], b[2]) <= c.NEAR_KM: up[f(x)] = f(y)
            G = C.defaultdict(list); seen = set()
            for x, a in enumerate(R):
                if a[0] not in seen: seen.add(a[0]); G[f(x)].append(a[0])
            out[i][d] = [(tuple(R[g][2]), n) for g, n in G.items()], {n: [a[1:] for a in R if a[0] == n] for n in seen}
    return out

#            animals per name, visits a year: few, share that comes often, how often; days of a stay; share of a group missed by the camera
SEA = {'sperm': (2.7, .07, .03, (.5, 4), 13, .35), 'humpback': (1.6, .22, .08, (.8, 2.5), 25, .35), 'killer': (1.3, .5, .15, (1, 5), 12, .1)}
#            size of a lasting group, share of visits spent with it, size of a passing group, days it lasts, share of days at its own corner
#            of six (seen only if a boat is in it), 1: a new corner each year, 2: the whales that come often share two corners
SOCIETY = {'alone': (1, 0, 1, 0, 0, 0), 'corners': (1, 0, 1, 0, .95, 0), 'corners with regulars': (1, 0, 1, 0, .95, 2), 'corners for a stay': (1, 0, 1, 0, .95, 1), 'passing threes': (1, 0, 3, 4, 0, 0),
           'passing threes in corners': (1, 0, 3, 4, .95, 1), 'groups': (10, 1, 1, 0, 0, 0), 'groups half': (10, .5, 1, 0, 0, 0), 'groups third': (10, .33, 1, 0, 0, 0)}

def world(kind, SK, society, rng):
    """the real days, places and numbers of names; who is there is made up"""
    more, base, often, how, stay, miss = SEA[kind]; g, q, tem, last, homely, short = SOCIETY[society]; rows = []; fresh = 0; salt = int(rng.integers(1 << 30))
    for i, days in SK.items():
        n = max(g, int(more*len({n for v in days.values() for n in v[1]}))); unit = np.arange(n)//g
        places = [p for v in days.values() for p, _ in v[0]]; places = [places[x] for x in rng.integers(0, len(places), 6)]     # six corners of the area
        rate = lambda m: base+(rng.random(m) < often)*rng.uniform(*how, m)
        ra, ru = rate(n), rate(unit[-1]+1); hu = rng.integers(0, 6, unit[-1]+1); home = hu[unit]
        if short == 2: ra = np.where(home < 2, ra*3, ra*.4)
        for y in sorted({D.date.fromordinal(d).year for d in days}):
            T = sorted(d for d in days if D.date.fromordinal(d).year == y); t0, H = T[0]-20, T[-1]-T[0]+21; here = np.full((n, H), -1); at = home.copy(); lab = 0
            def visits(r): return [(int(s), 1+int(rng.exponential(stay))) for s in rng.integers(0, H, rng.poisson(r*max(1, H/185)))]
            for w in range(n):
                for s, l in visits(ra[w]*(1-q)): lab += 1; here[w, s:s+l] = lab
            if q:
                for u in range(unit[-1]+1):
                    for s, l in visits(ru[u]*(1 if q == 1 else q*1.6)):
                        lab += 1; M = np.nonzero(unit == u)[0]; M = M[rng.random(len(M)) < (1 if q == 1 else .62)]; here[M, s:s+l] = lab
            if short == 1: at = rng.integers(0, 6, n)
            for d in T:
                clusters, R = days[d]; P = np.nonzero(here[:, d-t0] >= 0)[0]; L = here[P, d-t0].copy()
                if tem > 1 and len(P):                       # passing groups: whales here now, tied anew every few days
                    r2 = np.random.default_rng([salt, d//last]); o = r2.random(n)[P].argsort().argsort(); L = 10**6+o//tem
                w8 = np.array([k and len(k) for _, k in clusters], float); go = {}
                for l in np.unique(L): go[l] = rng.choice(len(clusters), p=w8/w8.sum())
                to = np.array([go[l] for l in L], int)
                if homely and len(P):
                    corner = np.array([int(np.argmin([c.km(p, z) for z in places])) for p, _ in clusters])          # which corner each boat is in
                    first = {l: x for x, l in reversed(list(enumerate(L)))}   # a passing group keeps to the corner of its first member
                    for x, w in enumerate(P):
                        if rng.random() < homely:
                            k = np.nonzero(corner == at[P[first[L[x]]] if tem > 1 else w])[0]; to[x] = rng.choice(k) if len(k) else -1
                left = set(range(len(P)))
                for j, (_, ks) in enumerate(clusters):
                    pick = []; mine = [x for x in left if to[x] == j]; o = {l: rng.random() for l in set(L[mine])}
                    mine.sort(key=lambda x: (rng.random() < miss, o[L[x]]))      # group by group, some tails missed at first
                    pick = mine[:len(ks)]
                    if len(pick) < len(ks):
                        rest = [x for x in left if x not in pick and to[x] != j and to[x] >= 0]; rng.shuffle(rest); pick += rest[:(len(ks)-len(pick))//2]
                    left -= set(pick); new = [f'{i}/{P[x]}' for x in pick]
                    while len(new) < len(ks): fresh += 1; new.append(f'new{fresh}')
                    for old, nw in zip(ks, new): rows += [(nw, d, *a) for a in R[old]]
    return rows

# ------------------------------------------------------------------ printing
def rng_(v): return ' to '.join(f'{x:+.3f}' for x in v)

def supply(kind, rows):
    use(kind); X = c.Data(rows); print(f'\n===== {kind}'); c.supply(X, rows)
    r = c.focal(c.build(X, c.WINDOWS), 'days')
    for k in WINS:
        q = placed(X, *WINS[k]); print(f'place check, {k}: whale-days {len(q)}, first dates {len({x[0] for x in q})}')
    fam = c.families(X); T = c.build(X, WINS)
    for k in WINS: r = c.focal(T, k); print(k, 'units', {n: len({u(x) for x in r}) for n, u in units(fam).items()}, 'largest family holds', max(C.Counter(fam(x[1]) for x in r).values()), 'of', len(r), '| areas', C.Counter(X.day[x[0]][x[1]][0][3] for x in r).most_common(5))
    return X

def one(kind, rows, B, S, seed):
    """the unchanged rule of T-2799 with what the scale needs"""
    use(kind); X = c.Data(rows); o = c.rule(X, B, S, seed); T = c.build(X, WINS); return X, o, {k: c.focal(T, k) for k in WINS}, c.families(X)

def compare(Z, B, rng, show=True):
    out = {}
    for k in WINS:
        for a in ('humpback', 'killer'):
            for lab, f in (('ratio', lr), ('points', points)):          # points decide, the ratio is printed beside them
                if min(len({x[0] for x in Z[s][2][k]}) for s in (a, 'sperm')) < 20: out[lab, a, k] = 'TOO FEW', np.nan, (np.nan,)*2; continue
                e, q = against(Z[a][2][k], Z[a][3], Z['sperm'][2][k], Z['sperm'][3], B, rng, f); out[lab, a, k] = side(q), e, q
                if show: g = np.exp if f is lr else lambda x: 100*x; print(f'{k}, {lab}: {a} against sperm whale {g(e):.2f} ({g(q[0]):.2f} to {g(q[1]):.2f}) {"times" if f is lr else "points"}: {side(q)}')
        half = most = [np.nan]*2
        if out['points', 'humpback', k][0] != 'TOO FEW':
            part = lambda q: against(Z['humpback'][2][k], Z['humpback'][3], [(d, a, q*n, q*f, w) for d, a, n, f, w in Z['sperm'][2][k]], Z['sperm'][3], B, rng, points)[1]
            half, most = part(.5), part(.75)
        ok = Z['killer'][1][k]['verdict']; v = 'THE SCALE HOLDS' if ok.startswith('yes') and most[1] < 0 else 'THE SCALE FAILS' if ok == 'no' or half[0] > 0 else 'OPEN'
        out['reading', '', k] = v, np.nan, half
        if show: print(f'{k}: humpback less three quarters of sperm whale {100*most[0]:+.1f} to {100*most[1]:+.1f} points, less half {100*half[0]:+.1f} to {100*half[1]:+.1f}; READING {k}: {v}')
    return out

def line(lab, r, fam, rng, B=4000, level=.05):
    if len({x[0] for x in r}) < 5: print(f'  {lab}: {len(r)} cases on {len({x[0] for x in r})} dates, too few'); return
    s, n, f = c.estimate(r); q = wide(r, fam, B, rng, points, level); print(f'  {lab}: {len(r)} cases, {len({x[0] for x in r})} dates, near {n:.3f}, far {f:.3f}, {s:+.3f} ({q[0][0]:+.3f} to {q[0][1]:+.3f}, by {q[1]}), near over far {np.exp(lr(n, f)):.2f}')

def score(TAB):
    Z = {}; rng = np.random.default_rng(11)
    for k in KINDS:
        Z[k] = X, o, R, fam = one(k, TAB[k], 10000, 4999, 1); print(f'\n===== {k}: the rule of T-2799 as it stands'); c.show(o)
        for w in WINS: line(f'{w}, widest of four units, 97.5%', R[w], fam, rng, 10000, .025)
    print('\n===== one scale'); compare(Z, 10000, rng)
    for k in KINDS:
        use(k); X, o, R, fam = Z[k]; print(f'\n===== {k}: other planned rows, 95%')
        W = {f'{a}-{b}': (a, b) for a, b in c.CURVE}
        for lab, sg in (('later', 1), ('earlier', -1)):
            T = c.build(X, W, sg)
            for n in W: line(f'{lab} {n} days', c.focal(T, n), fam, rng)
        for w, (lo, hi) in WINS.items():
            print(f' -- {w}'); assert abs(np.nan_to_num(c.estimate(cases(X, lo, hi))[0]-c.estimate(R[w])[0])) < 1e-9
            line('mirror in time', cases(X, lo, hi, sign=-1), fam, rng)
            q = placed(X, lo, hi); line("beyond the other whale's rate at A's second place on days without A", q, fam, rng)
            for a, b in ((0, 3), (3, 8), (8, 20), (20, 9999)): line(f'A next seen {a} to {b:.0f} km from its first place', cases(X, lo, hi, keep=lambda x, d, e: (z := apart(X, x, d, x, e)) is not None and a <= z < b), fam, rng)
            line('seen side by side with A again (30 min, 3 km)', cases(X, lo, hi, keep=lambda x, d, e: (x, e) in X.pos, seen=lambda x, y, e: together(X, x, y, e)), fam, rng)
            def cap(km, strict=False):
                def f(d, x, y):
                    u, v = X.day[d][x], X.day[d][y]; q = X.kind(u, v, strict=strict); return None if q == 'far' and min(c.km(i[1], j[1]) for i in u for j in v) > km else q
                return f
            line('far whales 8 to 30 km away', cases(X, lo, hi, kind=cap(30)), fam, rng); line('far whales 8 to 80 km away', cases(X, lo, hi, kind=cap(80)), fam, rng)
            line('far too far for one moving group', cases(X, lo, hi, kind=cap(1e9, True)), fam, rng)
            def twin(d, x, y):
                u, v = X.day[d][x], X.day[d][y]; q = X.kind(u, v); return None if q == 'near' and any(i[0] == j[0] and i[1] == j[1] for i in u for j in v) else q
            line('without near pairs of the very same minute and place', cases(X, lo, hi, kind=twin), fam, rng)
            if k == 'sperm': line('any source of photographs', cases(X, lo, hi, kind=lambda d, x, y: X.kind(X.day[d][x], X.day[d][y], True)), fam, rng)
            for lab, u in (('area', lambda x: X.day[x[0]][x[1]][0][3]), ('month', month), ('family', lambda x: fam(x[1])), ('whale', lambda x: x[1])):
                t = C.Counter()
                for x in R[w]: t[u(x)] += x[4]
                top = t.most_common(1)[0][0]; line(f'without the {lab} that carries most'+(f' ({top})' if lab in ('area', 'month') else ''), [x for x in R[w] if u(x) != top], fam, rng)
            U = collections_by(R[w], month); print(f'  months with near above far {U[0]}, below {U[1]}, equal {U[2]}')

def collections_by(r, u):
    G = C.defaultdict(list)
    for x in r: G[u(x)].append(x)
    s = [c.estimate(v)[0] for v in G.values()]; return sum(x > 0 for x in s), sum(x < 0 for x in s), sum(x == 0 for x in s)

if __name__ == '__main__':
    cmd, folder = sys.argv[1:3]; TAB = {k: read(k, folder) for k in KINDS}
    if cmd == 'supply':
        for k in KINDS: supply(k, TAB[k])
    elif cmd == 'score': score(TAB)
    elif cmd == 'worlds':
        soc, N, seed = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); V = C.defaultdict(C.Counter); M = C.defaultdict(list); SK = {}
        for k in KINDS: use(k); SK[k] = skeleton(TAB[k])
        for i in range(N):
            Z = {}
            for k in KINDS:
                use(k); rows = world(k, SK[k], (soc.split('/')*3)[KINDS.index(k)], np.random.default_rng([seed, i, KINDS.index(k)])); Z[k] = one(k, rows, 400, 99, i)
                w = C.Counter(len(v) > 1 for v in Z[k][0].dates.values())
                for n in WINS:
                    r = Z[k][1][n]; V[k, n][r['verdict']] += 1; M[k, n].append((r['near'], r['far'], r['focal'], r['dates'], w[True]+w[False], w[True], r.get('moved', [np.nan])[0]))
            for n, x in compare(Z, 400, np.random.default_rng([seed, i, 9]), False).items(): V[('against sperm',)+n][x[0]] += 1; M[('against sperm',)+n].append(x[1])
            if i % 10 == 9 or i == N-1: print(i+1, file=sys.stderr, flush=True)
        for k in V:
            m = np.array(M[k], float)
            print(f'{soc} | {" ".join(k)} | {dict(V[k])}', '| near %.3f far %.3f cases %.0f dates %.0f animals %.0f on two dates %.0f away %+.3f' % tuple(np.nanmean(m, 0)) if m.ndim == 2 else f'| median {np.nanmedian(m):+.2f}, middle 80% {np.nanquantile(m, .1):+.2f} to {np.nanquantile(m, .9):+.2f}')

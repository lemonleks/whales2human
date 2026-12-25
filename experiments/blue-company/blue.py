"""Do blue whales, too, come back with the whale they were photographed beside? The rule of T-2799 on the scale of T-2799.

comeback.py is the program of T-2799 (as it stands after its reviews), yard.py the one of T-2828 (humpbacks and killer whales,
commit 877d3f004). Both are byte-for-byte copies. This file reads the blue whale table,
names its areas, and compares blue whales with sperm whales.

  python3 -I blue.py supply BLUE                       counts only, never looks at the second whale
  python3 -I blue.py worlds BLUE SPERM SOC_BLUE SOC_SPERM N SEED     (SOC_SPERM may be 'real') made-up animals in the real dates, places, name counts
  python3 -I blue.py company BLUE N SOC ...            the test of company alone on made-up animals
  python3 -I blue.py score BLUE SPERM                  the one score
BLUE and SPERM are GBIF rows, one JSON object per line (checksums in plan.md). Needs numpy.
"""
import sys, os, json, collections as C, datetime as D, importlib.util
import numpy as np
def _load(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(os.path.dirname(os.path.abspath(__file__)), n + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
y = _load('yard'); c = y.c; WINS = y.WINS

def area(a, b):
    if a < 30: return f'south {round(a/3)} {round(b/8)}'
    if a < 33.3: return 'San Diego'
    if a < 35: return 'Santa Barbara Channel'
    if a < 36.3: return 'Big Sur'
    if a < 37.2: return 'Monterey'
    if a < 39: return 'Farallones'
    if a < 42.5: return 'north'
    return f'far north {round(a/3)} {round(b/8)}'

def tenth(a, b): return all(abs(x*10-round(x*10)) < 1e-6 for x in (a, b))

def read_blue(path):
    """(whale, day, hour or None, place, 'one'). No hour, so not used for near and far: rows at 00:00 and rows whose place is a full tenth of a degree both ways.
    A place gets a tiny step (under a metre) for each date: places here are rounded to a hundredth of a degree, so the same place on two dates is no stand-in."""
    out = []; step = {}
    for l in open(path):
        r = json.loads(l); a, b, t = r['decimalLatitude'], r['decimalLongitude'], r['eventDate']
        if not r['organismID'] or a is None: continue
        h = int(t[11:13])+int(t[14:16])/60
        if t[11:16] == '00:00' or tenth(a, b): h = None
        k = step.setdefault((a, b, t[:10]), len(step)); q = b+k*1e-9; y.AREA[q] = area(a, b)
        out.append((r['organismID'], D.date.fromisoformat(t[:10]).toordinal(), h, (a, q), 'one'))
    return out

def use(kind): c.island = y.azores if kind == 'sperm' else y.AREA.__getitem__
def table(kind, path):
    use(kind); return c.read(path) if kind == 'sperm' else read_blue(path)

def same(u, v): return any(i[0] == j[0] and i[1] == j[1] for i in u for j in v)

def supply(rows):
    use('blue'); X = c.Data(rows); c.supply(X, rows); n = C.Counter(); dd = C.defaultdict(set)
    for d, v in X.day.items():
        W = sorted(v)
        for i in range(len(W)):
            for j in range(i):
                if X.kind(v[W[i]], v[W[j]]) == 'near': k = 'one sighting' if same(v[W[i]], v[W[j]]) else 'neighbours'; n[k] += 1; dd[k].add(d)
    print('near pairs', dict(n), 'dates', {k: len(v) for k, v in dd.items()})
    print('animals on one date only', sum(len(v) == 1 for v in X.dates.values()))
    T, M, L = c.build(X, WINS), c.build(X, WINS, only_moved=True), c.build(X, WINS, lift=True)
    for k, w in WINS.items():
        r = c.focal(T, k); s = lambda q: f'{len(q)} cases, {len({x[0] for x in q})} dates, {len({y.month(x) for x in q})} months, {len({x[1] for x in q})} whales A'
        print(k, s(r)); print('  areas', C.Counter(X.day[x[0]][x[1]][0][3] for x in r).most_common(), 'years', sorted(C.Counter(D.date.fromordinal(x[0]).year for x in r).items()))
        print('  A 8 km or more away', s(c.focal(M, k)), '| own rate', s(c.focal(L, k)), "| A's second place", s(y.placed(X, *w)))
        print('  own sighting against neighbours', s(y.cases(X, *w, kind=mates(X))))
        for lab, want in (('one sighting', True), ('neighbours', False)): print(f'  near = {lab}:', s(y.cases(X, *w, kind=pick(X, want))))

def pick(X, want):
    def f(d, a, b):
        u, v = X.day[d][a], X.day[d][b]; q = X.kind(u, v); return None if q == 'near' and same(u, v) != want else q
    return f

# ------------------------------------------------------------------ made-up blue whales and sperm whales
#            animals per name, visits a year: few, share that comes often, how often; days of a stay; share of a group missed by the camera
y.SEA['blue'] = (1.35, .3, .15, (.8, 3), 25, .25)
#            as in yard.py: size of a lasting group, share of visits spent with it, passing group, days it lasts, share at its own corner, kind of corner
y.SOCIETY.update({'pairs': (2, 1, 1, 0, 0, 0), 'pairs in corners': (2, 1, 1, 0, .95, 0), 'pairs of a year': (2, 1, 1, 0, 0, 0), 'pairs of a year in corners': (2, 1, 1, 0, .95, 1)})

def made_up(kind, SK, society, rng):
    """yard.world(); in 'pairs of a year' every second whale gets another name each year, so partners change from year to year"""
    rows = y.world(kind, SK, society, rng)
    if not society.startswith('pairs of a year'): return rows
    top = C.defaultdict(int)
    for w, *_ in rows:
        if '/' in w: i, n = w.rsplit('/', 1); top[i] = max(top[i], int(n))
    P = {}; out = []
    for w, d, *a in rows:
        if '/' in w:
            i, n = w.rsplit('/', 1); n = int(n); k = i, D.date.fromordinal(d).year
            if n % 2:
                if k not in P: P[k] = rng.permutation(top[i]//2+1)
                w = f'{i}/{2*P[k][n//2]+1}'
        out.append((w, d, *a))
    return out

NEAR = {'near': None, 'one sighting': True, 'neighbours': False}
def mates(X):
    """for the test of company: 'near' is a whale of A's own sighting, 'far' a neighbour (another sighting within 30 minutes and 3 km)"""
    def f(d, a, b):
        u, v = X.day[d][a], X.day[d][b]; return None if X.kind(u, v) != 'near' else 'near' if same(u, v) else 'far'
    return f
LEVEL = .01                                 # 97.5% ranges gave a false COMPANY in 12 of 320 made-up tables without company
def company(r, fam, B, rng):
    """COMPANY when the whole 99% range of own sighting less neighbours lies above zero, by the widest of four units"""
    if len({x[0] for x in r}) < 20: return 'TOO FEW'
    return 'COMPANY' if y.wide(r, fam, B, rng, y.points, LEVEL)[0][0] > 0 else 'NOT SHOWN'
def rows_of(X, w): return {n: y.cases(X, *WINS[w], kind=None if want is None else pick(X, want)) for n, want in NEAR.items()}

def reading(rb, fb, rs, fs, B, rng):
    """blue whale points against three quarters and against half of the sperm whale points, whole 97.5% range"""
    if min(len({x[0] for x in r}) for r in (rb, rs)) < 20: return 'TOO FEW', None, None
    part = lambda q: y.against(rb, fb, [(d, a, q*n, q*f, w) for d, a, n, f, w in rs], fs, B, rng, y.points)[1]
    most, half = part(.75), part(.5); less, more = most[1] < 0, half[0] > 0
    return 'IN BETWEEN' if less and more else 'CLEARLY LESS' if less else 'AS IN SPERM WHALES' if more else 'CANNOT TELL', most, half

def worlds(blue, sperm, soc_b, soc_s, N, seed):
    """SOC_SPERM 'real': made-up blue whales are read against the published sperm whale result itself"""
    TAB = {'sperm': sperm, 'blue': sorted(blue, key=lambda r: (r[1], -1 if r[2] is None else r[2], r[3]))}; SK = {}; V = C.defaultdict(C.Counter); M = C.defaultdict(list); real = None
    for k in TAB: use(k); SK[k] = y.skeleton(TAB[k])
    if soc_s == 'real': use('sperm'); X = c.Data(sperm); T = c.build(X, WINS); real = {w: c.focal(T, w) for w in WINS}, c.families(X)
    for i in range(N):
        for j, (k, s) in enumerate((('sperm', soc_s), ('blue', soc_b))):
            if s == 'real': rs, fs = real; continue
            use(k); X, o, R, fam = y.one(k, made_up(k, SK[k], s, np.random.default_rng([seed, i, j])), 400, 99, i); few = [len(v) > 1 for v in X.dates.values()]
            if k == 'sperm': rs, fs = R, fam
            for w in WINS:
                r = o[w]; V[k, w][r['verdict']] += 1; e = []
                if k == 'blue':
                    V['own sighting against neighbours', w][company(y.cases(X, *WINS[w], kind=mates(X)), fam, 400, np.random.default_rng([seed, i, 8]))] += 1
                    for n, q in rows_of(X, w).items(): V['reading of '+n, w][reading(q, fam, rs[w], fs, 400, np.random.default_rng([seed, i, 9]))[0]] += 1; e += c.estimate(q)[1:]
                M[k, w].append((r['near'], r['far'], r['focal'], r['dates'], len(few), sum(few), r.get('moved', [np.nan])[0], *e[2:]))
        if i % 10 == 9: print(i+1, file=sys.stderr, flush=True)
    for k in V:
        m = f'{soc_b} | {soc_s} | {" ".join(k)} | {dict(V[k])}'
        if k in M:
            q = np.nanmean(np.array(M[k], float), 0); m += ' | near %.3f far %.3f cases %.0f dates %.0f animals %.0f on two dates %.0f away %+.3f' % tuple(q[:7])
            if k[0] == 'blue': m += ' | one sighting %.3f against %.3f, neighbours %.3f against %.3f' % tuple(q[7:])
        print(m, flush=True)

def mates_only(blue, societies, N):
    """error rate and power of the test of company alone, with three widths of range"""
    use('blue'); SK = y.skeleton(sorted(blue, key=lambda r: (r[1], -1 if r[2] is None else r[2], r[3])))
    for soc in societies:
        V = C.defaultdict(C.Counter); E = C.defaultdict(list)
        for i in range(N):
            X = c.Data(made_up('blue', SK, soc, np.random.default_rng([77, i]))); fam = c.families(X)
            for w in WINS:
                r = y.cases(X, *WINS[w], kind=mates(X)); E[w].append(c.estimate(r)[0]); g = np.random.default_rng([78, i])
                for L in (.025, .01, .005): V[w][f'{100-100*L}%'] += int(y.wide(r, fam, 1000, g, y.points, L)[0][0] > 0)
        for w in V: print(f'{soc} | {w} | own sighting less neighbours: mean {np.mean(E[w]):+.3f}, spread {np.std(E[w]):.3f} | range above zero, of {N} runs: {dict(V[w])}', flush=True)

# ------------------------------------------------------------------ the score
def score(blue, sperm):
    rng = np.random.default_rng(11); Z = {}
    for k, t in (('sperm', sperm), ('blue', blue)):
        Z[k] = X, o, R, fam = y.one(k, t, 10000, 4999, 1); print(f'\n===== {k}: the rule of T-2799 as it stands'); c.show(o)
        for w in WINS: y.line(f'{w}, widest of four units, 97.5%', R[w], fam, rng, 10000, .025)
    use('blue'); X, o, R, fam = Z['blue']; Y = {w: rows_of(X, w) for w in WINS}
    print('\n===== blue whales on the sperm whale scale, 97.5%')
    for w in WINS:
        for n, q in Y[w].items():
            y.line(f'{w}, {n}', q, fam, rng, 10000, .025); v, most, half = reading(q, fam, Z['sperm'][2][w], Z['sperm'][3], 10000, rng)
            if most is not None: print(f'     less three quarters of the sperm whale points {100*most[0]:+.1f} to {100*most[1]:+.1f}, less half {100*half[0]:+.1f} to {100*half[1]:+.1f}')
            print(f'     READING {w}, {n}: {v}')
        q = y.cases(X, *WINS[w], kind=mates(X)); y.line(f"{w}, whales of A's own sighting (as near) against neighbours (as far), 99%", q, fam, rng, 10000, LEVEL); print(f'     TEST OF COMPANY {w}: {company(q, fam, 10000, rng)}')
    print('\n===== other planned rows, 95%'); W = {f'{a}-{b}': (a, b) for a, b in c.CURVE}
    for lab, sg in (('later', 1), ('earlier', -1)):
        for n, ab in W.items():
            for m in ('one sighting', 'neighbours'): y.line(f'{lab} {n} days, {m}', y.cases(X, *ab, kind=pick(X, NEAR[m]), sign=sg), fam, rng)
    placed = lambda a, d, e: (a, e) in X.pos; yr = lambda x: D.date.fromordinal(x[0]).year; mo = lambda x: D.date.fromordinal(x[0]).month
    for w, (lo, hi) in WINS.items():
        print(f' -- {w}'); assert abs(c.estimate(Y[w]['near'])[0]-c.estimate(R[w])[0]) < 1e-9
        for n, want in NEAR.items():
            K = None if want is None else pick(X, want); near = lambda **q: y.cases(X, lo, hi, kind=K, **q)
            print(f'  - {n}'); y.line('mirror in time', near(sign=-1), fam, rng)
            for a, b in ((0, 3), (3, 8), (8, 30), (30, 100), (100, 9999)): y.line(f'A next seen {a} to {b} km from its first place', near(keep=lambda x, d, e: (z := y.apart(X, x, d, x, e)) is not None and a <= z < b), fam, rng)
            y.line('in one sighting with A again', near(keep=placed, seen=lambda x, b, e: b in X.day[e] and same(X.day[e][x], X.day[e][b])), fam, rng)
            y.line('first day in June to August', [x for x in Y[w][n] if 6 <= mo(x) <= 8], fam, rng); y.line('first day in September to November', [x for x in Y[w][n] if 9 <= mo(x) <= 11], fam, rng)
            for lab, u in (('area', lambda x: X.day[x[0]][x[1]][0][3]), ('year', yr), ('month', y.month), ('first date', lambda x: x[0]), ('family', lambda x: fam(x[1])), ('whale', lambda x: x[1])):
                t = C.Counter()
                for x in Y[w][n]: t[u(x)] += x[4]
                if t: top = t.most_common(1)[0][0]; y.line(f'without the {lab} that carries most'+(f' ({top})' if lab in ('area', 'year', 'month') else ''), [x for x in Y[w][n] if u(x) != top], fam, rng)
            U = y.collections_by(Y[w][n], y.month) if Y[w][n] else (0, 0, 0); print(f'  months with near above far {U[0]}, below {U[1]}, equal {U[2]}')
        y.line('own sighting against neighbours, A 8 km or more away', y.cases(X, lo, hi, kind=mates(X), keep=lambda a, d, e: X.moved(a, d, e)), fam, rng); y.line('own sighting against neighbours, mirror in time', y.cases(X, lo, hi, kind=mates(X), sign=-1), fam, rng)
        y.line("all near, beyond the other whale's rate at A's second place on days without A", y.placed(X, lo, hi), fam, rng)
        def cap(km, strict=False):
            def f(d, a, b):
                u, v = X.day[d][a], X.day[d][b]; q = X.kind(u, v, strict=strict); return None if q == 'far' and min(c.km(i[1], j[1]) for i in u for j in v) > km else q
            return f
        for lab, K in (('far whales 8 to 30 km away', cap(30)), ('far too far for one moving group', cap(1e9, True))): y.line('all near, '+lab, y.cases(X, lo, hi, kind=K), fam, rng)
        n = C.defaultdict(set)
        for r in blue: n[r[3][0], round(r[3][1], 6)].add(r[1])
        Q = c.Data([(a, d, h if len(n[p[0], round(p[1], 6)]) == 1 else None, p, s) for a, d, h, p, s in blue]); y.line('all near, only places used on one date, as in T-2799', y.cases(Q, lo, hi), c.families(Q), rng)

if __name__ == '__main__':
    A = sys.argv
    if A[1] == 'supply': supply(table('blue', A[2]))
    elif A[1] == 'worlds': worlds(table('blue', A[2]), table('sperm', A[3]), A[4], A[5], int(A[6]), int(A[7]))
    elif A[1] == 'company': mates_only(table('blue', A[2]), A[4:], int(A[3]))
    elif A[1] == 'score': score(table('blue', A[2]), table('sperm', A[3]))

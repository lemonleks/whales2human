"""Checks chosen AFTER the score.  python3 -I after.py DIR   (needs numpy; uses yard.py and comeback.py beside it)"""
import sys, os, importlib.util, collections as C, datetime as D
import numpy as np
_s = importlib.util.spec_from_file_location('yard', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yard.py')); y = importlib.util.module_from_spec(_s); _s.loader.exec_module(y); c = y.c
rng = np.random.default_rng(3); Z = {}
for k in y.KINDS:
    rows = y.read(k, sys.argv[1]); y.use(k); X = c.Data(rows); fam = c.families(X); Z[k] = {}
    isl = C.defaultdict(lambda: C.defaultdict(set))
    for w, d, h, p, s in rows: isl[c.island(p[1])][d].add(w)
    out_ = {i: np.array(sorted(v)) for i, v in isl.items()}
    print(f'\n===== {k}')
    for w, (lo, hi) in y.WINS.items():
        r = y.cases(X, lo, hi); Z[k][w] = r, fam; print(f' -- {w}'); y.line('planned', r, fam, rng)
        print(f'  cases with any near animal seen again with A {sum(x[2] > 0 for x in r)}, any far one {sum(x[3] > 0 for x in r)}, of {len(r)}')
        def kind(f):
            def g(d, a, b):
                u, v = X.day[d][a], X.day[d][b]; q = X.kind(u, v); return f(d, a, b, u, v, q)
            return g
        back = lambda d, b: bool(c.inwin(X.arr[b], d, lo, hi, 1))
        y.line('only near and far animals that are themselves seen again in the window', y.cases(X, lo, hi, kind=kind(lambda d, a, b, u, v, q: q if q and back(d, b) else None)), fam, rng)
        for m, z in ((10, .5), (5, .2)):
            tight = lambda d, a, b, u, v, q: 'near' if any(abs(i[0]-j[0]) <= m/60 and c.km(i[1], j[1]) <= z for i in u for j in v) else 'far' if q == 'far' else None
            t = y.cases(X, lo, hi, kind=kind(tight)); y.line(f'near only within {m} minutes and {1000*z:.0f} m', t, fam, rng); Z[k][w, m] = t, fam
        # how often is an animal photographed that is surely still there: seen before and after within the window, on days with named photographs in its area
        if w == 'days':
            S = []
            for d, v in X.day.items():
                for b in v:
                    L = c.inwin(X.arr[b], d, lo, hi, 1)
                    if len(L) < 1: continue
                    E = out_[v[b][0][3]]; E = E[(E > d) & (E < L[-1])]
                    if len(E): S.append((d, b, np.mean([e in X.dates[b] for e in E]), 0., 1.))
            q = y.wide(S, fam, 4000, rng, lambda n, f: n, .05); print(f'  CAMERA: an animal seen before and after a day with photographs is seen on that day in {np.mean([x[2] for x in S]):.3f} ({q[0][0]:.3f} to {q[0][1]:.3f}) of cases, {len(S)} animals and days')
            # the same for days on which another animal of the first day is seen again
            S = []
            for d, v in X.day.items():
                for b in v:
                    L = c.inwin(X.arr[b], d, lo, hi, 1)
                    if not L: continue
                    E = sorted({e for a in v if a != b for e in c.inwin(X.arr[a], d, lo, hi, 1) if e < L[-1]})
                    if E: S.append((d, b, np.mean([e in X.dates[b] for e in E]), 0., 1.))
            print(f'  CAMERA, only days on which some other animal of the first day is seen: {np.mean([x[2] for x in S]):.3f}, {len(S)} animals and days')
        # animals of the same area and month that were not there on the first day
        T = N = 0.
        for d, a, n, f, m in r:
            i = X.day[d][a][0][3]; L = c.inwin(X.arr[a], d, lo, hi, 1); G = range(-30, 31) if w == 'years' else range(-30, 0)
            O = set().union(*(isl[i].get(d+g, ()) for g in G))-isl[i][d]
            if O: T += m*np.mean([np.mean([e in X.dates[o] for e in L]) for o in O]); N += m
        print(f'  animals named there within 30 days {"before or after" if w == "years" else "before"} but not on the first day: share seen with A later {T/N:.3f}')
        for a, b in ((1900, 2021), (2022, 2030)): y.line(f'first days {a} to {b}', [x for x in r if a <= D.date.fromordinal(x[0]).year <= b], fam, rng)
        for a, b in ((4, 5), (5, 11), (11, 99)): y.line(f'{a} to {b-1} animals with place and time on the first day' , [x for x in r if a <= len(X.day[x[0]]) < b], fam, rng)
        one = C.defaultdict(list)
        for x in r: one[x[1]].append(x)
        print('  each animal A counts once: %d animals, near %.3f, far %.3f' % (len(one), np.mean([np.mean([q[2] for q in v]) for v in one.values()]), np.mean([np.mean([q[3] for q in v]) for v in one.values()])))
        if k == 'sperm': Z['any source', w] = y.cases(X, lo, hi, kind=lambda d, a, b: X.kind(X.day[d][a], X.day[d][b], True)), fam
print('\n===== humpback less sperm whale, points, 97.5%')
for w in y.WINS:
    h = Z['humpback'][w]
    def show(lab, a, b):
        e, q = y.against(a[0], a[1], b[0], b[1], 10000, rng, y.points); t = y.against(a[0], a[1], [(d, x, .75*n, .75*f, m) for d, x, n, f, m in b[0]], b[1], 10000, rng, y.points)[1]
        print(f'  {w}, {lab}: {100*e:+.1f} ({100*q[0]:+.1f} to {100*q[1]:+.1f}); less three quarters of sperm whale {100*t[0]:+.1f} to {100*t[1]:+.1f}')
    show('as planned', h, Z['sperm'][w]); show('sperm whales with any source, as for humpbacks', h, Z['any source', w]); show('near within 10 minutes and 500 m in both', Z['humpback'][w, 10], Z['sperm'][w, 10])
print('\n===== animals photographed within 10 minutes and 500 m: place or company?')
for k in ('humpback', 'sperm'):
    rows = y.read(k, sys.argv[1]); y.use(k); X = c.Data(rows); fam = c.families(X); print(f' -- {k}')
    twin = lambda u, v: any(i[0] == j[0] and i[1] == j[1] for i in u for j in v)
    def kd(d, a, b, m=10, z=.5, no_twin=False):
        u, v = X.day[d][a], X.day[d][b]; q = X.kind(u, v)
        if q == 'far': return q
        return 'near' if any(abs(i[0]-j[0]) <= m/60 and c.km(i[1], j[1]) <= z for i in u for j in v) and not (no_twin and twin(u, v)) else None
    for a, b in ((1, 1), (2, 3), (4, 7), (8, 14), (15, 60), (61, 250), (251, 800)): y.line(f'{a} to {b} days', y.cases(X, a, b, kind=kd), fam, rng)
    for w, (lo, hi) in y.WINS.items():
        y.line(f'{w}, A next seen 8 km or more away', y.cases(X, lo, hi, kind=kd, keep=lambda x, d, e: (q := y.apart(X, x, d, x, e)) is not None and q >= 8), fam, rng)
        y.line(f'{w}, mirror in time', y.cases(X, lo, hi, kind=kd, sign=-1), fam, rng)
        y.line(f'{w}, without pairs of the very same minute and place', y.cases(X, lo, hi, kind=lambda d, a, b: kd(d, a, b, no_twin=True)), fam, rng)
        y.line(f'{w}, only side by side at 3 km but NOT this close', y.cases(X, lo, hi, kind=lambda d, a, b: None if (q := X.kind(X.day[d][a], X.day[d][b])) == 'near' and kd(d, a, b) == 'near' else q), fam, rng)
        old = X.kind                                      # the place row with the closer "near"
        X.kind = lambda u, v, cross=False, strict=False: (lambda q: q if q == 'far' else 'near' if any(abs(i[0]-j[0]) <= 1/6 and c.km(i[1], j[1]) <= .5 for i in u for j in v) else None)(old(u, v, cross, strict))
        y.line(f"{w}, beyond the other animal's rate at A's second place on days without A", y.placed(X, lo, hi), fam, rng); X.kind = old

"""Reviewer's recount, written from plan.md (no import of comeback.py, yard.py or check.py).
python3 -I review_check.py DIR     DIR holds humpback.jsonl, killer.jsonl, sperm.jsonl. Needs numpy."""
import sys, json, re, math, collections as C, datetime as D
import numpy as np
DIR = sys.argv[1]; NEAR, FAR = 3.0, 8.0; WIN = {'days': (1, 14), 'years': (251, 10**6)}; B = 4000

def area(k, la, lo):
    if k == 'sperm': return 'SM' if lo > -26.4 else 'TE' if lo > -27.7 else 'CE' if lo > -29.5 else 'WE'
    if k == 'humpback':
        if 65 <= la <= 67.5 and -25 <= lo < -16: return 'N Iceland' if lo >= -20 else 'Westfjords'
        if 66 <= la <= 71 and 25 <= lo <= 42: return 'Barents'
        if la >= 74 and 5 <= lo <= 35: return 'Svalbard'
        return round(la/3), round(lo/8)
    for lim, n in ((31, 'Baja'), (35.4, 'S Calif'), (38.5, 'Monterey'), (47, 'outer')):
        if la < lim: return n
    if la < 49.6 and lo > -125: return 'Salish'
    if 54.5 <= la < 60 and lo > -140: return 'SE Alaska S' if la < 57.2 else 'SE Alaska N'
    if 58 <= la < 62 and -154 <= lo < -146: return 'Kenai'
    return round(la/2), round(lo/3)

def collection(note):            # sperm whales only; the list of names is not in plan.md, it is taken from T-2799
    note = note.lower()
    for s in ('steiner', 'rita.ferreira', 'quaresma', 'filipa', 'ines clara', 'dbuac'):
        if s in note: return s
    return 'none' if 'no remarks' in note else 'other'

def eco(names):
    """kind of killer whale from its catalogue name. M = mammal hunter (Bigg's, "transient"), F = fish eater ("resident"), else None"""
    for n in names:
        if "Bigg's" in n or 'CAKW' in n or re.match(r'(T\d|CA\d|AT\d)', n): return 'M'
        if re.match(r'([JKLABCDGHIR]\d|A[BDEFGIJKNPSXY]\d)', n): return 'F'

def load(k):
    rows, names = [], C.defaultdict(set)
    for line in open(f'{DIR}/{k}.jsonl'):
        r = json.loads(line); note = r['occurrenceRemarks'] or ''; m = re.search(r'"organism_id":"([^"]*)"', note)
        la, lo = r['decimalLatitude'], r['decimalLongitude']
        if not m or m[1] in ('', '(unknown)') or la is None: continue
        if k == 'sperm' and not (36 <= la <= 40.5 and -32 <= lo <= -24): continue
        t = r['eventDate']; day = D.date.fromisoformat(t[:10]).toordinal(); h = None
        if len(t) > 10: p = [float(x) for x in t[11:19].split(':')]; h = p[0]+p[1]/60+(p[2]/3600 if len(p) > 2 else 0)
        n = re.search(r'"organism_name":"([^"]*)"', note); names[m[1]].add(n[1] if n else '')
        q = re.search(r'"occurrence_remarks":"(.*)"\}?$', note)
        rows.append((m[1], day, h, la, lo, area(k, la, lo), collection(q[1] if q else '') if k == 'sperm' else 0))
    return rows, names

def km(p, q): return 111.2*math.hypot(p[1]-q[1], (p[2]-q[2])*math.cos(math.radians((p[1]+q[1])/2)))

class T:
    def __init__(s, k):
        s.k = k; rows, s.names = load(k); s.seen = C.defaultdict(set); spot = C.defaultdict(set); s.day = C.defaultdict(lambda: C.defaultdict(list)); s.eff = C.defaultdict(set)
        for w, d, h, la, lo, a, c in rows: s.seen[w].add(d); spot[la, lo].add(d); s.eff[c, a].add(d)
        for w, d, h, la, lo, a, c in rows:
            if h is not None and len(spot[la, lo]) == 1: s.day[d][w].append((h, la, lo, a, c))
        s.n = len(rows); s.K = {}; up = {}; pair = C.Counter()
        for d, W in s.day.items():
            for a in W:
                for b in W:
                    if a < b:
                        q = s.link(W[a], W[b]); s.K[d, a, b] = s.K[d, b, a] = q
                        if q == 'near': pair[a, b] += 1
        def f(x):
            while up.get(x, x) != x: x = up[x]
            return x
        for (a, b), n in pair.items():
            if n >= 2: up[f(a)] = f(b)
        s.fam = f; s.pair = pair
    def link(s, P, Q):
        if not {p[4] for p in P} & {q[4] for q in Q}: return None
        z = [(abs(p[0]-q[0]), km(p, q)) for p in P for q in Q]
        if any(t <= .5 and x <= NEAR for t, x in z): return 'near'
        if {p[3] for p in P} == {q[3] for q in Q} and min(x for _, x in z) >= FAR: return 'far'
    def gap(s, a, d, b, e):
        P, Q = s.day.get(d, {}).get(a), s.day.get(e, {}).get(b); return min(km(p, q) for p in P for q in Q) if P and Q else None
    def cases(s, lo, hi, away=False, own=False, far_ok=None):
        """(first day, A, near share, far share, 1/animals of that day seen again)"""
        out = []
        for d, W in s.day.items():
            L = {}
            for a in W:
                e = [x for x in s.seen[a] if lo <= x-d <= hi]
                if away: e = [x for x in e if (g := s.gap(a, d, a, x)) is not None and g >= FAR]
                off = ()
                if own:
                    E = {x for x in s.eff[W[a][0][4], W[a][0][3]] if lo <= x-d <= hi}; e = [x for x in e if x in E]; off = E-s.seen[a]
                    if not off: continue
                if e: L[a] = e, off
            for a, (e, off) in L.items():
                G = {'near': [], 'far': []}
                for b in W:
                    q = s.K.get((d, a, b))
                    if q and not (q == 'far' and far_ok and not far_ok(a, b)):
                        G[q].append(np.mean([x in s.seen[b] for x in e])-(np.mean([x in s.seen[b] for x in off]) if own else 0))
                if G['near'] and G['far']: out.append((d, a, np.mean(G['near']), np.mean(G['far']), 1/len(L)))
        return out

def est(r):
    w = np.array([x[4] for x in r]); return [float((w*np.array([x[i] for x in r])).sum()/w.sum()) for i in (2, 3)]
def boot(r, unit, rng, c=(1, -1)):
    U = {}; g = np.array([U.setdefault(unit(x), len(U)) for x in r]); w = np.array([x[4] for x in r]); y = np.array([c[0]*x[2]+c[1]*x[3] for x in r]); m = len(U)
    k = rng.integers(0, m, (B, m)); return np.bincount(g, w*y, m)[k].sum(1)/np.bincount(g, w, m)[k].sum(1)
def widest(r, X, rng, lev=.025):
    best = None
    for n, u in (('months', lambda x: D.date.fromordinal(x[0]).strftime('%Y%m')), ('weeks', lambda x: D.date.fromordinal(x[0]).isocalendar()[:2]), ('families', lambda x: X.fam(x[1])), ('animals', lambda x: x[1])):
        z = boot(r, u, rng); q = np.quantile(z, [lev/2, 1-lev/2])
        if best is None or q[1]-q[0] > best[1][1]-best[1][0]: best = n, q, z
    return best
def say(lab, r, X, rng, lev=.025):
    if len({x[0] for x in r}) < 5: print(f'{lab}: {len(r)} cases, too few dates'); return
    n, f = est(r); u, q, _ = widest(r, X, rng, lev); print(f'{lab}: {len(r)} cases, {len({x[0] for x in r})} dates, near {n:.4f}, far {f:.4f}, {100*(n-f):+.1f} points ({100*q[0]:+.1f} to {100*q[1]:+.1f}, by {u})')

rng = np.random.default_rng(2828); X = {k: T(k) for k in ('sperm', 'humpback', 'killer')}; R = {}
print('=== 1. main counts, my own program; ranges 97.5%, widest of months, weeks, families, animals')
for k, x in X.items():
    print(f'-- {k}: {x.n} named rows, {len(x.seen)} animals')
    for w, (lo, hi) in WIN.items():
        R[k, w] = r = x.cases(lo, hi); say(w, r, x, rng); say(f'{w}, A away', x.cases(lo, hi, away=True), x, rng); say(f'{w}, beyond own rate', x.cases(lo, hi, own=True), x, rng)
        # plan text read literally: "each first day has the weight of its animals that are seen again"
        n = {}; [n.setdefault(y[0], round(1/y[4])) for y in r]; c = C.Counter(y[0] for y in r)
        say(f'{w}, literal reading of the plan sentence on weights', [(*y[:4], n[y[0]]/c[y[0]]) for y in r], x, rng)
print('=== 2. humpback less sperm whale, points')
for w in WIN:
    h, s = widest(R['humpback', w], X['humpback'], rng)[2], widest(R['sperm', w], X['sperm'], rng)[2]
    for c in (1, .75, .5): q = np.quantile(h-c*s, [.0125, .9875])*100; print(f'{w}: humpback less {c} of sperm whale {q[0]:+.1f} to {q[1]:+.1f}')
print('=== 3. killer whales: the kind is written in the table (organism_name: T.., CA.., AT.., "Bigg\'s KW", CAKW = seal hunters; J K L, A.., AB to AY = fish eaters)')
x = X['killer']; E = {a: eco(n) for a, n in x.names.items()}; print('animals by kind', dict(C.Counter(E.values())))
for w, (lo, hi) in WIN.items():
    P = C.Counter((q, 'same' if E[a] == E[b] else 'different') for (d, a, b), q in x.K.items() if q and a < b and E[a] and E[b])
    say(f'{w}, far animals of the same known kind only', x.cases(lo, hi, far_ok=lambda a, b: E[a] and E[a] == E[b]), x, rng)
    say(f'{w}, far animals not known to be of another kind', x.cases(lo, hi, far_ok=lambda a, b: not (E[a] and E[b] and E[a] != E[b])), x, rng)
print('pairs with both kinds known', dict(P), '; far pairs in all', sum(q == 'far' for (d, a, b), q in x.K.items() if a < b))
print('=== 4. does the place alone bring animals back together? Animals photographed 3 to 30 days before or after the first day, not on it, never near A,')
print('    within 3 km of A\'s first place ("near") against 8 km or more from it in the same area ("far"). No company here, only place.')
for k in ('sperm', 'humpback'):
    x = X[k]; days = sorted(x.day)
    for w, (lo, hi) in WIN.items():
        out = []
        for d, a, n, f, m in R[k, w]:
            L = [e for e in x.seen[a] if lo <= e-d <= hi]; N, F = set(), set(); P = x.day[d][a]
            for g in days:
                if not (3 <= abs(g-d) <= 30) or (w == 'days' and g > d): continue
                for b, Q in x.day[g].items():
                    if b == a or b in x.day[d] or x.pair[min(a, b), max(a, b)]: continue
                    z = min(km(p, q) for p in P for q in Q)
                    if z <= NEAR: N.add(b)
                    elif z >= FAR and {p[3] for p in P} == {q[3] for q in Q}: F.add(b)
            F -= N
            if N and F: out.append((d, a, np.mean([np.mean([e in x.seen[b] for e in L]) for b in N]), np.mean([np.mean([e in x.seen[b] for e in L]) for b in F]), m))
        say(f'{k} {w}', out, x, rng, .05)
print('=== 5. does A itself come back to its place? Later days with A within 8 km of its first place, against the other animals photographed within 15 days of that later day')
for k in ('sperm', 'humpback', 'killer'):
    x = X[k]
    for w, (lo, hi) in WIN.items():
        out = []
        for d, a, n, f, m in R[k, w]:
            s, o = [], []
            for e in x.seen[a]:
                if not lo <= e-d <= hi or (g := x.gap(a, d, a, e)) is None: continue
                z = [min(km(p, q) for p in x.day[d][a] for q in Q) < FAR for t in range(e-15, e+16) if t in x.day for b, Q in x.day[t].items() if b != a and Q[0][3] == x.day[d][a][0][3]]
                if z: s.append(g < FAR); o.append(np.mean(z))
            if s: out.append((d, a, np.mean(s), np.mean(o), m))
        say(f'{k} {w}: "near" is A, "far" the others', out, x, rng, .05)

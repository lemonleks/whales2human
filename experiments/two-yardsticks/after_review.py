"""Checks made after the review, all chosen after the score.  python3 -I after_review.py DIR   (needs numpy; uses yard.py and comeback.py beside it)
1. killer whales sorted by the kind written in their names; far animals of the same known kind only
2. what the place alone does: animals that were NOT there on the first day, by how far from A's first place they were photographed
3. where the upper end of the planned reading lies, with many draws and several seeds
4. the reading when the plan's sentence on weights is taken literally: a first day weighs as much as it has animals seen again"""
import sys, os, re, json, importlib.util, collections as C
import numpy as np
_s = importlib.util.spec_from_file_location('yard', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yard.py')); y = importlib.util.module_from_spec(_s); _s.loader.exec_module(y); c = y.c
DIR = sys.argv[1]; rng = np.random.default_rng(8)

def kind(n):
    """from the name in the table. SEAL: Bigg's or transient. FISH: resident. TROPIC: eastern tropical Pacific. Else None"""
    if "Bigg's" in n or 'CAKW' in n or re.match(r'(NGOS-)?(T|AT|CA)\d', n): return None if re.match(r'CA5\d\d', n) else 'SEAL'   # CA500 and up are offshore whales
    if 'SRKW' in n or 'NRKW' in n or 'Resident' in n or 'AG pod' in n or re.match(r'(A[A-SU-Z]|[A-DGHIR]|[JKL])\d', n): return 'FISH'
    if 'ETP' in n: return 'TROPIC'

X = {}
for k in y.KINDS:
    r = y.read(k, DIR); y.use(k); X[k] = c.Data(r); X[k].fam = c.families(X[k])

print('===== 1. killer whales by the kind written in their names'); x = X['killer']; y.use('killer'); N = {}
for l in open(os.path.join(DIR, 'killer.jsonl')):
    q = json.loads(l)['occurrenceRemarks'] or ''; m = re.search(r'"organism_id":"([^"]*)"', q); n = re.search(r'"organism_name":"([^"]*)"', q)
    if m and m[1].split('/')[-1] in x.dates: N[m[1].split('/')[-1]] = n[1] if n else ''
E = {a: kind(n) for a, n in N.items()}; print('animals', len(E), dict(C.Counter(str(v) for v in E.values())))
P = C.Counter()
for d, v in x.day.items():
    W = sorted(v)
    for i, a in enumerate(W):
        for b in W[i+1:]:
            q = x.kind(v[a], v[b])
            if q: P[q, 'not both known' if not (E[a] and E[b]) else 'same kind' if E[a] == E[b] else 'different kinds'] += 1
for q in sorted(P): print('  pairs', *q, P[q])
def only(test): return lambda d, a, b: (q if q != 'far' or test(E[a], E[b]) else None) if (q := x.kind(x.day[d][a], x.day[d][b])) else None
for w, (lo, hi) in y.WINS.items():
    y.line(f'{w}, as planned', y.cases(x, lo, hi), x.fam, rng, 4000, .025)
    y.line(f'{w}, far animals of the same known kind only', y.cases(x, lo, hi, kind=only(lambda p, q: p and p == q)), x.fam, rng, 4000, .025)
    y.line(f'{w}, far animals not known to be of another kind', y.cases(x, lo, hi, kind=only(lambda p, q: not (p and q and p != q))), x.fam, rng, 4000, .025)
    r = y.cases(x, lo, hi)
    for g in ('SEAL', 'FISH'): y.line(f'{w}, A of kind {g}', [z for z in r if E[z[1]] == g], x.fam, rng, 4000, .025)

print('===== 2. place without company, 95%. Animals not seen on the first day, photographed there 3 to 30 days from it (days: before it only):')
print("      within 3 km of A's first place (here called near) against 8 km or more from it in the same area (far)")
for k in y.KINDS:
    x = X[k]; y.use(k); days = sorted(x.day); beside = C.defaultdict(set)
    for d, v in x.day.items():
        for a in v:
            for b in v:
                if a != b and x.kind(v[a], v[b], True) == 'near': beside[a].add(b)
    for w, (lo, hi) in y.WINS.items():
        r = y.cases(x, lo, hi)
        for lab, skip in (('those never near A on any date', True), ('all of them', False)):
            out = []
            for d, a, _, _, m in r:
                L = c.inwin(x.arr[a], d, lo, hi, 1); G = {'near': set(), 'far': set()}; U = x.day[d][a]
                for g in days:
                    if not 3 <= abs(g-d) <= 30 or (w == 'days' and g > d): continue
                    for b, V in x.day[g].items():
                        if b == a or d in x.dates[b] or (skip and b in beside[a]) or V[0][3] != U[0][3]: continue
                        z = min(c.km(p[1], q[1]) for p in U for q in V)
                        if z <= 3: G['near'].add(b)
                        elif z >= 8: G['far'].add(b)
                G['far'] -= G['near']
                if G['near'] and G['far']: out.append((d, a, *(np.mean([np.mean([e in x.dates[b] for e in L]) for b in G[q]]) for q in ('near', 'far')), m))
            y.line(f'{k}, {w}, {lab}', out, x.fam, rng)

print('===== 3. humpback less three quarters of sperm whale, points: ends of the 97.5% range, 40,000 draws, eight seeds')
for w, (lo, hi) in y.WINS.items():
    h, s = (y.cases(X[k], lo, hi) for k in ('humpback', 'sperm')); s = [(d, a, .75*n, .75*f, m) for d, a, n, f, m in s]; Q = []
    for seed in range(8): Q.append(100*y.against(h, X['humpback'].fam, s, X['sperm'].fam, 40000, np.random.default_rng(seed), y.points)[1])
    Q = np.array(Q); print(f'  {w}: lower {Q[:, 0].min():+.2f} to {Q[:, 0].max():+.2f}, upper {Q[:, 1].min():+.2f} to {Q[:, 1].max():+.2f}')

print('===== 4. weights read literally, 97.5%'); rng = np.random.default_rng(4); Z = {}
for w, (lo, hi) in y.WINS.items():
    for k in y.KINDS:
        r = y.cases(X[k], lo, hi); n = C.Counter(z[0] for z in r); Z[k] = [(*z[:4], round(1/z[4])/n[z[0]]) for z in r]; y.line(f'{k}, {w}', Z[k], X[k].fam, rng, 10000, .025)
    q = 100*y.against(Z['humpback'], X['humpback'].fam, [(d, a, .75*n, .75*f, m) for d, a, n, f, m in Z['sperm']], X['sperm'].fam, 40000, rng, y.points)[1]
    print(f'  {w}: humpback less three quarters of sperm whale {q[0]:+.1f} to {q[1]:+.1f} points')

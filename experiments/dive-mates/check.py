"""Second-agent check of T-2844, written from plan.md before opening mates.py. Python 3 + numpy.
python3 -I check.py PHOTOS FAMILIES"""
import sys, zipfile, re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def sheet(path):
    z = zipfile.ZipFile(path)
    ss = [''.join(t.text or '' for t in s.iter(NS+'t')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    head = None
    for _, r in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if r.tag != NS+'row': continue
        d = {}
        for c in r:
            v = c.find(NS+'v')
            if v is not None and v.text is not None:
                d[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
        if head is None: head = d
        else: yield {head[k]: v for k, v in d.items() if k in head}
        r.clear()

def num(x):
    try: return int(float(x))
    except (TypeError, ValueError): return None

LIST = {'F','FF','FFF','EF','RDF','LDF','DORSAL F','DORSAL FLUKE','F - DORSAL SIDE','F- LOB','F - LOB','F - NOPIC'}
def is_tail(p):
    p = p.strip().upper()
    return p in LIST or any(s in p for s in ('NNF','ESCF','ESF','SLOWF')) or bool(re.search(r'NN\dF', p))

raw = list(sheet(sys.argv[1]))
fam = {num(r['ID#']): r.get('Social Unit', '').strip() for r in sheet(sys.argv[2]) if num(r.get('ID#'))}
fam = {k: v for k, v in fam.items() if v and v not in '.?'}
rows, cls = [], defaultdict(Counter)
for r in raw:
    w, c, t = num(r.get('IDN')), num(r.get('Cluster')), float(r['DateTime'])
    if w: cls[w, num(r['Year'])][r.get('Class', '').strip().upper()[:1]] += 1
    rows.append(dict(w=w, c=c, d=int(t), m=(t-int(t))*1440, p=r.get('Part', ''), org=r.get('Organization'),
                     ad=r.get('Adults', '').strip()))
def grown(w, d_year):
    k = cls[w, d_year]; n = sum(k.values())
    return k['C'] <= n/2 and k['M'] <= n/2
year = {int(float(r['DateTime'])): num(r['Year']) for r in raw}

# rule 1: clusters, split at pauses of more than 15 minutes (all rows with a number count)
by, splits = defaultdict(list), 0
for r in rows:
    if r['c']: by[r['d'], r['c']].append(r)
for (d, c), rr in by.items():
    rr.sort(key=lambda r: r['m']); k = 0
    for a, b in zip([None]+rr[:-1], rr):
        if a and b['m']-a['m'] > 15: k += 1; splits += 1
        b['C'] = (c, k)
# rules 2, 3
tr = defaultdict(list)
for r in rows:
    if r['w'] and r['c'] and grown(r['w'], year[r['d']]): tr[r['d'], r['w']].append(r)
V = defaultdict(list)
for (d, w), rr in tr.items():
    rr.sort(key=lambda r: r['m']); cur = [rr[0]]; vs = [cur]
    for a, b in zip(rr, rr[1:]):
        if b['m']-a['m'] > 15: cur = []; vs.append(cur)
        cur.append(b)
    out = []
    for v in vs:
        T = [r for r in v if is_tail(r['p'])]
        out.append(dict(w=w, d=d, s=v[0]['m'], cl={r['C'] for r in v}, t=T[-1]['m'] if T else None,
                        tc=T[-1]['C'] if T else None, rows=v, org=v[0]['org']))
    for a, b in zip(out, out[1:]+[None]): a['nx'] = b
    V[d] += out
print('dates', len(V), 'visits', sum(map(len, V.values())), 'with a tail', sum(v['t'] is not None for x in V.values() for v in x), 'splits', splits)

def pairs(limit=5, lo=25, hi=90, back=20):
    P = []
    for d, vs in V.items():
        for a, b in combinations([v for v in vs if v['t'] is not None], 2):
            if a['w'] == b['w'] or abs(a['t']-b['t']) > limit+1e-6: continue
            mate = a['tc'] == b['tc']
            if not mate and a['cl'] & b['cl']: continue
            nx = [v for v in (a, b) if v['nx']]
            if not nx: continue
            f = min(nx, key=lambda v: v['nx']['s']); o = b if f is a else a
            if not lo <= f['nx']['s']-f['t'] <= hi: continue
            both = bool(o['nx'] and o['nx']['s']-f['nx']['s'] <= back and lo <= o['nx']['s']-o['t'] <= hi)
            fa, fb = fam.get(a['w']), fam.get(b['w'])
            P.append(dict(d=d, pair=tuple(sorted((a['w'], b['w']))), mate=mate, both=both,
                          tog=bool(o['nx'] and f['nx']['cl'] & o['nx']['cl']), f=f, o=o, gap=abs(a['t']-b['t']),
                          fam=fa if fa and fa == fb else 'other', org=a['org']))
    return P
def share(Q, w=None):
    n, s = defaultdict(float), defaultdict(float)
    for i, q in enumerate(Q):
        x = 1 if w is None else w[i]
        n[q['d']] += x; s[q['d']] += x*q['tog']
    k = [s[d]/n[d] for d in n if n[d] > 0]
    return 100*np.mean(k) if k else np.nan
def diff(P, w=None):
    i = [k for k, q in enumerate(P) if q['mate']]; j = [k for k, q in enumerate(P) if not q['mate']]
    g = lambda ix: share([P[k] for k in ix], None if w is None else [w[k] for k in ix])
    return g(i)-g(j)
def pooled(P, w=None):
    w = np.ones(len(P)) if w is None else np.asarray(w, float)
    m = np.array([q['mate'] for q in P]); t = np.array([q['tog'] for q in P])
    a, b = w[m].sum(), w[~m].sum()
    return 100*((w*t)[m].sum()/a-(w*t)[~m].sum()/b) if a and b else np.nan
rng = np.random.default_rng(1)
def rngs(P, n=3000):
    ds = sorted({q['d'] for q in P}); D = {d: k for k, d in enumerate(ds)}
    M = np.full((len(ds), 2), np.nan)
    for d in ds:
        for m in (0, 1):
            x = [q['tog'] for q in P if q['d'] == d and q['mate'] == bool(m)]
            if x: M[D[d], m] = np.mean(x)
    A = []
    for _ in range(n):
        X = M[rng.integers(0, len(ds), len(ds))]
        A.append(100*(np.nanmean(X[:, 1])-np.nanmean(X[:, 0])))
    fs = sorted({q['fam'] for q in P}); F = []
    for _ in range(n//3):
        c = Counter(rng.choice(fs, len(fs)))
        F.append(diff(P, [c[q['fam']] for q in P]))
    return np.nanpercentile(A, [2.5, 97.5]), np.nanpercentile(F, [2.5, 97.5])
def say(name, P, ranges=True):
    for m in (True, False):
        Q = [q for q in P if q['mate'] == m]
        print(' ', name, 'mates' if m else 'non-mates', len(Q), 'on', len({q['d'] for q in Q}), 'dates,', len({q['pair'] for q in Q}),
              'pairs, together', sum(q['tog'] for q in Q), '| date vote %.1f, pair vote %.1f' % (share(Q), 100*np.mean([q['tog'] for q in Q])))
    print('   difference: date vote %+.1f, pair vote %+.1f' % (diff(P), pooled(P)))
    if ranges:
        a, f = rngs(P); print('   date vote, dates drawn %+.1f to %+.1f; families drawn %+.1f to %+.1f' % (*a, *f))
P = pairs(); A = [q for q in P if q['both']]
print('B, together but outside the limits of "both seen again":', sum(q['tog'] and not q['both'] for q in P), '(the plan does not say how they count; here: not together)')
for q in P: q['tog'] = q['tog'] and q['both']
say('A both seen', A); say('B first seen', P)

print('\n1. "Just as close in time"? Minutes between the two tails, both seen again')
for m in (True, False):
    Q = [q for q in A if q['mate'] == m]; g = np.array([q['gap'] for q in Q])
    print('  ', 'mates' if m else 'non-mates', 'median %.0f s, within 1 minute %d of %d (%.0f%%)' % (60*np.median(g), (g <= 1).sum(), len(g), 100*(g <= 1).mean()),
          '| in all of B: within 1 minute %.0f%%' % (100*np.mean([q['gap'] <= 1 for q in P if q['mate'] == m])))
print('   back within how many minutes of each other: mates median %.1f, non-mates %.1f' % tuple(np.median([q['o']['nx']['s']-q['f']['nx']['s'] for q in A if q['mate'] == m]) for m in (True, False)))

print('\n2. What is one vote?')
def by_whales(Q):
    k = defaultdict(list)
    for q in Q: k[q['pair']].append(q['tog'])
    return 100*np.mean([np.mean(v) for v in k.values()]), len(k)
def rng_dates(P, stat, n=2000):
    ds = sorted({q['d'] for q in P}); D = defaultdict(list)
    for q in P: D[q['d']].append(q)
    o = [stat([q for d in rng.choice(ds, len(ds)) for q in D[d]]) for _ in range(n)]
    return '%+.0f to %+.0f' % tuple(np.nanpercentile(o, [2.5, 97.5]))
def bw(P): return by_whales([q for q in P if q['mate']])[0]-by_whales([q for q in P if not q['mate']])[0]
a, b = by_whales([q for q in A if q['mate']]), by_whales([q for q in A if not q['mate']])
print('   each two WHALES one vote: mates %.0f%% (%d), non-mates %.0f%% (%d), difference %+.0f, dates drawn %s' % (*a, *b, a[0]-b[0], rng_dates(A, bw)))

def rng_fam(P, stat, n=2000):
    fs = sorted({q['fam'] for q in P}); D = defaultdict(list)
    for q in P: D[q['fam']].append(q)
    # a family drawn twice is two families: its pairs of whales are kept apart by the copy number
    o = [stat([dict(q, pair=(q['pair'], i)) for i, f in enumerate(rng.choice(fs, len(fs))) for q in D[f]]) for _ in range(n)]
    return '%+.0f to %+.0f' % tuple(np.nanpercentile(o, [2.5, 97.5]))
print('   the same, families drawn', rng_fam(A, bw), '| for comparison each pair of DIVES one vote: %+.1f, dates drawn %s, families drawn %s' % (pooled(A), rng_dates(A, pooled), rng_fam(A, pooled)))

print('\n3. The same date or the same two whales in both arms, each pair of dives one vote')
def cell(name, Q):
    m = [q['tog'] for q in Q if q['mate']]; n = [q['tog'] for q in Q if not q['mate']]
    print('  ', name, 'mates %d of %d, non-mates %d of %d, pair vote %+.0f (dates drawn %s), date vote %+.0f' % (sum(m), len(m), sum(n), len(n), pooled(Q), rng_dates(Q, pooled), diff(Q)))
k = {q['d'] for q in A if q['mate']} & {q['d'] for q in A if not q['mate']}; cell('dates with both kinds:', [q for q in A if q['d'] in k])
cell('dates with one kind only:', [q for q in A if q['d'] not in k])
k = {q['pair'] for q in A if q['mate']} & {q['pair'] for q in A if not q['mate']}; cell('two whales seen as both kinds:', [q for q in A if q['pair'] in k])
cell('without family F:', [q for q in A if q['fam'] != 'F'])
import datetime as DT
iso = lambda d: DT.date.fromordinal(d+693594).isoformat()
bad = lambda d: '2010-02-03' <= iso(d) <= '2010-02-11' or iso(d) in ('2009-03-18', '2010-03-05') or iso(d)[:7] in ('2015-02', '2015-03')
cell('without days of two clocks:', [q for q in A if not bad(q['d'])])
one = max({q['d'] for q in A}, key=lambda d: abs(pooled([q for q in A if q['d'] != d])-pooled(A)))
cell('without %s:' % iso(one), [q for q in A if q['d'] != one])
e = [diff([q for q in A if q['d'] != d]) for d in {q['d'] for q in A}]; print('   date vote, one date left out: %+.1f to %+.1f' % (min(e), max(e)))

print('\n4. The mates seen in different clusters: did they part?')
M = [q for q in A if q['mate']]; X = [q for q in M if not q['tog']]
def ranged(Q, n=4000):
    ds = sorted({q['d'] for q in Q}); a = np.array([[sum(q['d'] == d for q in Q), sum(q['d'] == d and not q['tog'] for q in Q)] for d in ds]); j = rng.integers(0, len(ds), (n, len(ds)))
    s = a[j].sum(1); return '%.0f to %.0f' % tuple(np.percentile(100*s[:, 1]/s[:, 0], [2.5, 97.5]))
print('   apart %d of %d, %.0f%%, dates drawn %s' % (len(X), len(M), 100*len(X)/len(M), ranged(M)))
print('   same number in the table, called two clusters only by the 15 minute rule:', sum(bool({c[0] for c in q['f']['nx']['cl']} & {c[0] for c in q['o']['nx']['cl']}) for q in X))
back = lambda q: q['o']['nx']['s']-q['f']['nx']['s']
for lo, hi in ((0, 1), (1, 5), (5, 10), (10, 20.001)):
    print('   back %d to %d minutes apart: mates apart %d of %d, non-mates apart %d of %d' % (lo, hi, *[f(q) for f in ()], *sum([[sum(not q['tog'] for q in A if q['mate'] == m and lo <= back(q) < hi), sum(q['mate'] == m and lo <= back(q) < hi for q in A)] for m in (True, False)], [])))
def alone(v): return {r['ad'] for r in v['rows'] if r['C'] in v['cl']}
print('   grown whales noted in the two later clusters:', Counter('both 1' if alone(q['f']['nx']) == {'1'} == alone(q['o']['nx']) else 'one of them 1' if {'1'} in (alone(q['f']['nx']), alone(q['o']['nx'])) else 'both 2 or more, or unsure' for q in X))
nv = [q[k]['nx'] for q in A for k in 'fo']; print('   first photograph within 1 minute of the next tail, in these %d visits: %.0f%%' % (len(nv), 100*np.mean([v['t'] is not None and v['t']-v['s'] < 1 for v in nv])))
print('   whales of these pairs without a family on the published list:', len({w for q in A for w in q['pair']} - set(fam)), 'of', len({w for q in A for w in q['pair']}), '| pairs of one listed family: mates', sum(q['fam'] != 'other' for q in M), 'non-mates', sum(q['fam'] != 'other' for q in A if not q['mate']))

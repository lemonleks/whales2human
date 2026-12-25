"""When two sperm whales dive side by side, are they side by side again after the dive? Named whales off Dominica.

  python3 -I mates.py supply PHOTOS FAMILIES     counts only, never whether two whales are together again
  python3 -I mates.py worlds N SEED [NAMES]      whole rule on made-up families under a made-up boat; reads no data
  python3 -I mates.py score  PHOTOS FAMILIES     the one score
PHOTOS  Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx, FAMILIES  GeneticData_byInd.xlsx. Needs numpy.
"""
import sys, re, math, zipfile, collections as C, datetime as D
import xml.etree.ElementTree as ET
import numpy as np

SPLIT, SAME, LO, HI, NEAR, LATE = 15.0, 5.0, 25.0, 90.0, 20.0, 240.0      # minutes
MATTERS = 25.0                                                            # points: a NO needs the whole range below this
X0 = D.date(1899, 12, 30).toordinal()
TAIL = {'F', 'FF', 'FFF', 'EF', 'RDF', 'LDF', 'DORSAL F', 'DORSAL FLUKE', 'F - DORSAL SIDE', 'F- LOB', 'F - LOB', 'F - NOPIC'}
TAILS = re.compile(r'NNF|ESCF|ESF|NN\dF|SLOWF')                           # list of T-2531

# ------------------------------------------------------------------ reading (xlsx and families as in T-2830)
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

class Sea:
    """days: date -> {whale: [visits]}; a visit is (first minute, minute of the tail or None, cluster at the tail, clusters)."""
    def __init__(self): self.days, self.fam, self.team, self.calf = {}, {}, {}, {}

def load(photos, families, only_F=False, calves=False):
    R = xlsx(photos); S = Sea(); S.fam = {r['ID#']: r['Social Unit'] for r in xlsx(families) if r.get('Social Unit')}; listed = set(S.fam)
    rows = []; kind = C.defaultdict(C.Counter); times = C.defaultdict(lambda: C.defaultdict(list)); cl = C.defaultdict(list)
    for r in R:
        i = (r.get('IDN') or '').strip(); i = i if i.isdigit() and i != '0' else None; d = int(r['Date'])+X0; t = float(r['TrueTime'])*1440; k = (r.get('Class') or '-')[0].upper(); p = r.get('Part') or ''
        rows.append((i, d, t, r.get('Cluster') or None, k, p == 'F' if only_F else p in TAIL or bool(TAILS.search(p)), r.get('Calves') or ''))
        if r.get('Organization'): S.team[d] = r['Organization']
        if i: kind[i, D.date.fromordinal(d).year][k] += 1; times[d][i].append(t/60)
        if rows[-1][3]: cl[d, rows[-1][3]].append(rows[-1])
    S.grown = {w for w, n in kind.items() if 2*n['C'] <= sum(n.values()) and 2*n['M'] <= sum(n.values())}
    S.young = {w for w, n in kind.items() if 2*n['C'] > sum(n.values())}
    al = C.defaultdict(lambda: C.defaultdict(set))                          # whales not on the published list join a family by presence
    for d, v in times.items():
        for i in v:
            if i in listed: continue
            for j in v:
                if j in listed and min(abs(a-b) for a in v[i] for b in v[j]) <= 2: al[i][S.fam[j]].add(D.date.fromordinal(d).year)
    for i, u in al.items():
        s = sorted((len(y) for y in u.values()), reverse=True)
        if s[0] >= 2 and (len(s) == 1 or s[0] > s[1]): S.fam[i] = max(u, key=lambda k: len(u[k]))
    W = C.defaultdict(list); S.split = 0
    for (d, c), v in cl.items():                                          # a cluster number silent for over 15 minutes is a new cluster
        v.sort(key=lambda r: r[2]); n = 0; y = D.date.fromordinal(d).year
        for q, r in enumerate(v):
            if q and r[2]-v[q-1][2] > SPLIT: n += 1; S.split += 1
            if re.search('[1-9]', r[6]) or r[4] == 'C': S.calf[d, (c, n)] = True
            if r[0] and ((r[0], y) in S.grown or calves and (r[0], y) in S.young): W[d, r[0]].append((r[2], (c, n), r[5]))
    for (d, i), v in W.items():
        v.sort(); runs = [[v[0]]]
        for a, b in zip(v, v[1:]):
            if b[0]-a[0] > SPLIT: runs.append([])
            runs[-1].append(b)
        S.days.setdefault(d, {})[i] = [visit(x) for x in runs]
    return S

def visit(x):
    f = [p for p in x if p[2]]; f = f[-1] if f else None
    return (x[0][0], f[0] if f else None, f[1] if f else None, frozenset(p[1] for p in x))

# ------------------------------------------------------------------ cases
def cases(day, lo=LO, hi=HI, same=SAME, atleast=0.0, near=NEAR):
    """pairs that went down within `same` minutes. (a, b, mates?, both seen again within `near` of each other?, together again?, minute)
    The first of the two that is seen again must be seen `lo` to `hi` minutes after her own tail."""
    L = []
    for w in day:
        for q, v in enumerate(day[w]):
            if v[1] is not None: L.append((v[1], w, v, day[w][q+1] if q+1 < len(day[w]) else None))
    L.sort(key=lambda x: (x[0], x[1])); out = []
    for i, (ta, a, va, na) in enumerate(L):
        for tb, b, vb, nb in L[i+1:]:
            if tb-ta > same: break
            if a == b or tb-ta < atleast: continue
            mate = va[2] == vb[2]
            if not mate and va[3] & vb[3]: continue                       # side by side a little earlier, but not at the tail: neither
            back = sorted((n[0], t, n) for n, t in ((na, ta), (nb, tb)) if n)
            if not back or not lo <= back[0][0]-back[0][1] < hi: continue
            both = len(back) == 2 and back[1][0]-back[0][0] <= near and lo <= back[1][0]-back[1][1] < hi
            seen = len(back) == 2 and back[1][0]-back[0][0] <= near
            out.append((min(a, b), max(a, b), mate, both, seen and bool(na[3] & nb[3]), ta, seen))
    return out

def moments(day):
    """pairs whose visits began within 20 minutes of each other: (a, b, beside each other?)"""
    L = sorted((v[0], w, v[3]) for w in day for v in day[w]); out = []
    for i, (t, a, c) in enumerate(L):
        for u, b, e in L[i+1:]:
            if u-t > NEAR: break
            if a != b: out.append((min(a, b), max(a, b), bool(c & e)))
    return out

def family(S, a, b): x, y = S.fam.get(a), S.fam.get(b); return x if x and x == y else 'other'
def table(S, days=None, **kw): return [(d,)+c+(family(S, c[0], c[1]),) for d in sorted(S.days if days is None else days) for c in cases(S.days[d], **kw)]
# row: 0 date, 1 a, 2 b, 3 mates, 4 both seen again, 5 together again, 6 minute, 7 seen within 20 minutes, 8 family

def weigh(r):
    c = C.Counter((x[0], x[3]) for x in r); return np.array([1/c[x[0], x[3]] for x in r])
def gap(r, y=None, w=None):
    """share together again: mates, non-mates, difference in points. Each date has one vote in each arm."""
    if not r: return np.nan, np.nan, np.nan
    y = np.array([x[5] for x in r], float) if y is None else y; w = weigh(r) if w is None else w; m = np.array([x[3] for x in r])
    if m.all() or not m.any(): return np.nan, np.nan, np.nan
    p, q = 100*(w*y)[m].sum()/w[m].sum(), 100*(w*y)[~m].sum()/w[~m].sum(); return p, q, p-q
def ranges(r, B, rng, y=None, level=.05):
    """the wider of two ranges of the difference: dates drawn again, families drawn again."""
    y = np.array([x[5] for x in r], float) if y is None else y; w = weigh(r); m = np.array([x[3] for x in r]); best = None
    if m.all() or not m.any(): return np.array([-np.inf, np.inf])
    for col in (0, 8):
        u = {k: i for i, k in enumerate(sorted({x[col] for x in r}))}; g = np.array([u[x[col]] for x in r]); n = len(u); k = rng.multinomial(n, np.full(n, 1/n), size=B)
        s = [k@np.bincount(g, w*z*v, n) for v in (m, ~m) for z in (y, 1)]
        with np.errstate(all='ignore'): e = 100*(s[0]/s[1]-s[2]/s[3])
        e = e[np.isfinite(e)]; q = np.quantile(e, [level/2, 1-level/2]) if len(e) > B/2 else np.array([-np.inf, np.inf])
        if best is None or q[1]-q[0] > best[1]-best[0]: best = q
    return best

def off_own(S, r, mom):
    """together again, less how often this pair was side by side on all OTHER dates when both were at the surface within 20 minutes."""
    keep, y = [], []
    for x in r:
        v = [z for d, z in mom.get((x[1], x[2]), []) if d != x[0]]
        if v: keep.append(x); y.append(x[5]-sum(v)/len(v))
    return keep, np.array(y)
def allmoments(S):
    o = C.defaultdict(list)
    for d, day in S.days.items():
        for a, b, z in moments(day): o[a, b].append((d, z))
    return o

def deal(day, fam, rng):
    """whales of one family change places between visits that began, and dived, within 20 minutes of each other. Clusters, sizes and minutes stay."""
    V = [[w, v] for w in day for v in day[w]]; P = []
    for i in range(len(V)):
        for j in range(i):
            (a, x), (b, y) = V[i], V[j]
            if fam.get(a) == fam.get(b) and abs(x[0]-y[0]) <= NEAR and (x[1] is None) == (y[1] is None) and (x[1] is None or abs(x[1]-y[1]) <= NEAR) and not x[3] & y[3]: P.append((i, j))
    if not P: return None
    at = C.defaultdict(list)
    for w, v in V: at[w].append(v)
    ok = lambda w, v, but: all(abs(u[0]-v[0]) > SPLIT and not u[3] & v[3] for u in at[w] if u is not but)
    for q in rng.integers(0, len(P), 12*len(P)).tolist():
        i, j = P[q]; a, x = V[i]; b, y = V[j]
        if a == b or not ok(a, y, x) or not ok(b, x, y): continue
        at[a].remove(x); at[b].remove(y); at[a].append(y); at[b].append(x); V[i][0], V[j][0] = b, a
    o = C.defaultdict(list)
    for w, v in V: o[w].append(v)
    return {w: sorted(v, key=lambda z: z[0]) for w, v in o.items()}

def dealt(S, n, seed):
    """n rows of (mates, non-mates, difference) when company is dealt again at every surfacing."""
    rng = np.random.default_rng([5, seed]); by = []
    for d in sorted(S.days):
        fixed = [(d,)+c+('',) for c in cases(S.days[d])]; L = []
        for _ in range(n):
            z = deal(S.days[d], S.fam, rng)
            if z is None: L = [fixed]*n; break
            L.append([(d,)+c+('',) for c in cases(z)])
        by.append(L)
    return np.array([gap([x for L in by for x in L[i] if x[4]]) for i in range(n)])

def rule(S, n=1000, B=4000, seed=1, quick=False):
    rng = np.random.default_rng(seed); r = table(S); f = [x for x in r if x[4]]; o = {}
    o['main'] = (f, gap(f), ranges(f, B, rng)); o['all'] = (r, gap(r), ranges(r, B, rng))
    k, y = off_own(S, f, allmoments(S)); o['own'] = (k, gap(k, y), ranges(k, B, rng, y))
    if quick and not (o['main'][2][0] > 0 and o['all'][2][0] > 0): n = 1      # made-up seas: no link is possible any more, so dealing is not needed
    z = dealt(S, n, seed); z = z[np.isfinite(z[:, 2])]; o['deal'] = z.mean(0) if len(z) else np.full(3, np.nan); o['p'] = (1+(z[:, 2] >= o['main'][1][2]-1e-9).sum())/(1+len(z))
    m, a, w = o['main'], o['all'], o['own']; o['link'] = m[2][0] > 0 and a[2][0] > 0 and o['p'] <= .05
    o['verdict'] = ('yes, beyond habit' if w[2][0] > 0 else 'yes, maybe only habit') if o['link'] else 'no' if m[2][1] < MATTERS else 'undecided'
    return o

# ------------------------------------------------------------------ made-up families under a boat
WORLDS = {  # memory: a cluster stays whole over the next dive with this chance. The first eight have none.
    'dealt anew': {}, 'some days big clusters': dict(clump=1.2), 'friends for years': dict(habit=3.), 'halves 2 km apart': dict(halves=2000., dates=700),
    'boat stays with a cluster': dict(stay=.5, dates=900), 'all fakes together': dict(clump=.8, habit=2., halves=1000., stay=.3, dates=900),
    'place alone 300 m': dict(place=300.), 'place alone 1 km': dict(place=1000.),
    'one family sticks': dict(memory=.9, only=0), 'company of the day': dict(day=4., named=.57),
    'memory .2': dict(memory=.2, named=.57), 'memory .4': dict(memory=.4, named=.57), 'memory .6': dict(memory=.6, named=.57), 'memory .4 with all fakes': dict(memory=.4, clump=.8, habit=2., halves=1000., stay=.3, dates=700)}
SIZES = [8, 8, 7, 7, 6, 5, 4, 4, 4, 3, 3]; TIMES_OUT = [.22, .15, .13, .12, .10, .08, .06, .05, .04, .03, .02]
def world(rng, memory=0., habit=0., day=0., halves=0., clump=0., stay=0., only=None, place=0., dates=330, base=-1.4, named=.62, spread=500., gapmin=1.5):
    """Every whale has a cycle of about 57 minutes. At each surfacing clusters form anew, whale by whale. A cluster leaves together. With `place` a whale
    comes up some 200 m from where it went down and joins whoever is near. The boat (4 m/s)
    goes to a cluster that is about to leave and photographs tails; a whale is named with probability `named`."""
    S = Sea(); hab = C.defaultdict(lambda: rng.normal())
    for f, n in enumerate(SIZES):
        for w in range(n): S.fam[f'{f:02d}{w}'] = str(f)
    for d in range(dates):
        f = rng.choice(len(SIZES), p=np.array(TIMES_OUT)/sum(TIMES_OUT)); W = [f'{f:02d}{w}' for w in range(SIZES[f])]; W = [w for w in W if rng.random() < .8]
        if len(W) < 2: continue
        today = C.defaultdict(lambda: rng.normal()); size = base+clump*rng.normal(); half = {w: rng.integers(2)*halves for w in W}; T = rng.uniform(2, 8)*60; seen = C.defaultdict(list)
        prev = []; pos = {w: rng.normal(0, spread, 2) for w in W}; due = {w: rng.uniform(0, 57) for w in W}; boat = np.zeros(2); free = 0.; mem = memory if only is None or only == f else 0.; ev = []; c = 0; cyc = 0
        while cyc*57 < T:
            new, rest = [], []
            for g in prev:
                (new.append(list(g)) if len(g) > 1 and rng.random() < mem else rest.extend(g))
            if not prev: rest = list(W)
            for w in rng.permutation(rest).tolist():
                s = [size+habit*np.mean([hab[f, min(w, v), max(w, v)] for v in g])+day*np.mean([today[min(w, v), max(w, v)] for v in g])-(9 if half[w] != half[g[0]] else 0)-(np.hypot(*(pos[w]-pos[g[0]]))/place if place else 0) for g in new]
                p = np.exp(np.array(s+[0.])); q = rng.choice(len(p), p=p/p.sum())
                new[q].append(w) if q < len(new) else new.append([w])
            due = {w: due[w]+rng.normal(57, 5) if cyc else due[w] for w in W}
            for g in new:
                t = np.mean([due[w] for w in g]); at = np.mean([pos[w] for w in g], 0)+rng.normal(0, 100, 2) if place else rng.normal(0, spread, 2)+np.array([half[g[0]], 0]); c += 1
                for w in g: due[w] = t+rng.uniform(-1.5, 1.5) if len(g) > 1 else t; pos[w] = at+rng.normal(0, 200, 2)
                ev.append((t, at, c, list(g), {w: due[w] for w in g}))
            prev = new; cyc += 1
        ev.sort(key=lambda e: e[0]); liked = set()
        for t, at, c, g, tl in ev:
            if t > T or t < free: continue
            far = np.hypot(*(at-boat))/240
            if far > t-free+1: continue
            if liked and rng.random() < stay and not liked & set(g): continue
            boat = at; free = t+gapmin; liked = set(g)
            for w in g:
                if rng.random() < named: seen[w].append([(tl[w], (c, 0), True)])
        S.days[d] = {w: [visit(x) for x in v] for w, v in seen.items()}; S.team[d] = 'made up'
    S.days = {d: v for d, v in S.days.items() if v}; return S

# ------------------------------------------------------------------ printing
def count(r):
    m, n = [x for x in r if x[3]], [x for x in r if not x[3]]
    return ' | '.join(f"{t} {len(v)} on {len({x[0] for x in v})} dates, {len({x[1:3] for x in v})} pairs" for t, v in (('mates', m), ('non-mates', n)))
R_ = lambda q: f'{q[0]:+.0f} to {q[1]:+.0f}'
def show(o):
    for k, t in (('main', 'both seen again within 20 minutes'), ('all', 'the first seen again, the other wherever'), ('own', "less the pair's share on other dates")):
        r, g, q = o[k]; print(f"{t}: {count(r)}\n   mates {g[0]:.1f}, non-mates {g[1]:.1f}, difference {g[2]:+.1f} ({q[0]:+.1f} to {q[1]:+.1f})")
    print('dealt again: mates %.1f, non-mates %.1f, difference %+.1f' % tuple(o['deal']), 'p %.4f' % o['p']); print('VERDICT:', o['verdict'])

def supply(S, lab=''):
    print(lab, 'dates', len(S.days), 'visits', sum(len(v) for x in S.days.values() for v in x.values()), 'with a tail', sum(z[1] is not None for x in S.days.values() for v in x.values() for z in v), 'cluster numbers split', getattr(S, 'split', 0))
    for t, kw in (('main', {}), ('non-mates within 15', dict(same=15.)), ('one dive missed', dict(lo=HI, hi=LATE))):
        r = table(S, **kw); f = [x for x in r if x[4]]; print(t, '\n  first seen again:', count(r), '\n  both seen again: ', count(f))
        for m in (True, False): print('    ', 'mates' if m else 'non-mates', dict(C.Counter(x[8] for x in f if x[3] == m).most_common()), dict(C.Counter(S.team.get(x[0], '?') for x in f if x[3] == m)))
    f = [x for x in table(S) if x[4]]; k, _ = off_own(S, f, allmoments(S)); print('with an own share from other dates:', count(k)); g = [v for x in S.days.values() for z in x.values() for v in z[1:]]; print('visits after the first of the day', len(g), '| first photograph within 1 minute of the tail', sum(v[1] is not None and v[1]-v[0] < 1 for v in g), '| 3 minutes or more before it', sum(v[1] is not None and v[1]-v[0] >= 3 for v in g), '| no tail', sum(v[1] is None for v in g))
    print('families', len({x[8] for x in f} - {'other'}), '| whales', len({w for x in f for w in x[1:3]}), '| dates', len({x[0] for x in f}), '| dates with both kinds', len({x[0] for x in f if x[3]} & {x[0] for x in f if not x[3]}))

def row(lab, r, rng, y=None):
    if sum(x[3] for x in r) < 5 or sum(not x[3] for x in r) < 5: print(f"{lab}: too few, {count(r)}, together again {sum(x[5] for x in r if x[3])} and {sum(x[5] for x in r if not x[3])}"); return
    g = gap(r, y); print(f"{lab}: {count(r)} | mates {g[0]:.0f}, non-mates {g[1]:.0f}, difference {g[2]:+.0f} ({R_(ranges(r, 4000, rng, y))})")

def backwards(day):
    """the film run backwards: a visit begins where its tail was and ends at its first photograph."""
    return {w: [(-(v[1] if v[1] is not None else v[0]), -v[0], v[2] or min(v[3]), v[3]) for v in reversed(z)] for w, z in day.items()}

def logit(A, y, it=40):
    b = np.zeros(A.shape[1])
    for _ in range(it):
        p = 1/(1+np.exp(-np.clip(A@b, -30, 30))); H = (A*(p*(1-p))[:, None]).T@A+1e-2*np.eye(A.shape[1]); s = np.linalg.solve(H, A.T@(y-p)-1e-2*b); b += s
        if abs(s).max() < 1e-7: break
    return b
def skill(S, r, rng):
    """part of the squared error that goes when we know who lay beside whom at the dive. Known before: the pair's share on other dates, whales seen that day before."""
    mom = allmoments(S); A, y = [], []
    for x in r:
        v = [z for d, z in mom.get((x[1], x[2]), []) if d != x[0]]; q = (sum(v)+.6)/(len(v)+2)
        A.append([1, math.log(q/(1-q)), math.log(sum(any(u[0] <= x[6] for u in z) for z in S.days[x[0]].values())), x[3]]); y.append(x[5])
    A, y, w = np.array(A, float), np.array(y, float), weigh(r); yr = np.array([D.date.fromordinal(x[0]).year for x in r]); g = np.unique([x[0] for x in r], return_inverse=True)[1]; k = rng.multinomial(g.max()+1, np.full(g.max()+1, 1/(g.max()+1)), size=4000)
    for lab, folds in (('each year forecast from the others', [(yr != t, yr == t) for t in np.unique(yr)]), ('team AU (2014 to 2016) forecast from team DAL', [(yr < 2013, yr > 2013)])):
        e = np.zeros((2, len(y)))
        for tr, te in folds:
            for i, c in enumerate(([0, 1, 2], [0, 1, 2, 3])): b = logit(A[tr][:, c], y[tr]); e[i, te] = (w*(y-1/(1+np.exp(-np.clip(A[:, c]@b, -30, 30))))**2)[te]
        s = [np.bincount(g, v) for v in e]; 
        with np.errstate(all='ignore'): z = 1-(k@s[1])/(k@s[0])
        print(f"squared error taken off, {lab}: {100*(1-s[1].sum()/s[0].sum()):+.1f}% ({100*np.nanquantile(z, .025):+.1f} to {100*np.nanquantile(z, .975):+.1f}), {int(sum(te.sum() for _, te in folds))} cases")

def score(P, F):
    S = load(P, F); rng = np.random.default_rng(3); show(rule(S, 2000, 10000)); r = table(S); f = [x for x in r if x[4]]; mom = allmoments(S)
    print('\nWhere is the other one when the first is seen again? Each date one vote')
    for m in (True, False):
        v = [x for x in r if x[3] == m]; w = weigh(v); g = lambda c: 100*sum(q for q, x in zip(w, v) if c(x))/w.sum()
        print('  ', 'mates' if m else 'non-mates', len(v), 'beside her %.0f, elsewhere within 20 minutes %.0f, not seen %.0f' % (g(lambda x: x[5]), g(lambda x: x[7] and not x[5]), g(lambda x: not x[7])), '| raw counts', sum(x[5] for x in v), sum(x[7] and not x[5] for x in v), sum(not x[7] for x in v))
    print('\nPlanned rows, 95% ranges, no verdict')
    y4 = lambda x: D.date.fromordinal(x[0]).year; iso = lambda x: D.date.fromordinal(x[0]).isoformat(); both = lambda k: [x for x in f if x[k] in {z[k] for z in f if z[3]} & {z[k] for z in f if not z[3]}]
    row('non-mates that left within 15 minutes', [x for x in table(S, same=15.) if x[4]], rng); row('tails within 2 minutes', [x for x in table(S, same=2.) if x[4]], rng)
    row('only dates with mates and non-mates', both(0), rng)
    p = {z[1:3] for z in f if z[3]} & {z[1:3] for z in f if not z[3]}; row('only pairs that were mates once and non-mates once', [x for x in f if x[1:3] in p], rng)
    row('both of one family', [x for x in f if x[8] != 'other'], rng)
    t = C.Counter(); u = C.Counter(); w = weigh(f)
    for x, q in zip(f, w):
        if x[3]: t[x[8]] += q*x[5]; u[x[1:3]] += q*x[5]
    row(f'without the family that carries most ({t.most_common(1)[0][0]})', [x for x in f if x[8] != t.most_common(1)[0][0]], rng); row('without the pair that carries most', [x for x in f if x[1:3] != u.most_common(1)[0][0]], rng)
    for a, b, c in (('team DAL, 2005 to 2012', 0, 2013), ('team AU, 2014 to 2016', 2013, 3000)): row(a, [x for x in f if b <= y4(x) < c], rng)
    row('without the days of two clocks or doubled numbers', [x for x in f if not ('2010-02-03' <= iso(x) <= '2010-02-11' or iso(x) in ('2009-03-18', '2010-03-05') or iso(x)[:7] in ('2015-02', '2015-03'))], rng)
    calf = {}
    for x in f:
        for a in (1, 2):
            for v in S.days[x[0]][x[a]]:
                if v[1] is not None and abs(v[1]-x[6]) <= SAME and (x[0], v[2]) in S.calf: calf[x] = 1
    row('no calf with either as they left', [x for x in f if x not in calf], rng); row('a calf with one of them', [x for x in f if x in calf], rng)
    tail = lambda x: sorted(min((abs(v[1]-x[6]), v[1]) for v in S.days[x[0]][x[a]] if v[1] is not None)[1] for a in (1, 2))
    near = [x for x in f if x[3]]; g = [(abs(np.diff(tail(x))[0])*60, x) for x in near]
    for lab, c in (('left within 10 seconds', lambda q: q <= 10), ('left 10 to 60 seconds apart', lambda q: 10 < q <= 60), ('left 1 to 5 minutes apart', lambda q: q > 60)):
        v = [x for q, x in g if c(q)]; w = weigh(v); print(f"mates that {lab}: {len(v)}, together again {100*sum(q*x[5] for q, x in zip(w, v))/max(w.sum(), 1e-9):.0f}%")
    def early(x):
        o = []
        for a in (1, 2):
            v = [z for z in S.days[x[0]][x[a]] if z[0] > x[6]+SAME+1]; o.append(bool(v) and v[0][1] is not None and v[0][1]-v[0][0] >= 3)
        return any(o)
    row('one of them seen 3 minutes or more before she left again', [x for x in f if early(x)], rng)
    row('one dive missed: seen again after 90 to 240 minutes, both', [x for x in table(S, lo=HI, hi=LATE) if x[4]], rng); row('one dive missed: the first seen again, the other wherever', table(S, lo=HI, hi=LATE), rng)
    row('one dive missed: non-mates that left within 15 minutes', [x for x in table(S, lo=HI, hi=LATE, same=15.) if x[4]], rng)
    B = Sea(); B.days = {d: backwards(v) for d, v in S.days.items()}; B.fam = S.fam; row('the film run backwards', [x for x in table(B) if x[4]], rng)
    row('only tails coded F', [x for x in table(load(P, F, only_F=True)) if x[4]], rng)
    K = load(P, F, calves=True); row('one grown whale and one calf', [x for x in table(K) if x[4] and sum((a, y4(x)) in K.young for a in x[1:3]) == 1], rng)
    skill(S, f, rng)
    print('\nTwo-way counts of the planned set (both seen again): mates together', sum(x[3] and x[5] for x in f), 'of', sum(x[3] for x in f), '| non-mates together', sum(x[5] and not x[3] for x in f), 'of', sum(not x[3] for x in f))
    for m in (True, False): print('  by family,', 'mates' if m else 'non-mates', {k: f"{sum(x[5] for x in f if x[8] == k and x[3] == m)}/{n}" for k, n in C.Counter(x[8] for x in f if x[3] == m).most_common()})

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'supply': supply(load(*sys.argv[2:4]))
    elif cmd == 'score': score(*sys.argv[2:4])
    elif cmd == 'worlds':
        N, seed = int(sys.argv[2]), int(sys.argv[3]); names = sys.argv[4].split(',') if len(sys.argv) > 4 else WORLDS
        for name in names:
            V = C.Counter(); Z = []
            for i in range(N):
                S = world(np.random.default_rng([seed, i]), **WORLDS[name]); o = rule(S, 39, 600, i, True); V[o['verdict']] += 1; m = o['main']
                Z.append([sum(x[3] for x in m[0]), sum(not x[3] for x in m[0]), len({x[0] for x in m[0] if x[3]}), len({x[0] for x in m[0] if not x[3]}), *m[1], *o['all'][1], o['own'][1][2], o['deal'][2], m[2][0] > 0, o['all'][2][0] > 0, o['own'][2][0] > 0, o['p'] <= .05])
            print(name, N, 'runs', dict(V), '| mates %.0f non %.0f dates %.0f %.0f | together again %.0f %.0f diff %+.0f | unfiltered %.0f %.0f %+.0f | own off %+.0f | dealt %+.0f | passes: range %.2f unfiltered %.2f own %.2f p %.2f' % tuple(np.nanmean(np.array(Z, float), 0))); sys.stdout.flush()

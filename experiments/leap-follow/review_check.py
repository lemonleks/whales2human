"""Second, separate count for T-2746, written by a reviewer from plan.md before reading leaps.py or check.py.
Changed after reading them, and only this: pair distances are sampled every 10 s, not 60 s (214 pairs, before 216; no count moved),
and the other blocks of output were added to the planned row and the distance rows.  Rule 8 of the plan says "the same demands hold at these minutes".  Read as written, that
includes 1 to 10 km between the groups.  leaps.py does not ask for it.  Both readings are printed.  Standard library only.  python3 -I review_check.py BRAHSS1415_Dataset_ALL.csv
"""
import bisect, csv, math, random, statistics, sys
from collections import defaultdict

CUT = {'inverted.fluke.s', 'inverted.pec.sla', 'inverted.bilater'}
def kind(name):
    n = name.lower()
    if n in ('breach', 'half.breach'): return 'leap'
    if 'slap' in n or 'throw' in n or n in CUT: return 'slap'

class Group: pass
DROPPED = []

def load(path):
    rows = defaultdict(list)
    with open(path, encoding='latin-1', newline='') as f:
        rd = csv.reader(f); h = next(rd)
        iD, iF, iT, iB, iLa, iLo, iS, iX = (h.index(x) for x in
            ('Date', 'FocalID', 'Time', 'Behaviour', 'Latitude', 'Longitude', 'Dataset', 'Treatment'))
        for r in rd:
            a, b, c = map(int, r[iT].split(':'))
            pos = None if 'NA' in (r[iLa], r[iLo]) else (float(r[iLa]), float(r[iLo]))
            rows[r[iF]].append((a*3600+b*60+c, r[iB], pos, r[iD], r[iS], r[iX]))
    G = {}
    for name, v in rows.items():
        v.sort(key=lambda x: x[0]); g = Group(); g.name = name
        assert len({x[3] for x in v}) == 1
        g.day = v[0][3]; g.team = v[0][4]; g.trial = v[0][5]; g.n = len(v)
        g.t = [x[0] for x in v]
        g.act = [(x[0], kind(x[1])) for x in v if kind(x[1])]; g.at = [x[0] for x in g.act]
        g.spans = []; s = p = g.t[0]                      # rule 3
        for t in g.t[1:]:
            if t - p > 1200: g.spans.append((s, p)); s = t
            p = t
        g.spans.append((s, p))
        fx = {}
        for x in v:
            if x[2]: fx.setdefault(x[0], []).append(x[2])
        g.ft = sorted(fx); g.fp = [tuple(sum(q[i] for q in fx[t])/len(fx[t]) for i in (0, 1)) for t in g.ft]
        G[name] = g
    return G

def watched(g, a, b): return any(s <= a and b <= e for s, e in g.spans)
def place(g, t):                                          # straight line between fixes, a fix within 10 min
    i = bisect.bisect_left(g.ft, t); near = []
    if i < len(g.ft): near.append(g.ft[i]-t)
    if i: near.append(t-g.ft[i-1])
    if not near or min(near) > 600: return None
    if i == 0: return g.fp[0]
    if i == len(g.ft): return g.fp[-1]
    a, b = g.ft[i-1], g.ft[i]; w = (t-a)/(b-a)
    return tuple(g.fp[i-1][k]*(1-w)+g.fp[i][k]*w for k in (0, 1))
def km(p, q):
    if not p or not q: return None
    la = math.radians((p[0]+q[0])/2)
    return 6371.0*math.hypot(math.radians(p[0]-q[0]), math.radians(p[1]-q[1])*math.cos(la))
def apart(a, b, step=10):
    d = []
    for t in range(max(a.t[0], b.t[0]), min(a.t[-1], b.t[-1])+1, step):
        if watched(a, t, t) and watched(b, t, t):
            x = km(place(a, t), place(b, t))
            if x is not None: d.append(x)
    return d
def loud(g, a, b, lo_open=False, kinds=('leap', 'slap')):  # act in [a,b) or (a,b]
    i = bisect.bisect_right(g.at, a) if lo_open else bisect.bisect_left(g.at, a)
    while i < len(g.at) and (g.at[i] <= b if lo_open else g.at[i] < b):
        if g.act[i][1] in kinds: return True
        i += 1
    return False

def prepare(G):
    by = defaultdict(list)
    for g in G.values(): by[g.day].append(g)
    D = {}
    for v in by.values():
        for i, a in enumerate(v):
            for b in v[i+1:]:
                d = apart(a, b)
                if d: D[a.name, b.name] = d
    drop = set()
    for (a, b), d in sorted(D.items(), key=lambda x: statistics.median(x[1])):
        if len(d) >= 60 and statistics.median(d) < .5 and a not in drop and b not in drop:
            drop.add(a if G[a].n < G[b].n else b)
    DROPPED[:] = [k for k, d in D.items() if len(d) >= 60 and statistics.median(d) < .5]
    left = {k: d for k, d in D.items() if not set(k) & drop}
    close = [k for k, d in left.items() if len(d) >= 60 and min(d) < 1]
    pairs = [k for k, d in left.items() if min(d) >= 1 and len(d) >= 60]
    return drop, close, pairs

def ok(a, b, t, lo, hi, w):
    if not watched(b, t-w, t+w) or loud(b, t-w, t): return False
    x = km(place(a, t), place(b, t)); return x is not None and lo <= x <= hi
def score(G, pairs, lo=1, hi=10, w=600, dist_ctrl=True, use=None, near=20, far=45):
    out = []
    for p in pairs:
        for a, b in (p, p[::-1]):
            a, b = G[a], G[b]
            for i, (t, k) in enumerate(a.act):
                if i and t-a.at[i-1] <= w: continue
                if not watched(a, t-w, t) or not ok(a, b, t, lo, hi, w): continue
                c = []
                for m in list(range(-far, -near+1))+list(range(near, far+1)):
                    u = t+60*m
                    if dist_ctrl:
                        if not ok(a, b, u, lo, hi, w): continue
                    elif not watched(b, u-w, u+w) or loud(b, u-w, u): continue
                    c.append(loud(b, u, u+w, True))
                if len(c) < 10: continue
                out.append(dict(day=a.day, a=a, b=b, t=t, k=k, hit=loud(b, t, t+w, True), e=sum(c)/len(c), m=len(c),
                                d=km(place(a, t), place(b, t))))
    return out
def judge(R, seed=1, turns=9999):
    s = defaultdict(float); n = defaultdict(int)
    for r in R: s[r['day']] += r['hit']-r['e']; n[r['day']] += 1
    v = list(s.values()); T = sum(v); N = len(R); rnd = random.Random(seed)
    if not N: return None
    p = (1+sum(sum(x if rnd.random() < .5 else -x for x in v) >= T-1e-9 for _ in range(turns)))/(turns+1)
    J = [(T-s[d])/(N-n[d]) for d in s if N > n[d]]; K = len(J); mj = sum(J)/K
    se = math.sqrt((K-1)/K*sum((j-mj)**2 for j in J)); x = T/N
    return dict(n=N, days=len(s), hit=sum(r['hit'] for r in R), exp=sum(r['e'] for r in R), x=x, lo=x-2.06*se, hi=x+2.06*se,
                p=p, starts=len({(r['a'].name, r['t']) for r in R}), nb=len({r['b'].name for r in R}), jk=(min(J), max(J)))
def show(label, R):
    j = judge(R)
    if not j: print(label, 'none'); return
    print(f"{label:<46} chances {j['n']:3d} days {j['days']:2d} starts {j['starts']:3d} neighbours {j['nb']:2d} | started {j['hit']:2d} ({100*j['hit']/j['n']:.1f}%) "
          f"expected {j['exp']:.1f} ({100*j['exp']/j['n']:.1f}%) | extra {100*j['x']:+.1f} ({100*j['lo']:+.1f} to {100*j['hi']:+.1f}) p {j['p']:.3f}")

if __name__ == '__main__':
    G = load(sys.argv[1]); drop, close, pairs = prepare(G)
    print('groups', len(G), 'dropped', len(drop), sorted(drop), 'too close pairs', len(close), 'pairs', len(pairs))
    for lab, dc in (('plan as written', True), ('as in leaps.py', False)):
        print(f'\n{lab}: distance {"asked" if dc else "not asked"} at the comparison minutes')
        R = score(G, pairs, dist_ctrl=dc); show('1-10 km, 10 min', R); j = judge(R)
        print('  verdict', 'YES' if j['p'] <= .05 else 'NO' if j['hi'] < .07 else 'UNDECIDED', '| one day out: %+.1f to %+.1f' % tuple(100*x for x in j['jk']))
        for lo, hi in ((1, 5), (5, 10), (10, 30)): show(f'{lo}-{hi} km', score(G, pairs, lo, hi, dist_ctrl=dc))
    print('\nSame whales noted by two teams: distinct events (a start by either record, starts within 10 min joined)')
    ev = hit = 0
    for a, b in sorted(DROPPED):
        A, B = sorted((G[a], G[b]), key=lambda g: g.name); last = -10**9
        st = sorted(((t, x, y) for x, y in ((A, B), (B, A)) for i, t in enumerate(x.at) if not i or t-x.at[i-1] >= 600), key=lambda q: q[0])
        for t, x, y in st:
            if t-last < 600 or not watched(x, t-600, t) or not ok(x, y, t, 0, 10, 600): continue
            n = sum(watched(y, t+60*m-600, t+60*m+600) and not loud(y, t+60*m-600, t+60*m) for m in list(range(-45, -19))+list(range(20, 46)))
            if n < 10: continue
            last = t; h = loud(y, t, t+600, True); ev += 1; hit += h; print('  ', x.name, y.name, 'second of day', t, 'second record starts', h)
    print('  events', ev, 'followed', hit)
    old = kind
    def kind(n): return 'slap' if n.strip().lower() == 'surface.activity' else old(n)
    print('\nSurface.Activity (889 rows, not mentioned in the plan) counted as a loud act')
    G = load(sys.argv[1]); _, _, pairs = prepare(G)
    for dc in (True, False): show('  distance asked' if dc else '  distance not asked', score(G, pairs, dist_ctrl=dc))

"""Does one humpback group's leap or slap set off another group's?  See plan.md.
python3 -I leaps.py DATA.csv trial 200      made-up worlds only (every group's own series turned round, so no real link is seen)
python3 -I leaps.py DATA.csv score          the one planned score
Needs numpy. DATA.csv is BRAHSS1415_Dataset_ALL.csv, doi 10.5061/dryad.gd0qc.
"""
import csv, sys, math, hashlib, collections
import numpy as np
SHA = 'c819a765d5697bdf232ff1c37b0dd7c00a7ac7a3e584ff0593bacca8ab03792b'
STEP = 10                       # seconds per grid step
W, Q = 600, 600                 # an answer comes within 10 min; a start needs 10 quiet, watched minutes before it
NEAR, FAR = 1.0, 10.0           # km: pairs that ever come nearer than NEAR are left out, answers are counted out to FAR
LAGS = np.r_[np.arange(-2700, -1199, 60), np.arange(1200, 2701, 60)]   # comparison minutes: 20 to 45 min before and after
GAP = 1200                      # a hole of more than 20 min between two records of a group is not watched
LIMIT = .07                     # a NO must exclude this many extra starts per quiet neighbour
BREACH = {'breach', 'half.breach'}
CUT = {'inverted.fluke.s', 'inverted.pec.sla', 'inverted.bilater'}     # names cut short in the file

def kind(b):
    b = b.strip().lower()
    return 'B' if b in BREACH else 'S' if 'slap' in b or 'throw' in b or b in CUT else ''

def sec(s):
    a, b, c = s.split(':'); return int(a) * 3600 + int(b) * 60 + int(c)

class Group: pass

def load(path):
    raw = open(path, 'rb').read(); assert hashlib.sha256(raw).hexdigest() == SHA, 'other version of the file'
    r = csv.reader(raw.decode('latin-1').splitlines()); next(r)
    rows = collections.defaultdict(list)
    for x in r: rows[x[5]].append(x)
    G = []
    for k, v in rows.items():
        g = Group(); g.name = k; g.day = v[0][1]; g.n = len(v); g.ship = v[0][15] in ('FA', 'FC'); g.land = v[0][6] == 'Land'
        g.wind = float(np.median([float(x[91]) for x in v])); g.calf = 'MC' in v[0][32]
        t = np.array([sec(x[22]) for x in v]); o = np.argsort(t, kind='stable'); v = [v[i] for i in o]; t = t[o]
        g.t0, g.t1 = int(t[0]), int(t[-1])
        g.ev = np.array([a for a, x in zip(t, v) if kind(x[24])], int); g.kd = np.array([kind(x[24]) for x in v if kind(x[24])], 'U1')
        p = [(a, float(x[37]), float(x[38])) for a, x in zip(t, v) if x[37] not in ('', 'NA')]
        g.p = np.array(p) if p else np.zeros((0, 3)); g.holes = [(int(a), int(b)) for a, b in zip(t, t[1:]) if b - a > GAP]
        G.append(g)
    return G

N = 24 * 3600 // STEP
I = np.arange(N); LQ, LW = Q // STEP, W // STEP

def where(g):
    """position on the grid: straight line between fixes, none where no fix lies within 10 min"""
    T = I * STEP; P = np.full((N, 2), np.nan)
    if len(g.p):
        t = g.p[:, 0]; k = np.searchsorted(t, T); m = len(t) - 1
        ok = np.minimum(abs(T - t[np.clip(k - 1, 0, m)]), abs(T - t[np.clip(k, 0, m)])) <= 600
        for j in (0, 1): P[ok, j] = np.interp(T[ok], t, g.p[:, j + 1])
    return P

def km(a, b): return 111.2 * np.hypot(a[:, 0] - b[:, 0], (a[:, 1] - b[:, 1]) * math.cos(math.radians(26.45)))

def prepare(G):
    """watched times; drop the second record of groups watched by two teams; list usable pairs with their distances"""
    for g in G:
        g.pos = where(g); w = np.zeros(N, bool); w[-(-g.t0 // STEP):g.t1 // STEP + 1] = True
        for a, b in g.holes: w[a // STEP + 1:b // STEP + 1] = False
        c = np.cumsum(np.r_[0, ~w]); g.watch = w
        g.before = w & (I >= LQ) & (c[I + 1] - c[np.maximum(I - LQ, 0)] == 0)                 # watched all through the 10 min before
        g.after = w & (I + LW < N) & (c[np.minimum(I + LW, N - 1) + 1] - c[I] == 0)           # and all through the 10 min after
    days = collections.defaultdict(list); drop = {}; near = []
    for g in G: days[g.day].append(g); g.pairs = []
    def together(a, b):
        d = km(a.pos, b.pos); return d, d[a.watch & b.watch & np.isfinite(d)]
    for gs in days.values():
        for i, a in enumerate(gs):
            for b in gs[i + 1:]:
                d, e = together(a, b)
                if len(e) >= 60 and np.median(e) < .5: s = a if a.n < b.n else b; drop[s.name] = (b if s is a else a).name
    keep = [g for g in G if g.name not in drop]
    for gs in days.values():
        gs = [g for g in gs if g.name not in drop]
        for i, a in enumerate(gs):
            for b in gs[i + 1:]:
                d, e = together(a, b)
                if len(e) < 60: continue
                if e.min() < NEAR: near.append((a.name, b.name)); continue
                a.pairs.append((b, d)); b.pairs.append((a, d))
    return keep, drop, near

def first_acts(t):
    """index of the first act of every bout: no other act of the group in the 10 min before it"""
    return np.flatnonzero(np.diff(np.r_[-10 ** 9, t]) >= Q) if len(t) else np.zeros(0, int)

def measure(G, ev, dist=(0, FAR), trigger=None, answer=None, want=None, mirror=False, w=W, info=None):
    """For each bout start of a group A and each quiet group B in range: did B start within w seconds, and how often
    does B start within w seconds of its own quiet minutes 20 to 45 min before and after?  Sums per day."""
    lw = w // STEP; V = {}
    for g in G:
        t, k = ev[g.name]; c = np.cumsum(np.r_[0, np.bincount(t // STEP, minlength=N)[:N]])
        quiet = g.before & g.after & (c[I] - c[np.maximum(I - LQ, 0)] == 0)
        s = first_acts(t); s = s[k[s] == answer] if answer and len(s) else s
        f = np.cumsum(np.r_[0, np.bincount(t[s] // STEP, minlength=N)[:N]]) if len(s) else np.zeros(N + 1, int)
        V[g.name] = quiet, f[np.minimum(I + lw, N - 1) + 1] - f[I] > 0
    D = collections.defaultdict(lambda: [0., 0., 0]); C = collections.Counter()
    for a in G:
        t, k = ev[a.name]
        for s in first_acts(t):
            i = int(t[s]) // STEP
            if not a.before[i]: C['A: first act comes in the first 10 min of watching or after a hole'] += 1; continue
            if trigger and k[s] != trigger: C['A: starts with another kind of act'] += 1; continue
            C['A: starts that could be used'] += 1; used = False
            for b, d in a.pairs:
                if not np.isfinite(d[i]) or not dist[0] <= d[i] < dist[1]: C['B: not watched, no position or out of range'] += 1; continue
                if want and not want(a, b): C['B: not in this subset'] += 1; continue
                q = i - lw - 1 if mirror else i; ok, x = V[b.name]
                if q < 0 or not ok[q]: C['B: already active, or not watched long enough'] += 1; continue
                j = i + LAGS // STEP; j = j[(j >= 0) & (j < N)]; j = j[ok[j]]
                if len(j) < 10: C['B: fewer than 10 comparison minutes'] += 1; continue
                e = D[a.day]; e[0] += x[q]; e[1] += x[j].mean(); e[2] += 1; used = True
                if info is not None: info.append((a.name, b.name, int(t[s]), round(float(d[i]), 1), int(x[q]), round(float(x[j].mean()), 3), len(j)))
            C['A: starts with at least one usable neighbour'] += used
    return np.array([D[k] for k in sorted(D)]).reshape(-1, 3), C

def judge(M, rng, m=9999):
    """extra = share that started minus share expected. Chance: the sign of whole days is turned. Range: one day left out at a time"""
    d, n = M[:, 0] - M[:, 1], M[:, 2]; s, k = d.sum(), len(d)
    if k < 3: return dict(n=int(n.sum()), days=k, seen=np.nan, expected=np.nan, extra=np.nan, lo=np.nan, hi=np.nan, p=np.nan, verdict='too few')
    p = (1 + ((rng.choice([-1, 1], (m, k)) @ d) >= s - 1e-9).sum()) / (m + 1)
    x = s / n.sum(); j = (s - d) / (n.sum() - n); se = math.sqrt((k - 1) / k * ((j - j.mean()) ** 2).sum()); lo, hi = x - 2.06 * se, x + 2.06 * se
    return dict(n=int(n.sum()), days=k, seen=M[:, 0].sum() / n.sum(), expected=M[:, 1].sum() / n.sum(), extra=x, lo=lo, hi=hi, p=p,
                verdict='YES' if p <= .05 else 'NO' if hi < LIMIT else 'UNDECIDED')

# ---------- made-up worlds ----------
def bouts(t, k):
    if not len(t): return []
    c = first_acts(t)[1:]; return list(zip(np.split(t, c), np.split(k, c)))

def join(b):
    if not b: return np.zeros(0, int), np.zeros(0, 'U1')
    t = np.concatenate([x for x, _ in b]); k = np.concatenate([x for _, x in b]); o = np.argsort(t, kind='stable'); return t[o], k[o]

def turned(g, rng):
    """the group's own series turned round inside its own watch: rhythm, bouts and amount stay, any link goes"""
    if not len(g.ev): return g.ev, g.kd
    L = g.t1 - g.t0 + 1; t = (g.ev - g.t0 + rng.integers(L)) % L + g.t0; o = np.argsort(t, kind='stable'); return t[o], g.kd[o]

def world(G, rng, pool, plant=0., shared=None):
    ev = {g.name: turned(g, rng) for g in G}
    if shared:                                       # a cause common to all groups of a day: bouts are thinned by a wave
        T, amp = shared; ph = {d: rng.uniform(0, 2 * math.pi) for d in sorted({g.day for g in G})}
        for g in G: ev[g.name] = join([b for b in bouts(*ev[g.name]) if rng.random() < math.exp(amp * (math.sin(2 * math.pi * b[0][0] / T + ph[g.day]) - 1))])
    if plant:                                        # contagion: a start sets off a quiet neighbour with this chance, 4 min later on average
        by = {g.name: g for g in G}
        for t, name in sorted((int(b[0][0]), g.name) for g in G for b in bouts(*ev[g.name])):
            for a, d in by[name].pairs:
                if d[t // STEP] < FAR and rng.random() < plant:
                    u = t + int(rng.exponential(240)); e, k = ev[a.name]
                    if a.t0 <= u <= a.t1 and not ((e > t - Q) & (e <= u)).any():
                        x, y = pool[rng.integers(len(pool))]; m = x + u <= a.t1; ev[a.name] = join([(e, k), (x[m] + u, y[m])])
    return ev

def trial(G, runs):
    rng = np.random.default_rng(1); pool = [(t - t[0], k) for g in G for t, k in bouts(g.ev, g.kd)]
    print('made-up worlds per row', runs)
    for name, kw in [('no link', {}), ('no link, shared wave 4 h, mild', dict(shared=(14400, .5))), ('no link, shared wave 4 h, strong', dict(shared=(14400, 1))),
                     ('no link, shared wave 2 h, mild', dict(shared=(7200, .5))), ('ARTEFACT: shared wave 2 h, strong', dict(shared=(7200, 1))),
                     ('ARTEFACT: shared wave 40 min, strong', dict(shared=(2400, 1))), ('planted 5%', dict(plant=.05)), ('planted 10%', dict(plant=.1)),
                     ('planted 15%', dict(plant=.15)), ('planted 20%', dict(plant=.2)), ('planted 30%', dict(plant=.3))]:
        r = [judge(measure(G, world(G, rng, pool, **kw))[0], rng, 499) for _ in range(runs)]; f = lambda k: np.array([x[k] for x in r]); v = f('verdict')
        print(f"{name:37s} yes {np.mean(v == 'YES'):.2f}  no {np.mean(v == 'NO'):.2f}  undecided {np.mean(v == 'UNDECIDED'):.2f} | chances to answer {np.median(f('n')):.0f}, days {np.median(f('days')):.0f}, "
              f"expected {np.median(f('expected')):.3f}, extra {np.median(f('extra')):+.3f} ({np.quantile(f('extra'), .05):+.3f} to {np.quantile(f('extra'), .95):+.3f}), median top of range {np.median(f('hi')):+.3f}", flush=True)

ROWS = [('PLANNED TEST: any start, neighbours 1 to 10 km, 10 min', {}),
        ('answer within 5 min', dict(w=300)), ('answer within 15 min', dict(w=900)),
        ('the first group starts with a leap', dict(trigger='B')), ('the first group starts with a slap', dict(trigger='S')),
        ('answer that starts with a leap', dict(answer='B')), ('answer that starts with a slap', dict(answer='S')),
        ('neighbour 1 to 5 km away', dict(dist=(0, 5))), ('neighbour 5 to 10 km away', dict(dist=(5, 10))), ('FAR CONTROL: neighbour 10 to 30 km away', dict(dist=(10, 30))),
        ('neither group in a ship trial', dict(want=lambda a, b: not a.ship and not b.ship)), ('at least one group in a ship trial', dict(want=lambda a, b: a.ship or b.ship)),
        ('both watched from land', dict(want=lambda a, b: a.land and b.land)), ('at least one followed by boat', dict(want=lambda a, b: not (a.land and b.land))),
        ('MIRROR: neighbour starts in the 10 min BEFORE', dict(mirror=True))]

def score(G):
    rng = np.random.default_rng(2024); ev = {g.name: (g.ev, g.kd) for g in G}; info = []
    print('groups that leapt or slapped at all', sum(len(g.ev) > 0 for g in G), 'of', len(G), '| acts: leaps', sum((g.kd == 'B').sum() for g in G), 'slaps', sum((g.kd == 'S').sum() for g in G), '| bout starts', sum(len(first_acts(g.ev)) for g in G))
    for name, kw in ROWS:
        M, C = measure(G, ev, info=info if not kw else None, **kw); q = judge(M, rng)
        print(f"{name:58s} chances {q['n']:4d} days {q['days']:2d}  started {q['seen']:.3f}  expected {q['expected']:.3f}  extra {q['extra']:+.3f} ({q['lo']:+.3f} to {q['hi']:+.3f})  p {q['p']:.4f}" + (f"  VERDICT {q['verdict']}" if not kw else ''))
        if not kw: keep = C, M
    print('\nwhat became of every start and neighbour in the planned test'); [print(f'{v:6d}  {k}') for k, v in sorted(keep[0].items())]
    print('\nper day: started, expected, chances'); print(keep[1].round(2).tolist())
    print('\nevery chance: first group, neighbour, second of the day, km, started, expected, comparison minutes'); [print(*x) for x in info]

if __name__ == '__main__':
    G, drop, near = prepare(load(sys.argv[1]))
    print('groups', len(G), '| second records dropped', len(drop), drop, '| pairs ever nearer than 1 km, left out', len(near), near, '| pairs kept', sum(len(g.pairs) for g in G) // 2)
    if sys.argv[2] == 'trial': trial(G, int(sys.argv[3]))
    if sys.argv[2] == 'score': score(G)

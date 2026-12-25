#!/usr/bin/env python3
"""Do four committed "visitor" rules of this project see that porpoises give way to bottlenose dolphins, and does the mirror in time throw the reaction away? Needs numpy.

  python3 -I visitors.py DATA RULES count            coverage, dolphin visits, porpoises BEFORE a visit. Nothing about porpoises after one
  python3 -I visitors.py DATA RULES trials N SEED [NAME]   made-up dolphin visits at times without dolphins, with and without a planted loss
  python3 -I visitors.py DATA RULES score            the planned score
  python3 -I visitors.py DATA RULES thin N SEED      real visits mixed with visits of nobody

DATA is a folder with the text files of Zenodo 5005647. RULES holds arrivals.py, quiet.py, visits.py and boats.py, fetched as plan.md says.
"""
import csv, datetime as dt, hashlib, math, os, sys, types, warnings
import numpy as np

warnings.simplefilter('ignore', RuntimeWarning)
RULE_SHA = {'arrivals.py': '39dd2b5f4c98fa52a5f4348ee7d7e811ecf3e0a7da9ef5981b644ec763f9c275', 'quiet.py': 'dee1c1ce8ca27bc0ba175d38cef49beee0f3972b52809cd187d07608fc264240',
            'visits.py': '5e86121d0c8144193f29e0de014139e5c6a59f0ed520c9fdc2779656eb841fd7', 'boats.py': '4a3d0d3854022fcf240ff9e0c726a95e833aec617c24757674c7c7a2e0268160'}
Z = dt.datetime(2013, 7, 1); ND = (dt.datetime(2014, 11, 1) - Z).days; N = ND * 288      # 5-minute pieces
OPEN, SHUT = 72, 216                     # the record of a day: 06:00 to 18:00
PAD = 288 * 32                           # empty days between two recorders in one long row
GAP = 36                                 # own curve: 3 h without dolphins make an arrival
TIDE = 12.4206012                        # hours between two high waters (main lunar tide)
BLOCKS = [('-6 to -4 h', -72, -48), ('-4 to -3 h', -48, -36), ('-3 to -2 h', -36, -24), ('-2 to -1 h', -24, -12), ('-1 to 0 h', -12, 0),
          ('0 to +1 h', 0, 12), ('+1 to +2 h', 12, 24), ('+2 to +3 h', 24, 36), ('+3 to +5 h', 36, 60)]           # before: from the first dolphin piece; after: from the last
OFFT = np.array([j * 288 + s for j in range(-60, 61) if abs(j) >= 2 for s in range(-12, 13, 2) if abs((j * 24 + s / 12 + TIDE / 2) % TIDE - TIDE / 2) <= 1])
OFFH = np.array([j * 288 + s for j in range(-30, 31) if abs(j) >= 2 for s in range(-12, 13, 2)])                # the same without the tide
WIDTH = np.array([y - x for _, x, y in BLOCKS] + [36, 36])
KM = lambda a, b: 111.2 * math.hypot(b[0] - a[0], (b[1] - a[1]) * math.cos(math.radians(a[0])))


def rules(folder):
    out = {}
    for f, h in RULE_SHA.items():
        t = open(os.path.join(folder, f), encoding='utf-8').read(); assert hashlib.sha256(t.encode()).hexdigest() == h, f
        if f == 'boats.py': assert t.endswith('\nmain()\n') and t.count('W = 4 ') == 1; t = t[:-7].replace('W = 4 ', 'W = 2 ')      # T-2757: 4 h before and 4 h after leave 20 starts in a day of 12 hours
        m = types.ModuleType('rule_' + f[:-3]); sys.modules[m.__name__] = m; exec(compile(t, f, 'exec'), m.__dict__); out[f[:-3]] = m
    a, v = out['arrivals'], out['visits']; a.N = N; a.K0 = int((Z - dt.datetime(1970, 1, 1)).total_seconds()) // 300
    v.QUIET = 3                           # T-2672: 12 hours without the visitor cannot be seen in a day of 12 hours. 
    return out


def rd(folder, f): return csv.DictReader(open(os.path.join(folder, f), encoding='latin-1'))


def load(folder, leave='impact'):
    """per recorder: p porpoises and d dolphins in each piece, rec recorded. leave: days left out, with impact piling in 2014 ('impact'), any piling in 2014 ('all'), or none"""
    A = []; where = {}; bad = set()
    for sp in ('dolphin', 'porpoise'):
        s = {}
        for r in rd(folder, f'{sp}_presence_&_DPH12_CPOD_data_2013-2014.txt'):
            k = (dt.datetime.strptime(r['Date'], '%d/%m/%Y') - Z).days; s.setdefault(r['Location'], set()).add(k); where[r['Location']] = (float(r['Latitude']), float(r['Longitude']))
            if r['Year'] == '2014' and (r['Impact'] == '1' and leave in ('impact', 'all') or r['Vibration'] == '1' and leave == 'all'): bad.add(k)
        A.append(s)
    S = {}
    for l in sorted(set(A[0]) & set(A[1]), key=int):
        rec = np.zeros(N, bool)
        for k in (A[0][l] & A[1][l]) - bad: rec[k * 288 + OPEN:k * 288 + SHUT] = True
        if rec.any(): S[l] = dict(rec=rec, p=np.zeros(N, bool), d=np.zeros(N, bool), at=where[l])
    for sp, c in (('dolphin', 'd'), ('porpoise', 'p')):
        for r in rd(folder, f'{sp}_encounter_durations_CPOD_data_2013-2014.txt'):
            t = dt.datetime.strptime(r['Date & Time'], '%d/%m/%Y %H:%M'); i = int((t - Z).total_seconds() // 300); j = int((t - Z).total_seconds() + float(r['Durations'])) // 300
            if r['Location'] in S: S[r['Location']][c][i:j + 1] = True
    for q in S.values(): q['p'] &= q['rec']; q['d'] &= q['rec']
    return S


def runs(v, gap):
    k = np.flatnonzero(v)
    if not len(k): return np.zeros((0, 3), int)
    cut = np.flatnonzero(np.diff(k) > gap); return np.c_[k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]], np.diff(np.r_[0, cut + 1, len(k)])]


def cs(x): return np.r_[0, np.cumsum(x)]


# ---------- the four rules. Each takes the recorders and, for each, the list of visits to be scored (None: the real ones) ----------
def dep(q): return q['rec'].astype(int)


def r2752(m, S, V=None):
    D = {l: dict(c=np.where(q['rec'], q['p'] * 1., np.nan), dep=dep(q) * (1 + (np.arange(N) > N // 2)), v={'x': q['d'] * 1.}) for l, q in S.items()}
    if V is not None:
        for l in D: D[l]['vis'] = V[l][:, 0], V[l][:, 1]
    m.SITES = {'x': list(S)}; return m.table(D, 'x')[0]


def a2752(m, R, rng, n):
    v = m.verdict(R, rng, n); return dict(a=v[0], loss=v[1], lo=v[2], hi=v[3], mir=v[4], over=v[5], less=v[7], n=int((R[:, 2] == 1).sum()), nm=int((R[:, 2] == -1).sum()), yes0=v[2] > 0 and v[1] >= .10 and v[7] >= .05)


def r2769(m, S, V=None):
    pad = np.zeros(PAD); L = N + PAD; f = lambda g: np.concatenate([np.r_[g(q), pad] for q in S.values()]); r = f(dep) > 0
    D = dict(c=np.where(r, f(lambda q: q['p'] * 1.), np.nan), p=f(lambda q: q['d'] * 1.), d=np.zeros(len(r)), o=np.zeros(len(r)))
    D['dep'] = np.concatenate([np.r_[dep(q) * (2 * i + 1 + (np.arange(N) > N // 2)), pad.astype(int)] for i, q in enumerate(S.values())])
    vis = None if V is None else tuple(np.concatenate([v[:, j] + i * L for i, v in enumerate(V.values())]).astype(int) for j in (0, 1))
    T = m.table(D, 'p', vis)[0]; T[:, 0] = T[:, 5] % L // 2016; return T


def a2769(m, T, rng, n):
    """the rule of T-2769 without its second visitor (common dolphins), which this sea does not have"""
    key = np.unique(T[:, 0], return_inverse=True)[1]; g = np.zeros((key.max() + 1, 4))
    for j, (d, c) in enumerate(((1, 3), (1, 4), (-1, 3), (-1, 4))): np.add.at(g[:, j], key, np.where(T[:, 1] == d, T[:, c], 0))
    f = lambda z: np.array([1 - z[..., 0] / z[..., 1], 1 - z[..., 2] / z[..., 3]]); x = f(g.sum(0)); b = f(rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g); b = x[:, None] + m.WIDE * (b - x[:, None])
    r = np.nanpercentile(b, [2.5, 97.5], 1); dl, dh = np.nanpercentile(b[0] - b[1], [5, 95]); F = T[T[:, 1] == 1]; one = [1 - F[F[:, 2] != k, 3].sum() / F[F[:, 2] != k, 4].sum() for k in np.unique(F[:, 2])]; lo, hi = r[:, 0]
    y0 = lo > 0 and x[0] >= .10 and min(one) >= .05
    a = ('undecided' if r[1, 1] < 0 else 'fewer') if y0 and dl > 0 else 'more' if hi < 0 and x[0] <= -.10 and dh < 0 and max(one) <= -.05 else 'no' if lo > -m.NO and hi < m.NO else 'undecided'
    return dict(a=a, loss=x[0], lo=lo, hi=hi, mir=x[1], over=dl, less=min(one), n=len(F), nm=int((T[:, 1] == -1).sum()), yes0=y0)


def hourly(x, rec): return np.where(rec.reshape(-1, 12).all(1), x.reshape(-1, 12).mean(1), np.nan)


def r2672(m, S, V=None):
    m.SITES = list(S); s = {l: hourly(q['p'], q['rec']) for l, q in S.items()}; kw = {l: q['d'].reshape(-1, 12).any(1) for l, q in S.items()}
    vis = {l: [[a / 12, (b + 1) / 12, 0] for a, b, _ in (runs(q['d'], 36) if V is None else V[l])] for l, q in S.items()}; return m.measure(s, kw, vis)[0]


def a2672(m, rows, rng, n):
    f, b, x = boot2672(rows, rng, n); L, B = m.loss(rows, 3), m.loss(rows, 4); lo, hi = np.nanpercentile(f, [2.5, 97.5]); dl = np.nanpercentile(x, 5)
    ps = {(r[0], r[2] > N // 24) for r in rows}; wo = min(m.loss([r for r in rows if (r[0], r[2] > N // 24) != q], 3) for q in ps); y0 = lo > 0 and L >= .15 and wo >= .10
    return dict(a='yes' if y0 and dl > 0 else 'no' if hi < .25 else 'undecided', loss=L, lo=lo, hi=hi, mir=B, over=dl, less=wo, n=sum(1 for r in rows if r[3]), nm=sum(1 for r in rows if r[4]), yes0=y0)


def boot2672(rows, rng, n):
    """as boot() of T-2672, but a calendar week is drawn with all its recorders: they stand 1 to 5 km apart, not hundreds"""
    w = np.array([r[1] for r in rows]); key = np.unique(w, return_inverse=True)[1]; g = np.zeros((key.max() + 1, 4)); np.add.at(g, key, np.array([[r[i][j] if r[i] else 0 for i in (3, 4) for j in (0, 1)] for r in rows]))
    z = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g; f, b = 1 - z[:, 0] / z[:, 1], 1 - z[:, 2] / z[:, 3]; return f, b, f - b


def r2757(m, S, V=None):
    H0, P = N // 12, PAD // 12; gap = np.full(P, np.nan); w = np.concatenate([np.r_[hourly(q['p'], q['rec']) * 60, gap] for q in S.values()]); no = np.zeros(P, bool)
    boat = np.concatenate([np.r_[q['d'].reshape(-1, 12).any(1), no] for q in S.values()]); z = np.zeros(len(w), bool); H = m.Hours(w, boat, z, z, 0); t = np.arange(len(w)) % (H0 + P)
    H.week = t // 168; H.month = t // 24 // 31; ev = m.events(H)
    if V is not None: ok = np.zeros(len(w), bool); ok[[a // 12 + i * (H0 + P) for i, v in enumerate(V.values()) for a in v[:, 0]]] = True; ev = ev[ok[ev]]
    return H, ev


def a2757(m, X, rng, n):
    v = m.verdict(*X, rng, n); return dict(a=v['answer'], loss=v['loss'], lo=v['lo'], hi=v['hi'], mir=v['mirror'], over=v['over'], less=v['less'], n=v['n'], nm=v['nm'], yes0=v['lo'] > 0 and v['loss'] >= .08 and v['less'] >= .04)


RULES = {'T-2752': ('arrivals', r2752, a2752, 36), 'T-2769': ('quiet', r2769, a2769, 15), 'T-2672': ('visits', r2672, a2672, 36), 'T-2757': ('boats', r2757, a2757, 36)}
YES = ('fewer', 'yes', 'fewer, perhaps hidden')


def run(M, name, S, V, rng, n=4000): f, r, a, _ = RULES[name]; return a(M[f], r(M[f], S, V), rng, n)


# ---------- own curve: every arrival, whether porpoises were there or not, against the same hour and tide on days without dolphins ----------
def curve(S, V=None, off=OFFT, blocks=BLOCKS, near=None):
    """rows: week, recorder, first piece, then observed and expected share of pieces with porpoises in each block. near: masks of dolphins at other recorders, then V holds times at which they came there"""
    out = []; L = N
    for i, (l, q) in enumerate(S.items()):
        d = q['d'] if near is None else q['d'] | near[l]; bad = ~q['rec'] | d; B = cs(bad); P = cs(q['p']); U = cs(~q['rec']); v = runs(q['d'], GAP) if V is None else V[l]; own = cs(~q['rec'] | q['d'])
        for a, b, *_ in v:
            if a % 288 < OPEN + GAP or (own if near else B)[a] - (own if near else B)[a - GAP]: continue
            w = b - a; k = a + off; k = k[(k >= 80) & (k + w + 80 < L)]; row = []
            for _n, x, y in blocks:
                x0, x1 = (x, y) if y <= 0 else (w + 1 + x, w + 1 + y); lo = min(-GAP, x0); hi = 0 if y <= 0 else x1; o = e = np.nan; C = own if near else B
                if (C[a] - C[a + lo] == 0) and (y <= 0 or C[a + hi] - C[b + 1] == 0 and a + hi < L):
                    j = k[B[k + (0 if y <= 0 else hi)] - B[k + lo] == 0]                              # comparison: no dolphins from 3 h before (or the start of the block) to the end of the block
                    if y <= 0: j = j[B[np.minimum(j + w + 1, L)] - B[j] == 0]                         # and none while the dolphins were there
                    if len(np.unique((j - a + 144) // 288)) >= 5: o, e = (P[a + x1] - P[a + x0]) / (y - x), ((P[j + x1] - P[j + x0]) / (y - x)).mean()
                row += [o, e]
            j = k[(B[k] - B[k - GAP] == 0) & (B[np.minimum(k + w + 1, L)] - B[k] == 0)]; e = (P[j] - P[j - GAP]).mean() / GAP if len(np.unique((j - a + 144) // 288)) >= 5 else np.nan
            for z in (a - 288, a + 288):                                                                 # the same 3 hours one day earlier and one day later, if recorded and without dolphins
                u = 300 < z < L - 300 and B[z] - B[z - GAP] == 0 and e == e; row += [(P[z] - P[z - GAP]) / GAP, e] if u else [np.nan, np.nan]
            if not np.isnan(row).all(): out.append([a // 2016, i, a] + row)
    return np.array(out, float).reshape(-1, 7 + 2 * len(blocks))


NEARB, FARB, AFTB = (2, 3, 4), (9, 10), (5, 6)          # the 3 h before, the same hours a day earlier and later, the 2 h after
NAMES = [b[0] for b in BLOCKS] + ['a day earlier', 'a day later', '3 h BEFORE', 'SAME HOURS A DAY AWAY', '2 h AFTER', 'BEFORE minus A DAY AWAY']


def missing(T, rng, n=4000):
    """missing share in each block, in the same 3 hours a day earlier and later, then the sums listed in NAMES; with 95% ranges. Whole calendar weeks drawn"""
    key = np.unique(T[:, 0], return_inverse=True)[1]; g = np.zeros((key.max() + 1, T.shape[1] - 3)); np.add.at(g, key, np.nan_to_num(T[:, 3:]))
    def f(z):
        o, e = z[..., ::2], z[..., 1::2]; s = lambda c: 1 - o[..., list(c)].sum(-1) / e[..., list(c)].sum(-1); x = [s((c,)) for c in range(o.shape[-1])]
        x += [s(NEARB), s(FARB), s(AFTB)]; return np.array(x + [x[-3] - x[-2]])
    return f(g.sum(0)), np.nanpercentile(f(rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g), [2.5, 97.5], 1)


def neighbours(S, km=(1, 5)):
    """times at which dolphins come to a recorder 1 to 5 km away while none is heard here from 3 h before to 3 h after. near: dolphins at any recorder within 5 km"""
    near, V = {}, {}
    for l, q in S.items():
        o = [r for k, r in S.items() if k != l and KM(q['at'], r['at']) <= km[1]]; near[l] = np.any([r['d'] for r in o], 0) if o else np.zeros(N, bool)
        far = [r for k, r in S.items() if k != l and km[0] <= KM(q['at'], r['at']) <= km[1]]; B = cs(~q['rec'] | q['d']); G = cs(near[l]); v = runs(np.any([r['d'] for r in far], 0), GAP) if far else np.zeros((0, 3), int)
        V[l] = np.array([(a, a, c) for a, b, c in v if a % 288 >= OPEN + GAP and a + GAP + 1 < N and B[a + GAP + 1] - B[a - GAP] == 0 and G[a] - G[a - GAP] == 0], int).reshape(-1, 3)
    return near, V


# ---------- made-up visits ----------
def move(S, V, rng, mode='', free=36):
    """each visit moves by whole days to a time at the same recorder that is recorded and without dolphins 3 h before and after. Its own pieces with dolphins go with it"""
    F, D = {}, {}
    for l, q in S.items():
        d = q['d'].copy(); B = cs(q['d']); taken = np.zeros(N, bool); out = []; R = cs(~q['rec']); P = cs(q['p'])
        for a, b, c in V[l]:
            for _ in range(200):
                k = a + 288 * int(rng.integers(1, 61)) * (1 if rng.random() < .5 else -1); m = k + b - a
                if not (300 < k and m < N - 300) or not OPEN <= k % 288 or R[m + 1] - R[k] or B[m + 1 + free] - B[k - free] or taken[k - free:m + free + 1].any(): continue
                if mode == 'few' and (P[k + 36] - P[k - 36] > 0) and rng.random() < .5: continue
                if mode == 'tide' and rng.random() > .5 + .5 * math.cos(2 * math.pi * k / 12 / TIDE): continue
                taken[k:m + 1] = True; d[k:m + 1] |= q['d'][a:b + 1]; out.append((k, m, c)); break
        F[l] = np.array(sorted(out), int).reshape(-1, 3); D[l] = d
    return F, D


def plant(S, F, D, rng, share, before=0, after=27, tide=False):
    """at a share of the made-up visits all porpoises are gone from `before` pieces ahead of the first dolphin click to `after` pieces past the last"""
    out = {}
    for l, q in S.items():
        p = q['p'].copy()
        if tide: t = np.arange(N) / 12 / TIDE; p &= ~((np.cos(2 * math.pi * t) > 0) & (np.random.default_rng(int(l)).random(N // 12 + 1)[np.arange(N) // 12] < .5))     # porpoises shun the high water half of the tide, by whole hours
        for a, b, _ in F[l]:
            if rng.random() < share: p[max(a - before, 0):b + 1 + after] = False
        out[l] = dict(q, p=p, d=D[l])
    return out


def real(S, gap): return {l: runs(q['d'], gap) for l, q in S.items()}


def keep(V, name, M):
    """the visits a rule itself would score: at least 2 pieces and under 6 h where the page says so"""
    return {l: v[(v[:, 2] >= 2) & (v[:, 1] - v[:, 0] < 72)] for l, v in V.items()} if name in ('T-2752', 'T-2769') else V


WORLDS = [('nothing', dict(share=0), ''), ('dolphins come where porpoises are few', dict(share=0), 'few'), ('the two like different halves of the tide', dict(share=0, tide=True), 'tide')]
WORLDS += [(f'{int(100 * s)}% of visits empty the place, from {n}', dict(share=s, before=b), '') for b, n, z in ((0, 'the first click', (.25, .5, .75)), (12, '1 h before', (.5,)), (36, '3 h before', (.25, .5))) for s in z]


def twice(V, name): return {l: np.concatenate([v, v]) for l, v in V.items()} if name in ('T-2752', 'T-2672', 'T-2757') else V      # moved visits find porpoises before them less often: two moves each, so that about as many are scored as in the real table


def trials(S, M, n, seed, only=''):
    print(f'{n} made-up tables a row, seed {seed}. "stopped by the mirror": all conditions for a loss are met but that one')
    for i, (name, kw, mode) in enumerate(WORLDS):
        if only and only not in name: continue
        rng = np.random.default_rng([seed, i]); print(name, flush=True)
        for rule, (_, _, _, gap) in RULES.items():
            V = keep(real(S, gap), rule, M); R = []
            for _ in range(n): F, D = move(S, twice(V, rule), rng, mode, gap); R.append(run(M, rule, plant(S, F, D, rng, **kw), F, rng, 400))
            g = lambda k: np.nanmean([r[k] for r in R]); print(f'  {rule}: loss {np.mean([r["a"] in YES for r in R]):.2f} no {np.mean([r["a"] == "no" for r in R]):.2f} undecided {np.mean([r["a"] == "undecided" for r in R]):.2f} more {np.mean([r["a"] == "more" for r in R]):.2f} | stopped by the mirror {np.mean([bool(r["yes0"]) and r["a"] not in YES for r in R]):.2f} | '
                                                                f'missing {g("loss"):+.3f} sd {np.nanstd([r["loss"] for r in R]):.3f}, mirror {g("mir"):+.3f} sd {np.nanstd([r["mir"] for r in R]):.3f}, range off 0 {np.mean([(r["lo"] > 0) or (r["hi"] < 0) for r in R]):.2f}, scored {g("n"):.0f}, mirror {g("nm"):.0f}', flush=True)
        V = real(S, GAP); X = []
        for _ in range(n): F, D = move(S, V, rng, mode); X.append(missing(curve(plant(S, F, D, rng, **kw), F), rng, 400))
        x = np.array([a for a, _ in X]); r = np.array([b for _, b in X])
        print('  own curve: ' + '; '.join(f'{k} {u:+.2f} sd {s:.2f} above 0 {h:.2f}' for k, u, s, h in zip(NAMES, np.nanmean(x, 0), np.nanstd(x, 0), (r[:, 0] > 0).mean(0))), flush=True)


    near, V = neighbours(S); X = []; S2 = {l: dict(q, d=q['d'] | near[l]) for l, q in S.items()}
    if only: return
    for _ in range(n): F, _D = move(S2, V, np.random.default_rng([seed, 99, _])); X.append(missing(curve(S, F, near=near), np.random.default_rng(_), 400))
    x = np.array([a for a, _ in X]); r = np.array([b for _, b in X]); print('dolphins 1 to 5 km away only, nothing planted: ' + '; '.join(f'{k} {u:+.2f} sd {s:.2f} above 0 {h:.2f}' for k, u, s, h in zip(NAMES, np.nanmean(x, 0), np.nanstd(x, 0), (r[:, 0] > 0).mean(0))))


def line(name, r): return f'{name}: {r["a"]}{" (stopped by the mirror alone)" if r["yes0"] and r["a"] not in YES else ""}. scored {r["n"]}, mirror {r["nm"]}. missing {r["loss"]:+.3f} ({r["lo"]:+.3f} to {r["hi"]:+.3f}); mirror {r["mir"]:+.3f}; difference, 5% point {r["over"]:+.3f}; smallest without one part {r["less"]:+.3f}'


def tell(T, title):
    x, q = missing(T, np.random.default_rng(1)); m = np.r_[(~np.isnan(T[:, 3::2])).sum(0), [0] * 4]; o = np.nansum(T[:, 3:], 0); print(title, f'arrivals {len(T)}, recorders {len(np.unique(T[:, 1]))}, dates {len(np.unique(T[:, 2] // 288))}, weeks {len(np.unique(T[:, 0]))}')
    for i, n in enumerate(NAMES): print(f'  {n}: missing {x[i]:+.3f} ({q[0, i]:+.3f} to {q[1, i]:+.3f})' + (f', arrivals {m[i]}' if m[i] else ''))
    return x


def score(folder, S, M):
    for name in RULES: print(line('PLANNED ' + name, run(M, name, S, None if name in ('T-2672', 'T-2757') else keep(real(S, RULES[name][3]), name, M), np.random.default_rng(1))))
    T = curve(S); tell(T, 'PLANNED own curve, same hour and tide:'); near, V = neighbours(S); tell(curve(S, V, near=near), 'PLANNED dolphins heard 1 to 5 km away and not here:')
    out = [];                                                                                  # without the recorder, and without the week, that carry most
    for c, w in ((1, 'recorder'), (0, 'week')): x = np.array([missing(T[T[:, c] != k], np.random.default_rng(1), 2)[0][-4:] for k in np.unique(T[:, c])]); out.append(f'without one {w}: 3 h before {x[:, 0].min():+.3f} to {x[:, 0].max():+.3f}, 2 h after {x[:, 2].min():+.3f} to {x[:, 2].max():+.3f}, before minus a day away {x[:, 3].min():+.3f} to {x[:, 3].max():+.3f}')
    print('\n'.join(out)); print('Reported only'); tell(curve(S, off=OFFH), 'same hour, tide not matched:')
    for lv, n in (('all', 'without any day with pile driving in 2014'), ('none', 'all days')):
        Q = load(folder, lv); tell(curve(Q), n + ', own curve:')
        for name in RULES: print('  ' + line(name, run(M, name, Q, None if name in ('T-2672', 'T-2757') else keep(real(Q, RULES[name][3]), name, M), np.random.default_rng(1))))
    for y, n in ((0, '2013'), (1, '2014')): tell(T[(T[:, 2] > N // 2) == y], n + ', own curve:')


def thin(S, M, n, seed):
    """a share of the real visits stays, the others move to times without dolphins"""
    print(f'{n} tables a row, seed {seed}. loss / no / undecided / more')
    for share in (1, .5, .25, 0):
        for name, (_, _, _, gap) in RULES.items():
            V = keep(real(S, gap), name, M); R = []
            for i in range(n):
                rng = np.random.default_rng([seed, int(100 * share), i]); stay = {l: rng.random(len(v)) < share for l, v in V.items()}; F, D = move(S, {l: v[~stay[l]] for l, v in twice(V, name).items()} if name == 'T-2769' else {l: np.concatenate([v[~stay[l]]] * 2) for l, v in V.items()}, rng, '', gap)
                R.append(run(M, name, {l: dict(q, d=D[l]) for l, q in S.items()}, {l: np.array(sorted(map(tuple, np.concatenate([F[l], V[l][stay[l]]]))), int).reshape(-1, 3) for l in S}, rng, 1000))
                if share == 1: break
            f = lambda a: np.mean([r['a'] in a for r in R]); g = lambda k: np.nanmean([r[k] for r in R]); print(f'{share:.2f} real, {name}: {f(YES):.2f} / {f(["no"]):.2f} / {f(["undecided"]):.2f} / {f(["more"]):.2f} | missing {g("loss"):+.3f}, mirror {g("mir"):+.3f}, scored {g("n"):.0f}', flush=True)


def count(S, M):
    print('recorders', len(S), 'recorder days', sum(int(q['rec'].sum()) for q in S.values()) // 144, 'dates', len({int(i) // 288 for q in S.values() for i in np.flatnonzero(q['rec'])[::144]}))
    r = np.concatenate([q['rec'] for q in S.values()]); print(f"pieces with porpoises {np.concatenate([q['p'] for q in S.values()])[r].mean():.4f}, with dolphins {np.concatenate([q['d'] for q in S.values()])[r].mean():.4f}; hours with porpoises {np.nanmean(np.concatenate([hourly(q['p'], q['rec']) > 0 for q in S.values()])[np.concatenate([q['rec'].reshape(-1, 12).all(1) for q in S.values()])]):.3f}")
    for name, (f, r_, _, gap) in RULES.items():
        V = keep(real(S, gap), name, M); print(name, 'visits', sum(len(v) for v in V.values()), end='; '); q = r_(M[f], S)
        if name == 'T-2752': a = q[q[:, 2] == 1]; print('scored', len(a), 'weeks', len(np.unique(a[:, 1])), 'dates', len(np.unique((a[:, 6]) // 288)), 'mirror', (q[:, 2] == -1).sum(), 'sum of expected', a[:, 5].sum() * 24)
        if name == 'T-2769': a = q[q[:, 1] == 1]; print('scored', len(a), 'weeks', len(np.unique(a[:, 0])), 'dates', len(np.unique(a[:, 5] % (N + PAD) // 288)), 'mirror', (q[:, 1] == -1).sum(), 'expected pieces', a[:, 4].sum() * 12)
        if name == 'T-2672': a = [z for z in q if z[3]]; print('scored', len(a), 'weeks', len({z[1] for z in a}), 'dates', len({z[2] // 24 for z in a}), 'mirror', sum(1 for z in q if z[4]))
        if name == 'T-2757': H, ev = q; a = H.rows(ev)[0]; print('starts', len(ev), 'scored', len(a), 'weeks', len(np.unique(a[:, 0])), 'mirror', len(H.rows(ev, d=-1)[0]))
    for n, o in (('hour and tide', OFFT), ('hour only', OFFH)): T = curve(S, off=o); print('own curve,', n, ': arrivals', len(T), 'dates', len(np.unique(T[:, 2] // 288)), 'weeks', len(np.unique(T[:, 0])), 'in each block', (~np.isnan(T[:, 3::2])).sum(0).tolist(), 'expected pieces', np.round(np.nansum(T[:, 4::2], 0) * WIDTH).tolist())
    near, V = neighbours(S); print('neighbours: times', sum(len(v) for v in V.values()), 'dates', len({int(a) // 288 for v in V.values() for a in v[:, 0]})); T = curve(S, V, near=near); print('  scored', len(T), 'recorders', len(np.unique(T[:, 1])), 'in each block', (~np.isnan(T[:, 3::2])).sum(0).tolist(), 'expected pieces', np.round(np.nansum(T[:, 4::2], 0) * WIDTH).tolist())


if __name__ == '__main__':
    M = rules(sys.argv[2]); S = load(sys.argv[1]); c = sys.argv[3]
    if c == 'count': count(S, M)
    if c == 'score': score(sys.argv[1], S, M)
    if c == 'thin': thin(S, M, int(sys.argv[4]), int(sys.argv[5]))
    if c == 'trials': trials(S, M, int(sys.argv[4]), int(sys.argv[5]), *sys.argv[6:7])

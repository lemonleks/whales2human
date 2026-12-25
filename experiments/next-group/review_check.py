"""Reviewer's program, written from plan.md. It shares no code with the author's files, not even the .rda reader.
Part 1 recounts the plan. Part 2 attacks the result (chosen by the reviewer after seeing the author's output).
usage: python3 -I review_check.py noaa_10km_1986_2020.rda rows.jsonl atlantic-surveys.txt"""
import sys, json, bz2, gzip, lzma, struct, math, collections as C, datetime as dt
import numpy as np
np.seterr(invalid='ignore')
RE = 6371.0; RINGS = [(0, 5), (5, 10), (10, 20), (20, 50), (50, 100), (100, 200)]

# ---------- an R data file as plain values: only vectors, lists, strings, attributes ----------
def open_rda(p):
    h = open(p, 'rb').read(3); return {b'BZh': bz2.open, b'\x1f\x8b\x08': gzip.open, b'\xfd7z': lzma.open}.get(h, open)(p, 'rb')
class RData:
    def __init__(s, p):
        s.f = open_rda(p); s.sym = []; s.f.read(5); s.f.read(2); v, _, _ = s.ints(3)
        if v == 3: s.f.read(s.ints(1)[0])
    def ints(s, n): return struct.unpack('>%di' % n, s.f.read(4 * n))
    def size(s):
        n, = s.ints(1)
        if n == -1: a, b = s.ints(2); n = (a << 32) + b
        return n
    def text(s):
        s.ints(1); n, = s.ints(1); return None if n == -1 else s.f.read(n).decode('utf8', 'replace')
    def pairs(s, flags):
        out = []                                                       # iterative walk over a pairlist
        while True:
            t = flags & 255
            if t in (254, 242): return out
            if t not in (2, 5, 6): out.append((None, s.value(flags))); return out
            if flags & 512: s.value()
            tag = s.value() if flags & 1024 else None
            out.append((tag, s.value())); flags, = s.ints(1)
    def value(s, flags=None):
        if flags is None: flags, = s.ints(1)
        t = flags & 255; att = flags & 512
        if t in (254, 242, 241, 251, 252, 253, 247, 248): return None
        if t == 255: return s.sym[(flags >> 8 or s.ints(1)[0]) - 1]
        if t == 1: v = s.text(); s.sym.append(v); return v
        if t in (2, 5, 6): return ('pl', s.pairs(flags))
        if t == 3:
            if att: s.value()
            s.value(); s.value(); s.value(); return None
        if t == 4: s.ints(1); s.sym.append(None); [s.value() for _ in range(4)]; return None
        if t in (249, 250): s.ints(1); [s.text() for _ in range(s.ints(1)[0])]; s.sym.append(None); return None
        if t == 238: info, state, a = s.value(), s.value(), s.value(); return s.alt(info, state)
        if t == 9: n, = s.ints(1); return None if n == -1 else s.f.read(n).decode('utf8', 'replace')
        if t in (7, 8): return s.f.read(s.ints(1)[0])
        if t in (10, 13): v = np.frombuffer(s.f.read(4 * s.size()), '>i4').astype(np.int32)
        elif t == 14: v = np.frombuffer(s.f.read(8 * s.size()), '>f8').astype(float)
        elif t == 24: v = s.f.read(s.size())
        elif t == 16:
            n = s.size(); table = {}; code = np.empty(n, np.int32); read = s.f.read; two = struct.Struct('>ii').unpack
            for i in range(n):
                _, m = two(read(8)); b = None if m == -1 else read(m); code[i] = table.setdefault(b, len(table))
            v = Str(code, [None if b is None else b.decode('utf8', 'replace') for b in table])
        elif t in (19, 20): v = [s.value() for _ in range(s.size())]
        elif t == 25: v = None
        else: raise ValueError('R type %d' % t)
        if att:
            a = dict(s.value()[1])
            if isinstance(v, list) and a.get('names') is not None: v = C.OrderedDict(zip(a['names'].list(), v))
            if a.get('levels') is not None and isinstance(v, np.ndarray): L = a['levels'].list(); v = Str(np.where(v < 1, len(L), v - 1), L + [None])
        return v
    def alt(s, info, state):
        name = info[1][0][1]
        if name == 'compact_intseq': n, a, d = state; return np.arange(int(n)) * int(d) + int(a)
        if name.startswith('wrap_'): return state[0] if isinstance(state, list) else dict(enumerate(q for _, q in state[1]))[0]
        if name == 'deferred_string': raise ValueError(name)
        return None
class Str:
    def __init__(s, code, lev): s.c, s.l = code, lev
    def list(s): return [s.l[i] for i in s.c]
    def arr(s): return np.array(['' if q is None else q for q in s.l], dtype=object)[s.c]

# ---------- geometry on degrees (haversine), no unit vectors ----------
def dist(a1, o1, a2, o2):
    a1, o1, a2, o2 = map(np.radians, (a1, o1, a2, o2)); h = np.sin((a2 - a1) / 2) ** 2 + np.cos(a1) * np.cos(a2) * np.sin((o2 - o1) / 2) ** 2
    return 2 * RE * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
def go(a, o, brg, km):
    a, o, b = map(np.radians, (a, o, brg)); d = np.asarray(km) / RE; A = np.arcsin(np.sin(a) * np.cos(d) + np.cos(a) * np.sin(d) * np.cos(b))
    return np.degrees(A), (np.degrees(o + np.arctan2(np.sin(b) * np.sin(d) * np.cos(a), np.cos(d) - np.sin(a) * np.sin(A))) + 180) % 360 - 180
def course(a1, o1, a2, o2):
    a1, o1, a2, o2 = map(np.radians, (a1, o1, a2, o2)); return np.degrees(np.arctan2(np.sin(o2 - o1) * np.cos(a2), np.cos(a1) * np.sin(a2) - np.sin(a1) * np.cos(a2) * np.cos(o2 - o1))) % 360

def cut(a, o, t, i):
    """steps i -> i+1 into pieces of at most 1 km; middle of each piece"""
    km = dist(a[i], o[i], a[i + 1], o[i + 1]); n = np.maximum(1, np.ceil(km)).astype(int); k = np.repeat(np.arange(len(i)), n)
    u = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + .5) / n[k]; do = (o[i + 1] - o[i] + 180) % 360 - 180
    return i[k], a[i][k] + u * (a[i + 1] - a[i])[k], (o[i][k] + u * do[k] + 180) % 360 - 180, t[i][k] + u * (t[i + 1] - t[i])[k], km[k] / n[k], course(a[i], o[i], a[i + 1], o[i + 1])[k]
def sea_class(b): b = np.asarray(b, float); return np.where(np.isnan(b), 5, np.select([np.round(b) <= 2, np.round(b) == 3, np.round(b) == 4, np.round(b) == 5], [0, 1, 2, 3], 4)).astype(int)

def merge(s, km=2.0):
    """rows of one day nearer than km to the last kept one are one meeting"""
    o = np.lexsort((s['t'], s['day'], s['cru'])); keep = []
    for i in o:
        if keep and s['cru'][i] == s['cru'][keep[-1]] and s['day'][i] == s['day'][keep[-1]] and dist(s['a'][i], s['o'][i], s['a'][keep[-1]], s['o'][keep[-1]]) < km: continue
        keep.append(i)
    k = np.array(keep); return {q: v[k] for q, v in s.items()}

def pacific(path, rng):
    r = RData(path); top = dict(r.value()[1]); d = top['noaa_10km_1986_2020']['cohorts']['all']; das, si = d['das'], d['sightings']; del top
    a, o, t = das['Lat'], das['Lon'], das['DateTime']; cru = das['Cruise'] * 1e4 + das['year']; on = das['OnEffort'] == 1; h = np.diff(t); km = dist(a[:-1], o[:-1], a[1:], o[1:])
    with np.errstate(invalid='ignore'): ok = (cru[:-1] == cru[1:]) & on[:-1] & on[1:] & (h >= 0) & (h <= 3600) & (km > 0) & (km <= 40) & (km / (np.maximum(h, 60) / 3600) <= 40)
    i, A, O, T, w, H = cut(a, o, t, np.flatnonzero(ok)); sp = si['species'].arr(); ids = list(zip(si['Cruise'], si['DateTime'], si['SightNo'].arr() if isinstance(si['SightNo'], Str) else si['SightNo']))
    codes = C.defaultdict(set); row = {}
    for j, k in enumerate(ids): codes[k].add(sp[j]); row.setdefault(k, j)
    def sights(test):
        j = np.array(sorted(row[k] for k in row if test(codes[k]))); j = j[si['OnEffort'][j] == 1]; b = si['Course'][j] + si['Bearing'][j]; D = si['DistNm'][j] * 1.852; known = ~np.isnan(b + D)
        x, y = go(si['Lat'][j], si['Lon'][j], b, D); s = dict(a=np.where(known, x, si['Lat'][j]), o=np.where(known, y, si['Lon'][j]), t=si['DateTime'][j], day=si['DateTime'][j] // 86400, year=si['year'][j], cru=si['Cruise'][j] * 1e4 + si['year'][j], sea=sea_class(si['Bft'][j]))
        g = np.flatnonzero(known)[rng.integers(0, known.sum(), len(A))]; return merge(s), go(A, O, H + si['Bearing'][j][g], D[g]), len(j), int((~known).sum())
    bad = {'079', '096', '098'}; S, Q, raw, un = sights(lambda c: '046' in c); X, Q2, raw2, _ = sights(lambda c: '046' not in c and any(q[:1].isdigit() and q not in bad for q in c))
    print('  sightings with sperm whales on effort %d, without angle or distance %d' % (raw, un))
    return dict(a=A, o=O, t=T, w=w, day=T // 86400, year=das['year'][i], cru=cru[i], sea=sea_class(das['Bft'][i]), Q=Q, Q2=Q2), S, X
def atlantic(path, use=None, drop_sets=(), frame=None):
    """use: which rows sperm whale meetings come from; frame: which rows build the track"""
    R = [q for q in map(json.loads, open(path)) if q['t'] and len(q['t']) >= 16 and q['lat'] is not None and q['ds'] not in drop_sets]; names = sorted({q['ds'] for q in R})
    for q in R: q['s'] = (dt.datetime.fromisoformat(q['t']) - dt.datetime(1970, 1, 1)).total_seconds()
    R.sort(key=lambda q: (q['ds'], q['s'], q['id'])); F = [q for q in R if frame is None or frame(q)]; col = lambda V, f: np.array([f(q) for q in V])
    a, o, t = (col(F, lambda q: float(q[k])) for k in ('lat', 'lon', 's')); cru = col(F, lambda q: names.index(q['ds'])); day = t // 86400; h = np.diff(t); km = dist(a[:-1], o[:-1], a[1:], o[1:])
    ok = (cru[1:] == cru[:-1]) & (day[1:] == day[:-1]) & (h <= 7200) & (km > 0) & (km / (np.maximum(h, 60) / 3600) <= 30); i, A, O, T, w, _ = cut(a, o, t, np.flatnonzero(ok)); year = col(F, lambda q: int(q['t'][:4]))
    def sights(V): return merge(dict(a=col(V, lambda q: q['lat']), o=col(V, lambda q: q['lon']), t=col(V, lambda q: q['s']), day=col(V, lambda q: q['s'] // 86400), year=col(V, lambda q: int(q['t'][:4])), cru=col(V, lambda q: names.index(q['ds'])), sea=np.zeros(len(V), int), n=col(V, lambda q: q['n'] or 0)))
    S = sights([q for q in R if q['sp'] == 'Physeter macrocephalus']); X = sights([q for q in R if q['order'] == 'Cetacea' and q['sp'] not in ('Physeter macrocephalus', 'Cetacea', 'Chordata', 'Animalia', None)])
    if frame is not None:                                             # keep only meetings that fall inside a kept step of the track
        f = np.flatnonzero(ok); inside = np.array([((cru[f] == c) & (t[f] <= q) & (t[f + 1] >= q)).any() for c, q in zip(S['cru'], S['t'])]); S = {k: v[inside] for k, v in S.items()}
    return dict(a=A, o=O, t=T, w=w, day=T // 86400, year=year[i], cru=cru[i], sea=np.zeros(len(A), int), Q=(A, O), Q2=(A, O)), S, X, names

# ---------- expected number per piece: length x sea state x place (other years) ----------
class Map:
    def __init__(s, E):
        s.E = E; key = np.floor(E['a']) * 1000 + np.floor(E['o']); s.k, s.c = np.unique(key, return_inverse=True); n = len(s.k); W = np.bincount(s.c, E['w'], n)
        x = [np.bincount(s.c, E['w'] * f, n) / W for f in (np.cos(np.radians(E['a'])) * np.cos(np.radians(E['o'])), np.cos(np.radians(E['a'])) * np.sin(np.radians(E['o'])), np.sin(np.radians(E['a'])))]
        s.a = np.degrees(np.arctan2(x[2], np.hypot(x[0], x[1]))); s.o = np.degrees(np.arctan2(x[1], x[0])); s.nb = [np.flatnonzero(dist(s.a[i], s.o[i], s.a, s.o) <= 300) for i in range(n)]; s.y = np.unique(E['year'])
        s.days = C.defaultdict(list); o = np.lexsort((E['t'], E['day'], E['cru'])); kk = np.stack([E['cru'][o], E['day'][o]], 1); b = np.r_[0, np.flatnonzero((np.diff(kk, axis=0) != 0).any(1)) + 1, len(o)]
        s.days = {tuple(kk[p]): o[p:q] for p, q in zip(b[:-1], b[1:])}
    def expect(s, S):
        E = s.E; cr = np.unique(E['cru']); ci = np.searchsorted(cr, E['cru']); W = np.zeros((len(cr), 6)); np.add.at(W, (ci, E['sea']), E['w']); N = np.zeros((len(cr), 6)); np.add.at(N, (np.searchsorted(cr, S['cru']), S['sea']), 1)
        exp = (W * (N.sum(1) / np.maximum(W.sum(1), 1))[:, None]).sum(0); f = np.where(exp > 0, (N.sum(0) + 1) / (exp + 1), 1); w = E['w'] * f[E['sea']]; n = len(s.k); ny = len(s.y)
        A = np.zeros((n, ny)); np.add.at(A, (s.c, np.searchsorted(s.y, E['year'])), w); B = np.zeros((n, ny))
        cell = np.empty(len(S['t']), int)
        for i in range(len(cell)):
            p = s.days.get((S['cru'][i], S['day'][i])); p = np.arange(0, len(E['a']), 50) if p is None else p; cell[i] = s.c[p[dist(S['a'][i], S['o'][i], E['a'][p], E['o'][p]).argmin()]]
        np.add.at(B, (cell, np.searchsorted(s.y, S['year'])), 1); m = len(S['t']) / w.sum(); L = np.empty((n, ny))
        for i in range(n):
            p = s.nb[i]; aa, bb = A[p].sum(0), B[p].sum(0); L[i] = (bb.sum() - bb + 1000 * m) / (aa.sum() - aa + 1000)
        r = w * L[s.c, np.searchsorted(s.y, E['year'])]; return r * len(S['t']) / r.sum()

def tally(M, S, others=None, fixed=True, start=None):
    """survey x ring tables of found and expected; 'found' also by day"""
    E = M.E; cr = np.unique(np.r_[E['cru'], S['cru']]); z = lambda: np.zeros((len(cr), 6)); r = M.expect(S); T = {k: [z(), z()] for k in ('own', 'swim', 'other', 'fixed')}; D = C.Counter(); day = C.defaultdict(list); qa, qo = E['Q']
    def add(tab, c, x, v):
        for b, (lo, hi) in enumerate(RINGS): tab[c, b] += (v * ((x >= lo) & (x < hi))).sum()
    for i, k in enumerate(zip(S['cru'], S['day'])): day[k].append(i)
    if others is not None:
        r2 = M.expect(others); od = C.defaultdict(list); [od[k].append(i) for i, k in enumerate(zip(others['cru'], others['day']))]
    for k, v in day.items():
        v = np.array(sorted(v, key=lambda i: (S['t'][i], i))); p = M.days.get(k, np.array([], int)); c = np.searchsorted(cr, k[0])
        for n, i in enumerate(v):
            if start is not None and not start[i]: continue
            q = p[E['t'][p] > S['t'][i]]; h = (E['t'][q] - S['t'][i]) / 3600; x = dist(S['a'][i], S['o'][i], qa[q], qo[q]); j = v[n + 1:]; y = dist(S['a'][i], S['o'][i], S['a'][j], S['o'][j]); hj = (S['t'][j] - S['t'][i]) / 3600
            add(T['own'][0], c, y, 1); add(T['own'][1], c, x, r[q]); add(T['swim'][0], c, y, y > 2 + 5.5 * hj); add(T['swim'][1], c, x, r[q] * (x > 2 + 5.5 * h)); D[k] += int(((y >= 5) & (y < 20)).sum())
            if others is not None:
                j = np.array(od.get(k, []), int); j = j[others['t'][j] > S['t'][i]]; add(T['other'][0], c, dist(S['a'][i], S['o'][i], others['a'][j], others['o'][j]), 1); add(T['other'][1], c, dist(S['a'][i], S['o'][i], E['Q2'][0][q], E['Q2'][1][q]), r2[q])
    if fixed:
        o = np.argsort(qa); la = qa[o]
        for i in range(len(S['t'])):
            u, v = np.searchsorted(la, [S['a'][i] - 1.81, S['a'][i] + 1.81]); q = o[u:v]; q = q[E['year'][q] != S['year'][i]]; c = np.searchsorted(cr, S['cru'][i]); j = np.flatnonzero((S['year'] != S['year'][i]) & (abs(S['a'] - S['a'][i]) < 1.81))
            add(T['fixed'][1], c, dist(S['a'][i], S['o'][i], qa[q], qo[q]), r[q]); add(T['fixed'][0], c, dist(S['a'][i], S['o'][i], S['a'][j], S['o'][j]), 1)
    return T, D
def ratio(T, near, name='own', over=None, far=(5,), B=2000, seed=20):
    n = len(T['own'][0]); w = np.r_[np.ones((1, n)), np.random.default_rng(seed).multinomial(n, np.ones(n) / n, B)]
    def lev(k, c): return (w @ T[k][0][:, list(c)].sum(1)) / (w @ T[k][1][:, list(c)].sum(1))
    with np.errstate(all='ignore'):
        v = lev(name, near) / lev(name, far)
        if over: v = v / (lev(over, near) / lev(over, far))
    v = np.where(np.isfinite(v), v, 1e9); return '%.2f (%.2f-%.2f)' % (v[0], *np.percentile(v[1:], [2.5, 97.5]))
def line(t, T): print('  %-62s N %s | 10-20 %s | M %s | P %s | pairs %s' % (t, ratio(T, (1, 2)), ratio(T, (2,)), ratio(T, (3,)), ratio(T, (4,)), T['own'][0].sum(0).astype(int).tolist()), flush=True)

if __name__ == '__main__':
    rda, gb, lst = sys.argv[1:4]; print('PART 1. The plan, recounted. Rate = found over expected, divided by the same at 100-200 km (95%, whole surveys drawn)')
    P = pacific(rda, np.random.default_rng(5)); At = atlantic(gb); names = At[3]; title = {l.split(' | ')[0]: l.split(' | ')[2] for l in open(lst).read().splitlines()[1:]}; keep = {}
    for nm, (E, S, X) in (('PACIFIC', P), ('ATLANTIC', At[:3])):
        M = Map(E); T, D = tally(M, S, X); keep[nm] = M, S, T, D; dd = C.Counter(zip(S['cru'], S['day']))
        print('%s searched km %d, days %d, surveys %d | meetings %d on %d days, %d with two or more | others %d' % (nm, E['w'].sum(), len(M.days), len(np.unique(E['cru'])), len(S['t']), len(dd), sum(v > 1 for v in dd.values()), len(X['t'])))
        print('  found   ', T['own'][0].sum(0).astype(int).tolist(), '\n  expected', T['own'][1].sum(0).round(1).tolist()); line('as planned', T)
        print('  N not one group %s | N other kinds %s | N fixed %s | N over others %s | N over fixed %s | M over others %s' % (ratio(T, (1, 2), 'swim'), ratio(T, (1, 2), 'other'), ratio(T, (1, 2), 'fixed'), ratio(T, (1, 2), over='other'), ratio(T, (1, 2), over='fixed'), ratio(T, (3,), over='other')))
    print('\nPART 2. Attacks, chosen after reading the output')
    for nm in keep:
        M, S, T, D = keep[nm]; tot = sum(D.values()); top = D.most_common(5); print('%s: near pairs (5-20 km) %d on %d days; the five busiest days give %d (%d%%); days with one near pair or more: %d of %d' % (nm, tot, sum(v > 0 for v in D.values()), sum(v for _, v in top), 100 * sum(v for _, v in top) / tot, sum(v > 0 for v in D.values()), len(M.days)))
        print('  each ring over the fixed-place control: 5-10 %s | 10-20 %s | 20-50 %s' % tuple(ratio(T, (b,), over='fixed') for b in (1, 2, 3)))
        n = len(T['own'][0]); far = [];                                                # every survey left out: which planned verdicts flip
        for q in range(n):
            U = {k: [np.delete(a, q, 0) for a in v] for k, v in T.items()}; m = len(U['own'][0]); w = np.r_[np.ones((1, m)), np.random.default_rng(8).multinomial(m, np.ones(m) / m, 1000)]
            with np.errstate(all='ignore'): L = [(w @ U['own'][0][:, c].sum(1)) / (w @ U['own'][1][:, c].sum(1)) for c in ([1, 2], [3], [4], [5])]; N, Mi, Pw = (np.where(np.isfinite(x / L[3]), x / L[3], 1e9) for x in L[:3])
            far.append((np.percentile((Mi - 1 - (N - 1) / 2)[1:], 97.5) < 0, np.percentile(Pw[1:], 97.5) < 1.5, np.percentile(Mi[1:], 2.5) > 1))
        far = np.array(far); print('  leaving out one survey at a time (%d): "steep" fails in %d; a safe distance of 50 km is named in %d; M lower limit above 1 in %d' % (n, (~far[:, 0]).sum(), far[:, 1].sum(), far[:, 2].sum()))
    n = keep['ATLANTIC'][1]['n']; print('ATLANTIC whales per meeting: 1 in %d%%, 1-2 in %d%%, 5 or more in %d%%' % (100 * (n == 1).mean(), 100 * (n <= 2).mean(), 100 * (n >= 5).mean()))
    for t, kw in (('track from rows of other animals only, meetings inside it', dict(frame=lambda q: q['sp'] != 'Physeter macrocephalus')),
                  ('without Gomex Sperm Whale Survey 2000 and the 2011 double', dict(drop_sets=[k for k, v in title.items() if v.startswith('Gomex Sperm Whale') or 'NEFSCBoat2011' in v])),
                  ('without GoMMAPPS and AMAPPS SE 2016 (jumps over 30 km/h)', dict(drop_sets=[k for k, v in title.items() if 'GoMMAPPS' in v or 'Southeast Shipboard Cruise Summer 2016' in v]))):
        E, S, X, _ = atlantic(gb, **kw); M = Map(E); T, D = tally(M, S); line(t + ' (%d)' % len(S['t']), T); print('  %-62s N over fixed %s' % ('', ratio(T, (1, 2), over='fixed')), flush=True)
    M, S, T, D = keep['ATLANTIC']
    for km in (5, 10):
        U, _ = tally(M, merge(S, km)); line('one meeting per %d km' % km, U); print('  %-62s N over fixed %s, 10-20 over fixed %s' % ('', ratio(U, (1, 2), over='fixed'), ratio(U, (2,), over='fixed')))

"""How near is the next group? Counts and rule of the plan.
usage: near.py FOLDER_WITH_NPZ [pacific|atlantic]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
R = 6371.0; EDGES = np.array([0, 5, 10, 20, 50, 100, 200]); NR = 6; KAPPA = 1000.0; REACH = (2.0, 5.5)
def chord(p, q): return 2 * R * np.arcsin(np.clip(np.sqrt(((p - q) ** 2).sum(-1)) / 2, 0, 1))
def ring(x): return np.searchsorted(EDGES, x, 'right') - 1            # 6 = 200 km or more

class Sea:
    """what stays the same whatever the sightings are"""
    def __init__(s, d):
        s.d = d; lat = np.degrees(np.arcsin(d['P'][:, 2])); lon = np.degrees(np.arctan2(d['P'][:, 1], d['P'][:, 0]))
        code = np.floor(lat + 90).astype(int) * 1000 + np.floor(lon + 180).astype(int); s.codes, s.cell = np.unique(code, return_inverse=True)
        s.years, s.yi = np.unique(d['year'], return_inverse=True); s.crus, s.ci = np.unique(d['cru'], return_inverse=True)
        n = len(s.codes); c = np.stack([np.bincount(s.cell, d['P'][:, k] * d['w'], n) for k in range(3)], 1); c /= np.linalg.norm(c, axis=1)[:, None]
        t = cKDTree(c); p = t.query_pairs(2 * np.sin(300 / R / 2), output_type='ndarray'); i = np.r_[p[:, 0], p[:, 1], np.arange(n)]; j = np.r_[p[:, 1], p[:, 0], np.arange(n)]
        s.nb = coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)).tocsr(); s.n = n
        s.key = d['cru'].astype(np.int64) * 100000 + d['day'].astype(np.int64); s.order = np.lexsort((d['T'], s.key)); s.skey = s.key[s.order]
        s.tree = None
    def rate(s, S, sea):
        """expected sightings per km of every piece: sea state x same waters in OTHER years (within 300 km)"""
        d = s.d; nc = len(s.crus); W = np.zeros((nc, 6)); np.add.at(W, (s.ci, d['sea']), d['w']); N = np.zeros((nc, 6)); np.add.at(N, (np.searchsorted(s.crus, S['cru']), S['sea']), 1)
        e = (N.sum(1) / np.maximum(W.sum(1), 1))[:, None] * W; h = np.where(e.sum(0) > 0, (N.sum(0) + 1) / (e.sum(0) + 1), 1.0)
        w = d['w'] * h[d['sea']]; ny = len(s.years); A = np.zeros((s.n, ny)); np.add.at(A, (s.cell, s.yi), w); B = np.zeros((s.n, ny))
        np.add.at(B, (s.cell[S['piece']], np.searchsorted(s.years, S['year'])), 1); A = s.nb @ A; B = s.nb @ B
        m = len(S['T']) / w.sum(); lam = (B.sum(1, keepdims=True) - B + KAPPA * m) / (A.sum(1, keepdims=True) - A + KAPPA)
        r = h[d['sea']] * lam[s.cell, s.yi] * d['w']; return r * len(S['T']) / r.sum()

def pick(d, kind):
    a = (d['kind'] == kind) & (d['son'] == 1)
    return dict(X=d['sX'][a], P=d['sP'][a], T=d['sT'][a], day=d['sday'][a], year=d['syear'][a], cru=d['scru'][a], sea=d['ssea'][a])
def attach(sea, S):
    """nearest piece of the same day (for the cell only)"""
    d = sea.d; key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64); out = np.zeros(len(key), int)
    for i, k in enumerate(key):
        a, b = np.searchsorted(sea.skey, [k, k + 1]); q = sea.order[a:b] if b > a else np.arange(0, len(d['w']), 50)
        out[i] = q[((d['P'][q] - S['P'][i]) ** 2).sum(1).argmin()]
    S['piece'] = out; return S

def count(sea, S, O, fixed=True):
    """per survey and ring: meetings found (Y) and expected (E). Focal = sperm whale meeting made while searching."""
    d = sea.d; nc = len(sea.crus); f = np.searchsorted(sea.crus, S['cru']); z = lambda: np.zeros((nc, NR + 1)); out = {k: [z(), z()] for k in ('own', 'other', 'far_from_reach', 'nextday', 'fixed', 'own_before')}
    r = sea.rate(S, d['sea']); r2 = sea.rate(O, d['sea']); key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64); okey = O['cru'].astype(np.int64) * 100000 + O['day'].astype(np.int64)
    os_ = np.argsort(okey, kind='stable'); ok = okey[os_]; ss = np.argsort(key, kind='stable'); sk = key[ss]
    def put(name, c, w, x, v): np.add.at(out[name][w][c], ring(x), v)
    for i in range(len(key)):
        for lag in (0, 1):
            a, b = np.searchsorted(sea.skey, [key[i] + lag, key[i] + lag + 1]); q = sea.order[a:b]
            a, b = np.searchsorted(sk, [key[i] + lag, key[i] + lag + 1]); j = ss[a:b]; j = j[j != i]
            x = chord(S['X'][i], d['Q'][q]); y = chord(S['X'][i], S['X'][j])
            if lag: put('nextday', f[i], 1, x, r[q]); put('nextday', f[i], 0, y, 1); continue
            hq = (d['T'][q] - S['T'][i]) / 3600; hj = (S['T'][j] - S['T'][i]) / 3600; l = hq > 0; m = (hj > 0) | ((hj == 0) & (j > i))
            put('own', f[i], 1, x[l], r[q][l]); put('own', f[i], 0, y[m], 1); put('own_before', f[i], 1, x[~l], r[q][~l]); put('own_before', f[i], 0, y[~m], 1)
            l &= x > REACH[0] + REACH[1] * hq; m &= y > REACH[0] + REACH[1] * hj; put('far_from_reach', f[i], 1, x[l], r[q][l]); put('far_from_reach', f[i], 0, y[m], 1)
            a, b = np.searchsorted(ok, [key[i], key[i] + 1]); j = os_[a:b]; l = hq > 0; x = chord(S['X'][i], d['Q2'][q]); put('other', f[i], 1, x[l], r2[q][l])
            j = j[O['T'][j] > S['T'][i]]; put('other', f[i], 0, chord(S['X'][i], O['X'][j]), 1)
    if fixed:
        if sea.tree is None: sea.tree = cKDTree(d['Q'])
        t = cKDTree(S['X']); c = 2 * np.sin(200 / R / 2)
        for i in range(0, len(key), 100):
            I = np.arange(i, min(i + 100, len(key)))
            for w, L in ((1, sea.tree.query_ball_point(S['X'][I], c)), (0, t.query_ball_point(S['X'][I], c))):
                fi = np.repeat(I, [len(v) for v in L]); q = np.concatenate([np.asarray(v, int) for v in L]); yy = d['year'][q] if w else S['year'][q]; k = yy != S['year'][fi]; fi, q = fi[k], q[k]
                np.add.at(out['fixed'][w], (f[fi], np.minimum(ring(chord(S['X'][fi], (d['Q'] if w else S['X'])[q])), NR)), r[q] if w else 1.0)
    return out

NEAR, MID, WIDE, FAR = [2 - 1, 2], [3], [4], [5]           # 5-20, 20-50, 50-100, 100-200 km
def lifts(o, draw):
    """draw: surveys x draws matrix of weights. Rate over expected, each ring divided by the ring 100-200 km."""
    L = {}
    for k, (Y, E) in o.items():
        y, e = draw.T @ Y, draw.T @ E
        with np.errstate(all='ignore'):
            lev = lambda c: y[:, c].sum(1) / e[:, c].sum(1); far = lev(FAR)
            for n, c in (('near', NEAR), ('mid', MID), ('wide', WIDE)): L[k, n] = lev(c) / far
            L[k, 'level050'] = lev([0, 1, 2, 3]); L[k, 'level50'] = lev(WIDE); L[k, 'level100'] = far
            for q in range(NR): L[k, q] = lev([q]) / far
    return L
def verdict(o, rng, B=1000):
    nc = len(o['own'][0]); draw = np.c_[np.ones(nc), rng.multinomial(nc, np.ones(nc) / nc, B).T]; L = lifts(o, draw)
    with np.errstate(all='ignore'):
        D = {'N': L['own', 'near'], 'M': L['own', 'mid'], 'P': L['own', 'wide'], 'N/other': L['own', 'near'] / L['other', 'near'], 'N/fixed': L['own', 'near'] / L['fixed', 'near'],
             'N not the same group': L['far_from_reach', 'near'], 'N other species': L['other', 'near'], 'N fixed place': L['fixed', 'near'], 'M other species': L['other', 'mid'], 'M fixed place': L['fixed', 'mid'],
             'M/other': L['own', 'mid'] / L['other', 'mid'], 'M/fixed': L['own', 'mid'] / L['fixed', 'mid'], 'M - half N': (L['own', 'mid'] - 1) - .5 * (L['own', 'near'] - 1)}
    ci = {k: (v[0], *np.nanpercentile(np.where(np.isfinite(v[1:]), v[1:], 1e9), [2.5, 97.5])) for k, v in {**D, **{k: L[k] for k in L}}.items()}
    lo = lambda k: ci[k][1]; hi = lambda k: ci[k][2]
    V = {'near': lo('N') > 1, 'not sight': lo('N/other') > 1, 'not place': lo('N/fixed') > 1, 'two groups': lo('N not the same group') > 1}
    V['yes'] = V['near'] and V['not sight'] and V['not place']; V['no'] = hi('N') < 1.5
    V['steep'] = V['near'] and hi('M - half N') < 0; V['wide clump'] = lo('M') > 1 and lo('M/other') > 1
    ok = [hi(('own', 2)) < 1.5, hi('M') < 1.5, hi('P') < 1.5]                 # rings 10-20, 20-50, 50-100 km
    V['apart'] = next((e for e, q in ((10, all(ok)), (20, all(ok[1:])), (50, ok[2])) if q), 0)       # 0 = no distance can be named
    return ci, V

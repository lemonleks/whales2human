"""Does a right whale call sooner, or later, when another right whale's contact call has just reached it? Rules in plan.md.
  python3 -I places.py fetch IN                      seven years of sounds, recorders and placed calls, 50 MB, by range requests
  python3 -I places.py build IN WORK YEAR [YEAR ..]  arrivals -> placed calls, one small table a year
  python3 -I places.py counts WORK YEAR [YEAR ..]    counts only: nothing at lags under 120 s is computed
  python3 -I places.py chain IN WORK YEAR [YEAR ..]  checks of the chain itself (also needs the archive's seven tables of placed calls in IN)
  python3 -I places.py one-whale IN                  one and two made-up whales through the whole chain
  python3 -I places.py made-up WORK RUNS SEED YEAR [YEAR ..]
  python3 -I places.py score WORK YEAR [YEAR ..]
Needs numpy. IN and WORK lie outside the repository."""
import datetime as D, gzip, heapq, io, os, re, sys, urllib.request, zipfile
import numpy as np

URL = 'https://zenodo.org/api/records/20059427/files/Full_Dataset.zip/content'
C = 1.45                                   # km a second
NEAR, FAR = 5., 15.                        # km between the two whales
WIN, LONG, USUAL = (10., 30.), (30., 90.), (120., 300.)
EDGE = 330.
name = lambda y: '2010_Reprocess' if str(y) == '2010' else str(y)


# ---------------------------------------------------------------- reading
class Remote(io.RawIOBase):
    def __init__(s, u):
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script', 'Range': 'bytes=0-0'}), timeout=60)
        s.u, s.p, s.n = r.geturl(), 0, int(r.headers['Content-Range'].split('/')[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else (s.p + o if w == 1 else s.n + o); return s.p
    def readinto(s, b):
        if s.p >= s.n or not len(b): return 0
        e = min(s.p + len(b), s.n) - 1
        d = urllib.request.urlopen(urllib.request.Request(s.u, headers={'User-Agent': 'research-script', 'Range': f'bytes={s.p}-{e}'}), timeout=120).read()
        b[:len(d)] = d; s.p += len(d); return len(d)

def fetch(out):
    os.makedirs(out, exist_ok=True)
    z = zipfile.ZipFile(io.BufferedReader(Remote(URL), 1 << 20))
    for i in z.infolist():
        b = i.filename.split('/')[-1]
        if re.search(r'source-docs/Detections/20\d\d(_Reprocess)?_all_Right_Whale_Edge_Detector_D_1', i.filename) or re.search(r'source-docs/(Deployments|Localizations)/20\d\d(_Reprocess)?_all(\.xml|_Group)', i.filename):
            open(os.path.join(out, b), 'wb').write(z.read(i)); print(b, i.file_size, flush=True)

def recorders(d, y):
    s = gzip.open(os.path.join(d, name(y) + '_all.xml.gz'), 'rt', errors='replace').read()
    a = re.findall(r'<Number>(\d+)</Number>.*?<x_m>([^<]+)</x_m>\s*<y_m>([^<]+)</y_m>', s, re.S)
    R = np.full((max(int(q[0]) for q in a) + 1, 2), np.nan)
    for k, x, z in a: R[int(k)] = float(x) / 1e3, float(z) / 1e3
    assert np.isfinite(R).all()
    return R

def arrivals(d, y):
    """start (s), recorder, mean frequency; one recorder's starts within 1 s of the one kept before are one arrival"""
    ts = lambda s: D.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
    out = []; t = c = None
    for l in gzip.open(os.path.join(d, name(y) + '_all_Right_Whale_Edge_Detector_D_1.xml.gz'), 'rt', errors='replace'):
        if '<Start>' in l: t = re.search('<Start>([^<]+)', l).group(1)
        elif '<Channel>' in l: c = int(re.search('<Channel>([^<]+)', l).group(1))
        elif '<Hz>' in l and c is not None: out.append((ts(t), c, np.mean([float(v) for v in re.search('<Hz>([^<]+)', l).group(1).split()]))); c = None
    return merge(np.array(out))

def merge(a):
    keep = []
    for k in np.unique(a[:, 1]):
        b = a[a[:, 1] == k]; b = b[np.argsort(b[:, 0], kind='stable')]; last = -1e18
        for r in b:
            if r[0] - last > 1: keep.append(r); last = r[0]
    a = np.array(keep)
    return a[np.argsort(a[:, 0], kind='stable')]


# ---------------------------------------------------------------- arrivals -> calls
def place(det, R, step=.5, reach=8., tol=.5, fine=.25, least=4, hz=30.):
    """calls: time at the whale, x, y, recorders used, rms (s), km to the nearest recorder. And for every arrival the call it serves, or -1"""
    t, ch, f = det[:, 0], det[:, 1].astype(int), det[:, 2]
    K = len(R); g = np.arange(-reach, reach + 1e-9, step); gx, gy = map(np.ravel, np.meshgrid(g, g)); m = np.hypot(gx, gy) <= reach; gx, gy = gx[m], gy[m]
    cell = [np.c_[gx + R[k, 0], gy + R[k, 1]] for k in range(K)]; tau = []
    for k in range(K):
        d = np.hypot(cell[k][:, None, 0] - R[None, :, 0], cell[k][:, None, 1] - R[None, :, 1]); tau.append(((d - d[:, [k]]) / C).astype(np.float32))
    far = np.hypot(R[:, None, 0] - R[None, :, 0], R[:, None, 1] - R[None, :, 1]).max() / C + 1
    used = np.zeros(len(t), bool)

    def solve(i):
        r = ch[i]; j = np.arange(i + 1, np.searchsorted(t, t[i] + far)); j = j[(~used[j]) & (ch[j] != r)]; j = j[np.abs(f[j] - f[i]) <= hz]
        if len(np.unique(ch[j])) < least - 1: return None
        T = tau[r]; err = np.full((K, len(T)), 9., np.float32)
        for u in j: err[ch[u]] = np.minimum(err[ch[u]], np.abs(T[:, ch[u]] - (t[u] - t[i])))
        hit = err < tol; n = hit.sum(0); b = n.max()
        if b < least - 1: return None
        w = np.flatnonzero(n == b); s = np.where(hit[:, w], err[:, w] ** 2, 0).sum(0); best = None
        for v in w[np.argsort(s)[:3]]:
            p = cell[r][v].copy(); q = [i]
            for k in np.flatnonzero(hit[:, v]):
                z = j[ch[j] == k]; q.append(z[np.argmin(np.abs(t[z] - t[i] - T[v, k]))])
            q = np.array(q); t0 = t[i]
            for _ in range(8):
                d = np.hypot(p[0] - R[ch[q], 0], p[1] - R[ch[q], 1]) + 1e-6
                J = np.c_[np.ones(len(q)), (p[0] - R[ch[q], 0]) / d / C, (p[1] - R[ch[q], 1]) / d / C]
                sol = np.linalg.lstsq(np.vstack([J, np.diag([1e-6, .02, .02])]), np.r_[t[q] - t0 - d / C, 0, 0, 0], rcond=None)[0]
                t0 += sol[0]; p += np.clip(sol[1:], -2, 2)
            e = t[q] - t0 - np.hypot(p[0] - R[ch[q], 0], p[1] - R[ch[q], 1]) / C
            if np.abs(e).max() > fine: continue
            rms = np.sqrt((e ** 2).mean())
            if best is None or rms < best[1]: best = (len(q), rms, t0, p, q)
        return best

    heap = []; out = []; serve = np.full(len(t), -1)
    for i in range(len(t)):
        s = solve(i)
        if s: heap.append((-s[0], s[1], i))
    heapq.heapify(heap)
    while heap:                             # most recorders first, then the best fit; an arrival serves one call only
        n, rms, i = heapq.heappop(heap)
        if used[i]: continue
        s = solve(i)
        if not s: continue
        if (-s[0], s[1]) != (n, rms): heapq.heappush(heap, (-s[0], s[1], i)); continue
        used[s[4]] = True; serve[s[4]] = len(out); out.append((s[2], s[3][0], s[3][1], s[0], s[1], np.hypot(s[3][0] - R[:, 0], s[3][1] - R[:, 1]).min()))
    a = np.array(out).reshape(-1, 6); o = np.argsort(a[:, 0]); back = np.empty(len(o), int); back[o] = np.arange(len(o))
    return a[o], np.where(serve >= 0, back[np.maximum(serve, 0)] if len(o) else -1, -1)

def crowd(ta, ra, ca, n, still=None, gap=9.):
    """at how many of the recorders that placed a call another sound arrived within 9 s. ta, ra, ca: time, recorder and call of every arrival;
    still: sorted keys of the arrivals that serve no call, so that they are sorted once only"""
    key = ra * 1e10 + (ta - 1.1e9); serve = ca >= 0
    if still is None: still = np.sort(key[~serve])
    k, c = key[serve], ca[serve]; o = np.argsort(k); k, c = k[o], c[o]; d = np.diff(k) <= gap; h = np.r_[False, d] | np.r_[d, False]
    j = np.searchsorted(still, k); far = np.r_[still, 1e18]; low = np.r_[-1e18, still]; h |= (far[j] - k <= gap) | (k - low[j] <= gap)
    return np.bincount(c[h], minlength=n)

def build(src, work, years):
    os.makedirs(work, exist_ok=True)
    for y in years:
        R, det = recorders(src, y), arrivals(src, y); o, serve = place(det, R); g = np.flatnonzero(np.diff(det[:, 0]) > 1800)
        e = np.r_[det[0, 0], det[g, 0], det[g + 1, 0], det[-1, 0]]       # recording may begin or end here
        near = np.array([np.abs(e - q).min() for q in o[:, 0]])
        np.save(os.path.join(work, f'calls_{y}.npy'), np.c_[o, near]); np.save(os.path.join(work, f'arrivals_{y}.npy'), np.c_[det[:, :2], serve])
        print(y, 'recorders', len(R), 'arrivals', len(det), 'placed', len(o), 'by recorders used', np.bincount(o[:, 3].astype(int))[4:].tolist(), flush=True)

class World:
    """placed calls (o) and all arrivals (ta, ra, ca); s: the source of each call, a chain of calls within 3 km and 10 minutes of each other"""
    def __init__(w, o, ta, ra, ca, s=None, still=None): w.still = still; w.o, w.ta, w.ra, w.ca = o, ta, ra, ca.astype(int); w.s = sources(*o[:, :3].T) if s is None else s
    def base(w): return (w.o[:, 3] >= 5) & (w.o[:, 5] < 6) & (w.o[:, 6] > EDGE)
    def crowd(w):
        if w.still is None: k = w.ca < 0; w.still = np.sort(w.ra[k] * 1e10 + (w.ta[k] - 1.1e9))
        return crowd(w.ta, w.ra, w.ca, len(w.o), w.still)
    def calls(w, crowded=2): a = w.o[w.base() & (w.crowd() <= crowded), :3]; return a[np.argsort(a[:, 0])].T
    def moved(w, rng):
        """every source moved by its own 5 to 15 minutes, either way, with its arrivals. Arrivals that serve no call stay"""
        m = rng.uniform(300, 900, w.s.max() + 1) * rng.choice([-1, 1], w.s.max() + 1); m = m[w.s]; o = w.o.copy(); o[:, 0] += m
        w.crowd() if w.still is None else 0; return World(o, w.ta + np.where(w.ca >= 0, m[w.ca], 0), w.ra, w.ca, w.s, w.still)
def load(work, years):
    O, A, n = [], [], 0
    for y in sorted(years, key=int):                         # sources() needs calls in order of time
        o, a = np.load(os.path.join(work, f'calls_{y}.npy')), np.load(os.path.join(work, f'arrivals_{y}.npy')); a[:, 2] = np.where(a[:, 2] >= 0, a[:, 2] + n, -1); O.append(o); A.append(a); n += len(o)
    return World(np.vstack(O), *np.vstack(A).T)


# ---------------------------------------------------------------- couples
def couples(t, x, y):
    """every ordered couple within EDGE s: trigger, listener, km, seconds from the arrival of the first at the second"""
    I, J = [], []; k = 1; n = len(t)
    while k < n:
        i = np.flatnonzero(t[k:] - t[:-k] < EDGE)
        if not len(i): break
        I.append(i); J.append(i + k); k += 1
    if not I: return (np.zeros(0, int),) * 2 + (np.zeros(0),) * 2
    i, j = np.concatenate(I), np.concatenate(J); i, j = np.r_[i, j], np.r_[j, i]
    d = np.hypot(x[i] - x[j], y[i] - y[j]); return i, j, d, t[j] - t[i] - d / C

day = lambda t: ((np.asarray(t) - 18000) // 86400).astype(int)          # clock of the bay in winter
inside = lambda L, w: (L >= w[0]) & (L < w[1])
def tally(t, x, y, lo=NEAR, hi=FAR, wins=(WIN, LONG), c=None):
    """by day: calls in each window, and the usual number a second"""
    i, j, d, L = c or couples(t, x, y); q = (d >= lo) & (d < hi); i, L = i[q], L[q]; u, k = np.unique(day(t), return_inverse=True)
    s = lambda m: np.bincount(k[i[m]], minlength=len(u)).astype(float)
    return u, np.array([s(inside(L, w)) for w in wins]).T, s(inside(np.abs(L), USUAL)) / (2 * (USUAL[1] - USUAL[0]))
def ratio(n, r, w): return n.sum() / max(r.sum() * (w[1] - w[0]), 1e-9)
def spread(u, n, r, w, rng, B=2000):
    """95% range from drawing days, and from drawing weeks; the wider end of each"""
    e = []
    for g in (u, (u + 3) // 7):
        _, k = np.unique(g, return_inverse=True); a, b = np.bincount(k, n), np.bincount(k, r) * (w[1] - w[0]); z = rng.integers(0, len(a), (B, len(a)))
        e.append(np.percentile(a[z].sum(1) / np.maximum(b[z].sum(1), 1e-9), [2.5, 97.5]))
    return min(q[0] for q in e), max(q[1] for q in e)

def sources(t, x, y, km=3., gap=600.):
    """calls within 3 km and 10 minutes of each other are one source"""
    p = np.arange(len(t))
    def root(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    k = 1
    while k < len(t):
        near = t[k:] - t[:-k] < gap
        if not near.any(): break
        for i in np.flatnonzero(near & (np.hypot(x[k:] - x[:-k], y[k:] - y[:-k]) < km)): p[root(i)] = root(i + k)
        k += 1
    return np.unique([root(i) for i in range(len(t))], return_inverse=True)[1]

def decide(R, lo, hi, p_hi, p_lo, no_day, no_year, long_):
    """the frozen rule of plan.md"""
    if R >= 1.15 and lo > 1 and p_hi <= .02 and min(no_day, no_year) >= 1.08 and R >= long_ * 1.05: return 'sooner'
    if R <= .80 and hi < 1 and p_lo <= .02 and max(no_day, no_year) <= .87: return 'later'
    if lo > .80 and hi < 1.25: return 'no change that matters'
    return 'undecided'
def run(w, rng, worlds=99, B=1000, crowded=2):
    """all ratios are divided by their mean in worlds in which every source is moved by its own minutes"""
    t, x, y = w.calls(crowded); u, n, r = tally(t, x, y); raw = ratio(n[:, 0], r, WIN); W, Q = [], []
    for _ in range(worlds):
        _, m, q = tally(*w.moved(rng).calls(crowded)); W.append(ratio(m[:, 0], q, WIN)); Q.append(ratio(m[:, 1], q, LONG))
    W = np.array(W); z = W.mean(); R = raw / z; lo, hi = np.array(spread(u, n[:, 0], r, WIN, rng, B)) / z; long_ = ratio(n[:, 1], r, LONG) / np.mean(Q); r = r * z
    dev = (n[:, 0] - r * 20) * (1 if R > 1 else -1); k = np.arange(len(u)) != np.argmax(dev); no_day = ratio(n[k, 0], r[k], WIN)
    yr = np.array([D.date.fromordinal(719163 + q).year for q in u]); ny = [ratio(n[yr != q, 0], r[yr != q], WIN) for q in np.unique(yr) if r[yr != q].sum() > 0] or [R]
    ph, pl = ((W >= raw).sum() + 1) / (worlds + 1), ((W <= raw).sum() + 1) / (worlds + 1)
    return dict(R=R, lo=lo, hi=hi, p_hi=ph, p_lo=pl, no_day=no_day, no_year=min(ny) if R > 1 else max(ny), long_=long_), dict(u=u, n=n, r=r, yr=yr, W=W / z, z=z, zl=np.mean(Q))


def counts(work, years):
    for yy in years:
        w = load(work, [yy]); o = w.o; a = o[:, 3] >= 5; b = a & (o[:, 5] < 6); e = w.base(); t, x, z = w.calls(); u, _, r = tally(t, x, z, wins=()); q = r * 20; mon = np.array([D.date.fromordinal(719163 + v).month for v in u])
        i, j, d, L = couples(t, x, z); trig = len(np.unique(i[(d >= NEAR) & (d < FAR) & inside(np.abs(L), USUAL)]))
        print(yy, '| placed', len(o), '| 5 or more recorders', a.sum(), '| under 6 km from one', b.sum(), '| away from breaks', e.sum(), '| not crowded', len(t), '| days', len(u), 'with calls due', (q > 0).sum(),
              '| calls with another whale 120 to 300 s off', trig, f'| due in 20 s {q.sum():.1f}, fullest day {q.max() / q.sum():.2f}', '| by month', {int(v): float(round(q[mon == v].sum(), 1)) for v in np.unique(mon)}, flush=True)


def chain(src, work, years):
    """three checks of the chain that do not touch the question: chance calls, deafness of a recorder, the archive's own places"""
    for y in years:
        R = recorders(src, y); w = load(work, [y]); o = w.o; keep = (o[:, 3] >= 5) & (o[:, 5] < 6)
        det = arrivals(src, y); m = det.copy(); m[:, 0] += (m[:, 1] + 1) * 97.; m = m[np.argsort(m[:, 0])]; f, _ = place(m, R); q = lambda a: np.bincount(a[a[:, 5] < 6, 3].astype(int), minlength=12)[4:].tolist()
        print(y, 'calls by recorders used (4, 5, ..)', q(o), 'with every recorder moved by its own minutes', q(f))
        S = np.zeros((9, 2)); B = np.r_[0, 1.5, 3, 5, 8, 12, 20, 40, 80, 160]; k = o[keep]
        for r in range(len(R)):
            t = np.sort(w.ta[w.ra == r])
            if len(t) < 2: continue
            d = np.hypot(k[:, 1] - R[r, 0], k[:, 2] - R[r, 1]); p = k[:, 0] + d / C; j = np.clip(np.searchsorted(t, p), 1, len(t) - 1); hit = np.minimum(abs(t[j] - p), abs(t[j - 1] - p)) < .35
            g = p - t[np.clip(np.searchsorted(t, p - .6) - 1, 0, None)]; u = (k[:, 3] - hit >= 5) & (d < 16) & (g > 0) & (g < 160); b = np.digitize(g[u], B) - 1; np.add.at(S, (b, 0), hit[u]); np.add.at(S, (b, 1), 1)
        print('   share of recorders within 16 km that catch a call, by seconds since their last sound', dict(zip([f'{a:g}-{b:g}' for a, b in zip(B, B[1:])], (S[:, 0] / np.maximum(S[:, 1], 1)).round(2).tolist())), flush=True)
        s = gzip.open(os.path.join(src, name(y) + '_all_Group_3D_Localiser_Group_3D_Localiser_Localisations_L_1.xml.gz'), 'rt', errors='replace').read()
        T = np.array([D.datetime.fromisoformat(v.replace('Z', '+00:00')).timestamp() for v in re.findall('<Event>([^<]+)', s)]); P = np.array([(float(a), float(b)) for a, b in re.findall(r'<Coordinate>\s*<Longitude>([^<]+)</Longitude>\s*<Latitude>([^<]+)', s)])
        x, z = (P[:, 0] - 289.6949) * 111.32 * np.cos(np.radians(42.0193)), (P[:, 1] - 42.0193) * 111.2; d = np.hypot(x[:, None] - R[:, 0], z[:, None] - R[:, 1]); i = np.flatnonzero(d.min(1) < 6); q = np.argsort(w.ta); t, r = w.ta[q], w.ra[q].astype(int); first = o[:, 0] + o[:, 5] / C; E = []
        for v in i:
            j = np.arange(np.searchsorted(t, T[v] - 1), np.searchsorted(t, T[v] + 22)); e = t[j] - d[v, r[j]] / C; n = max([len(set(r[j][np.abs(e - g) < .35])) for g in e] or [0]); a = np.argmin(abs(first - T[v])); E.append((abs(first[a] - T[v]), np.hypot(o[a, 1] - x[v], o[a, 2] - z[v]), n, o[a, 3]))
        E = np.array(E); m = (E[:, 0] < 2) & (E[:, 3] >= 5); f = m & (E[:, 1] > 4); c = m & ~f
        print(f'   archive: {len(T)} rows, {len(i)} under 6 km from a recorder, {m.sum()} of them also placed here with 5 or more recorders; middle distance {np.median(E[m, 1]):.2f} km, over 4 km {f.sum()}; recorders that fit the archive place / ours: {E[c, 2].mean():.1f} / {E[c, 3].mean():.1f} where close, {E[f, 2].mean():.1f} / {E[f, 3].mean():.1f} where over 4 km', flush=True)


# ---------------------------------------------------------------- one made-up whale through the whole chain
CAUGHT = np.array([.65, .65, .58, .42, .32, .26, .24, .20])      # share of recorders that catch a call, steps of 4 km, 2012
GAPS = {'every 3.7 s': lambda g: 3.7 + g.normal(0, .2), 'every 8 s': lambda g: 8 + g.normal(0, .6), 'every 12 s': lambda g: 12 + g.normal(0, 1), 'every 16 s': lambda g: 16 + g.normal(0, 1.5),
        'every 24 s': lambda g: 24 + g.normal(0, 3), 'mixed, middle 45 s': lambda g: max(4, 45 * np.exp(g.normal(0, .8)))}
def one_whale(src, runs=3):
    """made-up whales at fixed places, their arrivals laid over a real day whose recorders are moved apart in time"""
    rng = np.random.default_rng(5); R = recorders(src, 2012)[:10]; bg = arrivals(src, 2012); bg = bg[bg[:, 1] < 10]; bd = day(bg[:, 0]); u, cn = np.unique(bd, return_counts=True)
    def spot():
        while True:
            p = np.array([rng.uniform(-10, 14), rng.uniform(0, 16)])
            if np.hypot(*(p - R).T).min() < 5: return p
    def heard(p, t0, end, gap):
        d = np.hypot(*(p - R).T); t = t0; ev = []; rows = []
        while t < end:
            for _ in range(rng.integers(5, 40)): ev.append(t); t += gap(rng)
            t += rng.uniform(300, 2400)
        ev = np.array(ev); pr = CAUGHT[np.minimum(d // 4, 7).astype(int)]; loud = 1.2 * rng.normal(size=len(ev))
        for r in range(10):
            h = rng.random(len(ev)) < 1 / (1 + np.exp(-(np.log(pr[r] / (1 - pr[r])) + loud))); rows.append(np.c_[ev[h] + d[r] / C + rng.normal(0, .1, h.sum()), np.full(h.sum(), r), 140 + rng.normal(0, 8, h.sum())])
        return len(ev), np.vstack(rows)
    for whales, names in ((1, list(GAPS)), (2, ['every 24 s', 'mixed, middle 45 s'])):
        for nm in names:
            for quiet, (a, b) in (('quiet day', (500, 3000)), ('noisy day', (4000, 20000))):
                T = np.zeros(8)
                for _ in range(runs * (4 if whales == 2 else 1)):
                    dd = rng.choice(u[(cn > a) & (cn < b)]); z = bg[bd == dd].copy(); z[:, 0] += (z[:, 1] + 1) * 137.; t0 = dd * 86400 + 18600.; P = [spot()]
                    while whales == 2 and len(P) < 2:
                        p = spot()
                        if NEAR + 1 < np.hypot(*(p - P[0])) < FAR - 1: P.append(p)
                    H = [heard(p, t0, t0 + 40000, GAPS[nm]) for p in P]; det = merge(np.vstack([z] + [h[1] for h in H])); o, serve = place(det, R); w = World(np.c_[o, np.full(len(o), 1e9)], *det[:, :2].T, serve); g = w.base(); k = g & (w.crowd() <= 2)
                    off = np.min([np.hypot(o[:, 1] - p[0], o[:, 2] - p[1]) for p in P], 0) > 4; T[:4] += sum(h[0] for h in H), g.sum(), k.sum(), (k & off).sum()
                    for q, c in ((4, 99), (6, 2)):
                        _, n, r = tally(*w.calls(c)); T[q] += n[:, 0].sum(); M = [tally(*w.moved(rng).calls(c)) for _ in range(20)]; T[q + 1] += r.sum() * 20 * (np.mean([ratio(f[1][:, 0], f[2], WIN) for f in M]) if whales == 2 else 1)
                print(f'{whales} whale(s) {nm:20s}{quiet:10s} calls {T[0]:.0f} placed {T[1]:.0f} kept {T[2]:.0f}, of these over 4 km off {T[3]:.0f} | couples 5 to 15 km, 10 to 30 s: without the crowding rule {T[4]:.0f} (due {T[5]:.1f}), with it {T[6]:.0f} (due {T[7]:.1f})', flush=True)


# ---------------------------------------------------------------- made-up seasons
def more(w, k, t):
    """copies of the calls k, now called at times t"""
    n = len(w.o); o = w.o[k].copy(); o[:, 0] = t; at = np.flatnonzero(w.ca >= 0); at = at[np.argsort(w.ca[at], kind='stable')]; c = w.ca[at]; a = np.searchsorted(c, k); e = np.searchsorted(c, k, 'right')
    ix = np.concatenate([at[p:q] for p, q in zip(a, e)]) if len(k) else np.zeros(0, int); new = np.repeat(np.arange(len(k)), e - a)
    return World(np.vstack([w.o, o]), np.r_[w.ta, w.ta[ix] + (t - w.o[k, 0])[new]], np.r_[w.ra, w.ra[ix]], np.r_[w.ca, n + new], np.r_[w.s, w.s[k]])
def later(w, k, by):
    m = np.zeros(len(w.o)); m[k] = by; o = w.o.copy(); o[:, 0] += m; return World(o, w.ta + np.where(w.ca >= 0, m[w.ca], 0), w.ra, w.ca, w.s)
def fewer(w, keep):
    """calls that were never made: they and their arrivals go"""
    new = np.cumsum(keep) - 1; a = (w.ca < 0) | keep[w.ca]; return World(w.o[keep], w.ta[a], w.ra[a], np.where(w.ca[a] >= 0, new[w.ca[a]], -1), np.unique(w.s[keep], return_inverse=True)[1])
def plant(kind, w, rng):
    v = float(kind.split()[-1]) if kind[-1].isdigit() else 0; o = w.o; t = o[:, 0]
    if kind.startswith('bad places'):                      # a share of the calls is put 5 to 15 km from its whale, but stays with its source
        o = o.copy(); h = rng.random(len(o)) < v / 100; a, r = rng.uniform(0, 2 * np.pi, h.sum()), rng.uniform(5, 15, h.sum()); o[h, 1] += r * np.cos(a); o[h, 2] += r * np.sin(a); return World(o, w.ta, w.ra, w.ca)
    if kind.startswith('shared spells'):                   # half of all calls outside shared spells of some minutes are never made
        T0 = t.min(); e = T0 + np.cumsum(rng.exponential(v * 60, int((t.max() - T0) / v / 60 * 1.3) + 50)); return fewer(w, (np.searchsorted(e, t) % 2 == 0) | (rng.random(len(t)) < .5))
    i, j, d, L = couples(*o[:, :3].T); q = (d >= NEAR) & (d < FAR)
    if 'answers' in kind:                                  # so many of 100 heard calls get one extra call from another whale, heard calling within 5 minutes
        z = LONG if kind[0] == 's' else WIN; h = np.flatnonzero(q & (np.abs(L) < 300)); h = h[np.argsort(rng.random(len(h)))]; h = h[np.unique(i[h], return_index=True)[1]]
        h = h[rng.random(len(h)) < v / 100]; return more(w, j[h], t[i[h]] + d[h] / C + rng.uniform(*z, len(h)))
    if kind.startswith('waits'):                           # the listener's call in the window comes 20 to 90 s later
        h = np.unique(j[q & inside(L, WIN)]); h = h[rng.random(len(h)) < 1 - v]; return later(w, h, rng.uniform(20, 90, len(h)))
    return w
KINDS = ['no link', 'bad places 5', 'bad places 10', 'bad places 20', 'shared spells 1', 'shared spells 3', 'shared spells 10', 'answers 3', 'answers 5', 'answers 10', 'answers 20', 'slow answers 10', 'waits 0.7', 'waits 0.5', 'waits 0.3']
def made_up(work, runs, seed, years, worlds=49):
    w = load(work, years); keep = []
    for k in KINDS:
        rng = np.random.default_rng([seed, KINDS.index(k)]); V = {}; Rs = []; Ls = []; Zs = []
        for _ in range(runs * (4 if k == KINDS[0] else 1)):
            q = w.moved(rng); o = np.argsort(q.o[:, 0]); back = np.empty(len(o), int); back[o] = np.arange(len(o)); q = World(q.o[o], q.ta, q.ra, np.where(q.ca >= 0, back[q.ca], -1), q.s[o])
            q = plant(k, q, rng); o = np.argsort(q.o[:, 0]); back = np.empty(len(o), int); back[o] = np.arange(len(o)); q = World(q.o[o], q.ta, q.ra, np.where(q.ca >= 0, back[q.ca], -1))     # sources are read anew, as in the real table
            v, e = run(q, rng, worlds, 500); z = decide(**v); V[z] = V.get(z, 0) + 1; keep.append([KINDS.index(k), *v.values()]); Rs.append(v['R']); Ls.append(v['long_']); Zs.append(e['z'])
        print(f'{k:20s}', {z: V.get(z, 0) for z in ('sooner', 'later', 'no change that matters', 'undecided')}, 'ratio mean %.2f (%.2f to %.2f)' % (np.mean(Rs), *np.percentile(Rs, [5, 95])), '30 to 90 s %.2f' % np.mean(Ls), 'divided by %.2f' % np.mean(Zs), flush=True); np.save(os.path.join(work, 'trials.npy'), np.array(keep))


# ---------------------------------------------------------------- score
def month(t): return np.array([D.date.fromordinal(719163 + int(q)).month for q in day(t)])
def steady(t, x, y):
    """another call within 2 km in the hour before or after"""
    n = np.zeros(len(t), int); g = 1
    while g < len(t):
        h = np.flatnonzero(t[g:] - t[:-g] < 3600)
        if not len(h): break
        c = h[np.hypot(x[h + g] - x[h], y[h + g] - y[h]) < 2]; np.add.at(n, c, 1); np.add.at(n, c + g, 1); g += 1
    return n > 0
def ends(t, x, y, which):
    """couples whose first call opens (which = -1) or whose second call closes (1) a spell: nothing within 3 km in the 330 s before, or after.
    Both kinds are read 10 to 90 s after the arrival of the earlier call"""
    i, j, d, L = couples(t, x, y); own = d < 3; edge = np.ones(len(t), bool); edge[i[own & ((L < 0) if which < 0 else (L > 0))]] = False
    q = (d >= NEAR) & (d < FAR) & (edge[i] if which < 0 else edge[j]); return i[q], j[q], d[q], L[q]
def score(work, years, worlds=999, small=200):
    rng = np.random.default_rng(20261225); w = load(work, years); v, e = run(w, rng, worlds, 2000); t, x, y = w.calls(); r = e['r']; n = e['n'][:, 0]
    print('years', *years, '| calls', len(t), '| days', len(e['u']), 'with calls due', (r > 0).sum(), '| weeks', len(np.unique((e['u'][r > 0] + 3) // 7)))
    print('MAIN seen %d due %.1f (before the division by %.3f: %.1f)' % (n.sum(), r.sum() * 20, e['z'], r.sum() * 20 / e['z'])); print({k: round(float(q), 3) for k, q in v.items()})
    print('worlds without a link: 95%% of ratios %.2f to %.2f' % tuple(np.percentile(e['W'], [2.5, 97.5]))); print('VERDICT', decide(**v))
    for q in np.unique(e['yr']): m = e['yr'] == q; print('  ', q, 'seen %d due %.1f ratio %.2f' % (n[m].sum(), r[m].sum() * 20, ratio(n[m], r[m], WIN)))
    dv = n - r * 20; o = np.argsort(-np.abs(dv))[:5]; print('   five days furthest from what was due (seen, due):', [(str(D.date.fromordinal(719163 + int(e['u'][q]))), int(n[q]), round(float(r[q] * 20), 1)) for q in o]); print('   days above', (dv > 0).sum(), 'below', (dv < 0).sum(), flush=True)
    M = [w.moved(rng) for _ in range(small)]; N = {}
    def null(c):
        if c not in N: N[c] = [m.calls(c) for m in M]
        return N[c]
    def row(nm, lo=NEAR, hi=FAR, win=WIN, crowded=2, cut=None, end=0):
        def f(a):
            if cut is not None: k = cut(*a); a = tuple(q[k] for q in a)
            if len(a[0]) < 2: return np.zeros(1, int), np.zeros((1, 1)), np.zeros(1)
            return tally(*a, lo, hi, (win,), ends(*a, end) if end else None)
        u, n, r = f(w.calls(crowded)); z = np.nanmean([ratio(b[1][:, 0], b[2], win) if b[2].sum() > 0 else np.nan for b in map(f, null(crowded))]); r = r * z; n = n[:, 0]
        if r.sum() <= 0: print(f'{nm:50s} nothing due'); return
        a, b = spread(u, n, r, win, rng); print(f'{nm:50s} seen {n.sum():5.0f}  due {r.sum() * (win[1] - win[0]):7.1f}  ratio {ratio(n, r, win):.2f} ({a:.2f} to {b:.2f})', flush=True)
    for q in ((10, 15), (15, 20), (20, 30), (30, 45), (45, 60), (60, 90), (30, 90), (90, 120)): row(f'{q[0]} to {q[1]} s after arrival', win=q)
    for lo, hi in ((0, 2), (2, 5), (5, 7.5), (7.5, 10), (10, 15), (15, 30)): row(f'{lo} to {hi} km', lo, hi)
    row('up to the end of March', cut=lambda *a: month(a[0]) <= 3); row('April and May', cut=lambda *a: month(a[0]) > 3); row('both places steady', cut=steady)
    for m in (0, 1, 3, 99): row(f'crowded at up to {m} recorders' if m < 99 else 'no crowding rule', crowded=m)
    row('no crowding rule, sound still on its way', win=(-3., 0.), crowded=99); row('no crowding rule, 0 to 10 s', win=(0., 10.), crowded=99)
    row('first call opens a spell, 10 to 90 s after', win=(10., 90.), end=-1); row('mirror: second call closes a spell', win=(10., 90.), end=1)


if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]
    if c == 'fetch': fetch(a[0])
    elif c == 'build': build(a[0], a[1], a[2:])
    elif c == 'counts': counts(a[0], a[1:])
    elif c == 'chain': chain(a[0], a[1], a[2:])
    elif c == 'one-whale': one_whale(a[0])
    elif c == 'made-up': made_up(a[0], int(a[1]), int(a[2]), a[3:])
    elif c == 'score': score(a[0], a[1:])

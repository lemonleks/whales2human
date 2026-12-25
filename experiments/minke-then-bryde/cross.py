"""Off Kauai placed calls of Bryde's whales almost vanish after another Bryde's whale's call arrives (T-2751).
Part 1: do they also vanish after a MINKE whale's call arrives?   Part 2: in minke whales, does the quiet follow the
moment the call reaches the other WHALE, or the moment it reaches the RECORDERS?

usage (Python 3.11+, numpy):
  python3 -I cross.py counts  BRYDES_CSV BOINGS_CSV                       # supply only, never a real count after an arrival
  python3 -I cross.py made-up BRYDES_CSV BOINGS_CSV PART RUNS SEED [CASE ...]
  python3 -I cross.py score   BRYDES_CSV BOINGS_CSV                       # the one score
"""
import csv, hashlib, sys
from datetime import datetime, timezone
import numpy as np

SHA_B = "b9b2b29bb8954b8be2e4ff8b182e9e65e684127d02fdd2824f6a90c9be906845"
SHA_M = "4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9"
# ---- taken over from T-2751 (bryde.py) without change
C, WIN, BASE, EDGE, KM = 1.5, (10, 30), (120, 300), 320, (10, 45)
LIMIT, SMALL, PMAX, SLACK, MOVE = .80, .68, .02, .20, 900
WORLDS, BOOT = 999, 2000
# ---- new here
LEAD = 20                    # s, part 2: the call reaches the recorders this much before it reaches the whale
BIG = 1e10
# 47 recorders, read roughly off the published map (Helble et al. 2024, figure 3): four lines of ten, seven further south; km
GRID = np.array([(a, b) for a in (-8.5, -3.5, 2, 6.5) for b in np.linspace(25, -26, 10)]
                + [(-3, -31), (0, -30), (2, -33), (8, -32), (-1, -36), (3, -38), (4, -48)], float)


def load(path, sha):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit("input differs from the pinned table")
    r = list(csv.DictReader(raw.decode().splitlines()))
    t = np.array([datetime.fromisoformat(q["time_utc"][:19]).replace(tzinfo=timezone.utc).timestamp() for q in r])
    x = (np.array([float(q["lon"]) for q in r]) + 159.95) * 102.75
    y = (np.array([float(q["lat"]) for q in r]) - 22.55) * 110.75
    d = np.diff(t)
    cut = np.flatnonzero((d < 0) | (d > 2400)) + 1            # rows are kept track by track; 40 minutes is the authors' limit
    return [(t[q], x[q], y[q]) for q in np.split(np.arange(len(t)), cut)]


class Flat:
    """tracks of one species as long arrays"""
    def __init__(s, tr):
        s.tr = tr
        s.n = np.array([len(q[0]) for q in tr])
        s.id = np.repeat(np.arange(len(tr)), s.n)
        s.t, s.x, s.y = (np.concatenate([q[k] for q in tr]) for k in range(3))
        s.a = np.r_[0, np.cumsum(s.n)[:-1]]


class Now:
    """one state of the world: times (moved or not) and which calls are in the table"""
    def __init__(s, f, shift=None, keep=None, t=None):
        s.f = f
        s.t = (f.t if t is None else t) + (0 if shift is None else shift[f.id])
        s.keep = np.ones(len(s.t), bool) if keep is None else keep
        s.keep[f.a] = s.keep[f.a + f.n - 1] = True            # ends stay, so that the span of a track is the same
        s.S = np.sort((f.id * BIG + s.t)[s.keep])
        s.first, s.last = s.t[f.a], s.t[f.a + f.n - 1]

    def F(s, i, z):
        return np.searchsorted(s.S, i * BIG + z, side="left")


def pairs(L, N, same, recorders=False, need=8, spare=2 * MOVE + 60, km=None):
    """Every call of a neighbour with every listener whose track overlaps it: listener, neighbour, call, distance to the
    listener's place on the straight line between its calls. Tracks up to half an hour apart are kept for the made-up worlds,
    in which both are moved; distances stay as they are in the real table."""
    st, en = N.t[N.a], N.t[N.a + N.n - 1]
    I, J, K, D, E = [], [], [], [], []
    for i, (ta, xa, ya) in enumerate(L.tr):
        for j in np.flatnonzero((st < ta[-1] + spare) & (en > ta[0] - spare)):
            if same and i == j:
                continue
            tb, xb, yb = N.tr[j]
            q = np.flatnonzero((tb > ta[0] - spare) & (tb < ta[-1] + spare))
            X, Y = np.interp(tb[q], ta, xa), np.interp(tb[q], ta, ya)
            d = np.hypot(X - xb[q], Y - yb[q])
            if km:
                m = (d >= km[0]) & (d < km[1])
                q, d, X, Y = q[m], d[m], X[m], Y[m]
            if not len(q):
                continue
            I.append(np.full(len(q), i)); J.append(np.full(len(q), j)); K.append(N.a[j] + q); D.append(d)
            if recorders:
                own = np.hypot(X[:, None] - GRID[:, 0], Y[:, None] - GRID[:, 1])
                oth = np.hypot(xb[q, None] - GRID[:, 0], yb[q, None] - GRID[:, 1])
                E.append(np.clip(-np.partition(own - oth, need - 1, axis=1)[:, need - 1], -d, d))
    out = [np.concatenate(z) for z in (I, J, K, D)]
    return (*out, np.concatenate(E)) if recorders else tuple(out)


def rows(P, l, n, km=KM, win=WIN, base=BASE, speed=C, fast=False, lead=None):
    """One row per call of a neighbour that reaches a slow listener.
    0 seen, 1 due, 2 day, 3 pair, 4 distance, 5 6 seen and due while neither has heard the other, 7 listener,
    8 9 seen and due in the first 10 s after arrival, 10 seen 10-30 s after the RECORDERS' moment, 11 lead in s"""
    I, J, K, D = P[:4]
    ok = n.keep[K] & (D >= km[0]) & (D < km[1])
    if lead is not None:
        ok &= (D - P[4]) / C >= lead
    I, J, K, D = I[ok], J[ok], K[ok], D[ok]
    t = n.t[K]
    r = t + D / C
    f, g = (lambda z: l.F(I, z)), (lambda z: n.F(J, z))
    k = (r - EDGE >= l.first[I]) & (r + EDGE <= l.last[I]) & (f(r + EDGE) - f(r - EDGE) < 8)
    slow = g(t + EDGE) - g(t - EDGE) < 9
    k &= ~slow if fast else slow
    I, J, D, t, r = I[k], J[k], D[k], t[k], r[k]
    f = lambda z: l.F(I, z)
    a = t + D / speed
    pace = (f(r + base[1]) - f(r + base[0]) + f(r - base[0]) - f(r - base[1])) / (2 * (base[1] - base[0]))
    trip = 2 * D / C
    out = [f(a + win[1]) - f(a + win[0]), pace * (win[1] - win[0]), r // 86400, I * 10000 + J, D,
           f(r) - f(r - trip), pace * trip, I, f(r + 10) - f(r), pace * 10]
    if len(P) > 4:
        e = t + P[4][ok][k] / C
        out += [f(e + win[1]) - f(e + win[0]), r - e]
    return np.stack(out, 1).astype(float)


def ratio(q, o=0, e=1):
    return q[:, o].sum() / max(q[:, e].sum(), 1e-9)


def spread(q, key, rng, o=0, e=1, n=BOOT):
    """95% range from drawing whole units again"""
    u, k = np.unique(key, return_inverse=True)
    a, b = np.bincount(k, q[:, o]), np.bincount(k, q[:, e])
    M = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), n).astype(float)
    return np.percentile((M @ a) / np.maximum(M @ b, 1e-9), [2.5, 97.5])


def groups(l, n):
    """number of the group of overlapping tracks (either species) for every listener track"""
    iv = sorted([(a, b, 0, i) for i, (a, b) in enumerate(zip(l.first, l.last))] + [(a, b, 1, i) for i, (a, b) in enumerate(zip(n.first, n.last))])
    g, end, out = -1, -1, np.zeros(len(l.first), int)
    for a, b, s, i in iv:
        if a > end:
            g += 1
        end = max(end, b)
        if s == 0:
            out[i] = g
    return out


def widest(q, G, rng, o=0, e=1):
    c = [spread(q, k, rng, o, e) for k in (q[:, 2], G[q[:, 7].astype(int)], q[:, 7])]     # day, group, listener
    return max(c, key=lambda z: z[1] - z[0])


def without_top(q, key):
    u, k = np.unique(key, return_inverse=True)
    miss = np.bincount(k, q[:, 1] - q[:, 0])
    return ratio(q[key != u[np.argmax(miss)]])


def shifts(f, rng):
    return rng.integers(-MOVE, MOVE + 1, len(f.n)).astype(float)


def one(P, l, n, rng, worlds=WORLDS):
    """T-2751's rule. l and n: listener's and neighbour's species"""
    q = rows(P, l, n)
    G = groups(l, n)
    r, c = ratio(q), widest(q, G, rng)
    rest = max(without_top(q, q[:, 3]), without_top(q, q[:, 2]))          # without the pair, or the day, that carries most of the lack
    null = np.array([ratio(rows(P, Now(l.f, shifts(l.f, rng), l.keep.copy(), l.t), Now(n.f, shifts(n.f, rng), n.keep.copy(), n.t)))
                     for _ in range(worlds)])
    p = (1 + (null <= r).sum()) / (1 + worlds)
    un, first = ratio(q, 5, 6), ratio(q, 8, 9)
    word = "undecided"
    if r <= LIMIT and c[1] < 1 and p <= PMAX and rest <= .85:
        word = "quiet" if r < un and first >= r - SLACK else "loss of another shape"
    elif first <= .5:
        word = "loss of another shape"                       # a finder that is deaf for a few seconds only
    elif c[0] > SMALL:
        word = "no quiet"
    elif c[0] > OWN:
        word = "not as deep as after their own kind"
    return dict(word=word, r=r, lo=c[0], hi=c[1], p=p, rest=rest, un=un, first=first, q=q, null=null, G=G)


OWN = .40                    # planted quiet as deep as after their own kind gives less than this, see plan


def two(P, l, n, rng):
    """whose clock? arrivals that reach the recorders LEAD s or more before the whale"""
    q = rows(P, l, n, lead=LEAD)
    w, e = ratio(q), ratio(q, 10, 1)
    G, best = groups(l, n), None
    for key in (q[:, 2], G[q[:, 7].astype(int)]):                # day or group of overlapping tracks, whichever is wider
        u, k = np.unique(key, return_inverse=True)
        W, E, D = (np.bincount(k, q[:, c]) for c in (0, 10, 1))
        M = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), BOOT).astype(float)
        c = [np.percentile(z, [2.5, 97.5]) for z in ((M @ W) / (M @ D), (M @ E) / (M @ D), (M @ W - M @ E) / (M @ D))]
        if best is None or c[2][1] - c[2][0] > best[2][1] - best[2][0]:
            best = c
    cw, ce, cd = best
    word = "undecided"
    if cd[1] < 0 and w <= LIMIT:
        word = "whale's clock"
    elif cd[0] > 0 and e <= LIMIT:
        word = "recorders' clock"
    return dict(word=word, w=w, e=e, cw=cw, ce=ce, cd=cd, q=q)


# ---------- made-up worlds. Each starts from the real tracks moved in time, which cuts any link ----------

QUIET = np.array([0, .9, .9, .9, .9, .9, .8, .8, .8, .6, .6, .6, .58, .58, .58, .4, .4, .4])      # share missing, 5 s steps from arrival (T-2751, after.py)
SHAPE = np.array([.3, .65, .8, 1, 1, 1, .9, .85, .55, .45, .35, .25])                            # minke whales, largest = 1 (T-2751, bryde.py)


def couples(P, l, n, back, ahead, km, slow=False):
    """every call of a listener from `back` s before to `ahead` s after a neighbour's CALL: index of the listener's call, row of P, seconds since the call"""
    I, J, K, D = P[:4]
    m = np.flatnonzero(n.keep[K] & (D >= km[0]) & (D < km[1]))
    if slow:
        t = n.t[K[m]]
        m = m[n.F(J[m], t + EDGE) - n.F(J[m], t - EDGE) < 9]
    order = np.argsort(l.f.id * BIG + l.t, kind="stable")
    S = (l.f.id * BIG + l.t)[order]
    t = I[m] * BIG + n.t[K[m]]
    a, b = np.searchsorted(S, t + back), np.searchsorted(S, t + ahead)
    c = b - a
    row = np.repeat(m, c)
    pos = np.repeat(a - np.r_[0, np.cumsum(c)[:-1]], c) + np.arange(c.sum())
    call = order[pos]
    return call, row, l.t[call] - n.t[K[row]]


def hush(P, l, n, rng, shape, share, km, late=False, slow=False, clock="whale", blur=0.):
    """calls due after an arrival never come, or come 15 to 60 s later and, if that is quiet time again, later still"""
    X = 5 * len(shape)
    err = rng.normal(0, blur, 1 << 20)[(P[0] * 7919 + P[1]) % (1 << 20)] if blur else np.zeros(len(P[0]))      # km, one error for each pair
    now, active, moved_ = l, np.ones(len(l.t), bool), np.zeros(len(l.t), bool)
    for _ in range(12 if late else 1):
        call, row, s = couples(P, now, n, -45, X + 45, km, slow)
        lag = s - (err[row] + P[3][row] if clock == "whale" else P[4][row]) / C
        ok = (lag >= 0) & (lag < X)
        stay = np.ones(len(l.t))
        np.multiply.at(stay, call[ok], 1 - share * shape[(lag[ok] // 5).astype(int)])
        hit = active & (rng.random(len(stay)) > stay)
        hit[l.f.a] = hit[l.f.a + l.f.n - 1] = False
        moved_ |= hit
        if not late:
            return Now(l.f, None, l.keep & ~hit, l.t), hit.mean()
        t = np.where(hit, now.t + rng.uniform(15, 60, len(stay)), now.t)
        now, active = Now(l.f, None, l.keep.copy(), np.minimum(t, l.last[l.f.id])), hit
    return now, moved_.mean()


def fault(P, l, n, rng, shape, share, km, reach, need, louder=False, slow=False):
    """The fault sits in each RECORDER: it misses a listener's call by the time since the neighbour's call reached that recorder.
    A call stays in the table if `need` recorders within reach still have it. louder: only recorders nearer to the neighbour are hit."""
    X = 5 * len(shape)
    call, row, s = couples(P, l, n, -45, X + 45, km, slow)
    f, g = l.f, n.f
    own = np.hypot(f.x[:, None] - GRID[:, 0], f.y[:, None] - GRID[:, 1])
    ok = own <= reach
    alone = ok.sum(1)
    for z in np.array_split(np.arange(len(call)), max(1, len(call) // 50000)):
        k = P[2][row[z]]
        oth = np.hypot(g.x[k, None] - GRID[:, 0], g.y[k, None] - GRID[:, 1])
        lag = s[z, None] + (own[call[z]] - oth) / C
        lost = (lag >= 0) & (lag < X)
        lost &= rng.random(len(z))[:, None] < share * shape[np.clip(lag // 5, 0, len(shape) - 1).astype(int)]
        if louder:
            lost &= oth < own[call[z]]
        np.logical_and.at(ok, call[z], ~lost)
    keep = (ok.sum(1) >= need) | (alone < need)
    return Now(f, None, l.keep & keep, l.t), 1 - keep.mean()


def noisy(l, n, rng):
    """spells of 3 to 20 minutes, a third of all time, in which half of everybody's calls are missed, the same spells for both species"""
    lo, hi = min(l.t.min(), n.t.min()) - 5000, max(l.t.max(), n.t.max()) + 5000
    m = int((hi - lo) / 2000)
    a = lo + np.cumsum(rng.uniform(6, 40, m) * 60 + np.r_[0, rng.uniform(3, 20, m - 1) * 60])
    b = rng.uniform(3, 20, m) * 60
    out = []
    for w in (l, n):
        k = np.maximum(np.searchsorted(a, w.t, side="right") - 1, 0)
        hit = (w.t >= a[k]) & (w.t < a[k] + b[k]) & (rng.random(len(w.t)) < .5)
        out.append(Now(w.f, None, w.keep & ~hit, w.t))
    return out


ONE = {"no link": None, "noisy minutes": None,
       "skipped, as deep as own kind": ("hush", 1., False), "late, as deep as own kind": ("hush", 1., True),
       "skipped, 70%": ("hush", .7, False), "skipped, 50%": ("hush", .5, False), "late, 50%": ("hush", .5, True),
       "skipped, 35%": ("hush", .35, False), "skipped, 25%": ("hush", .25, False),
       "every recorder deaf 60 s": ("deaf", 1., 60), "every recorder deaf 30 s": ("deaf", 1., 30)}
TWO = {"no link": None, "whales skip, own clock": ("hush", False, "whale"), "whales late, own clock": ("hush", True, "whale"),
       "whales skip, distances wrong by 5 km": ("hush", False, "whale", 5.),
       "recorders, one shared moment": ("hush", False, "recorders"),
       "recorders, each its own": ("fault", False, 99), "recorders, each its own, reach 30 km": ("fault", False, 30),
       "recorders, only where the other is louder": ("fault", True, 99)}


def show(name, runs, words, v, names):
    v = np.array(v, float)
    print(f"{name}: {runs} runs, {words}; " + ", ".join(f"{a} {v[:, k].mean():.2f}" for k, a in enumerate(names)) + f"; sd of the first {v[:, 0].std():.2f}", flush=True)


def made_up(B, M, part, runs, seed, cases):
    if part == "1":
        P = pairs(B, M, False)
    else:
        P = pairs(M, M, True, recorders=True, km=KM)
    book = ONE if part == "1" else TWO
    for name in cases or book:
        rng = np.random.default_rng([seed, int(part), list(book).index(name)])
        words, v = {}, []
        for _ in range(runs):
            lost, c = 0., book[name]
            if part == "1":
                l, n = Now(B, shifts(B, rng)), Now(M, shifts(M, rng))
                if name == "noisy minutes":
                    l, n = noisy(l, n, rng)
                elif c and c[0] == "hush":
                    l, lost = hush(P, l, n, rng, QUIET, c[1], (3, 45), late=c[2])
                elif c:
                    l, lost = fault(P, l, n, rng, np.ones(c[2] // 5), 1., (0, 60), 25, 6)
                z = one(P, l, n, rng, 199)
                v.append((z["r"], z["lo"], z["hi"], z["p"] <= PMAX, z["un"], z["first"], lost, z["q"][:, 1].sum()))
            else:
                s = shifts(M, rng)
                l = n = Now(M, s)
                if c and c[0] == "hush":
                    l, lost = hush(P, l, n, rng, SHAPE, .45, KM, late=c[1], slow=True, clock=c[2], blur=c[3] if len(c) > 3 else 0.)
                elif c:
                    l, lost = fault(P, l, n, rng, SHAPE, .45, KM, c[2], 8, louder=c[1], slow=True)
                z = two(P, l, l, rng)
                v.append((z["w"], z["e"], z["cd"][0], z["cd"][1], ratio(rows(P, l, l)), lost, z["q"][:, 1].sum()))
            words[z["word"]] = words.get(z["word"], 0) + 1
        show(f"part {part}, {name}", runs, words, v, ("ratio", "low", "high", "p<=.02", "neither heard", "first 10 s", "calls lost", "due") if part == "1"
             else ("whale's window", "recorders' window", "difference low", "high", "all arrivals", "calls lost", "due"))


def supply(name, q, G):
    eff = lambda w: w.sum() ** 2 / (w ** 2).sum()
    def g(k):
        w = np.bincount(np.unique(k, return_inverse=True)[1], q[:, 1])
        return f"{len(w)} (worth {eff(w):.0f} equal, fullest {w.max() / w.sum():.2f})"
    print(f"{name}: arrivals {len(q)}, due in 20 s {q[:, 1].sum():.1f}, days {g(q[:, 2])}, groups {g(G[q[:, 7].astype(int)])}, listeners {g(q[:, 7])}, pairs {g(q[:, 3])}, mean distance {q[:, 4].mean():.1f} km")


def counts(B, M):
    b, m = Now(B), Now(M)
    print(f"calls {len(B.t)} and {len(M.t)}, tracks {len(B.n)} and {len(M.n)}")
    P, R = pairs(B, M, False), pairs(M, B, False)
    G, H = groups(b, m), groups(m, b)
    I, J, K, D = P
    a = (D >= KM[0]) & (D < KM[1]) & (M.t[K] + D / C >= b.first[I]) & (M.t[K] + D / C <= b.last[I]) & (M.t[K] >= m.first[J])
    r = (M.t[K] + D / C)[a]
    e = (r - EDGE >= b.first[I[a]]) & (r + EDGE <= b.last[I[a]])
    print(f"minke calls that reach a Bryde's track at 10-45 km: {a.sum()}, too near its ends {np.sum(~e)}")
    for km in ((3, 10), KM, (10, 20), (20, 30), (30, 45), (45, 80)):
        supply(f"Bryde's listener, slow minke, {km[0]}-{km[1]} km", rows(P, b, m, km), G)
    supply("Bryde's listener, fast minke, 10-45 km", rows(P, b, m, fast=True), G)
    supply("slow minke listener, Bryde's caller, 10-45 km", rows(R, m, b), H)
    q = rows(P, b, m)
    print("calls due by day:", "; ".join(f"{datetime.fromtimestamp(d * 86400, timezone.utc).date()} {q[q[:, 2] == d, 1].sum():.1f}" for d in np.unique(q[:, 2])))
    Q = pairs(M, M, True, recorders=True, km=KM)
    for lead in (0, 10, 20, 30):
        supply(f"part 2, minke and minke, recorders at least {lead} s earlier", rows(Q, m, m, lead=lead), groups(m, m))
    Q = pairs(B, B, True, recorders=True, need=6, km=KM)
    q = rows(Q, b, b)
    print(f"Bryde's and Bryde's: due {q[:, 1].sum():.1f}; due between the recorders' moment and the whale's, {np.sum(q[:, 1] / 20 * q[:, 11]):.1f}")


def f(z, o=0, e=1):
    return f"{z[:, o].sum():.0f} / {z[:, e].sum():.1f} = {ratio(z, o, e):.2f}"


def wide(z, G, rng, o=0, e=1):
    if not len(z):
        return "no such arrivals"
    c = widest(z, G, rng, o, e)
    return f"{f(z, o, e)} ({c[0]:.2f} to {c[1]:.2f})"


def tell(name, P, l, n, rng):
    v = one(P, l, n, rng)
    q, G = v["q"], v["G"]
    print(f"{name}\nVERDICT: {v['word']}")
    print(f"  10 to 30 s after arrival, 10-45 km: {f(q)}, range {v['lo']:.2f} to {v['hi']:.2f}; arrivals {len(q)}, days {len(np.unique(q[:, 2]))}, listeners {len(np.unique(q[:, 7]))}")
    print(f"  worlds with the link cut that are as low: p = {v['p']:.3f}; their middle {np.median(v['null']):.2f}, 2.5% {np.percentile(v['null'], 2.5):.2f}, 97.5% {np.percentile(v['null'], 97.5):.2f}")
    print(f"  without the pair or the day that carries most of the lack: {v['rest']:.2f}")
    print(f"  neither whale has heard the other: {wide(q, G, rng, 5, 6)}\n  first 10 s after arrival: {wide(q, G, rng, 8, 9)}")
    print("  planned rows that do not decide")
    for km in ((3, 10), (10, 20), (20, 30), (30, 45), (45, 80)):
        print(f"    {km[0]}-{km[1]} km: {wide(rows(P, l, n, km), G, rng)}")
    print(f"    fast neighbours, 10-45 km: {wide(rows(P, l, n, fast=True), G, rng)}")
    print(f"    usual level from the whole 300 s either side: {wide(rows(P, l, n, base=(0, 300)), G, rng)}")
    print("    10 s steps from arrival:", ", ".join(f"{a}: {ratio(rows(P, l, n, win=(a, a + 10))):.2f}" for a in range(-60, 120, 10)))
    print("    every day (seen / due):", "; ".join(f"{datetime.fromtimestamp(d * 86400, timezone.utc).date()} {q[q[:, 2] == d, 0].sum():.0f}/{q[q[:, 2] == d, 1].sum():.1f}" for d in np.unique(q[:, 2])))
    return q


def score(B, M):
    rng = np.random.default_rng(20261225)
    b, m = Now(B), Now(M)
    q = tell("PART 1. Bryde's whales after a minke whale's call", pairs(B, M, False), b, m, rng)
    tell("\nTHE REVERSE. slow minke whales after a Bryde's whale's call (does not decide)", pairs(M, B, False), m, b, rng)
    O = rows(pairs(B, B, True), b, b)
    own = np.isin(O[:, 7], np.unique(q[:, 7]))
    print(f"\nthe same Bryde's listeners after a call of their OWN kind: {f(O[own])}; all listeners, as in T-2751: {f(O)}")
    Q = pairs(M, M, True, recorders=True, km=KM)
    v = two(Q, m, m, rng)
    print(f"\nPART 2. minke whales, whose clock? the call reaches the recorders at least {LEAD} s before the whale\nVERDICT: {v['word']}")
    q = v["q"]
    print(f"  10 to 30 s after it reached the WHALE: {f(q)} ({v['cw'][0]:.2f} to {v['cw'][1]:.2f})")
    print(f"  10 to 30 s after it reached the RECORDERS: {f(q, 10, 1)} ({v['ce'][0]:.2f} to {v['ce'][1]:.2f})")
    print(f"  difference {v['w'] - v['e']:.2f} ({v['cd'][0]:.2f} to {v['cd'][1]:.2f}), {len(q)} arrivals, {len(np.unique(q[:, 2]))} days")
    print("  planned rows that do not decide: ratio in 10 s steps from the arrival at the whale, by how much earlier the recorders have it")
    for a, z in ((0, 5), (5, 10), (10, 15), (15, 20), (20, 25), (25, 60)):
        S = [rows(Q, m, m, win=(s, s + 10)) for s in range(-50, 60, 10)]
        k = (S[0][:, 11] >= a) & (S[0][:, 11] < z)
        print(f"    {a}-{z} s earlier, due {S[0][k, 1].sum() * 2:.0f}:", ", ".join(f"{s}: {ratio(x[k]):.2f}" for s, x in zip(range(-50, 60, 10), S)))
    for name, G2 in (("recorders moved 5 km east", GRID + [5, 0]), ("5 km north", GRID + [0, 5]), ("only the 40 northern ones", GRID[:40])):
        old = GRID.copy()
        globals()["GRID"] = G2
        z = two(pairs(M, M, True, recorders=True, km=KM), m, m, rng)
        globals()["GRID"] = old
        print(f"    {name}: whale {z['w']:.2f}, recorders {z['e']:.2f}, due {z['q'][:, 1].sum():.0f}, {z['word']}")


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 4:
        sys.exit(__doc__)
    B, M = Flat(load(a[2], SHA_B)), Flat(load(a[3], SHA_M))
    if a[1] == "counts":
        counts(B, M)
    elif a[1] == "made-up":
        made_up(B, M, a[4], int(a[5]), int(a[6]), a[7:])
    elif a[1] == "score":
        score(B, M)

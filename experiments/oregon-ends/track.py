"""Trains of one UTC day linked into tracks: steady clicks from one delay, followed in 30 s steps. plan.md gives every rule.

    python3 track.py FOLDER DATE [DATE ...]        list the tracks of a day"""
import glob, os, sys
from datetime import datetime, timezone
import numba
import numpy as np
from scipy import ndimage

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "oregon-pair"))
import pair

pair.MOST = 8000

WINDOW, STEP, LEAST = 60.0, 30.0, 8
SAME, PACE, GAP = 0.03, 0.35, 360.0           # ms: beams of one window closer than this are one; log pace; s without clicks that closes a track
NEAR, DRIFT, FAR = 0.03, 0.0005, 0.12         # ms, ms/s, ms: how far a track may move between two beams
LONG, HALF = 480.0, 150.0                     # s: shortest track; half of a window laid over the join of two files
EDGE, AFTER, TURN = 60.0, 600.0, 0.06         # s from a gap to a beginning, s from an end to a gap or to a new track within TURN ms
EVEN = 0.10                                   # share: a track less even than this is no whale
FLOOR = 15.0                                  # dB over the running middle of the envelope: the same floor for clicks in every file
PARTS = [p + r for p in (0.0, 0.367, 0.55) for r in (-2.76, 0.0, 2.76)]     # ms, where the line of one file can sit
REACH = -0.55, 0.98                           # ms, delays a whale can have


def slots(folder, date):
    out = []
    for p in sorted(glob.glob(f"{folder}/{date}T*.npz")):
        z = np.load(p)
        if int(z["short"]):
            continue
        z = {k: z[k] for k in z.files}
        a = datetime.strptime(os.path.basename(p)[:15], "%Y-%m-%dT%H%M").replace(tzinfo=timezone.utc).timestamp() + float(z["late"])
        out.append((a, a + float(z["seconds"]), z))
    return out


def clocks(S):
    """The shift of the two recordings (ms) as one slowly bending line for the day. Between files it can step by whole multiples of 10 ms, on the
    days of 2023 of 1 ms (the archive rounds the beginning of a file). The line of a single file can sit on a wrong part of the ping, +0.37 or
    +0.55 ms off, or one repeat of 2.76 ms. That would move all whales at once. So only the multiple is taken from the file itself.
    Returns a line for each file, None where the file fits neither, and the number of files that sat on a wrong part.
    The unit is 10 ms, and 1 ms if that fits more than a tenth of the files more"""
    has = [len(z["fit"]) == 2 and np.isfinite(z["fit"]).all() for *_, z in S]
    if sum(has) < 3:
        return [None] * len(S), 0
    x, y = lines(S, has, 10), lines(S, has, 1)
    n = [sum(f is not None for f in q[0]) for q in (x, y)]
    return y if n[1] > n[0] + len(S) / 10 else x


def lines(S, has, unit):
    out, wrong = [None] * len(S), 0
    mid = np.array([(a + b) / 2 for a, b, _ in S])
    slope = np.median([z["fit"][0] for (*_, z), h in zip(S, has) if h])
    r = np.array([np.polyval(z["fit"], m - a) - slope * (m - mid[0]) if h else np.nan for (a, _, z), m, h in zip(S, mid, has)])
    q = r % unit
    d = lambda x, y: (x - y + unit / 2) % unit - unit / 2
    near = lambda x: min(abs(d(x, p)) for p in PARTS)
    # the level that explains most files, counting those on wrong parts of the ping. Among equals the one most files sit on
    level = max(q[np.isfinite(q)], key=lambda v: (sum(near(d(w, v)) < 0.05 for w in q if w == w), (abs(d(q, v)) < 0.05).sum()))
    e = d(q, level)
    main = abs(e) < 0.1
    for k, m in enumerate(mid):
        if not has[k]:
            continue
        by = main & (abs(mid - m) <= 3600)
        l = np.median(e[by]) if by.any() else 0.0
        x = d(e[k], l)
        if near(x) > 0.03:
            continue
        wrong += abs(x) > 0.03
        out[k] = np.array([slope, r[k] - x + slope * (S[k][0] - mid[0])])
    return out, wrong


def usable(S):
    """files with a clock and a click floor below FLOOR. The rest are gaps. Their lines, and counts"""
    fit, wrong = clocks(S)
    high = [len(z["t"]) >= 0.8 * pair.MOST and z["level"].min() > FLOOR for *_, z in S]
    keep = [f is not None and not h for f, h in zip(fit, high)]
    n = dict(files=len(S), no_clock=sum(f is None for f in fit), wrong_part=int(wrong), high_floor=sum(high))
    return [x for x, k in zip(S, keep) if k], [f for f, k in zip(fit, keep) if k], n


def seek(job):
    """whale trains in one stretch of clicks, cut to the time from a to b: arrays of time, delay"""
    t, l, s, d, a, b = job
    if len(t) < 10:
        return []
    T, out = [], []
    for score, p in pair.chains(t - t[0], l, d):
        tt, dd = t[p], d[p]
        k = np.isfinite(d) & (t >= tt[0]) & (t <= tt[-1])
        mine = np.interp(t[k], tt, ndimage.median_filter(dd, 9, mode="nearest"))
        thin = score >= pair.ROUGH and (abs(d[k] - mine) < 0.03).sum() / (tt[-1] - tt[0]) <= pair.THIN
        T.append((score, tt, dd, pair.whale(tt, s[p], thin), abs(np.median(dd) - pair.KNOCK) < 0.05, pair.steady(tt) >= pair.UNEVEN))
    knock = any(h and u and sc >= pair.KNOCKS for sc, _, _, _, h, u in T)
    for sc, tt, dd, w, h, u in T:
        m = (tt >= a) & (tt < b)
        if w and not (h and (u or knock and sc < pair.SURE)) and m.any():
            out.append(np.column_stack([tt[m], dd[m]]))
    return out


def trains(S, fit, pool=None):
    """clicks of whale trains of every file, and of a window over every join of two files: absolute time, delay, number of the train.
    The 75 s on either side of a join are taken from the window over it"""
    P, J = [], []
    for (a, _, z), f in zip(S, fit):
        m = z["level"] >= FLOOR
        t, g = z["t"][m], z["got"][m]
        P.append((t + a, z["level"][m].astype(float), z["spec"][m], np.where(g[:, 1] >= pair.MATCH, g[:, 0] - np.polyval(f, t), np.nan)))
    for q, (a, b, _) in enumerate(S):
        left = q > 0 and a - S[q - 1][1] < 1
        right = q + 1 < len(S) and S[q + 1][0] - b < 1
        J.append((*P[q], a + HALF / 2 * left, b - HALF / 2 * right))
        if right:
            t, l, s, d = (np.concatenate([x[P[q][0] >= b - HALF], y[P[q + 1][0] < b + HALF]]) for x, y in zip(P[q], P[q + 1]))
            o = np.argsort(t, kind="stable")
            J.append((t[o], l[o], s[o], d[o], b - HALF / 2, b + HALF / 2))
    R = [x for r in (pool.imap(seek, J) if pool else map(seek, J)) for x in r]
    c = np.concatenate([np.column_stack([x, np.full(len(x), n)]) for n, x in enumerate(R)]) if R else np.zeros((0, 3))
    return c[np.argsort(c[:, 0])]


def pace(t):
    g = np.diff(t)
    g = g[(g > 0.28) & (g < 1.7)]
    return np.median(g) if len(g) >= 5 else 0.0


def uneven(t):
    """by how much of the middle interval a click interval differs from the one before (median), dolphins.py of #2560, @abarsegov. A whale gives
    about 3%, a track strung together from clicks at random 17%"""
    g = np.diff(t)
    m = pace(t)
    ok = (g > 0.7 * m) & (g < 1.3 * m)
    j = ok[1:] & ok[:-1]
    return np.median(abs(np.diff(g))[j]) / m if m and j.sum() >= 10 else np.nan


def beams(c):
    """in every window: time, delay, clicks, pace for each delay with enough clicks. Trains nearer than SAME are pooled into the larger one"""
    t, d, k = c[:, 0], c[:, 1], c[:, 2]
    out = []
    for a in np.arange(np.floor(t[0] / STEP) * STEP, t[-1], STEP) if len(t) else []:
        i, j = np.searchsorted(t, [a, a + WINDOW])
        if j - i < LEAST:
            continue
        tt, dd, kk = t[i:j], d[i:j], k[i:j]
        used = []
        for n, m, u in sorted(((kk == u).sum(), np.median(dd[kk == u]), u) for u in np.unique(kk))[::-1]:
            for g in used:
                if abs(g[0] - m) < SAME:
                    g[1].append(u)
                    break
            else:
                used.append([m, [u]])
        for m, us in used:
            q = np.isin(kk, us)
            p = pace(tt[kk == us[0]]) or pace(tt[q])
            if q.sum() >= LEAST and p > 0:
                out.append((a + WINDOW / 2, np.median(dd[q]), q.sum(), p))
    return out


def link(B):
    T, i = [], 0
    while i < len(B):
        j = i
        while j < len(B) and B[j][0] == B[i][0]:
            j += 1
        cand = []
        for a, b in enumerate(B[i:j]):
            for c, w in enumerate(T):
                dt = b[0] - w[-1][0]
                if 0 < dt <= GAP:
                    e = abs(b[1] - np.median([v[1] for v in w[-3:]]))
                    p = np.median([v[3] for v in w[-4:]])
                    if e < min(NEAR + DRIFT * dt, FAR) and abs(np.log(b[3] / p)) < PACE:
                        cand.append((e + dt * 1e-4, a, c))
        ua, uc = set(), set()
        for e, a, c in sorted(cand):
            if a not in ua and c not in uc:
                T[c].append(B[i + a]), ua.add(a), uc.add(c)
        T += [[b] for a, b in enumerate(B[i:j]) if a not in ua]
        i = j
    return [np.array(w) for w in T if w[-1][0] - w[0][0] >= LONG and len(w) >= 8]


def day(folder, date, S=None, pool=None):
    """kept tracks of a day: beginning, end, delay, share of windows with clicks, click times; counts of the others; times of gaps; noise"""
    S, fit, why = usable(S or slots(folder, date))
    if not S:
        return [], why, None, None
    kept = f"{folder}/trains-{date}.npy"
    if os.path.exists(kept):
        c = np.load(kept)
    else:
        c = trains(S, fit, pool)
        np.save(kept, c)
    T = link(beams(c)) if len(c) else []
    b = np.array([S[0][0]] + [y[0] for x, y in zip(S, S[1:]) if y[0] - x[1] > 1])          # sound begins
    e = np.array([x[1] for x, y in zip(S, S[1:]) if y[0] - x[1] > 1] + [S[-1][1]])         # sound ends
    nt = np.concatenate([a + 10 * np.arange(len(z["noise"])) + 5 for a, _, z in S])
    nv = np.concatenate([z["noise"] for *_, z in S])
    why["tracks"], L = len(T), []
    for w in T:
        x, y, m = w[0, 0] - WINDOW / 2, w[-1, 0] + WINDOW / 2, np.median(w[:, 1])
        k = c[(c[:, 0] >= x) & (c[:, 0] <= y)]
        k = k[abs(k[:, 1] - np.interp(k[:, 0], w[:, 0], w[:, 1])) < 0.03][:, 0]
        L.append([k[0], k[-1], m, len(w) * STEP / (y - x - STEP), k, w[0, 1], w[-1, 1], ""])
    for q in L:
        x, y, m = q[:3]
        q[7] = ("begins at a gap" if (x - b[b <= x + 1].max(initial=-1e18)) < EDGE else
                "outside reach" if not REACH[0] <= m <= REACH[1] else
                "knocking" if abs(m - pair.KNOCK) < 0.05 else
                "uneven" if not uneven(q[4]) < EVEN else
                "goes on" if any(0 < v[0] - y <= AFTER and abs(v[5] - q[6]) < TURN for v in L if v is not q) else "")
    for i, p in enumerate(L):                                                      # one whale and its echo: the shorter track goes
        for q in L[:i]:
            lo, hi = max(p[0], q[0]), min(p[1], q[1])
            if hi - lo >= 300 and twin(p[4], q[4], lo, hi) > 0.25:
                s = min(p, q, key=lambda v: v[1] - v[0])
                s[7] = s[7] or "echo"
    for q in L:
        q[7] = q[7] or ("" if allowed(np.array([q[1]]), e, nt, nv)[0] else "ends at a gap or in rising noise")
        why[q[7] or "kept"] = why.get(q[7] or "kept", 0) + 1
    if os.environ.get("ALL"):
        return L, why, e, (nt, nv)
    return [q for q in L if not q[7]], why, e, (nt, nv)


def allowed(y, e, nt, nv):
    """may a hunt end at these moments? Not within 600 s before a gap, not in a gap, not where the noise rises by 3 dB or more"""
    i = np.searchsorted(e, y)
    ok = i < len(e)
    nxt = e[np.minimum(i, len(e) - 1)]
    ok &= nxt - y >= AFTER
    f = lambda a: np.searchsorted(nt, a)
    k = np.stack([f(y - 120 + 5 + 10 * q) for q in range(3)] + [f(y + 60 + 5 + 10 * q) for q in range(3)])
    ok &= (k.min(0) >= 0) & (k.max(0) < len(nt))
    k = np.clip(k, 0, len(nt) - 1)
    ok &= abs(nt[k[3]] - (y + 65)) < 30                                            # there is sound at that moment
    v = nv[k]
    return ok & (np.median(v[3:], 0) - np.median(v[:3], 0) < 3)


@numba.njit(cache=True)
def most(p, q, lim=4.0, tol=0.006, top=3e-3, ds=1.5e-4):
    """largest number of clicks of q that follow p at one lag that may drift by up to 3 ms/s (tracks.py of #2560, @abarsegov)"""
    n, c, best = 0, p.mean(), 0
    L, X = np.empty(len(p) * len(q)), np.empty(len(p) * len(q))
    for i in range(len(p)):
        for j in range(len(q)):
            d = q[j] - p[i]
            if abs(d) < lim:
                L[n], X[n] = d, p[i] - c
                n += 1
    if n < 4:
        return 0
    s = -top
    while s <= top + 1e-9:
        v = np.sort(L[:n] - s * X[:n])
        i = 0
        for j in range(n):
            while v[j] - v[i] > 2 * tol:
                i += 1
            best = max(best, j - i + 1)
        s += ds
    return best


def twin(a, b, lo, hi):
    """middle share of the clicks of the train with fewer clicks that repeat the other at one drifting lag, minute by minute (#2560)"""
    o = []
    for x in np.arange(lo, hi - 59, 60):
        p, q = a[(a >= x) & (a < x + 60)], b[(b >= x - 4) & (b < x + 64)]
        if len(p) > len(q):
            p, q = b[(b >= x) & (b < x + 60)], a[(a >= x - 4) & (a < x + 64)]
        if len(p) >= 15 and len(q) >= 15:
            o.append(most(p, q) / len(p))
    return np.median(o) if len(o) >= 3 else 0.0


if __name__ == "__main__":
    from multiprocessing import Pool
    pool = Pool(int(os.environ.get("JOBS", 4)))
    for d in sys.argv[2:]:
        K, why, e, _ = day(sys.argv[1], d, pool=pool)
        print(d, why)
        if K:
            print("  length (min), 10 25 50 75 90%:", np.percentile([(k[1] - k[0]) / 60 for k in K], [10, 25, 50, 75, 90]).round(), "last clicks in the last 20 s of a file:", sum((k[1] % 300) >= 280 for k in K), "in the first 20 s:", sum((k[1] % 300) < 20 for k in K), "of", len(K))

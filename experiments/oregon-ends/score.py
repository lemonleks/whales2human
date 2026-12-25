"""Do hunts off Oregon end together? See plan.md.

    python3 score.py tracks FOLDER OUT DATE [DATE ...]     kept tracks (OUT.csv), and the forbidden moments of every day (OUT-moments.csv.gz)
    python3 score.py power OUT V [WORLDS]                      dealt hunts only, no real end is compared
    python3 score.py score OUT"""
import csv, gzip, json, os, sys
from multiprocessing import Pool
import numpy as np
import track

NEAR, SHARED, APART = 300.0, 300.0, 0.06
DEALS, DRAWS, BLOCK, FEW = 4000, 4000, 4, 4


def one(a):
    folder, d = a
    S = track.slots(folder, d)
    ends = np.array([q[1] for q in S])
    K, why, e, n = track.day(folder, d, S)
    return d, [[*k[:4], ends[np.searchsorted(ends, k[1] - 0.01)] - k[1]] for k in K], why, e, n


def make(folder, out, dates):
    stay = {r["date"]: r["stay"] for r in csv.DictReader(open(os.environ.get("DATES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "oregon-pair", "dates.csv"))))}
    bad = {}
    with Pool(4) as p, open(out + ".csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "stay", "first", "last", "delay", "filled", "to_file_end"])
        for d, K, why, e, n in p.imap(one, [(folder, d) for d in sorted(dates)]):
            w.writerows([d, stay[d], f"{x:.1f}", f"{y:.1f}", f"{m:.3f}", f"{q:.2f}", f"{r:.0f}"] for x, y, m, q, r in sorted(K))
            if n:
                bad[d + "e"], bad[d + "t"], bad[d + "v"] = e, n[0], n[1].astype("f4")
            print(d, json.dumps({k: int(v) for k, v in why.items()}), flush=True)
    with gzip.open(out + "-moments.csv.gz", "wt", newline="") as f:              # sound ends, and the noise every 10 s from a first moment, dB
        for d in sorted(k[:-1] for k in bad if k[-1] == "e"):
            f.write(f"{d},ends," + " ".join(f"{q:.6f}" for q in bad[d + "e"]) + "\n")
            t, v = bad[d + "t"], bad[d + "v"]
            for k in np.split(np.arange(len(t)), np.flatnonzero(abs(np.diff(t) - 10) > 1e-3) + 1):
                f.write(f"{d},{t[k[0]]:.6f}," + " ".join(str(q) for q in v[k].astype("f4")) + "\n")


def moments(out):
    E, T = {}, {}
    for l in gzip.open(out + "-moments.csv.gz", "rt"):
        d, a, v = l.rstrip("\n").split(",")
        v = np.array(v.split(), float if a == "ends" else "f4")
        if a == "ends":
            E[d] = v
        else:
            T.setdefault(d, []).append((float(a) + 10 * np.arange(len(v)), v))
    return {d: (E[d], *map(np.concatenate, zip(*T[d]))) for d in E}


def load(out, seams=True):
    """list of days: date, stay, first, last, delay, filled, block, what allowed() needs. seams=False: without tracks that end in the last 20 s
    of a file or within 10 s of the place, 75 s before its end, where two windows of trains are joined"""
    z, D = moments(out), {}
    for r in csv.DictReader(open(out + ".csv")):
        D.setdefault((r["date"], r["stay"]), []).append([float(r[k]) for k in ("first", "last", "delay", "filled", "to_file_end")])
    if not seams:
        D = {k: [t for t in v if t[4] >= 20 and abs(t[4] - 75) > 10] for k, v in D.items()}
        D = {k: v for k, v in D.items() if v}
    return [(d, s, *np.array(v).T[:4], blocks(np.array(v)[:, 0]), z[d]) for (d, s), v in sorted(D.items())]


def blocks(x):
    """four hours of UTC. A block of fewer than four tracks joins the one before it, the first the one after it"""
    b = (x % 86400 // (3600 * BLOCK)).astype(int)
    while True:
        u, n = np.unique(b, return_counts=True)
        if len(u) < 2 or n.min() >= FEW:
            return b
        k = n.argmin()
        b[b == u[k]] = u[k - 1] if k else u[1]


def deal(x, y, b, w, n, rng):
    """lengths dealt anew over the beginnings of a block. A deal that would end a hunt at a forbidden moment is mended by swapping
    lengths with random hunts of the block, up to 60 rounds, and what still does not fit is marked"""
    L = np.repeat((y - x)[None], n, 0)
    for u in np.unique(b):
        k = np.flatnonzero(b == u)
        L[:, k] = rng.permuted(L[:, k], axis=1)
    f = lambda q: track.allowed(q.ravel(), *w).reshape(q.shape)
    ok = f(x + L)
    for _ in range(60):
        r, i = np.nonzero(~ok)
        if not len(r):
            break
        r, first = np.unique(r, return_index=True)
        i = i[first]
        same = b[i][:, None] == b[None]
        j = np.where(same, rng.random(same.shape), -1).argmax(1)
        a, c = L[r, i].copy(), L[r, j].copy()
        oi, oj = f(x[i] + c), f(x[j] + a)
        go = oi & (oj | ~ok[r, j])
        g = np.flatnonzero(go)
        L[r[g], i[g]], L[r[g], j[g]] = c[g], a[g]
        ok[r[g], i[g]], ok[r[g], j[g]] = True, oj[g]
    return x + L, ok


def tab(x, y, z, ok=None, near=NEAR, band=None, f=None, least=0.0):
    i, j = np.triu_indices(len(x), 1)
    m = abs(z[i] - z[j]) >= APART
    if band:
        m &= (abs(x[i] - x[j]) >= band[0]) & (abs(x[i] - x[j]) < band[1])
    if least:
        m &= (f[i] >= least) & (f[j] >= least)
    i, j = i[m], j[m]
    a, b = y[..., i], y[..., j]
    p = np.minimum(a, b) - np.maximum(x[i], x[j]) >= SHARED
    if ok is not None:
        p &= ok[..., i] & ok[..., j]
    return p.sum(-1), (p & (abs(a - b) <= near)).sum(-1)


def tables(F, ends=None, deals=DEALS, seed=1, whole=False, **k):
    rng = np.random.default_rng(seed)
    O, D = np.zeros((len(F), 2)), np.zeros((len(F), 2, deals))
    for n, (d, s, x, y, z, f, b, w) in enumerate(F):
        e = y if ends is None else ends[n]
        if len(x) < 2:
            continue
        q, ok = deal(x, e, np.zeros(len(x), int) if whole else b, w, deals, rng)
        O[n], D[n] = tab(x, e, z, f=f, **k), tab(x, q, z, ok, f=f, **k)
    return O, D


def result(O, D, group, draws=DRAWS):
    """excess in 100 pairs, 95% over groups (stays or days), p of the deals, pairs, near, expected, groups with pairs"""
    g = np.array(group)
    u = [q for q in np.unique(g) if O[g == q, 0].sum() > 0]
    if not u:
        return (np.nan,) * 4 + (0, 0, 0.0, 0)
    o, e = np.array([O[g == q].sum(0) for q in u]), np.array([D.mean(2)[g == q].sum(0) for q in u])
    s = lambda v: v[..., 1] / np.maximum(v[..., 0], 1e-9)
    c = np.random.default_rng(0).multinomial(len(u), np.ones(len(u)) / len(u), size=draws).astype(float)
    lo, hi = np.percentile(100 * (s(c @ o) - s(c @ e)), [2.5, 97.5])
    r = s(D.sum(0).T)
    return 100 * (s(o.sum(0)) - s(e.sum(0))), lo, hi, (1 + (r >= s(o.sum(0)) - 1e-12).sum()) / (1 + len(r)), int(o[:, 0].sum()), int(o[:, 1].sum()), o[:, 0].sum() * s(e.sum(0)), len(u)


def text(r):
    return f"{r[0]:+.1f} in 100 ({r[1]:+.1f} to {r[2]:+.1f}), p {r[3]:.4f}, near {r[5]} of {r[4]} pairs, {r[6]:.1f} expected, {r[7]} groups"


def caller(F, ends=None, deals=DEALS, seed=1):
    """score 2: mean log length of the track that ends first in near-end pairs, less the same in dealt hunts. By day: sum and number, real and dealt"""
    rng = np.random.default_rng(seed)
    O, D = np.zeros((len(F), 2)), np.zeros((len(F), 2))
    for n, (d, s, x, y, z, f, b, w) in enumerate(F):
        e = y if ends is None else ends[n]
        if len(x) < 2:
            continue
        i, j = np.triu_indices(len(x), 1)
        m = abs(z[i] - z[j]) >= APART
        i, j = i[m], j[m]
        q, ok = deal(x, e, b, w, deals, rng)
        for A, y2, o in ((O, e[None], np.ones((1, len(x)), bool)), (D, q, ok)):
            p, r = y2[:, i], y2[:, j]
            k = (np.minimum(p, r) - np.maximum(x[i], x[j]) >= SHARED) & (abs(p - r) <= NEAR) & o[:, i] & o[:, j]
            l = np.log(np.where(p <= r, p - x[i], r - x[j]).clip(1))
            A[n] = (l * k).sum() / len(y2), k.sum() / len(y2)
    return O, D


def shorter(O, D, group, draws=DRAWS):
    g = np.array(group)
    u = np.unique(g)
    o, e = np.array([O[g == q].sum(0) for q in u]), np.array([D[g == q].sum(0) for q in u])
    s = lambda v: v[..., 0] / np.maximum(v[..., 1], 1e-9)
    c = np.random.default_rng(0).multinomial(len(u), np.ones(len(u)) / len(u), size=draws).astype(float)
    return s(o.sum(0)) - s(e.sum(0)), *np.percentile(s(c @ o) - s(c @ e), [2.5, 97.5])


def world(a):
    """dealt hunts with a habit put in. follow: a whale still clicking falls silent within three minutes after another one, in this share of
    pairs. cause: this share of pairs is stopped by one event, at any moment of their time together. v: share of joint ends the tracker sees"""
    F, follow, v, seed, cause = a
    rng, E = np.random.default_rng(seed), []
    may = lambda t, w: track.allowed(np.array([t]), *w)[0]
    for d, s, x, y, z, f, b, w in F:
        e = deal(x, y, b, w, 1, rng)[0][0].copy()
        if follow:
            for i in np.argsort(e):
                for j in range(len(x)):
                    if e[j] > e[i] and e[i] - max(x[i], x[j]) >= SHARED and abs(z[i] - z[j]) >= APART and rng.random() < follow * v:
                        t = min(e[j], e[i] + rng.uniform(0, 180))
                        if may(t, w) and t - x[j] >= track.LONG:
                            e[j] = t
        if cause:
            for i, j in zip(*np.triu_indices(len(x), 1)):
                lo, hi = max(x[i], x[j]) + max(SHARED, track.LONG), min(e[i], e[j])
                if hi > lo and abs(z[i] - z[j]) >= APART and rng.random() < cause * v:
                    t, u = rng.uniform(lo, hi) + rng.uniform(0, 180, 2)
                    t, u = min(t, e[i]), min(u, e[j])
                    if may(t, w) and may(u, w):
                        e[i], e[j] = t, u
        E.append(e)
    O, D = tables(F, E, deals=400, seed=seed + 1)
    g = [f[1] for f in F]
    return *result(O, D, g, 400)[:5], *(shorter(*caller(F, E, 100, seed + 2), g, 400) if follow > 0.1 or cause else (np.nan,) * 3)


def power(out, v, n, pairs=((0.0, 0.0), (0.1, 0.0))):
    F = load(out)
    print(f"{sum(len(f[2]) for f in F)} tracks, {len(F)} days, {len({f[1] for f in F})} stays, v {v}")
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        for follow, cause in pairs:
            R = np.array(p.map(world, [(F, follow, v, 7919 * k, cause) for k in range(n)], chunksize=5))
            t = (R[:, 3] <= .05) & (R[:, 1] > 0)
            print(f"follow {follow:.0%}, one cause {cause:.0%}: together {t.mean():.1%}, upper end below {8 * v:.1f} {np.mean(R[:, 2] < 8 * v):.1%}, middle {np.median(R[:, 0]):+.1f}, width {np.median(R[:, 2] - R[:, 1]):.1f}, "
                  f"pairs {np.median(R[:, 4]):.0f}; score 2 below 0 in {(t & (R[:, 7] < 0)).sum() / max(t.sum(), 1):.0%} of those together; worlds {n}", flush=True)


def score(out):
    F = load(out)
    day, stay = [f[0] for f in F], [f[1] for f in F]
    O, D = tables(F)
    print("planned, over stays:", text(result(O, D, stay)))
    print("the same over days:", text(result(O, D, day)))
    for name, g in (("day", day), ("stay", stay)):
        g = np.array(g)
        h = max(set(g), key=lambda q: O[g == q, 0].sum())
        k = g != h
        print(f"without the {name} with most pairs ({h}):", text(result(O[k], D[k], np.array(stay)[k])))
    for name, k in (("ends within 2 minutes", dict(near=120.0)), ("ends within 10 minutes", dict(near=600.0)), ("begun under 3 minutes apart", dict(band=(0, 180))), ("begun 3 to 15 minutes apart", dict(band=(180, 900))),
                    ("begun 15 minutes apart or more", dict(band=(900, 1e9))), ("clicks in 70% of the windows or more", dict(least=0.7)), ("lengths dealt over the whole day", dict(whole=True))):
        print("no vote,", name + ":", text(result(*tables(F, **k), stay)))
    G = load(out, seams=False)
    print("asked for too: without tracks that end at a seam of files or windows:", text(result(*tables(G), [f[1] for f in G])))
    for name, k in (("earlier half of the dates", slice(0, len(F) // 2)), ("later half", slice(len(F) // 2, None))):
        print("no vote,", name + ":", text(result(O[k], D[k], stay[k])))
    G = [(d, s, -y, -x, z, f, b, None) for d, s, x, y, z, f, b, w in F]
    keep, track.allowed = track.allowed, lambda y, *w: np.ones(len(y), bool)
    M = [(d, s, x, y, z, f, b, ()) for d, s, x, y, z, f, b, _ in G]
    print("no vote, beginnings within 5 minutes:", text(result(*tables(M), stay)))
    track.allowed = keep
    print("score 2, log length of the first to end in near pairs, less dealt: %+.2f (%+.2f to %+.2f)" % shorter(*caller(F), stay))
    print("date, stay, pairs, near, expected")
    for d, s, o, e in zip(day, stay, O, D.mean(2)):
        print(f"  {d} {s} {o[0]:.0f} {o[1]:.0f} {o[0] * e[1] / max(e[0], 1e-9):.1f}")


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "tracks":
        make(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif m == "power":
        power(sys.argv[2], float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 2000)
        power(sys.argv[2], float(sys.argv[3]), 200, ((0.05, 0.0), (0.2, 0.0), (0.0, 0.1), (0.0, 0.2)))
    else:
        score(sys.argv[2])

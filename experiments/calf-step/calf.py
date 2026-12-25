"""A humpback mother and her calf, both with a tag: do their single lunges match beyond a common dive?
All times are whole tenths of a second after the start of the mother's tag, so that a gap of exactly 2 s is never left to rounding.

python3 calf.py FOLDER structure          counts only, no lunge of one whale is set against one of the other
python3 calf.py FOLDER trials SETS WORLDS made-up whales in the real dives
python3 calf.py FOLDER score WORLDS       the vote and the published figures (once)
"""
import csv
import glob
import os
import sys
import numpy as np
import scipy.io as sio

MOTHER, CALF = "mn10_139a", "mn10_139b"
SURFACE, DEEP, TOGETHER, LEAST, HIT = 2.0, 5.0, 300, 3, 20  # metres, metres, tenths, lunges, tenths
NEAR, FAR = np.arange(-50, 51, 5), np.arange(-300, 301, 5)  # shifts tried, tenths


def lunges(folder, name):
    m = sio.loadmat(os.path.join(folder, name + "_lunges.mat"), squeeze_me=True)
    return 2 * (np.sort(np.atleast_1d(m["LungeI"]).astype(int)) - 1), float(m["starttime"]) * 86400


def whale(folder, name, zero):
    """Lunge times and dives of one tag. A dive runs from the last sample above 2 m to the next one above 2 m and reaches 5 m."""
    t, start = lunges(folder, name)
    p = np.nan_to_num(np.load(os.path.join(folder, "depth", name + ".npz"))["p"].astype(float))
    on = np.flatnonzero(sio.loadmat(os.path.join(folder, name + "_tagon.mat"), squeeze_me=True)["tagon"])
    move = int(round((start - zero) * 10))
    up = p < SURFACE
    edge = np.flatnonzero(np.diff(up.astype(int)))
    a, b = edge[~up[edge + 1]] + 1, edge[up[edge + 1]] + 1
    b = b[b > a[0]]
    dives = [(2 * i + move, 2 * j + move) for i, j in zip(a, b) if p[i:j].max() >= DEEP and i >= on[0] and j <= on[-1]]
    return dict(t=t + move, dives=np.array(dives), on=(2 * on[0] + move, 2 * on[-1] + move), depth=p[t // 2])


def load(folder):
    zero = lunges(folder, MOTHER)[1]
    x, y = whale(folder, MOTHER, zero), whale(folder, CALF, zero)
    lo, hi = max(x["on"][0], y["on"][0]), min(x["on"][1], y["on"][1])
    for w in (x, y):
        w["dives"] = w["dives"][(w["dives"][:, 0] >= lo) & (w["dives"][:, 1] <= hi)]
        k = (w["t"] >= lo) & (w["t"] <= hi)
        w["t"], w["depth"] = w["t"][k], w["depth"][k]
    gap = np.abs(x["dives"][:, None, 0] - y["dives"][None, :, 0]).astype(float)
    pairs = []
    while gap.min() <= TOGETHER:  # nearest first, each dive once
        i, j = np.unravel_index(gap.argmin(), gap.shape)
        pairs.append((i, j))
        gap[i, :] = gap[:, j] = np.inf
    cut = lambda w, d: w["t"][(w["t"] >= d[0]) & (w["t"] <= d[1])]
    rows = [(cut(x, x["dives"][i]), cut(y, y["dives"][j])) for i, j in sorted(pairs)]
    return x, y, pairs, rows, [r for r in rows if min(len(r[0]), len(r[1])) >= LEAST]


# ---- chance worlds: each returns, for every dive, an array of WORLDS rows of lunge times of one whale
def order(dives, n, rng):
    """The whale's own pauses of that dive in another order. First and last lunge stay."""
    out = []
    for t in dives:
        p = np.diff(t)
        k = np.argsort(rng.random((n, len(p))), 1)
        out.append(np.hstack([np.full((n, 1), t[0]), t[0] + np.cumsum(p[k], 1)]))
    return out


def shape(dives, n, rng):
    """The pattern of another dive of the same whale, one of the ten nearest in number of lunges, stretched between first and last lunge."""
    size, out = np.array([len(t) for t in dives]), []
    for k, t in enumerate(dives):
        near = [q for q in np.argsort(np.abs(size - size[k]) + np.random.default_rng(k).random(len(size)) * .5) if q != k][:10]
        u = np.linspace(0, 1, len(t))
        s = np.array([np.interp(u, np.linspace(0, 1, size[q]), (dives[q] - dives[q][0]) / (dives[q][-1] - dives[q][0])) for q in near])
        out.append(np.rint(t[0] + s[rng.integers(len(s), size=n)] * (t[-1] - t[0])).astype(int))
    return out


def count(A, B, lags):
    """Hits per dive, world and shift: inner lunges of either whale with any lunge of the other within 2.0 s once the calf is moved by the shift."""
    out = []
    for a, b in zip(A, B):
        d = np.abs(a[:, None, :, None].astype(np.int32) - b[:, None, None, :] - lags[None, :, None, None].astype(np.int32)) <= HIT
        out.append(d[:, :, 1:-1, :].any(3).sum(2) + d[:, :, :, 1:-1].any(2).sum(2))
    return np.array(out)  # dive, world, shift


def best(c):
    """T-2749: one shift for all dives, the best of up to 5 s. Hits per dive and world, and the shift."""
    k = c.sum(0).argmax(1)
    return np.take_along_axis(c, k[None, :, None], 2)[:, :, 0], k


def learned(c):
    """One shift of up to 30 s learned on every second dive and used on the others, both ways round."""
    out, ks = np.zeros(c.shape[:2], int), []
    for h in (0, 1):
        k = c[1 - h::2].sum(0).argmax(1)
        out[h::2] = np.take_along_axis(c[h::2], k[None, :, None], 2)[:, :, 0]
        ks.append(k)
    return out, ks


def test(rows, n, rng):
    A, B = [r[0] for r in rows], [r[1] for r in rows]
    size = np.array([len(a) + len(b) - 4 for a, b in rows])
    total, res = size.sum(), {}
    one = lambda X: [x[None] for x in X]
    draw = np.random.default_rng(7).integers(len(size), size=(2000, len(size)))
    c0 = count(one(A), one(B), FAR)
    worlds = {"order": (order(A, n, rng), order(B, n, rng)), "shape": (shape(A, n, rng), shape(B, n, rng))}
    worlds = {k: count(*v, FAR) for k, v in worlds.items()}
    near = np.isin(FAR, NEAR)
    for rule, lags, pick, use in (("best shift up to 5 s", NEAR, best, near), ("learned shift up to 30 s", FAR, learned, near | True)):
        real, k = pick(c0[:, :, use])
        r = dict(total=int(total), real=real.sum() / total, dive=real[:, 0], size=size, shift=[float(lags[int(q)]) / 10 for q in np.ravel(k)])
        for name, w in worlds.items():
            w = pick(w[:, :, use])[0]
            c, q = w.sum(0), w.mean(1)
            m = size[draw].sum(1)
            t = (real[:, 0][draw].sum(1) - q[draw].sum(1)) / (m - q[draw].sum(1))
            r[name] = dict(chance=c.mean() / total, p=(1 + (c >= real.sum()).sum()) / (n + 1), tied=(real.sum() - c.mean()) / (total - c.mean()),
                           low=np.percentile(t, 2.5), high=np.percentile(t, 97.5))
        res[rule] = r
    return res


def verdict(r):
    """The rule of the plan for one way of setting the shift."""
    o, s = r["order"], r["shape"]
    if max(o["p"], s["p"]) <= .01 and min(o["tied"], s["tied"]) >= .10:
        return "YES"
    return "NO" if max(o["high"], s["high"]) < .41 else "UNDECIDED"


# ---- made-up whales
def patterns(folder):
    """Dives of three lunges or more of the humpbacks tagged on other days, as patterns from 0 to 1, by the dive tables of the archive."""
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, "DiveInfo-mn*.csv"))):
        name = os.path.basename(f)[9:18]
        if name in (MOTHER, CALF) or not os.path.exists(os.path.join(folder, name + "_lunges.mat")):
            continue
        t = lunges(folder, name)[0]
        for d in csv.DictReader(open(f)):
            q = t[(t >= 10 * float(d["start_cue"])) & (t <= 10 * float(d["end_cue"]))]
            if len(q) >= LEAST:
                out.setdefault(name, []).append((q - q[0]) / (q[-1] - q[0]))
    return {k: v for k, v in out.items() if len(v) >= 25}


def fill(t, pool, rng):
    n = np.array([len(q) for q in pool])
    q = pool[rng.choice(np.argsort(np.abs(n - len(t)) + rng.random(len(n)))[:8])]
    return np.interp(np.linspace(0, 1, len(t)), np.linspace(0, 1, len(q)), q)


def made(rows, pools, rng, kind, q=0., delay=0.):
    """Real first and last lunge and number of lunges of each whale and dive. All between is made up."""
    pa, pb = (pools[k] for k in rng.choice(sorted(pools), 2, replace=False))
    out = []
    for a, b in rows:
        sa, sb = fill(a, pa, rng), fill(b, pb, rng)
        ta, tb = a[0] + sa * (a[-1] - a[0]), b[0] + sb * (b[-1] - b[0])
        if kind == "pace":  # both speed up and slow down together, up to threefold, by the clock of the dive
            lo, hi = min(a[0], b[0]), max(a[-1], b[-1])
            u = np.linspace(0, 1, 201)
            v = 1 + .5 * np.sin(2 * np.pi * (rng.uniform(.5, 2.5) * u + rng.random()))
            c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)])
            w = lambda t: np.interp((t - lo) / (hi - lo), c / c[-1], u)
            ta, tb = (g[0] + (w(t) - w(t[0])) / (w(t[-1]) - w(t[0])) * (g[-1] - g[0]) for t, g in ((ta, a), (tb, b)))
        if kind == "pause":  # both skip the same 90 s once in the dive, and stop and begin again up to 15 s from its ends, each for itself
            lo, hi = max(a[0], b[0]), min(a[-1], b[-1])
            if hi - lo > 1500:
                x = rng.uniform(lo + 200, hi - 1100)
                ta, tb = (np.where((t > x) & (t < x + 900) & (np.arange(len(t)) % (len(t) - 1) > 0),
                                   np.where(t < x + 450, x - rng.uniform(0, 150, len(t)), x + 900 + rng.uniform(0, 150, len(t))), t) for t in (ta, tb))
        if kind == "tied":
            k = np.flatnonzero(rng.random(len(tb)) < q)
            k = k[(k > 0) & (k < len(tb) - 1)]
            tb[k] = ta[np.abs(ta[None] + delay - tb[k][:, None]).argmin(1)] + delay + rng.normal(0, 10, len(k))
        out.append((np.sort(np.rint(ta).astype(int)), np.sort(np.rint(tb).astype(int))))
    return out


def trials(folder, sets, n):
    rows, pools = load(folder)[4], patterns(folder)
    print(sets, "made-up studies each,", n, "chance worlds; patterns from", {k: len(v) for k, v in pools.items()})
    print("kind, share tied, delay s | by each way of setting the shift: yes, no, undecided; share matched beyond chance (smaller of the two worlds), mean and the middle 95% of the studies")
    for kind, q, delay in (("none", 0, 0), ("pace", 0, 0), ("pause", 0, 0), ("tied", .3, 30), ("tied", .5, 30), ("tied", .7, 30), ("tied", 1, 30), ("tied", .5, 100), ("tied", .7, 100)):
        got = {}
        for s in range(sets):
            rng = np.random.default_rng([s, int(q * 100), delay, len(kind) + ord(kind[-1])])
            for rule, r in test(made(rows, pools, rng, kind, q, delay), n, rng).items():
                got.setdefault(rule, []).append((verdict(r), min(r["order"]["tied"], r["shape"]["tied"])))
        print(kind, q, delay / 10, "|", " | ".join("%s: %.3f %.3f %.3f; %+.3f (%+.3f to %+.3f)" % ((rule,) + tuple(np.mean([v[0] == k for v in g]) for k in ("YES", "NO", "UNDECIDED")) +
              (np.mean([v[1] for v in g]), *np.percentile([v[1] for v in g], [2.5, 97.5]))) for rule, g in got.items()), flush=True)


# ---- the published figures: share of the calf's lunges with one of the mother's within 20 s and within 5 s
def published(x, y, pairs, n, rng):
    a, dives = x["t"], y["dives"]
    own = [y["t"][(y["t"] >= d[0]) & (y["t"] <= d[1])] for d in dives]
    fed = [(d[0], t) for d, t in zip(dives, own) if len(t)]
    calf = np.concatenate([t for _, t in fed])
    paired = {int(y["dives"][j][0]) for _, j in pairs}

    def share(t):
        k = np.clip(np.searchsorted(a, t), 1, len(a) - 1)
        g = np.minimum(np.abs(t - a[k - 1]), np.abs(a[k] - t))
        return np.array([(g <= w).mean() for w in (200, 50)])

    size = np.array([len(t) for _, t in fed])

    def moved():
        while True:
            t = calf + int(rng.uniform(1800, 18000)) * rng.choice([-1, 1])
            if t[0] >= a[0] - 200:  # inside the mother's feeding time
                return t

    def start():
        """Every feeding dive of the calf keeps its start and gets the lunges of another of its feeding dives, one of the ten nearest in number."""
        out = []
        for k, (d, _) in enumerate(fed):
            o = [j for j in np.argsort(np.abs(size - size[k]) + rng.random(len(size)) * .5) if j != k][:10]
            j = o[rng.integers(len(o))]
            out.append(fed[j][1] - fed[j][0] + d)
        return np.concatenate(out)

    real = share(calf)
    print("calf lunges in dives:", len(calf), "in", len(fed), "dives,", sum(int(d) in paired for d, _ in fed), "of them begun within 30 s of a dive of the mother")
    print("within 20 s and within 5 s of a lunge of the mother: real %.3f %.3f" % tuple(real))
    for name, f in (("moved by 3 to 30 minutes", moved), ("only the start of each dive kept", start)):
        w = np.array([share(f()) for _ in range(n)])
        print("  %s: mean %.3f %.3f, middle 95%% %.3f to %.3f and %.3f to %.3f, p %.4f %.4f" % (name, *w.mean(0), *np.percentile(w[:, 0], [2.5, 97.5]), *np.percentile(w[:, 1], [2.5, 97.5]),
              *((1 + (w >= real - 1e-9).sum(0)) / (n + 1))))


def structure(x, y, pairs, rows, used):
    n = lambda w: [int(((w["t"] >= a) & (w["t"] <= b)).sum()) for a, b in w["dives"]]
    na, nb = n(x), n(y)
    print("time with both tags on %.1f h" % ((min(x["on"][1], y["on"][1]) - max(x["on"][0], y["on"][0])) / 36000))
    for name, w, k in (("mother", x, na), ("calf", y, nb)):
        print(name, "lunges", len(w["t"]), "in dives", sum(k), "| dives", len(k), "with a lunge", sum(q > 0 for q in k), "with 3 or more", sum(q >= LEAST for q in k))
    print("common dives", len(pairs), "| both lunge", sum(min(len(a), len(b)) > 0 for a, b in rows), "| both lunge 3 times or more", len(used), [(len(a), len(b)) for a, b in used])
    print("inner lunges", sum(len(a) - 2 for a, b in used), "of the mother,", sum(len(b) - 2 for a, b in used), "of the calf")
    for name, k in (("mother", 0), ("calf", 1)):
        p = np.concatenate([np.diff(r[k]) for r in used]) / 10
        print("own pauses in these dives,", name, "quartiles", np.percentile(p, [25, 50, 75]).round(1))


if __name__ == "__main__":
    folder, what = sys.argv[1], sys.argv[2]
    if what == "trials":
        trials(folder, int(sys.argv[3]), int(sys.argv[4]))
    else:
        x, y, pairs, rows, used = load(folder)
        structure(x, y, pairs, rows, used)
        if what == "score":
            n = int(sys.argv[3])
            for rule, r in test(used, n, np.random.default_rng(20261225)).items():
                print("\n%s: inner lunges %d, real share %.3f, shift s %s" % (rule, r["total"], r["real"], r["shift"]))
                for k in ("order", "shape"):
                    print("  %s: chance %.3f, matched beyond chance %+.3f (%+.3f to %+.3f), p %.4f" % (k, r[k]["chance"], r[k]["tied"], r[k]["low"], r[k]["high"], r[k]["p"]))
                print("  hits by dive", list(zip(r["dive"].tolist(), r["size"].tolist())), "\n ", verdict(r), "THE VOTE" if rule.startswith("learned") else "(second reading, no vote)")
            print()
            published(x, y, pairs, n, np.random.default_rng(20261226))

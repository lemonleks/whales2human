"""Everything here was chosen after the score.   python3 after.py FOLDER [WORLDS] [SETS]"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calf as C

folder, n, sets = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1999, int(sys.argv[3]) if len(sys.argv) > 3 else 400
x, y, pairs, rows, used = C.load(folder)
line = lambda r: "real %.3f | " % r["real"] + " | ".join("%s: chance %.3f, beyond %+.3f (%+.3f to %+.3f), p %.4f" % (k, r[k]["chance"], r[k]["tied"], r[k]["low"], r[k]["high"], r[k]["p"]) for k in ("order", "shape"))


def fixed(rows, lag, hit, n, rng):
    """The planned count with one shift given beforehand and any width of a hit."""
    keep, C.HIT = C.HIT, hit
    A, B, L = [r[0] for r in rows], [r[1] for r in rows], np.array([lag])
    size = np.array([len(a) + len(b) - 4 for a, b in rows])
    real = C.count([a[None] for a in A], [b[None] for b in B], L)[:, 0, 0]
    draw = np.random.default_rng(7).integers(len(size), size=(2000, len(size)))
    out = dict(real=real.sum() / size.sum())
    for k, f in (("order", C.order), ("shape", C.shape)):
        w = C.count(f(A, n, rng), f(B, n, rng), L)[:, :, 0]
        c, q = w.sum(0), w.mean(1)
        t = (real[draw].sum(1) - q[draw].sum(1)) / (size[draw].sum(1) - q[draw].sum(1))
        out[k] = dict(chance=c.mean() / size.sum(), p=(1 + (c >= real.sum()).sum()) / (n + 1), tied=(real.sum() - c.mean()) / (size.sum() - c.mean()), low=np.percentile(t, 2.5), high=np.percentile(t, 97.5))
    C.HIT = keep
    return out


rng = np.random.default_rng(1)
print("1. clocks as they are, or the calf moved by the 4.5 s of the paper; hits of other widths")
for lag in (0, -45):
    for hit in (20, 50, 100):
        print("  shift %.1f s, within %d s | %s" % (lag / 10, hit / 10, line(fixed(used, lag, hit, n, rng))))

print("2. other ways to cut and pair the dives, the vote (learned shift) and the old way")
for title, change in (("surface at 1 m", dict(SURFACE=1.)), ("surface at 3 m", dict(SURFACE=3.)), ("dives begun within 10 s", dict(TOGETHER=100)), ("dives begun within 60 s", dict(TOGETHER=600)),
                      ("two lunges of each are enough", dict(LEAST=2))):
    keep = {k: getattr(C, k) for k in change}
    for k, v in change.items():
        setattr(C, k, v)
    u = C.load(folder)[4]
    for rule, r in C.test(u, n, rng).items():
        print("  %s, %d dives, %d lunges, %s | %s | %s" % (title, len(u), r["total"], rule, line(r), C.verdict(r)))
    for k, v in keep.items():
        setattr(C, k, v)

print("3. without one dive: smallest and largest share beyond chance (smaller of the two worlds)")
for rule in ("best shift up to 5 s", "learned shift up to 30 s"):
    v = [min(r["order"]["tied"], r["shape"]["tied"]) for r in (C.test(used[:k] + used[k + 1:], 499, rng)[rule] for k in range(len(used)))]
    print("  %s: %+.3f to %+.3f" % (rule, min(v), max(v)))

print("4. how often a made-up pair with a given link shows as little as the real one,", sets, "studies, 199 worlds each")
real = {k: min(r["order"]["tied"], r["shape"]["tied"]) for k, r in C.test(used, n, rng).items()}
pools = C.patterns(folder)
for q in (.2, .3, .4, .5):
    got = {}
    for s in range(sets):
        g = np.random.default_rng([99, s, int(q * 100)])
        for k, r in C.test(C.made(used, pools, g, "tied", q, 30), 199, g).items():
            got.setdefault(k, []).append(min(r["order"]["tied"], r["shape"]["tied"]))
    print("  %d%% of the calf's inner lunges tied:" % (100 * q), "; ".join("%s %.3f" % (k, np.mean(np.array(v) <= real[k] + 1e-9)) for k, v in got.items()), flush=True)

print("5. each lunge of the calf in a dive where the mother lunged too: seconds to her nearest lunge (+ the calf is later)")
s = np.concatenate([[(t - a[np.abs(a - t).argmin()]) / 10 for t in b] for a, b in rows if len(a) and len(b)])
print("  %d lunges, the calf later in %d; shares by 5 s from -25 to 25:" % (len(s), (s > 0).sum()), np.histogram(s, np.arange(-25, 26, 5))[0].tolist(), "farther", int((np.abs(s) > 25).sum()))
print("6. the published figures: all lunges of the calf below 10 m", len(y["t"]), "within 20 s and 5 s, calf later in %.3f" % np.mean([t > x["t"][np.abs(x["t"] - t).argmin()] for t in y["t"]]))


print("7. looser links: the planned count with a learned shift and wider hits")
for hit in (20, 50, 100):
    C.HIT = hit
    r = C.test(used, n, rng)["learned shift up to 30 s"]
    print("  within %d s, shifts %s | %s" % (hit / 10, r["shift"], line(r)))
C.HIT = 20

print("8. the calf's inner lunges in the 20 s after a lunge of the mother and in the 20 s before one, against her and its pauses in another order or shape")


def side(A, B):
    d = [b[:, 1:-1, None] - a[:, None, :] for a, b in zip(A, B)]
    return np.array([sum(((q > 0) & (q <= 200)).any(2).sum(1) for q in d), sum(((q < 0) & (q >= -200)).any(2).sum(1) for q in d)])


A, B = [r[0] for r in used], [r[1] for r in used]
real = side([a[None] for a in A], [b[None] for b in B])[:, 0]
for k, f in (("order", C.order), ("shape", C.shape)):
    w = side(f(A, n, rng), f(B, n, rng))
    print("  %s: after %d, chance %.1f, p %.4f | before %d, chance %.1f, p for as few %.4f | of %d" % (k, real[0], w[0].mean(), (1 + (w[0] >= real[0]).sum()) / (n + 1), real[1], w[1].mean(), (1 + (w[1] <= real[1]).sum()) / (n + 1), sum(len(b) - 2 for b in B)))

print("9. how often the vote says yes when the calf follows by 5 s, but loosely,", sets, "studies, 199 worlds each")
for spread in (30, 50):
    for q in (.5, 1.):
        yes, wide = [], []
        for s in range(sets):
            g = np.random.default_rng([98, s, spread, int(q * 100)])
            m = []
            for a, b in C.made(used, pools, g, "none"):
                t = b.astype(float)
                k = np.flatnonzero(g.random(len(t)) < q)
                k = k[(k > 0) & (k < len(t) - 1)]
                t[k] = a[np.abs(a[None] + 50 - t[k][:, None]).argmin(1)] + 50 + g.normal(0, spread, len(k))
                m.append((a, np.sort(np.rint(t).astype(int))))
            yes.append(C.verdict(C.test(m, 199, g)["learned shift up to 30 s"]) == "YES")
            C.HIT = 100
            r = C.test(m, 199, g)["learned shift up to 30 s"]
            C.HIT = 20
            wide.append(max(r["order"]["p"], r["shape"]["p"]) <= .01)
        print("  %d%% of the calf's inner lunges tied, s.d. %d s: yes in %.3f; with hits of 10 s p at most .01 in %.3f" % (100 * q, spread / 10, np.mean(yes), np.mean(wide)), flush=True)

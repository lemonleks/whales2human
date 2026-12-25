"""Reviewer's own count of the planned test. The count (everything but more()) was written from plan.md before reading step.py, recount.py or after.py.
more() came afterwards: checks chosen by the reviewer after seeing the result.
python3 check.py FOLDER [worlds] [more]    FOLDER as for the other programs (FOLDER/depth and the unpacked lunge files). Needs numpy, scipy.
Events: starts and durations of Allen et al. 2024, Table 1, one day earlier, as the plan says."""
import datetime, glob, os, sys
import numpy as np
from scipy.io import loadmat

F = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 999
E = """A 1 2018-03-05T17:55 23 bb180304-45 bb180305-42b
B 2 2019-02-24T16:46 61 bb190224-48 bb190224-52
C 3 2019-02-25T11:05 425 bb190225-54 bb190225-55
D 4 2019-02-26T19:37 42 bb190226-48 bb190226-51 bb190226-53
E 4 2019-02-26T20:30 298 bb190226-48 bb190226-51
F 4 2019-02-27T09:32 450 bb190226-48 bb190226-51
G 5 2019-03-02T17:12 24 bb190302-48 bb190302-52
H 5 2019-03-02T17:39 113 bb190302-48 bb190302-52 bb190302-53
I 5 2019-03-02T19:40 729 bb190302-52 bb190302-53
J 6 2019-03-04T14:12 115 bb190304-45 bb190304-51
K 6 2019-03-04T10:11 171 bb190304-51 bb190304-57
L 6 2019-03-04T16:13 123 bb190304-51 bb190304-57"""
ZERO = datetime.datetime(2018, 1, 1)
BASE = (ZERO.toordinal() + 366)          # day number of the tags' clock (MATLAB)
rng = np.random.default_rng(24122026)


def load(tag, surface):
    """Dives as (start, end, lunge times), seconds since ZERO on the tag's own clock."""
    lunges = np.sort(np.atleast_1d(loadmat(glob.glob(F + "/**/" + tag + "_lunges.mat", recursive=True)[0])["LungeI"].ravel())).astype(int) - 1
    z = np.load(os.path.join(F, "depth", tag + ".npz"))
    p, t0 = np.nan_to_num(z["p"].astype(float)), round((float(z["t0"]) - BASE) * 86400, 2)
    out, i, n = [], 0, len(p)
    above = np.flatnonzero(p < surface)
    for a, b in zip(above[:-1], above[1:]):               # a, b: neighbouring samples above the surface line
        if b - a > 1 and p[a + 1:b].max() >= 5:
            k = lunges[(lunges > a) & (lunges < b)]
            out.append((t0 + a / 10, t0 + b / 10, t0 + k / 10))
    return out


def common(x, y, lo, hi):
    """Nearest first, each dive once, starts at most 30 s apart, both starts inside the event."""
    X = [i for i, d in enumerate(x) if lo <= d[0] <= hi]
    Y = [i for i, d in enumerate(y) if lo <= d[0] <= hi]
    c = sorted((abs(x[i][0] - y[j][0]), i, j) for i in X for j in Y if abs(x[i][0] - y[j][0]) <= 30)
    u, v, out = set(), set(), []
    for g, i, j in c:
        if i not in u and j not in v:
            u.add(i); v.add(j); out.append((i, j))
    return sorted(out)


def order(t, w):
    """w copies of one dive with its pauses in another order."""
    g = np.diff(t)
    k = np.argsort(rng.random((w, len(g))), 1)
    return np.concatenate([np.full((w, 1), t[0]), t[0] + np.cumsum(g[k], 1)], 1)


def shape(i, dives, w):
    """w copies of dive i that borrow the pattern of one of the ten dives nearest in number of lunges."""
    t = dives[i]; n = len(t)
    o = sorted((abs(len(d) - n), rng.random(), j) for j, d in enumerate(dives) if j != i)[:10]
    pick = rng.integers(0, len(o), w); out = np.empty((w, n))
    for q, (_, _, j) in enumerate(o):
        d = dives[j]; s = (d - d[0]) / (d[-1] - d[0])
        out[pick == q] = t[0] + (t[-1] - t[0]) * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(s)), s)
    return out


def hits(a, b, shifts, within=2.0):
    """a: worlds x lunges, b the same. Inner lunges of both with one of the other near, for each shift: worlds x shifts."""
    out = np.zeros((len(a), len(shifts)), int)
    for k, s in enumerate(shifts):
        d = np.abs(a[:, :, None] - b[:, None, :] + s) <= within + 1e-6
        out[:, k] = d.any(2)[:, 1:-1].sum(1) + d.any(1)[:, 1:-1].sum(1)
    return out


SH = np.arange(-5, 5.01, .5)


def score(rows, w=W, shifts=SH, within=2.0):
    """rows: list of (a, b) lunge times of one pair in one event. Real hits and chance hits, best shift taken in every world."""
    A, B = [r[0] for r in rows], [r[1] for r in rows]
    real = sum(hits(a[None], b[None], shifts, within) for a, b in rows)[0]
    n = sum(len(a) + len(b) - 4 for a, b in rows)
    o = sum(hits(order(a, w), order(b, w), shifts, within) for a, b in rows).max(1)
    s = sum(hits(shape(i, A, w), shape(i, B, w), shifts, within) for i in range(len(rows))).max(1)
    return n, real.max(), o, s, shifts[real.argmax()]


def table(surface, w=W, show=True, within=2.0):
    tags, out, dives = {}, {}, {}
    for line in E.splitlines():
        ev, g, st, m, *names = line.split()
        lo = (datetime.datetime.fromisoformat(st) - ZERO).total_seconds(); hi = lo + 60 * int(m)
        for nm in names:
            if nm not in tags: tags[nm] = load(nm, surface)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                x, y = tags[names[i]], tags[names[j]]
                r = [(x[a][2], y[b][2]) for a, b in common(x, y, lo, hi)]
                r = [q for q in r if min(len(q[0]), len(q[1])) >= 3]
                dives[g] = dives.get(g, 0) + len(r)
                if len(r) > 1: out[g, ev, names[i][-3:], names[j][-3:]] = (r,) + score(r, w, within=within)
    return dives, out


def line(name, parts, dives=""):
    n, h = sum(p[1] for p in parts), sum(p[2] for p in parts)
    o, s = sum(p[3] for p in parts), sum(p[4] for p in parts)
    t = [(h - c.mean()) / (n - c.mean()) for c in (o, s)]; p = [(1 + (c >= h).sum()) / (1 + len(c)) for c in (o, s)]
    print(f"{name:24s} {dives!s:>4} dives {n:5d} inner lunges, near {h / n:.3f}, order {o.mean() / n:.3f} p {p[0]:.4f}, shape {s.mean() / n:.3f} p {p[1]:.4f}, "
          f"tied {t[0]:+.4f} {t[1]:+.4f}, passes {max(p) <= .01 and min(t) >= .10}", flush=True)
    return max(p) <= .01 and min(t) >= .10


def swap(t, w):
    """w copies in which only neighbouring pauses change places (each pair with probability one half): the slow pattern of the dive stays."""
    g = np.repeat(np.diff(t)[None], w, 0); off = rng.integers(0, 2, w)
    for o in (0, 1):
        for k in range(o, g.shape[1] - 1, 2):
            f = (off == o) & (rng.random(w) < .5)
            g[f, k], g[f, k + 1] = g[f, k + 1].copy(), g[f, k].copy()
    return np.concatenate([np.full((w, 1), t[0]), t[0] + np.cumsum(g, 1)], 1)


def everything(surface=2.0):
    """For the published measure: all lunges and all dives of both whales inside each event."""
    tags, out = {}, []
    for line_ in E.splitlines():
        ev, g, st, m, *names = line_.split()
        lo = (datetime.datetime.fromisoformat(st) - ZERO).total_seconds(); hi = lo + 60 * int(m)
        for nm in names:
            if nm not in tags: tags[nm] = load(nm, surface)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                x, y = tags[names[i]], tags[names[j]]
                out.append((g, ev, [d for d in x if lo <= d[0] <= hi], [d for d in y if lo <= d[0] <= hi], common(x, y, lo, hi), x, y))
    return out


def near1(a, b, within):
    return 0 if not len(b) else int((np.abs(a[:, None] - b[None]).min(1) <= within + 1e-6).sum())


def more(w):
    out = table(2.0, 2)[1]
    G = "3456"
    print("\nA. no shift between the clocks at all, planned dives and window")
    for g in G: line("group " + g, [(v[0],) + score(v[0], w, np.array([0.])) for k, v in out.items() if k[0] == g])
    print("\nB. group 4 with other settings of the search (the plan: up to 5 s in steps of 0.5 s, window 2 s)")
    P4 = [v[0] for k, v in out.items() if k[0] == "4"]
    for nm, sh, wi in (("plan", SH, 2.), ("step 0.25 s", np.arange(-5, 5.01, .25), 2.), ("step 1 s", np.arange(-5, 5.01, 1.), 2.), ("up to 4 s", np.arange(-4, 4.01, .5), 2.),
                       ("up to 6 s", np.arange(-6, 6.01, .5), 2.), ("window 1.5 s", SH, 1.5), ("window 2.5 s", SH, 2.5), ("window 3 s", SH, 3.)):
        line("  " + nm, [(r,) + score(r, w, sh, wi) for r in P4])
    line("  without F (one day)", [(v[0],) + score(v[0], w) for k, v in out.items() if k[0] == "4" and k[1] != "F"])
    print("\nC. only neighbouring pauses change places, so any slow common pattern of the dive stays")
    for g in G:
        real = n = 0; c = np.zeros(w)
        for k, v in out.items():
            if k[0] == g:
                real += v[2]; n += v[1]; c += sum(hits(swap(a, w), swap(b, w), SH) for a, b in v[0]).max(1)
        print(f"  group {g} near {real / n:.3f}, swapped {c.mean() / n:.3f}, p {(1 + (c >= real).sum()) / (1 + w):.4f}")
    print("\nD. planted artefact: both whales feed alone, but every common dive has one long pause (3 to 6 usual ones) at the same moment. 20 sets, 199 worlds")
    pool = [q for k, v in out.items() for r in v[0] for q in r if len(q) >= 6]
    for g in "345":
        t = []
        for _ in range(20):
            parts = []
            for k, v in out.items():
                if k[0] != g: continue
                rows = []
                for a, b in v[0]:
                    at, size = rng.uniform(.25, .75), rng.uniform(3, 6); new = []
                    for z in (a, b):
                        L, m = z[-1] - z[0], len(z) - 1
                        gap = min(size * L / (m + size), .6 * L); u = pool[rng.integers(len(pool))]; e = np.diff(u); e = rng.choice(e, m) ; e = np.concatenate([[0], np.cumsum(e)]) / e.sum()
                        s0 = e * (L - gap); new.append(z[0] + s0 + np.where(s0 > at * (L - gap), gap, 0)); new[-1][-1] = z[-1]
                    rows.append(tuple(new))
                parts.append((rows,) + score(rows, 199))
            n, h = sum(p[1] for p in parts), sum(p[2] for p in parts); o, s = sum(p[3] for p in parts), sum(p[4] for p in parts)
            t.append((min((h - c.mean()) / (n - c.mean()) for c in (o, s)), max((1 + (c >= h).sum()) / 200 for c in (o, s))))
        t = np.array(t); print(f"  group {g}: tied share {t[:, 0].mean():.3f}, passes the group rule in {((t[:, 0] >= .1) & (t[:, 1] <= .01)).mean():.0%}")
    print("\nE. lunges counted and different lunges (in a trio one lunge stands in two pairs)")
    for g in G:
        seen = set(); n = 0
        for k, v in out.items():
            if k[0] == g:
                for a, b in v[0]:
                    for nm, z in ((k[2], a), (k[3], b)):
                        for t_ in z[1:-1]: seen.add((nm, round(t_, 1))); n += 1
        print(f"  group {g}: {n} counted, {len(seen)} different")
    print("\nF. published measure, a lunge of the other whale within 5 s, all lunges of the events")
    tot = dict(n=0, stays=0, real=0, fixed=0, start=0, startfixed=0, order=0, orderfixed=0); R = 60
    for g, ev, X, Y, C, xa, ya in everything():
        A, B = (np.concatenate([d_[2] for d_ in Z] + [np.zeros(0)]) for Z in (X, Y))
        if not len(A) or not len(B): continue
        both = lambda a, b, s=0.: near1(a + s, b, 5.) + near1(b, a + s, 5.)
        tot["n"] += len(A) + len(B); tot["real"] += both(A, B)
        tot["stays"] += sum(len(d_[2]) if len(d_[2]) < 3 else 2 for Z in (X, Y) for d_ in Z)
        tot["fixed"] += max(both(A, B, s) for s in np.arange(-5, 5.01, .5))
        def world(Z, how):
            use = [d_ for d_ in Z if len(d_[2])]; res = []
            for d_ in use:
                if how == "order": res.append(order(d_[2], 1)[0] if len(d_[2]) >= 3 else d_[2])
                else:
                    o = sorted(use, key=lambda q: (abs(len(q[2]) - len(d_[2])), rng.random())); o = [q for q in o if q is not d_][:10] or [d_]
                    q = o[rng.integers(len(o))]; res.append(q[2] - q[0] + d_[0])
            return np.concatenate(res)
        for _ in range(R):
            a, b = world(X, "start"), world(Y, "start")
            tot["start"] += both(a, b) / R; tot["startfixed"] += max(both(a, b, s) for s in np.arange(-5, 5.01, .5)) / R
            a, b = world(X, "order"), world(Y, "order"); tot["order"] += both(a, b) / R; tot["orderfixed"] += max(both(a, b, s) for s in np.arange(-5, 5.01, .5)) / R
    n = tot["n"]
    print(f"  {n} lunges; {tot['stays'] / n:.0%} of them (first, last, or in dives with fewer than 3) are never moved in the author's 'dive together' worlds")
    print(f"  clocks as they are: real {tot['real'] / n:.3f}; pauses in another order, first and last lunges real {tot['order'] / n:.3f}; only the starts of the dives kept, all lunges from another dive of the same whale {tot['start'] / n:.3f}")
    print(f"  best shift up to 5 s for each pair and event, also in every world: real {tot['fixed'] / n:.3f}; pauses in another order {tot['orderfixed'] / n:.3f}; only the starts kept {tot['startfixed'] / n:.3f}")


if __name__ == "__main__":
    print("worlds", W)
    if len(sys.argv) > 3: more(W); raise SystemExit
    for surface in (2.0, 1.0, 1.5, 2.5, 3.0):
        print("\nsurface", surface, "m")
        d, out = table(surface)
        ok = {}
        for g in sorted({k[0] for k in out}):
            ok[g] = line("group " + g, [v for k, v in out.items() if k[0] == g], d[g])
        print("groups 3 to 6 that pass:", sum(ok[g] for g in "3456"), "of 4")
        if surface == 2.0:
            print("the same, but a gap of exactly 2.0 s does not count (times stand on a grid of 0.1 s, so such gaps are common)")
            d1, o1 = table(surface, within=1.999)
            print("groups 3 to 6 that pass:", sum([line("group " + g, [v for k, v in o1.items() if k[0] == g], d1[g]) for g in "3456"]), "of 4\nby event and pair, 2.0 s counted")
            for k, v in out.items(): line("  " + " ".join(k[1:]) + " shift %+.1f" % v[5], [v], len(v[0]))

"""Made-up whales in the real frames: for every paired dive the real first and last lunge and number of lunges of both whales are kept,
everything in between is made up. Real inner lunges of the paired whales are never used.
  none   : inner lunges from the patterns of a whale tagged on another date
  common : the same, but both whales also speed up and slow down together (an artefact, no heed to single lunges)
  tied q : the same, and a share q of the inner lunges of B stands 1 s (s.d.) from a lunge of A, clocks 3 s apart"""
import sys
import numpy as np
from rows import load, inside, LEAST
from step import test, verdict


def foreign(cache, date):
    out = []
    for name, w in cache.items():
        if name[:6] == date[:6] and abs(int(name[6:8]) - int(date[6:8])) <= 1:
            continue
        r = [inside(w, d)[0] for d in w["dives"]]
        r = [q for q in r if len(q) >= LEAST]
        if len(r) >= 25:
            out.append([(q - q[0]) / (q[-1] - q[0]) for q in r])
    return out


def fill(t, pool, rng):
    n = np.array([len(q) for q in pool])
    k = rng.choice(np.argsort(np.abs(n - len(t)) + rng.random(len(n)))[:8])
    return np.interp(np.linspace(0, 1, len(t)), np.linspace(0, 1, n[k]), pool[k])


def warp(rng, depth=.5):
    """A smooth clock from 0 to 1 whose speed differs up to three times between parts of the dive."""
    u = np.linspace(0, 1, 101)
    v = 1 + depth * np.sin(2 * np.pi * (rng.uniform(.5, 2.5) * u + rng.random()))
    c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)])
    return u, c / c[-1]


def made(pairs, pools, rng, kind, q=0.0):
    out = []
    for rows in pairs:
        pa, pb = (pools[k] for k in rng.choice(len(pools), 2, replace=False))
        new = []
        for r in rows:
            a, b = r["a"], r["b"]
            sa, sb = fill(a, pa, rng), fill(b, pb, rng)
            if kind == "common":
                u, c = warp(rng)
                sa, sb = np.interp(sa, c, u), np.interp(sb, c, u)
            ta, tb = a[0] + sa * (a[-1] - a[0]), b[0] + sb * (b[-1] - b[0])
            if kind == "tied":
                k = np.flatnonzero(rng.random(len(tb)) < q)
                k = k[(k > 0) & (k < len(tb) - 1)]
                tb[k] = ta[np.abs(ta[None] - tb[k][:, None]).argmin(1)] + rng.normal(0, 1, len(k))
                tb = np.sort(tb) + 3
            new.append(dict(a=ta, b=tb))
        out.append(new)
    return out


def one(args):
    """One made-up study: all groups with at least 100 inner lunges, then the rule of the plan."""
    folder, kind, q, s, worlds = args
    data, cache = load(folder)
    G = {}
    for e in data:
        if len(e["rows"]) >= 2:
            G.setdefault(e["group"], []).append((e["names"][0][2:8], e["rows"]))
    out = {}
    for g, v in sorted(G.items()):
        if sum(len(r["a"]) + len(r["b"]) - 4 for _, rows in v for r in rows) >= 100:
            rng = np.random.default_rng([s, int(g), int(q * 100), kind == "common"])
            out[g] = test(made([r for _, r in v], foreign(cache, "bb" + v[0][0]), rng, kind, q), worlds, rng)
    return out


if __name__ == "__main__":
    folder, sets, worlds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    print("%d made-up studies each, %d chance worlds" % (sets, worlds))
    for kind, q in (("none", 0), ("common", 0), ("tied", .1), ("tied", .2), ("tied", .3)):
        R = [one((folder, kind, q, s, worlds)) for s in range(sets)]
        V = [verdict(r) for r in R]
        print(kind, q, "| verdict YES %.2f NO %.2f UNDECIDED %.2f |" % tuple(np.mean([v[0] == k for v in V]) for k in ("YES", "NO", "UNDECIDED")),
              "group: passes, tied share found (smaller of the two) |", "; ".join("%s: %.2f, %+.3f s.d. %.3f" % (g, np.mean([g in v[1] for v in V]),
              np.mean([min(r[g]["order"]["tied"], r[g]["shape"]["tied"]) for r in R]), np.std([min(r[g]["order"]["tied"], r[g]["shape"]["tied"]) for r in R])) for g in R[0]), flush=True)

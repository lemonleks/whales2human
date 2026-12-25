"""Do two whales that go down together also stay in step lunge by lunge?

Two chance worlds, both keep for every dive and whale the first lunge, the last lunge and the number of lunges:
  order: the whale's own pauses of that dive in another order (the test of T-1357)
  shape: the pattern of another dive of the same whale, stretched between the first and the last lunge
"""
import sys
import numpy as np
from rows import load

WIDE, LAGS, FAR = 2.0, np.arange(-5, 5.01, 0.5), 1e4


class Side:
    """All rows of one whale of a pair in one long array, rows far apart, so that a world is one pass."""

    def __init__(self, rows, base):
        self.n = np.array([len(r) for r in rows])
        self.row = np.repeat(np.arange(len(rows)), self.n)
        self.t = np.concatenate([r - b + FAR * k for k, (r, b) in enumerate(zip(rows, base))])
        self.first = np.concatenate([[0], np.cumsum(self.n)[:-1]])
        self.last = self.first + self.n - 1
        self.inner = np.ones(len(self.t), bool)
        self.inner[self.first] = self.inner[self.last] = False
        self.pause = np.diff(self.t)
        self.within = self.row[1:] == self.row[:-1]
        self.rows = [self.t[a:b + 1] for a, b in zip(self.first, self.last)]
        self.like = []
        for k, r in enumerate(self.rows):  # the ten other dives nearest in number of lunges, as shapes from 0 to 1
            near = np.argsort(np.abs(self.n - self.n[k]) + np.random.default_rng(k).random(len(self.n)) * .5)
            near = [q for q in near if q != k][:10]
            u = np.linspace(0, 1, len(r))
            self.like.append([np.interp(u, np.linspace(0, 1, self.n[q]), (self.rows[q] - self.rows[q][0]) / (self.rows[q][-1] - self.rows[q][0])) for q in near])

    def order(self, rng):
        key = rng.random(len(self.pause))
        p = self.pause[self.within]
        r = self.row[1:][self.within]
        p = p[np.lexsort((key[self.within], r))]
        step = np.zeros(len(self.t))
        step[1:][self.within] = p
        c = np.cumsum(step)
        return self.t[self.first][self.row] + c - c[self.first][self.row]

    def shape(self, rng):
        return np.concatenate([r if not s else r[0] + s[rng.integers(len(s))] * (r[-1] - r[0]) for r, s in zip(self.rows, self.like)])


def near(x, y):
    """Distance from each x to the nearest y, both sorted."""
    k = np.clip(np.searchsorted(y, x), 1, len(y) - 1)
    return np.minimum(np.abs(x - y[k - 1]), np.abs(y[k] - x))


def share(a, b, ta, tb, wide=WIDE, lags=LAGS):
    """Inner lunges of both whales with a lunge of the other within `wide` s, at the best common lag: their number, the lag, the number per dive."""
    hit = [((near(ta, tb + g) <= wide) & a.inner, (near(tb + g, ta) <= wide) & b.inner) for g in lags]
    k = int(np.argmax([x.sum() + y.sum() for x, y in hit]))
    dive = np.bincount(a.row[hit[k][0]], minlength=len(a.n)) + np.bincount(b.row[hit[k][1]], minlength=len(a.n))
    return dive.sum(), lags[k], dive


def sides(rows):
    base = [min(r["a"][0], r["b"][0]) for r in rows]
    return Side([r["a"] for r in rows], base), Side([r["b"] for r in rows], base)


def test(pairs, n, rng, wide=WIDE, lags=LAGS, kinds=("order", "shape")):
    """pairs: a list of lists of rows, one per pair of whales and event. Real share, share by chance, tied share and p for each world."""
    S = [sides(r) for r in pairs if r]
    total = sum(a.inner.sum() + b.inner.sum() for a, b in S)
    got = [share(a, b, a.t, b.t, wide, lags) for a, b in S]
    real = sum(g[0] for g in got)
    seen, size = np.concatenate([g[2] for g in got]), np.concatenate([a.n + b.n - 4 for a, b in S])
    draw = np.random.default_rng(7).integers(len(size), size=(2000, len(size)))  # whole dives redrawn, for the limits only
    out = dict(total=int(total), dives=len(size), real=real / total, lags=[float(g[1]) for g in got])
    for kind in kinds:
        w = [[share(a, b, np.sort(getattr(a, kind)(rng)), np.sort(getattr(b, kind)(rng)), wide, lags) for a, b in S] for _ in range(n)]
        count = np.array([sum(g[0] for g in x) for x in w])
        dive = np.mean([np.concatenate([g[2] for g in x]) for x in w], 0)
        c = count.mean() / total
        r, q, m = seen[draw].sum(1), dive[draw].sum(1), size[draw].sum(1)
        out[kind] = dict(chance=c, p=(1 + (count >= real).sum()) / (n + 1), tied=(out["real"] - c) / (1 - c), ratio=out["real"] / c,
                         low=np.percentile((r - q) / (m - q), 2.5), high=np.percentile((r - q) / (m - q), 97.5))
    return out


def groups(data, pick=lambda r: True):
    g = {}
    for e in data:
        r = [q for q in e["rows"] if pick(q)]
        if len(r) >= 2:
            g.setdefault(e["group"], []).append(r)
    return g


def verdict(results):
    """The rule of the plan, from the results of the groups with at least 100 inner lunges."""
    big = {g: o for g, o in results.items() if o["total"] >= 100}
    least = {g: min(o["order"]["tied"], o["shape"]["tied"]) for g, o in big.items()}
    ok = [g for g, o in big.items() if max(o["order"]["p"], o["shape"]["p"]) <= .01 and least[g] >= .10]
    two = sorted(big, key=lambda g: -big[g]["total"])[:2]
    small = all(max(big[g]["order"]["high"], big[g]["shape"]["high"]) < .10 for g in two)
    return "YES" if len(ok) >= 3 else "NO" if small else "UNDECIDED", ok


if __name__ == "__main__":
    data, _ = load(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4999
    keep = {}
    for wide in (WIDE, 1.0, 5.0):
        print("\nwithin %g s%s\ngroup dives inner lunges | real share | order and shape: chance, tied share (95%% limits), ratio, p | common lags" % (wide, ", THE VOTE" if wide == WIDE else ", reported only"))
        for name, pairs in sorted(groups(data).items()):
            o = test(pairs, n, np.random.default_rng([20261224, int(name)]), wide)
            if wide == WIDE:
                keep[name] = o
            print(name, o["dives"], o["total"], "| %.3f |" % o["real"], " | ".join("%s %.3f %+.3f (%+.3f to %+.3f) %.2f %.4f" % (k, o[k]["chance"], o[k]["tied"], o[k]["low"], o[k]["high"], o[k]["ratio"], o[k]["p"]) for k in ("order", "shape")), "|", o["lags"], flush=True)
    print("\nVERDICT", *verdict(keep))

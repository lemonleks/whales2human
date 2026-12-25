"""After the review: whales 14, 15 and 16 were tagged "from different groups", says the team's report of 2011. What is left without them?
Also: strangers in other waters, Dominica pairs whose clocks no shared sound ties, and the missing number for Blainville's whales.

    python -I after_groups.py INPUTS
"""
import copy
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yardstick as y  # noqa: E402

c = y.c
rng = np.random.default_rng(20261226)


def moves(W, reach=2, shift=None):
    """as in after.py: for each encounter, moves with a companion on record and those within `reach` minutes of the same move of a companion"""
    out = {}
    for i, w in enumerate(W):
        for j, b in enumerate(W):
            if i == j or w.group != b.group:
                continue
            d = (0 if shift is None else int(shift[j])) + b.t0 - w.t0
            for s in (0, 1):
                f = lambda q: np.flatnonzero((q.down[1:] == s) & (q.down[:-1] == 1 - s)) + 1
                e, o = f(w), f(b) + d
                k = e - d
                ok = (k >= reach) & (k < len(b.down) - reach)
                e, k = e[ok], k[ok]
                e = e[c.near(w, b, e, np.clip(e + w.t0 - b.t0, 0, len(b.down) - 1)) & ~np.isnan(b.down[k - reach]) & ~np.isnan(b.down[k + reach])]
                g = w.group
                if g == "gulf07":
                    g += " March" if (w.t0 + (e[0] if len(e) else 0)) * 60 < 1175385600 else " April"
                a = out.setdefault(g, np.zeros(2))
                a += len(e), (np.abs(e[:, None] - o[None]).min(1) <= reach).sum() if len(o) and len(e) else 0
    return out


def scale(W, reach=2, draws=999, boot=10000):
    A, M = moves(W, reach), [moves(W, reach, c.shifts(W, rng)) for _ in range(draws)]
    g = [k for k in A if A[k][0] > 0]
    n, h = np.array([A[k] for k in g]).T
    q = np.array([np.sum([m[k] for m in M if k in m], 0) for k in g])
    q = q[:, 1] / np.maximum(q[:, 0], 1)
    C = rng.integers(0, len(g), (boot, len(g)))
    f = lambda n, h, q: 100 * (h.sum(-1) / n.sum(-1) - (q * n).sum(-1) / n.sum(-1)) / (1 - (q * n).sum(-1) / n.sum(-1))
    null = np.array([sum(m[k][1] for k in g if k in m) / max(sum(m[k][0] for k in g if k in m), 1) for m in M])
    again = f(n[C], h[C], q[C])
    return dict(n=int(n.sum()), h=int(h.sum()), k=len(g), joint=f(n, h, q), again=again, range=np.percentile(again, [2.5, 97.5]), p=(1 + (null >= h.sum() / n.sum()).sum()) / (draws + 1))


def tell(name, r):
    print(f"  {name:62s} {r['h']:4d} of {r['n']:4d} moves, {r['k']:2d} encounters: beyond chance {r['joint']:+5.1f}% ({r['range'][0]:+.1f} to {r['range'][1]:+.1f}), p {r['p']:.3f}", flush=True)
    return r


def line(name, r):
    print(f"  {name:62s} {r['cases']:4d} cases, {r['encounters']} encounters: {r['gain']:+6.1f}% ({r['range'][0]:+.1f} to {r['range'][1]:+.1f}), p {r['p']:.3f}", flush=True)
    return r


def split(W):
    """the three whales of 2011 as single whales: their minutes still train the own forecast, but nobody is their companion"""
    out = []
    for w in W:
        w = copy.copy(w)
        if w.group == "ca11":
            w.group = "ca11 " + w.name
        out.append(w)
    return out


def main(folder):
    Z, X = y.ziphius(folder)
    y.window(Z, 48), y.window(X, 48)
    six = [w for w in Z if w.group in y.FRESH]
    five, three = [w for w in six if w.group != "ca11"], [w for w in six if w.group == "ca11"]
    S = y.sperm(folder)
    how = dict(long_rest=150.0)

    print("1. The planned forecast score without the whales of 2011, 999 moved companions, 10,000 redraws")
    s, x = y.measure(S, rng), y.measure(X, rng, **how)
    for name, W in (("five encounters", five), ("five encounters, whales of 2011 still train the own forecast", split(six))):
        z = line(name, y.measure(W, rng, **how))
        v, d, lo, hi = y.verdict(z, x, s, rng)
        print(f"     by the rule of the plan: {v}; less sperm whales {d:+.1f} ({lo:+.1f} to {hi:+.1f})")
    for seed in range(1, 6):
        r = y.measure(five, np.random.default_rng(seed), **how)
        print(f"     seed {seed}: {r['gain']:+.1f}, p {r['p']:.3f}")
    line("strangers, with the three whales of 2011 among them", y.measure(X + three, rng, **how))
    line("strangers, six pairs in the same waters", y.measure([w for w in X if w.group not in ("x0", "x1")], rng, **how))

    print("2. Every planned row on goose-beaked whales without those of 2011, 199 moved companions, 4,000 redraws")
    few = dict(draws=199, boot=4000, long_rest=150.0)
    nine = [w for w in Z if w.group != "ca11"]
    line("all encounters, 4 of them published by Cioffi", y.measure(nine, rng, **few))
    line("companion came up", y.measure(five, rng, keep=lambda T, R, K: K == 1, **few))
    line("companion went down", y.measure(five, rng, keep=lambda T, R, K: K == 0, **few))
    line("moved by 10 to 30 minutes", y.measure(five, rng, move=lambda W, g: c.shifts(W, g, 10, 30), **few))
    for h in (12, 24, 96, 100000):
        line(f"first {h} hours" if h < 1e5 else "all hours on record", y.measure(y.table(folder, five, h), rng, **few))
    line("time turned round", y.measure(c.backwards(five), rng, **few))
    line("within 5 minutes", y.within(five, rng, 5, few))

    print("3. Joint moves within 2 minutes, 999 moved companions")
    z = tell("goose-beaked, five encounters", scale(five))
    tell("goose-beaked, the whales of 2011 alone", scale(three))
    tell("goose-beaked, only the two pairs known to be from one group", scale([w for w in five if w.group in ("ca12", "ca13")]))
    tell("strangers, eight pairs as planned", scale(X))
    tell("strangers, with the whales of 2011", scale(X + three))
    tell("strangers, six pairs in the same waters", scale([w for w in X if w.group not in ("x0", "x1")]))
    q = tell("sperm whales", scale(S))
    t = tell("sperm whales, without 106, 114 and 100", scale([w for w in S if w.group not in ("dom14_106", "dom14_114", "dom15_100")]))
    for n, r in (("all sperm whales", q), ("without those three", t)):
        d = z["again"] - rng.permutation(r["again"])
        print(f"  five encounters less {n}: {z['joint'] - r['joint']:+.1f} points ({np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f})")
    for k in (1, 5, 10):
        tell(f"goose-beaked, five encounters, within {k} min", scale(five, k, 199))

    print("4. Blainville's pair: why the score printed no number")
    c.LONG_REST = 150.0
    W = y.window(y.others(folder)[0], 48)
    T = y.Table(W)
    T.own()
    _, T.date = np.unique(T.block, return_inverse=True)
    T.dates = T.date.max() + 1
    A = c.tally(T)[0]
    M = [c.tally(T, c.shifts(W, rng))[0] for _ in range(199)]
    g = [100 * m[1].sum() / m[0].sum() for m in M if m[4].sum()]
    print(f"  {int(A[4].sum())} cases, gain of the real companion {100 * A[1].sum() / A[0].sum():+.1f}%; {199 - len(g)} of 199 moved companions leave no case at all; mean gain of the other {len(g)}: {np.mean(g):+.1f}%")


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    main(sys.argv[1])

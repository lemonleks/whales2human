"""How wide is "within two minutes"? Asked for by @DenisSergeevitch in review of #2750, after the score.

The count of joint moves compares WHOLE minutes. Each move goes to the first whole minute after it, so two moves whose minutes differ by 2
can lie almost three minutes apart. Here the same moves are counted by their exact times, for both species.

    python -I seconds.py INPUTS
"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import after_groups as g  # noqa: E402

y, c = g.y, g.y.c
plain = c.from_spells


def from_spells(name, group, t0, n, spells, z=None, v=None):
    """as in T-2544, and keep the exact minute at which every dive or rest began"""
    w = plain(name, group, t0, n, spells, z, v)
    w.exact = [{int(np.ceil(a)): a for a, _, s, *_ in spells if s == k} for k in (0, 1)]
    return w


c.from_spells = from_spells


def moves(W, reach=2, shift=None, exact=True, gaps=None):
    """after_groups.moves with exact times for the comparison. Which moves count is decided as before."""
    out = {}
    for i, w in enumerate(W):
        for j, b in enumerate(W):
            if i == j or w.group != b.group:
                continue
            d = (0 if shift is None else int(shift[j])) + b.t0 - w.t0
            for s in (0, 1):
                f = lambda q: np.flatnonzero((q.down[1:] == s) & (q.down[:-1] == 1 - s)) + 1
                e, o = f(w), f(b)
                k = e - d
                ok = (k >= reach) & (k < len(b.down) - reach)
                e, k = e[ok], k[ok]
                e = e[c.near(w, b, e, np.clip(e + w.t0 - b.t0, 0, len(b.down) - 1)) & ~np.isnan(b.down[k - reach]) & ~np.isnan(b.down[k + reach])]
                name = w.group
                if name == "gulf07":
                    name += " March" if (w.t0 + (e[0] if len(e) else 0)) * 60 < 1175385600 else " April"
                a = out.setdefault(name, np.zeros(2))
                a[0] += len(e)
                if len(o) and len(e):
                    E, O = np.array([w.exact[s][m] for m in e]), np.array([b.exact[s][m] for m in o]) + d
                    m, x = np.abs(e[:, None] - o[None] - d).min(1), np.abs(E[:, None] - O[None]).min(1)
                    a[1] += ((x if exact else m) <= reach).sum()
                    if gaps is not None:
                        gaps += [(name, q) for q in x[m <= reach]]
    return out


def main(folder):
    Z, X = y.ziphius(folder)
    y.window(Z, 48), y.window(X, 48)
    six = [w for w in Z if w.group in y.FRESH]
    five, S = [w for w in six if w.group != "ca11"], y.sperm(folder)
    for exact in (False, True):
        g.moves = lambda W, reach=2, shift=None: moves(W, reach, shift, exact)
        g.rng = np.random.default_rng(20261226)
        print("exact times, 2.0 minutes or less" if exact else "whole minutes, as scored (up to almost 3 minutes)")
        r = {n: g.tell(n, g.scale(W)) for n, W in (("goose-beaked, five encounters", five), ("goose-beaked, six as planned", six), ("strangers, eight pairs", X), ("sperm whales", S),
                                                    ("sperm whales, Gulf of California", [w for w in S if w.group == "gulf07"]))}
        a, b = r["goose-beaked, five encounters"], r["sperm whales"]
        d = a["again"] - g.rng.permutation(b["again"])
        print(f"  five encounters less all sperm whales: {a['joint'] - b['joint']:+.1f} points ({np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f})")
    for n, W in (("goose-beaked, five", five), ("sperm whales", S)):
        q = []
        A, B = moves(W, exact=False, gaps=q), moves(W)
        t = np.array([v for _, v in q])
        print(f"{n}: of {len(t)} moves counted by whole minutes {(t > 2).sum()} lie more than 2 minutes apart, the widest {t.max():.2f}")
        print("  each encounter, whole minutes / exact, of all moves:", "; ".join(f"{k} {A[k][1]:.0f} / {B[k][1]:.0f} of {A[k][0]:.0f}" for k in A if A[k][0]))


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    main(sys.argv[1])

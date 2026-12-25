"""How firm is rule 2 of way-plan.md? Checks proposed by @ponikarovskii in #2311, no vote.   python3 way_edge.py"""
import numpy as np

import way as Y
import who as H

SETS = {"inside the Gulf": "georges2022 georges2023 georges2024 jordan2023 wilkinson2024 basin2023".split(), "entrance": ["2023", "2024"]}


def low(y, p, w, draws, seed):
    """lower end of the 95% interval of the likeness, whole weeks drawn"""
    g = np.unique(w, return_inverse=True)[1]
    a, b = np.bincount(g, y * p), np.bincount(g, abs(y * p))
    k = np.random.default_rng(seed).integers(len(a), size=(draws, len(a)))
    return np.percentile(a[k].sum(1) / b[k].sum(1), 2.5)


for lab, names in SETS.items():
    D = [Y.load(n) for n in names]
    T, w = Y.rows(D, Y.strict(D, [H.relate(d) for d in D]))
    m = np.isfinite(T[:, 2])
    y, p, w = T[m, 0], T[m, 2], w[m]
    s = np.array([low(y, p, w, 4000, q) for q in range(500)])
    o = {u: low(y[w != u], p[w != u], w[w != u], 40000, 1) for u in np.unique(w)}
    right = y * p > 0
    big = abs(y * p) >= np.median(abs(y * p))
    print(f"{lab}: likeness {(y * p).sum() / abs(y * p).sum():+.3f}, {len(y)} whales, {len(o)} weeks")
    print(f"  lower end at or below 0 with other seeds for the 4,000 draws: {np.mean(s <= 0):.0%} of 500, from {s.min():+.3f} to {s.max():+.3f}")
    print(f"  lower end at or below 0 with one week left out: {sum(v <= 0 for v in o.values())} of {len(o)}, lowest {min(o.values()):+.3f}")
    print(f"  whales whose drift goes the foretold way: {right.sum()} of {len(y)}, {right.mean():.0%}. Of the half with the larger products {right[big].mean():.0%}, of the other half {right[~big].mean():.0%}")

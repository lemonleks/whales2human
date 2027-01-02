"""Separately written recount of the addendum (S02 -> S03), from addendum-plan.md.

csv-module loaders, per-row neighbour search with lexsort (distance, file order),
SciPy L-BFGS fit. Does not import score.py or addendum.py.

Usage: python3 -I experiments/shape-template/addendum_check.py <data-dir> --out <file>
"""
import argparse
import csv
import math
import os

import numpy as np
from scipy.optimize import minimize


def s02(path):
    res = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                n = int(float(r["nclicks"]))
                if not 3 <= n <= 10:
                    continue
                g = [float(r[f"ICI{i}"]) for i in range(1, n)]
            except (ValueError, KeyError):
                continue
            if all(math.isfinite(x) and x > 0 for x in g):
                res.append((g, n, r["date"], r["year"]))
    return res


def s03(path):
    res = []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        icis = [c for c in rd.fieldnames if c.startswith("ICI")]
        for r in rd:
            vals = [r[c].strip() for c in icis]
            filled = [v not in ("", "NA", "NaN", "nan") for v in vals]
            n = sum(filled) + 1
            if not 3 <= n <= 10 or not all(filled[: n - 1]) or any(filled[n - 1:]):
                continue
            g = [float(v) for v in vals[: n - 1]]
            if all(x > 0 for x in g):
                res.append((g, n, r["date"], "2023"))
    return res


def opps(cs):
    return [(i, k, int(k == c[1])) for i, c in enumerate(cs) for k in range(3, min(c[1], 9) + 1)]


def feats(cs, op):
    rows = []
    for i, k, _ in op:
        g = cs[i][0]
        cur, ear = g[: k - 1], g[: k - 2]
        rec = ear[-3:]
        rows.append([float(k == j) for j in range(4, 10)] +
                    [math.log(g[0]), math.log(sum(ear)), math.log(sum(cur)), math.log(ear[-1]),
                     math.log(sum(rec) / len(rec))])
    return np.array(rows)


def share(pool, cs, op, K, loyo):
    out = np.empty(len(op))
    for k in range(3, 10):
        mem = [j for j in range(len(pool)) if pool[j][1] >= k]
        P = np.log(np.array([pool[j][0][: k - 1] for j in mem]))
        E = np.array([pool[j][1] == k for j in mem])
        Y = np.array([pool[j][3] for j in mem])
        ordr = np.arange(len(mem))
        for r, (i, kk, _) in enumerate(op):
            if kk != k:
                continue
            d = ((P - np.log(np.array(cs[i][0][: k - 1]))) ** 2).sum(1)
            if loyo:
                d[Y == cs[i][3]] = np.inf
            out[r] = (E[np.lexsort((ordr, d))[:K]].sum() + 0.5) / (K + 1)
    return out


def fit(X, y):
    A = np.column_stack([np.ones(len(X)), X])
    pen = np.r_[0.0, np.ones(X.shape[1])]

    def f(w):
        z = A @ w
        p = 1 / (1 + np.exp(-z))
        return np.sum(np.logaddexp(0, z) - y * z) + np.sum(pen * w * w), A.T @ (p - y) + 2 * pen * w

    return minimize(f, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B",
                    options={"maxiter": 20000, "gtol": 1e-10, "ftol": 1e-15}).x


def bits(w, X, y):
    p = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(X)), X]) @ w)))
    return -(y * np.log2(p) + (1 - y) * np.log2(1 - p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pp = os.path.join(a.data, "pacific_coda_data.csv")
    if not os.path.exists(pp):
        pp = os.path.join(a.data, "S02", "pacific_coda_data.csv")
    dev, te = s02(pp), s03(os.path.join(a.data, "S03", "codasp.galapagos.20260423.csv"))
    op = opps(dev)
    y = np.array([o[2] for o in op], float)
    X = feats(dev, op)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    t = share(dev, dev, op, 50, True)
    lt = np.log(t / (1 - t))
    tm, ts = lt.mean(), lt.std()
    wR = fit((X - mu) / sd, y)
    wT = fit(np.column_stack([(X - mu) / sd, (lt - tm) / ts]), y)
    o2 = opps(te)
    y2 = np.array([o[2] for o in o2], float)
    Z = (feats(te, o2) - mu) / sd
    q = share(dev, te, o2, 50, False)
    br, bt = bits(wR, Z, y2), bits(wT, np.column_stack([Z, (np.log(q / (1 - q)) - tm) / ts]), y2)
    per = {}
    for (i, _, _), u, v in zip(o2, br, bt):
        per.setdefault(i, [0.0, 0.0])
        per[i][0] += u
        per[i][1] += v
    byd = {}
    for i, (u, v) in per.items():
        byd.setdefault(te[i][2], []).append((u, v))
    ds = sorted(byd)
    R = np.array([np.mean([x[0] for x in byd[d]]) for d in ds])
    T = np.array([np.mean([x[1] for x in byd[d]]) for d in ds])
    g = R - T
    b = g[np.random.default_rng(20261226).integers(0, len(ds), size=(9999, len(ds)))].mean(1)
    lo, hi = np.percentile(b, [2.5, 97.5])
    G = g.mean()
    v = "PASS" if (G > 0 and G >= 0.01 * R.mean() and lo > 0) else (
        "RIVAL EXPLAINS" if (G <= 0 or hi < 0.01 * R.mean()) else "INCONCLUSIVE")
    lines = [f"addendum check: S02 {len(dev)} codas, S03 {len(te)} codas, {len(o2)} opps, {len(ds)} dates",
             f"R2 {R.mean():.5f} T {T.mean():.5f} gain {G:+.5f} ({100*G/R.mean():+.2f}%) 95% {lo:+.5f} to {hi:+.5f}",
             f"addendum check VERDICT: {v}"]
    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

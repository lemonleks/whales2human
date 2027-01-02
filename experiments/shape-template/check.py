"""Separately written recount of the shape-template verdict (H1 and H2 primary).

Own CSV reader (csv module), own neighbour search (lexsort on distance then
file order), own fit (SciPy L-BFGS on the penalised loss). Reads the plan
(plan.md), not score.py.

Usage: python3 -I experiments/shape-template/check.py <data-dir> --out <file>
"""
import argparse
import csv
import math
import os

import numpy as np
from scipy.optimize import minimize


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dominica(path):
    rows = read_rows(path)
    seen, codas = set(), []
    for r in rows:
        n = int(float(r["nClicks"]))
        if not 3 <= n <= 10:
            continue
        g = [float(r[f"ICI{i}"]) for i in range(1, 10)]
        if any(x <= 0 for x in g[: n - 1]) or any(x != 0 for x in g[n - 1:]):
            continue
        if "NOISE" in r["CodaType"]:
            continue
        key = (r["Date"], tuple(g))
        if key in seen:
            continue
        seen.add(key)
        codas.append((g[: n - 1], n, r["Date"], int(r["Date"].replace("-", "/").split("/")[2])))
    return codas


def pacific(path):
    codas = []
    for r in read_rows(path):
        try:
            n = int(float(r["nclicks"]))
        except ValueError:
            continue
        if not 3 <= n <= 10:
            continue
        try:
            g = [float(r[f"ICI{i}"]) for i in range(1, n)]
        except (ValueError, KeyError):
            continue
        if all(math.isfinite(x) and x > 0 for x in g):
            codas.append((g, n, r["date"], r["year"]))
    return codas


def opps(codas):
    out = []
    for i, (g, n, _, _) in enumerate(codas):
        for k in range(3, min(n, 9) + 1):
            out.append((i, k, 1 if k == n else 0))
    return out


def feats(codas, op):
    X = []
    for i, k, _ in op:
        g = codas[i][0]
        ind = [1.0 if k == j else 0.0 for j in range(4, 10)]
        before = g[: k - 1]          # gaps g1..g(k-1); last one is current
        earlier = before[:-1]        # g1..g(k-2)
        rec = earlier[-3:]
        X.append(ind + [math.log(g[0]), math.log(sum(earlier)), math.log(sum(before)),
                        math.log(earlier[-1]), math.log(sum(rec) / len(rec))])
    return np.array(X)


def knn_share(pool, codas, op, K, same_date_out):
    res = np.empty(len(op))
    for k in range(3, 10):
        members = [j for j in range(len(pool)) if pool[j][1] >= k]
        P = np.log(np.array([pool[j][0][: k - 1] for j in members]))
        ends = np.array([pool[j][1] == k for j in members])
        dates = [pool[j][2] for j in members]
        order_ix = np.arange(len(members))
        for r, (i, kk, _) in enumerate(op):
            if kk != k:
                continue
            q = np.log(np.array(codas[i][0][: k - 1]))
            d = ((P - q) ** 2).sum(1)
            if same_date_out:
                d = np.where(np.array([x == codas[i][2] for x in dates]), np.inf, d)
            pick = np.lexsort((order_ix, d))[:K]
            res[r] = (ends[pick].sum() + 0.5) / (K + 1)
    return res


def fit(X, y, lam):
    A = np.column_stack([np.ones(len(X)), X])
    pen = np.r_[0.0, np.full(X.shape[1], lam)]

    def f(w):
        z = A @ w
        nll = np.sum(np.logaddexp(0, z) - y * z)
        p = 1 / (1 + np.exp(-z))
        return nll + np.sum(pen * w * w), A.T @ (p - y) + 2 * pen * w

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
    dpath = os.path.join(a.data, "S01", "DominicaCodas.csv")
    ppath = os.path.join(a.data, "pacific_coda_data.csv")
    if not os.path.exists(ppath):
        ppath = os.path.join(a.data, "S02", "pacific_coda_data.csv")
    dom = dominica(dpath)
    dev = [c for c in dom if c[3] <= 2009]
    tests = {"H1": [c for c in dom if 2010 <= c[3] <= 2012], "H2": pacific(ppath)}
    lines = [f"check: dev {len(dev)} codas, H1 {len(tests['H1'])}, H2 {len(tests['H2'])}"]
    op = opps(dev)
    y = np.array([o[2] for o in op], float)
    X = feats(dev, op)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    pt = knn_share(dev, dev, op, 50, True)
    lt = np.log(pt / (1 - pt))
    tm, ts = lt.mean(), lt.std()
    Xs = (X - mu) / sd
    wR = fit(Xs, y, 1.0)
    wT = fit(np.column_stack([Xs, (lt - tm) / ts]), y, 1.0)
    res = {}
    for name, cs in tests.items():
        o = opps(cs)
        yy = np.array([x[2] for x in o], float)
        Z = (feats(cs, o) - mu) / sd
        q = knn_share(dev, cs, o, 50, False)
        Tz = (np.log(q / (1 - q)) - tm) / ts
        lr, lt2 = bits(wR, Z, yy), bits(wT, np.column_stack([Z, Tz]), yy)
        per = {}
        for (i, _, _), a1, b1 in zip(o, lr, lt2):
            per.setdefault(i, [0.0, 0.0])
            per[i][0] += a1
            per[i][1] += b1
        bydate = {}
        for i, (r_, t_) in per.items():
            bydate.setdefault(cs[i][2], []).append((r_, t_))
        dates = sorted(bydate)
        R = np.array([np.mean([v[0] for v in bydate[d]]) for d in dates])
        T = np.array([np.mean([v[1] for v in bydate[d]]) for d in dates])
        gain = R - T
        rng = np.random.default_rng(20261226)
        bs = gain[rng.integers(0, len(dates), size=(9999, len(dates)))].mean(1)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        res[name] = (gain.mean(), gain.mean() / R.mean(), lo, hi, R.mean())
        lines.append(f"{name}: opps {len(o)} dates {len(dates)} R2 {R.mean():.5f} T {T.mean():.5f} "
                     f"gain {gain.mean():+.5f} ({100*gain.mean()/R.mean():+.2f}%) 95% {lo:+.5f} to {hi:+.5f}")
    ok = all(g > 0 and r >= 0.01 and lo > 0 for g, r, lo, hi, _ in res.values())
    riv = all(g <= 0 or hi < 0.01 * R2 for g, r, lo, hi, R2 in res.values())
    lines.append("check VERDICT: " + ("PASS" if ok else "RIVAL EXPLAINS" if riv else "INCONCLUSIVE"))
    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

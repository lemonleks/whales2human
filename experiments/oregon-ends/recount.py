"""Score 1 again from the table of tracks, written from plan.md without score.py: plain loops, and dealt hunts drawn one beginning after another
instead of by swaps. Days are read from the csv, forbidden moments from the gz.

    python3 recount.py OUT [DEALS]"""
import csv
import gzip
import random
import sys
from bisect import bisect_left
from collections import defaultdict
from statistics import median

import numpy as np


def may_end(t, gaps, when, noise):
    k = bisect_left(gaps, t)
    if k == len(gaps) or gaps[k] - t < 600:
        return False
    a, b = bisect_left(when, t - 115), bisect_left(when, t + 65)
    if b + 3 > len(when) or abs(when[b] - t - 65) >= 30:
        return False
    return median(noise[b : b + 3]) - median(noise[a : a + 3]) < 3


def share(H):
    """pairs and near pairs among hunts (beginning, end, delay)"""
    n = near = 0
    for i, (a, b, c) in enumerate(H):
        for d, e, f in H[:i]:
            if abs(c - f) >= 0.06 and min(b, e) - max(a, d) >= 300:
                n += 1
                near += abs(b - e) <= 300
    return n, near


def parts(H):
    """tracks by four hours of their beginning, small blocks joined to the one before"""
    B = defaultdict(list)
    for k, h in enumerate(H):
        B[int(h[0] % 86400) // 14400].append(k)
    while len(B) > 1 and min(map(len, B.values())) < 4:
        u = sorted(B)
        k = min(u, key=lambda q: (len(B[q]), q))
        i = u.index(k)
        B[u[i - 1] if i else u[1]] += B.pop(k)
    return list(B.values())


def deal(H, P, ok):
    """beginnings in random order, each gets a random length that is left and fits. Begun anew when stuck, up to 200 times"""
    out = []
    for p in P:
        for _ in range(200):
            left, new = [H[k][1] - H[k][0] for k in p], []
            for k in random.sample(p, len(p)):
                fit = [q for q in range(len(left)) if ok(H[k][0] + left[q])]
                if not fit:
                    break
                l = left.pop(random.choice(fit))
                new.append((H[k][0], H[k][0] + l, H[k][2]))
            if len(new) == len(p):
                break
        out += new
    return out


def main(name, deals):
    random.seed(1)
    D, W = defaultdict(list), {}
    for l in gzip.open(name + "-moments.csv.gz", "rt"):
        d, a, v = l.split(",")
        w = W.setdefault(d, ([], [], []))
        if a == "ends":
            w[0].extend(map(float, v.split()))
        else:
            for k, q in enumerate(v.split()):
                w[1].append(float(a) + 10 * k)
                w[2].append(float(q))
    stay = {}
    for r in csv.DictReader(open(name + ".csv")):
        D[r["date"]].append((float(r["first"]), float(r["last"]), float(r["delay"])))
        stay[r["date"]] = r["stay"]
    S = {d: share(H) for d, H in D.items()}
    T = {d: [] for d in D}
    for d, H in D.items():
        w = W[d]
        seen = {}
        def ok(t):
            if t not in seen:
                seen[t] = may_end(t, *w)
            return seen[t]
        P = parts(H)
        T[d] = [share(deal(H, P, ok)) for _ in range(deals)]
    n, near = (sum(v[k] for v in S.values()) for k in (0, 1))
    E = {d: np.mean(T[d], 0) for d in D}
    exp = sum(e[1] for e in E.values()) / sum(e[0] for e in E.values())
    chance = [sum(T[d][k][1] for d in D) / max(sum(T[d][k][0] for d in D), 1) for k in range(deals)]
    p = (1 + sum(c >= near / n - 1e-12 for c in chance)) / (1 + deals)
    for what, g in (("stays", stay), ("days", {d: d for d in D})):
        u, X = sorted(set(g.values())), []
        for _ in range(4000):
            q = [d for s in random.choices(u, k=len(u)) for d in D if g[d] == s]
            a, b, c, e = (sum(f[d][k] for d in q) for f in (S, E) for k in (0, 1))
            if a and c:
                X.append(100 * (b / a - e / c))
        lo, hi = np.percentile(X, [2.5, 97.5])
        print(f"{near} near ends in {n} pairs, {n * exp:.1f} expected, {100 * (near / n - exp):+.1f} in 100 ({lo:+.1f} to {hi:+.1f} over {len(u)} {what}), p {p:.4f}, {deals} deals")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2000)

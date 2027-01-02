"""POST HOC. Separately written recount of the deciding lines of posthoc_rival.txt.

Same-information rivals F and M on H1, H2, S03 and inside S02, and H1 split by units present
in / absent from development. Uses the readers, features and SciPy fit of the two earlier
recounts (check.py, addendum_check.py) and imports neither score.py nor addendum.py.
Neighbours: one row at a time, sorted on (distance, file order). M is built from R2's five
inputs alone, never from the gaps, so it cannot use anything R2 lacks.
Not recounted: other K, clicks 3-5 against 6-9, F+T, H1 by year, H3 and the repeats.

Usage: python3 -I experiments/shape-template/posthoc_rival_check.py <data-dir> --out <file>
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addendum_check as B  # noqa: E402
import check as C  # noqa: E402


def with_units(path):
    """check.py's codas plus the unit: a row's unit is looked up by date and gaps."""
    unit = {}
    for r in C.read_rows(path):
        gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, 10))
        unit.setdefault((r["Date"], gaps), r["Unit"])
    return [c + (unit[(c[2], tuple(c[0]) + (0.0,) * (10 - c[1]))],) for c in C.dominica(path)]


def five(X, k, moments):
    return np.array([(x[6:] - moments[j][0]) / moments[j][1] for x, j in zip(X, k)])


def from_inputs(X, k):
    """Log gaps so far as far as R2's inputs tell them; a sum is spread evenly over its gaps."""
    out = np.zeros((len(X), 8))
    for r, j in enumerate(k):
        first, upto_prev, upto_now, prev, mean3 = np.exp(X[r, 6:])
        g = [first] + [None] * (j - 2)          # g1 ... g(j-1)
        g[j - 2] = upto_now - upto_prev
        g[j - 3] = prev
        window = min(3, j - 2)                  # how many gaps the mean covers
        start = j - 2 - window                  # index of its first gap
        holes = [i for i in range(start, j - 2) if g[i] is None]
        if holes:
            rest = window * mean3 - sum(g[i] for i in range(start, j - 2) if g[i] is not None)
            for i in holes:
                g[i] = rest / len(holes)
        holes = [i for i in range(j - 1) if g[i] is None]
        if holes:
            rest = upto_now - sum(x for x in g if x is not None)
            for i in holes:
                g[i] = rest / len(holes)
        out[r, : j - 1] = np.log(np.round(g, 12))
    return out


def share(P, kp, end, grp, Q, kq, own, K=50):
    out = np.empty(len(Q))
    for j in range(3, 10):
        m = np.flatnonzero(kp == j)
        for r in np.flatnonzero(kq == j):
            d = ((P[m] - Q[r]) ** 2).sum(1)
            if own is not None:
                d[grp[m] == own[r]] = np.inf
            out[r] = (end[m][np.lexsort((m, d))[:K]].sum() + 0.5) / (K + 1)
    return out


def score(dev, test, field, all_gap_share):
    """Bits per coda under R2, T, F and M. field: tuple position that keeps neighbours apart."""
    od, ot = B.opps(dev), B.opps(test)
    y, yt = (np.array([o[2] for o in q], float) for q in (od, ot))
    kd, kt = (np.array([o[1] for o in q]) for q in (od, ot))
    grp = np.array([dev[o[0]][field] for o in od])
    X, Z = C.feats(dev, od), C.feats(test, ot)
    mu, sd = X.mean(0), X.std(0)
    mom = {j: (X[kd == j, 6:].mean(0), X[kd == j, 6:].std(0)) for j in range(3, 10)}
    I, J = five(X, kd, mom), five(Z, kt, mom)
    pairs = {"R2": None,
             "T": (all_gap_share(dev, dev, od, 50, True), all_gap_share(dev, test, ot, 50, False)),
             "F": (share(I, kd, y, grp, I, kd, grp), share(I, kd, y, grp, J, kt, None))}
    U, V = from_inputs(X, kd), from_inputs(Z, kt)
    pairs["M"] = (share(U, kd, y, grp, U, kd, grp), share(U, kd, y, grp, V, kt, None))
    res = {}
    for name, pq in pairs.items():
        a, b = (X - mu) / sd, (Z - mu) / sd
        if pq is not None:
            u, v = (np.log(p / (1 - p)) for p in pq)
            a = np.column_stack([a, (u - u.mean()) / u.std()])
            b = np.column_stack([b, (v - u.mean()) / u.std()])
        loss = C.bits(C.fit(a, y, 1.0), b, yt)
        res[name] = np.zeros(len(test))
        for (i, _, _), x in zip(ot, loss):
            res[name][i] += x
    return res, pairs


def inside(cs, pairs, scale_from):
    """S02 alone: weights refitted without the scored year; shares as in the S03 fit."""
    op = B.opps(cs)
    y = np.array([o[2] for o in op], float)
    yr = np.array([cs[o[0]][3] for o in op])
    D = C.feats(scale_from, B.opps(scale_from))
    X = (C.feats(cs, op) - D.mean(0)) / D.std(0)
    res = {}
    for name, pq in pairs.items():
        loss = np.empty(len(y))
        for g in sorted(set(yr)):
            tr = yr != g
            A = X
            if pq is not None:
                u = np.log(pq[0] / (1 - pq[0]))
                A = np.column_stack([X, (u - u[tr].mean()) / u[tr].std()])
            loss[~tr] = C.bits(C.fit(A[tr], y[tr], 1.0), A[~tr], y[~tr])
        res[name] = np.zeros(len(cs))
        for (i, _, _), x in zip(op, loss):
            res[name][i] += x
    return res


COMPARE = (("R2", "T"), ("R2", "F"), ("R2", "M"), ("F", "T"), ("M", "T"))


def line(label, test, res, a, b, keep=None):
    byd = {}
    for i, c in enumerate(test):
        if keep is None or keep[i]:
            byd.setdefault(c[2], []).append(res[a][i] - res[b][i])
    g = np.array([np.mean(byd[d]) for d in sorted(byd)])
    bs = g[np.random.default_rng(20261226).integers(0, len(g), size=(9999, len(g)))].mean(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return (f"{label}: codas {sum(map(len, byd.values()))} dates {len(g)} {a} - {b} "
            f"{g.mean():+.5f} 95% {lo:+.5f} to {hi:+.5f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pac = os.path.join(a.data, "pacific_coda_data.csv")
    if not os.path.exists(pac):
        pac = os.path.join(a.data, "S02", "pacific_coda_data.csv")
    dom = with_units(os.path.join(a.data, "S01", "DominicaCodas.csv"))
    dev = [c for c in dom if c[3] <= 2009]
    h1 = [c for c in dom if 2010 <= c[3] <= 2012]
    s02 = B.s02(pac)
    s03 = B.s03(os.path.join(a.data, "S03", "codasp.galapagos.20260423.csv"))
    out = ["POST HOC recount (decides nothing)"]
    known = {c[4] for c in dev}
    for name, d, t, field, fn in (("H1", dev, h1, 2, C.knn_share), ("H2", dev, s02, 2, C.knn_share),
                                  ("S03", s02, s03, 3, B.share)):
        r, shares = score(d, t, field, fn)
        for p, q in COMPARE:
            out.append(line(name, t, r, p, q))
        if name == "H1":
            for label, want in (("H1 units in development", True), ("H1 units absent from development", False)):
                keep = [(c[4] in known) == want for c in t]
                for p, q in COMPARE:
                    out.append(line(label, t, r, p, q, keep))
        if name == "S03":
            r = inside(s02, shares, dev)
            for p, q in COMPARE:
                out.append(line("inside S02", s02, r, p, q))
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

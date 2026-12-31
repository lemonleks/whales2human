"""Search for dual prices using HiGHS. Verify independently in integers."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix, hstack, vstack

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample import setup, tables, totals
from cells import Outer, B, up

L = 10**8


def suffix(x):
    return x[..., ::-1].cumsum(axis=-1)[..., ::-1]


def verify(model, dynamic, weights, prices):
    n = model.n
    assert len(prices) == n and len(weights) == 4 and min(weights) >= 0
    # Python integers. Remove four winner prices and a free column price.
    total = n*sum(v*int(b) for v, b in zip(weights, model.b)) + sum(prices)
    for i in range(n):
        R = [0 if dynamic else L*int(x) for x in model.V[i]]
        for a, cost in zip(weights, model.A):
            if a:
                R = [r-a*int(x) for r, x in zip(R, cost[i])]
        R = [r-p for r, p in zip(R, prices)]
        row = max(R)
        total += row
        if dynamic:
            # Residual mass M-D/n is nonnegative. Its coefficients are <= 0.
            # The rest is a convex mixture of suffix steps (including zero).
            s = best = 0
            for j in range(n-1, -1, -1):
                s += R[j]-row+n*L*int(model.Q[i, j])
                best = max(best, s)
            total += up(best, n)+L*int(model.Q[i, n])
    return up(total, n*L)  # units 1/B


def suggest(model, dynamic):
    n = model.n
    i, j = np.indices((n, n)).reshape(2, -1)
    size = n*n
    k = np.arange(size)
    # Use consecutive differences for the column equations to retain sparsity.
    ids = j+1 < n
    row = coo_matrix((np.ones(size), (i, k)), shape=(n, size))
    col = coo_matrix((np.r_[np.ones(size), -np.ones(sum(ids))],
                      (np.r_[j, j[ids]+1], np.r_[k, k[ids]])), shape=(n, size))
    eq = vstack([row, col])
    rhs = np.r_[np.ones(n+1), np.zeros(n-1)]
    A = model.A/B
    ub, cap = csr_matrix(A.reshape(4, size)), n*model.b/B
    const = 0.
    reward = model.V.ravel()/B
    if dynamic:
        # P = M-D/n and T_ij = D_ij-D_i,j-1. Each row of T sums to <= 1.
        eq = hstack([eq, vstack([coo_matrix(((n-j)/n, (i, k)), shape=(n, size)),
                                 coo_matrix((np.full(size, 1/n), (j, k)), shape=(n, size))])])
        ub = vstack([hstack([ub, suffix(A).reshape(4, size)/n]),
                     hstack([csr_matrix((n, size)), row])])
        cap = np.r_[cap, np.ones(n)]
        const = model.Q[:, n].sum()/B
        reward = np.r_[np.zeros(size), suffix(model.Q[:, :n]/B).ravel()]
    res = linprog(-reward, ub, cap, eq, rhs, method="highs-ds")
    if not res.success:
        raise RuntimeError(res.message)
    lam = [max(0, round(-v*L)) for v in res.ineqlin.marginals[:4]]
    y = -res.eqlin.marginals[n:]
    prices = [round(v*B*L) for v in y-np.r_[y[1:], 0.]]
    bound = verify(model, dynamic, lam, prices)
    assert abs(bound/B - (const-res.fun)/n) < 1e-4
    return bound, lam, prices


def calculate(p, grids, ranges, tally, reader, n, omit):
    for_all = Outer(n)
    no061 = Outer(n)
    for key, k in p.cases.items():
        dest = no061 if k.date != "061" else for_all
        dest.add(grids[key][reader], ranges[key], k.cue, k.y)
    for key in ("A", "V", "Q"):
        getattr(for_all, key)[:] += getattr(no061, key)
    for a, m in ((None, for_all), ("061", no061)):
        if a not in omit:
            continue
        targets = totals(tally, a)
        m.finish(targets)
        msg = [p.name, reader, n, "all" if a is None else "omit061"]
        for dynamic in (False, True):
            bound, lam, prices = suggest(m, dynamic)
            print(*msg, "repeat" if dynamic else "static", bound, *lam, flush=True)
        if bound < B*targets["supported"]:
            omit.remove(a)


if __name__ == "__main__":
    args = setup()
    for p, grids, ranges, tally in tables(args):
        for reader in range(2):
            active = {None, "061"}
            for n in (64, 128, 256, 512):
                if not active:
                    break
                calculate(p, grids, ranges, tally, reader, n, active)

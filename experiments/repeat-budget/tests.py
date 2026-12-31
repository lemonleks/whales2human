"""Small direct LP and analytic checks independent of the sparse reformulation."""
from pathlib import Path
import sys
from decimal import Decimal, localcontext

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solve import Outer, B, suggest, verify
from cells import cdf, H, S, Clocks, U
from sample import opportunities


def direct(m, dynamic):
    n = m.n
    k = n*n
    # Direct coordinates M,D. No suffix variables or column differencing.
    u = np.eye(2*k)
    M, D = u.reshape(2, n, n, -1)
    A = np.pad(m.A.reshape(4, k)/B, ((0, 0), (0, k)))
    eq = np.vstack([M.sum(axis=0), M.sum(axis=1)])
    ub = np.vstack([A, (D-n*M).reshape(k, -1), (D[:, :-1]-D[:, 1:]).reshape(n*(n-1), -1)])
    rhs = np.r_[n*m.b/B, np.zeros(len(ub)-4)]
    reward = (np.r_[np.zeros(k), m.Q[:, :n].ravel()/B] if dynamic else
              np.r_[m.V.ravel()/B, np.zeros(k)])
    sol = linprog(-reward, ub, rhs, eq, np.ones(2*n), bounds=(0, 1))
    assert sol.success
    return ((m.Q[:, n].sum()/B if dynamic else 0)-sol.fun)/n


def synthetic():
    with localcontext() as ctx:
        ctx.prec = 70
        for i in (0, 1, H//10**14, H//100000, H//20, H, 127*H, 10000*H):
            lo, hi = cdf(i)
            assert lo <= S*(1-(-Decimal(i)/H).exp()) <= hi
    for n in (4, 8, 16):
        m = Outer(n)
        independent = 0.
        for side in (0, 1):
            x, y = (.10, .15) if side else (.25, .08)
            grid = np.array([0., 15.]), np.array([[x], [y]])
            window = (Decimal(".01"), Decimal("7.125"))
            a, b = map(float, window)
            z = Clocks(grid)
            w, W = cdf(z.h[0][-1])
            for i in range(1, n):
                lo = z.edge(i*w, n, False)/U
                hi = z.edge(i*W, n, True)/U
                t = -np.log1p(i*np.expm1(-15*x)/n)/x
                assert lo-1e-13 <= t <= hi+1e-13
            value = x*np.exp(-y)/(x+y)*(np.exp(-(x+y)*a)-np.exp(-(x+y)*b))
            # Mixture of all cyclic permutations is the independent rank law.
            pi = np.array([np.roll(np.arange(n), i) for i in range(n)])
            law = np.ones(n)/n, pi, 0.
            assert max(abs(v-value) for v in opportunities(grid, window, law, 10)) < 1e-11
            independent += value
            m.add(grid, window, side, 0)
        m.finish(dict(joined=1, plain=1, joinedC=0, plainC=0))
        # Build synthetic winner targets from an actual permutation. No reliance
        # on feasibility of a requested number outside this synthetic grid.
        p = np.eye(n)
        avg = (m.A*p).sum(axis=(1, 2))/n
        q = np.rint((avg[:2]-avg[2:])/2).astype(np.int64)
        m.b = np.r_[q+1000, -q+1000]
        for dynamic in (False, True):
            answer = direct(m, dynamic)
            integer, weights, prices = suggest(m, dynamic)
            assert answer-1e-9 <= integer/B < answer+1e-5
            # Deliberately poor prices still bound the optimum and independence
            # when ignoring winners entirely.
            loose = verify(m, dynamic, [0]*4, list(range(n)))/B
            assert loose+1e-10 >= max(answer, independent)
        assert m.Q.sum()/n/B >= independent
        assert m.V.mean()/B >= independent
        print(n, "direct LP, dual, inverse and independent ranks passed")


if __name__ == "__main__":
    synthetic()

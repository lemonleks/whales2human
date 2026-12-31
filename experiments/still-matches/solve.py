"""T-5300. One independent optimization for each tag, fixed number of pairs."""
from itertools import combinations

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

from pool import compatible


def distance(a, b):
    return abs(a.b-b.b), abs(a.z-b.z), abs(a.t-b.t)


def cost(a, b):
    return tuple(round(x*u) for x, u in zip(distance(a, b), (10**6, 10**6, 1000)))


def totals(pairs, measure=cost):
    return tuple(map(sum, zip(*(measure(*p) for p in pairs))))


def term(a, quantity):
    n = round(a.r*10**6)
    sign = 1 if a.role == 0 else -1
    return sign*n if quantity == 'R' else -sign*abs(n)


def require(pairs, ref, guarded):
    assert len(pairs) == len(ref)
    assert all(compatible(a, b) for a, b in pairs)
    assert all(abs(a.t-b.t) >= 60 for a, b in combinations([x for p in pairs for x in p], 2))
    if guarded:
        assert all(x <= cap for x, cap in zip(totals(pairs), totals(ref)))


def solve(pool, ref, what, high=False, guarded=True):
    """Binary endpoints plus binary matching edges. No y or r in the b objective."""
    ends = sorted(pool, key=lambda a: (a.t, a.line))
    cap = totals(ref)
    edges = [(i, j) for i, a in enumerate(ends) for j, b in enumerate(ends)
             if compatible(a, b) and (not guarded or
             all(x <= v for x, v in zip(cost(a, b), cap)))]
    n, k = len(ends), len(ref)
    m = n + (len(edges) if guarded else 0)
    rr, cc, vv, lows, highs = [], [], [], [], []

    def limit(items, lo, hi):
        for i, v in items:
            rr.append(len(lows))
            cc.append(i)
            vv.append(v)
        lows.append(lo)
        highs.append(hi)

    for role in (0, 1):
        limit(((i, 1) for i, a in enumerate(ends) if a.role == role), k, k)
    # One per half-open 60 s window anchored on an available end.
    for i, a in enumerate(ends):
        if i == 0 or a.t != ends[i-1].t:
            limit(((j, 1) for j in range(i, n) if ends[j].t-a.t < 60), 0, 1)
    if guarded:
        incident = [[(i, -1)] for i in range(n)]
        costs = []
        for col, (i, j) in enumerate(edges, n):
            incident[i].append((col, 1))
            incident[j].append((col, 1))
            costs.append(cost(ends[i], ends[j]))
        for row in incident:
            limit(row, 0, 0)
        for h, maximum in enumerate(cap):
            limit(((i, c[h]) for i, c in enumerate(costs, n)), 0, maximum)
    else:
        # With no pair costs, matching sorted depths is optimal for the maximum
        # depth gap. Every prefix in one role needs enough partners in the other.
        for a in ends:
            limit(((i, int(b.z <= a.z) if b.role == a.role else
                    -int(b.z <= a.z or b.z-a.z <= 20)) for i, b in enumerate(ends)),
                  -np.inf, 0)
    c = np.zeros(m)
    if what == 'b':
        assert guarded and not high
        c[n:] = [v[0] for v in costs]
    else:
        c[:n] = [term(a, what)*(-1 if high else 1) for a in ends]
    mat = csc_matrix((vv, (rr, cc)), shape=(len(lows), m))
    res = milp(c, integrality=np.ones(m), bounds=Bounds(0, 1),
               constraints=LinearConstraint(mat, lows, highs),
               options={'mip_rel_gap': 0.0})
    if not res.success:
        raise RuntimeError(res.message)
    assert abs(round(res.fun)-res.mip_dual_bound) < 0.5
    if guarded:
        pairs = [(ends[i], ends[j]) for v, (i, j) in zip(res.x[n:], edges) if v > .5]
    else:
        columns = [sorted([a for i, a in enumerate(ends) if a.role == r and res.x[i] > .5],
                          key=lambda e: (e.z, e.line)) for r in (0, 1)]
        pairs = list(zip(*columns))
    require(pairs, ref, guarded)
    exact = totals(pairs)[0] if what == 'b' else sum(term(x, what) for p in pairs for x in p)
    assert exact == round(res.fun)*(-1 if high else 1)
    return sorted(pairs, key=lambda p: p[0].line)

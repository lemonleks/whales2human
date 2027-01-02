"""Independent maxima as a single path with bounded timing adjustments."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from credit import audit, LIMITS


def maximum(times, limits, err, forbid):
    count, bouts, lo, hi = limits
    low = (lo/10-.05)*.9998
    high = (hi/10+.05)*1.0002
    n = len(times)
    # Source and sink are -1 and n. Internal arcs either separate bouts
    # or span a chosen number of within-bout intervals.
    arcs = []
    for i in range(n):
        if i+1 == forbid:
            continue
        arcs.extend([(-1, i, 0), (i, n, 0)])
        for j in range(i+1, n):
            gap = times[j]-times[i]
            if j+1 == forbid or gap+2*err < low:
                continue
            arcs.append((i, j, 0))
            for k in range(1, count):
                if k*low > gap+2*err:
                    break
                if k*high >= gap-2*err:
                    arcs.append((i, j, k))

    m = len(arcs)
    entries, lower, upper = [], [], []

    def add(row, l, u):
        entries.extend((len(lower), col, value) for col, value in row)
        lower.append(l)
        upper.append(u)

    for node in range(-1, n+1):
        net = int(node == -1)-int(node == n)
        add([(a, int(i == node)-int(j == node)) for a, (i, j, _) in enumerate(arcs)
             if node in (i, j)], net, net)
    add([(a, 1) for a, (_, j, k) in enumerate(arcs) if not k and j < n], 1, bouts)
    add([(a, max(1, k)) for a, (_, j, k) in enumerate(arcs) if j < n], 1, count)
    for a, (i, j, k) in enumerate(arcs):
        if i < 0 or j == n:
            continue
        # At x=0 allow the full range [-2*err, 2*err] for the correction.
        gap = times[j]-times[i]
        lower_step = max(1, k)*low-gap
        upper_step = k*high-gap if k else 2*err
        delta = [(m+j, 1), (m+i, -1)]
        if lower_step > -2*err:
            add(delta+[(a, -2*err-lower_step)], -2*err, np.inf)
        if upper_step < 2*err:
            add(delta+[(a, 2*err-upper_step)], -np.inf, 2*err)
    r, col, values = zip(*entries)
    matrix = coo_matrix((values, (r, col)), shape=(len(lower), m+n))
    result = milp([-int(j < n) for _, j, _ in arcs]+[0]*n,
                  integrality=[1]*m+[0]*n,
                  bounds=Bounds([0]*m+[-err]*n, [1]*m+[err]*n),
                  constraints=LinearConstraint(matrix, lower, upper),
                  options={"mip_rel_gap": 0})
    assert result.success and result.mip_gap == 0
    return round(-result.fun)


if __name__ == "__main__":
    ids, ts, _, _, labels, _ = audit.audit_columns(sys.argv[1])
    for tag, ranks in [("199a", [18, 22, 26]), ("199b", [7, 18])]:
        times = sorted(float(t) for t in ts[(ids == ("sw05_"+tag).encode()) & (labels == b"SC")])
        for err in (.1, 1):
            results = [maximum(times, LIMITS[tag], err, rank) for rank in [None]+ranks]
            print(tag, err, "all then omit", ranks, results, flush=True)

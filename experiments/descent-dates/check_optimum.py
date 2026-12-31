"""Optional independent optimization of time and reuse constraints (SciPy >=1.9)."""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_links import recount


def optimum(views, times, fast):
    # Include every opposite-tempo comparison within 900s. Express the 35s rule
    # as a constraint on endpoints, including endpoints of the same comparison.
    edges = [(p,q) for p,q in combinations(views, 2)
             if fast[p[1]] != fast[q[1]] and abs(times[p[1]][4]-times[q[1]][4]) <= 900]
    n = len(edges)
    if n == 0:
        return 0
    use = {v:np.array([int(v in edge) for edge in edges]) for v in views}
    constraints = [sum(use[v] for v in views if k in v) for k in {i for v in views for i in v}]
    for p,q in combinations(sorted(views,key=lambda v:(times[v[1]][0],v[1])),2):
        if times[q[1]][4]-times[p[1]][4] <= 35:
            constraints.append(use[p]+use[q])
    A = np.asarray(constraints)
    fit = milp(-np.ones(n),integrality=np.ones(n),bounds=Bounds(0,1),
               constraints=LinearConstraint(A,-np.inf,1),options={'mip_rel_gap':0})
    assert fit.status == 0, fit.message
    z = np.rint(fit.x)
    assert np.allclose(z,fit.x) and (A@z <= 1).all() and (z>=0).all() and (z<=1).all()
    assert abs(z.sum()+fit.fun) < 1e-7 and abs(z.sum()+fit.mip_dual_bound) < 1e-7
    return int(z.sum())


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    data = Path(sys.argv[2]) if len(sys.argv)>2 else root/'tools/coda-pairs.csv'
    panels, tags, times, fast = recount(Path(sys.argv[1]),data)
    for label, panel in zip(('14','3074','union'),panels):
        out = {}
        for k in sorted({(tags[a],tags[b]) for a,b in panel}):
            views = [p for p in panel if (tags[p[0]],tags[p[1]]) == k]
            out['-'.join(k)] = optimum(views,times,fast)
        print(label, out, 'total', sum(out.values()))

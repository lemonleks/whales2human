"""Optional numerical proposal stage. The proof lives in joint_dates.py."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'caller-repairs')]
import repair
import joint_dates as jd


def tables(rows, counts, endpoints):
    days, groups, sizes = jd.layout(rows)
    for j, d in enumerate(days):
        train = [(g, k) for i, (g, k) in enumerate(zip(groups, sizes)) if i != j]
        n = sum(k for g, k in train)
        test = groups[j]
        xy = np.array([(r.x, r.y) for r in test], dtype=float)/jd.UNIT
        vertices = repair.hull_gain.vertices(train, test, n)
        pts = np.array([(float(x), y) for x, y in vertices])/jd.UNIT
        x, y = xy.T[:, None, :]-pts.T[:, :, None]/n
        loss = [(np.abs(y)-np.abs(y-(b/jd.M)*x))/(10*counts[d]) for b in endpoints[d]]
        yield xy, sizes[j], pts, loss


def propose(folds, bits, fixed=False):
    # At a trial price add up to three near-binding affine constraints per day.
    # The linear program is used only for choosing multipliers.
    price = np.zeros((3, 2))
    cuts = {}
    top, ceiling = -np.inf, np.inf
    for _ in range(120):
        score = 0.
        for j, (xy, k, points, scores) in enumerate(folds):
            raw = scores[bits[j]]
            costs = raw-xy@(price.sum(axis=0)-price[j])
            ids = np.argpartition(costs, k-1, axis=1)[:, :k]
            values = np.take_along_axis(costs, ids, axis=1).sum(axis=1)+points@price[j]
            score += values.min()
            for i in np.argsort(values)[:3]:
                chosen = ids[i]
                g = -np.tile(xy[chosen].sum(axis=0), (3, 1))
                g[j] = points[i]
                key = tuple(float(j == h) for h in range(3))+tuple(-g.ravel())
                cuts[key] = min(cuts.get(key, np.inf), raw[i, chosen].sum())
        if top < score:
            top, pick = score, price.copy()
        if ceiling-top < 1e-11:
            break
        limits = [(None, None)]*3+[(0, 0) if fixed and j == 1 else (-.05, .05)
                                  for j in range(3) for i in range(2)]
        opt = linprog([-1]*3+[0]*6, np.array(list(cuts)), list(cuts.values()), bounds=limits,
                      method="highs", options={"dual_feasibility_tolerance": 1e-10,
                                               "primal_feasibility_tolerance": 1e-10})
        if not opt.success:
            break
        price = opt.x[3:].reshape(3, 2)
        ceiling = -opt.fun
    return tuple(tuple(round(float(u)*jd.UNIT) for u in p) for p in pick)


def run(path):
    raw = repair.pinned(Path(path), repair.PINS[2])
    rows = repair.panel(raw, repair.links(raw))
    part, = (g for g in repair.components.parts(rows) if len(g) == 334)
    counts = Counter(rows[i].day for i in repair.check(rows, [r.name for r in rows])[0])
    ends = {d: repair.bounds.outward(z) for d, z in repair.components.slopes(rows).items()
            if d in counts}
    verified = jd.bounds(part, counts, ends)
    folds = list(tables(part, counts, ends))
    days = sorted({r.day for r in part})
    print("corner, two prices / three prices / supplied, in billionths down")
    for bits in product((0, 1), repeat=3):
        slopes = {d: ends[d][v] for d, v in zip(days, bits)}
        trial = [propose(folds, bits, flag) for flag in (True, False)]
        nums = [jd.certificate(part, counts, slopes, p) for p in trial]
        print(bits, *(x*10**9//1 for x in [*nums, verified[bits]]))
        print(trial[1])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(sys.argv[1])

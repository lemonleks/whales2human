"""Seed sensitivity for the clock aid, combined aids and group deletion."""
from math import sqrt
from pathlib import Path
from statistics import NormalDist
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run
from ceiling import SCENARIOS, thresholds


def interval(k, n):
    z = NormalDist().inv_cdf(0.975)
    center = k + z*z/2
    radius = z*sqrt(k*(1-k/n) + z*z/4)
    return max(0, (center-radius)/(n+z*z)), min(1, (center+radius)/(n+z*z))


def simulate(q, batch):
    rng = np.random.Generator(np.random.PCG64(195000 + 1000*batch + q))
    left, right, t, loss, swap, onset, _ = rng.random((7, run.N, 84, 24))
    rng.random((run.N, 84))
    a, b, _ = run.TASKS[q]
    mid = (a+b)/2
    rows = []
    for name in SCENARIOS:
        u, v, w, x = dict(run.settings(q))[name]
        mask = (t >= u) & (loss >= v) & (onset >= x)
        sizes = mask.sum(2, dtype=np.int16)
        sizes[sizes < 4] = 0
        if name == "omit":
            sizes[np.arange(run.N), 20 + sizes[:, 20:].argmax(1)] = 0
        mask &= sizes[:, :, None] > 0
        trials = []
        for p, r in ((mid, mid), (a, b)):
            # For 146 the common log(3) term for all non-first categories cancels.
            lo, hi = left < p, right < r
            if w:
                switched = swap < w
                lo, hi = np.where(switched, hi, lo), np.where(switched, lo, hi)
            counts = [(y & mask).sum(2, dtype=np.int16) for y in (lo, hi)]
            trials.append(run.assess(sizes, counts, q)[0])
        rows.append(trials)
    return np.array(rows)


def main():
    assert run.N == 2000 and run.CUT == 42
    earlier = {}
    for line in (HERE/"scores.txt").read_text().splitlines():
        r = line.split()
        if r[0] in SCENARIOS:
            earlier[r[0], int(r[1])] = tuple(map(int, (r[5], r[6], r[8], r[-1])))
    print("batch scenario family_hits power_143 power_144 power_145 power_146")
    groups = []
    for j in range(11):
        # (task, intervention, world, panel)
        x = np.stack([simulate(q, j) for q in run.TASKS])
        if j:
            groups.append(x)
        for i, name in enumerate(SCENARIOS):
            family = int(x[:, i, 0].any(0).sum())
            hits = x[:, i, 1].sum(1)
            print(j, name, family, *hits)
            if j == 0:
                for k, q in enumerate(run.TASKS):
                    passed = int(interval(hits[k], run.N)[0] >= .8 and
                                 interval(family, run.N)[1] <= .05)
                    assert earlier[name, q] == (x[k, i, 0].sum(), family, hits[k], passed)
    print("scenario task passes min max hits lower upper family_hits lower upper pass")
    pool = np.stack(groups)
    n = len(groups)*run.N
    minimum, maximum = thresholds(run.N)
    for i, name in enumerate(SCENARIOS):
        family = pool[:, :, i, 0].any(1).sum(1)
        lo, hi = interval(family.sum(), n)
        for k, q in enumerate(run.TASKS):
            hits = pool[:, k, i, 1].sum(1)
            a, b = interval(hits.sum(), n)
            passes = ((hits >= minimum) & (family <= maximum)).sum()
            print(name, q, passes, hits.min(), hits.max(), hits.sum(),
                  f"{a:.6f}", f"{b:.6f}", family.sum(), f"{lo:.6f}", f"{hi:.6f}",
                  int(a >= .80 and hi <= .05))
    print("omission task gained lost change paired_se")
    for k, q in enumerate(run.TASKS):
        d = pool[:, k, 2, 1].astype(float) - pool[:, k, 1, 1]
        print("omit", q, (d > 0).sum(), (d < 0).sum(), f"{d.mean():+.5f}",
              f"{d.std(ddof=1)/sqrt(n):.6f}")


if __name__ == "__main__":
    main()

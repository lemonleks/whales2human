"""How sure would a third sample inside the Gulf be? third-plan.md      python3 third_power.py
Whole weeks are drawn from the eleven recorders heard so far, likeness +0.30."""
import numpy as np

import again as A

OLD, NEW = ("inner-tracks.csv.gz", "course-tracks.csv.gz"), ("again-tracks.csv.gz",)


def weeks(paths):
    files = {}
    for p in paths:
        files.update(A.F.read(p)[0])
    day, x = A.F.pairs(files)
    n = x[:, 0] * x[:, 1] * x[:, 2]
    i = np.unique(A.week(day), return_inverse=True)[1]
    return np.c_[np.bincount(i, n), np.bincount(i, abs(n))]


def passes(w, rng):
    k = rng.integers(len(w), size=(600, len(w)))
    return np.percentile(w[k, 0].sum(1) / np.maximum(w[k, 1].sum(1), 1e-9), 2.5) > 0


if __name__ == "__main__":
    pool, second = np.concatenate([weeks(OLD), weeks(NEW)]), weeks(NEW)
    print(f"{len(pool)} weeks, likeness {pool[:, 0].sum() / pool[:, 1].sum():+.2f}. Second sample {len(second)} weeks, {second[:, 0].sum() / second[:, 1].sum():+.2f}")
    rng = np.random.default_rng(0)
    for k in (6, 8, 10, 12, 15, 20):
        new = [pool[rng.integers(len(pool), size=k)] for _ in range(1000)]
        none = [w * np.c_[rng.choice([-1, 1], k), np.ones(k)] for w in new]              # no common course: the sign of every week is drawn
        f = lambda v: np.mean([passes(w, rng) for w in v])
        print(f"  {k:2d} weeks: alone {f(new):.0%}, with the second sample {f([np.r_[second, w] for w in new]):.0%}"
              f" | without a common course: alone {f(none):.0%}, with the second sample {f([np.r_[second, w] for w in none]):.0%}")

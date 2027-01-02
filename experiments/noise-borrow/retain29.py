"""Test the 90% prediction from #5416. Adapted from #5389, see retain29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1
from choice import choose
from common import eligible
from near import SHIFT, angles, projection, restore
from rms import H, scores
from same30 import BLOCK, BLOCKS, REPEATS, RUNS, UNITS, frozen, losses


FIRST = 5955356736
RUN = np.arange(1, RUNS+1)
NAMES = ("P-B", "P-H", "H-B", "margin")
CRITICAL = 3.5473335535785795
TABLE = Path(__file__).with_name("refits-fit.txt")


def other_means():
    # frozen verifies the #5351 digest. Recover its five-decimal integer grid
    # before summation so the held-out entry cancels exactly in each column.
    original = frozen(TABLE)
    indices = np.rint(original*UNITS).astype(np.int64)
    if not np.array_equal(indices/UNITS, original):
        raise ValueError("weights outside the original grid")
    return (indices.sum(axis=0)-indices)/((RUNS-1)*UNITS)


def block(first, triples, size=BLOCK, batch=16384):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    low, high, pooled = triples.T
    row = np.zeros(4+3*RUNS)
    row[0] = first
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        c = angles(d)[:, 0]
        idx = np.flatnonzero(c < .5)
        row[1] += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        x[:, :3*OLD] += SHIFT[0]
        gaps, recent, full = scores(x)
        g = gaps[:, 1]
        k = np.flatnonzero(eligible(g, c[idx]))
        if not len(k):
            continue
        upper = choose(g[k])
        row[2] += (~upper).sum()
        row[3] += upper.sum()
        # Choose using only the pre-continuation gap. Constants come first.
        switch = np.where(upper, high[:, None], low[:, None])
        weights = np.vstack((np.broadcast_to(pooled[:, None], switch.shape), switch))
        u = fresh.standard_normal((len(k)*REPEATS, NEW, 3))
        y = ar1(u, H, x[k, -1].repeat(REPEATS, axis=0))
        b = recent[k]
        p_loss, b_loss = np.split(losses(y, b, (full[k]-b)/.75, weights), 2, axis=1)
        # H uses exactly one of these two forecasts on each history.
        h_loss = np.where(upper[:, None], b_loss, p_loss)
        row[4:] += np.concatenate([x.sum(axis=0) for x in (p_loss, h_loss, b_loss)])
    return row


def contrasts(totals):
    """Compute RMSE before averaging over triples, using actual group counts."""
    if (totals[..., 2:4] <= 0).any() or (totals[..., 4:] <= 0).any():
        raise ValueError("missing group or nonpositive RMSE")
    n = totals[..., 2:4].sum(axis=-1, keepdims=True)
    errors = np.sqrt(totals[..., 4:]/n)
    p, h, b = np.split(errors, 3, axis=-1)
    effects = np.stack([p-b, p-h, h-b, (p-h)-.90*(p-b)], axis=-1)
    return errors, np.concatenate([effects, effects.mean(axis=-2, keepdims=True)], axis=-2)


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != 4+3*RUNS or len(rows) < 2
            or not np.isfinite(rows).all() or (rows < 0).any()
            or (rows[:, 1] > BLOCK).any() or (rows[:, 2:4].sum(1) > rows[:, 1]).any()):
        raise ValueError("invalid block table")
    total = rows.sum(axis=0)
    errors, point = contrasts(total)
    # Omitting the same block everywhere retains covariance across the 30 exclusions.
    omitted = contrasts(total-rows)[1]
    m = len(rows)
    # Center differences so identical omissions give exactly zero variance.
    z = omitted-omitted[0]
    se = np.sqrt((m-1)/m*((z-z.mean(axis=0))**2).sum(axis=0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return errors.reshape(3, RUNS).T, point, se, limits, omitted


def direction(se, lower, upper):
    if se > 0 and lower > 0:
        return "positive"
    if se > 0 and upper < 0:
        return "negative"
    return "unresolved"


def decision(full, margin):
    if full != "positive":
        return "unresolved"
    if margin == "positive":
        return "supported"
    if margin == "negative":
        return "failed"
    return "unresolved"


def report(rows):
    expected = FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)
    if not np.array_equal(rows[:, 0], expected):
        raise ValueError("wrong block IDs or order")
    errors, point, se, limits, omitted = paired(rows)
    angle, low, high = rows[:, 1:4].sum(axis=0).astype(np.int64)
    print("candidates angle low high eligible", BLOCK*BLOCKS, angle, low, high, low+high)
    labels = [*RUN, "mean"]
    signs = [[direction(se[i, j], *limits[:, i, j]) for j in range(4)]
             for i in range(RUNS+1)]
    print("excluded RMSE_P RMSE_H RMSE_B prediction")
    for label, scores3, row in zip(labels, np.vstack([errors, errors.mean(0)]), signs):
        print(label, *(f"{x:.12f}" for x in scores3), decision(row[0], row[3]))
    print("excluded contrast estimate SE lower upper omit_min omit_max direction")
    for j, name in enumerate(NAMES):
        for i, label in enumerate(labels):
            d = omitted[:, i, j]
            values = (point[i, j], se[i, j], *limits[:, i, j], d.min(), d.max())
            print(label, name, *(f"{x:.12f}" for x in values), signs[i][j])
        outcomes = [row[j] for row in signs[:-1]]
        print(name, "positive unresolved negative", outcomes.count("positive"),
              outcomes.count("unresolved"), outcomes.count("negative"))
    margins = point[:-1, 3]
    print("margin min max exclusions", RUN[margins.argmin()], RUN[margins.argmax()])
    largest = rows[:, 2:4].sum(1).argmax()
    print("omitting largest", int(rows[largest, 0]), *(f"{v:.12f}" for v in omitted[largest, -1]))
    if signs[-1][0] == "positive":
        print("mean gain ratio", f"{point[-1, 1]/point[-1, 0]:.9f}")
    print("mean prediction", decision(signs[-1][0], signs[-1][3]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    args = parser.parse_args()
    if args.blocks and args.blocks.exists():
        parser.error("choose a new block path")
    run = partial(block, triples=other_means())
    starts = range(FIRST, FIRST+BLOCKS*BLOCK, BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((BLOCKS, 4+3*RUNS))
        for i, row in enumerate(pool.map(run, starts), 1):
            rows[i-1] = row
            if i % 64 == 0:
                print(f"Blocks {i}/{BLOCKS}", file=sys.stderr, flush=True)
    report(rows)
    if args.blocks:
        with args.blocks.open("xb") as stream:
            np.save(stream, rows, allow_pickle=False)


if __name__ == "__main__":
    main()

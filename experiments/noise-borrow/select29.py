"""Test a choice made from one observed history. See select29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1
from near import H, SHIFT, angles, projection, restore
from retain29 import direction, other_means
from same30 import BLOCK, BLOCKS, REPEATS, RUNS, losses


FIRST = 12246812736
LOWER, UPPER = .60133, .63386
WIDTH = 6+4*RUNS
CRITICAL = 3.3585955362650095


def observe(x):
    """Use only the 40 observed seconds. Return the denominator as well as the gap."""
    if x.shape != (len(x), 4*OLD, 3) or not len(x):
        raise ValueError("invalid history")
    earlier, recent = x[:, :3*OLD], x[:, 3*OLD:]
    o, t = earlier.mean(1, keepdims=True), recent.mean(1, keepdims=True)
    energy = ((earlier-o)**2).sum((1, 2)) + ((recent-t)**2).sum((1, 2))
    s = np.sqrt(energy/(12*OLD))
    if (s <= 0).any() or not np.isfinite(s).all():
        raise ValueError("invalid residual scale")
    gap = np.sqrt(((o-t)**2).mean(2)[:, 0])/s
    if not np.isfinite(gap).all():
        raise ValueError("invalid gap")
    return gap, s, t, o-t


def choose(gap, s):
    keep = (gap >= LOWER) & (gap <= UPPER)
    return keep, s[keep] < 1


def block(first, triples, size=BLOCK, batch=16384):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    fixed = triples[:, [2, 1]].T.reshape(-1, 1)
    row = np.zeros(WIDTH)
    row[0] = first
    sums = row[6:].reshape(2, 2, RUNS)
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        # Only the current (0.50) column enters the screen.
        idx = np.flatnonzero(angles(d)[:, 1] < .5)
        row[1] += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        x[:, :3*OLD] += SHIFT[1]
        gap, s, recent, delta = observe(x)
        keep, low = choose(gap, s)
        row[2] += (gap < LOWER).sum()
        row[3] += (gap > UPPER).sum()
        if not len(low):
            continue
        weights = np.broadcast_to(fixed, (2*RUNS, len(low)))
        u = fresh.standard_normal((len(low)*REPEATS, NEW, 3))
        y = ar1(u, H, x[keep, -1].repeat(REPEATS, axis=0))
        error = losses(y, recent[keep], delta[keep], weights).reshape(-1, 2, RUNS)
        for group, take in enumerate((low, ~low)):
            row[4+group] += take.sum()
            sums[group] += error[take].sum(0)
    return row


def contrasts(total):
    n = total[..., 4:6]
    if (n <= 0).any():
        raise ValueError("insufficient coverage")
    sums = total[..., 6:].reshape(*n.shape, 2, RUNS)
    # A uses L on every low-scale history and B on every other history.
    selected = np.stack((sums[..., 0, 0, :], sums[..., 1, 1, :]), axis=-2)
    grouped = np.concatenate((sums, selected[..., None, :]), axis=-2)
    overall = np.sqrt(grouped.sum(axis=-3)/n.sum(axis=-1)[..., None, None])
    within = np.sqrt(grouped/n[..., None, None])
    scores = np.concatenate((overall[..., None, :, :], within), axis=-3)
    gains = overall[..., :2, :]-overall[..., 2:, :]
    return scores, np.concatenate((gains, gains.mean(-1, keepdims=True)), axis=-1)


def paired(rows):
    if (rows.shape != (BLOCKS, WIDTH) or not np.isfinite(rows).all() or (rows < 0).any()
            or not np.array_equal(rows[:, 0], FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64))
            or (rows[:, :6] != np.floor(rows[:, :6])).any() or (rows[:, 1] > BLOCK).any()
            or (rows[:, 2:6].sum(1) != rows[:, 1]).any()):
        raise ValueError("invalid block table")
    if ((rows[:, 6:].reshape(BLOCKS, 2, -1) == 0) != (rows[:, 4:6, None] == 0)).any():
        raise ValueError("inconsistent counts and losses")
    total = rows.sum(0)
    scores, point = contrasts(total)
    omitted = contrasts(total-rows)[1]
    z = omitted-omitted[0]
    se = np.sqrt((BLOCKS-1)/BLOCKS*((z-z.mean(0))**2).sum(0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return scores, point, se, limits, omitted


def decision(left, right):
    if "negative" in (left, right):
        return "failed"
    if left == right == "positive":
        return "supported"
    return "unresolved"


def report(rows):
    scores, point, se, limits, omitted = paired(rows)
    angle, below, above, low, high = rows[:, 1:6].sum(0).astype(np.int64)
    print("angle", angle)
    print("outside", below, above)
    print("groups", low, high)
    labels = [*range(1, RUNS+1), "mean"]
    print("excluded group RMSE_L RMSE_B RMSE_A")
    for group, values in zip(("all", "low", "high"), scores):
        for label, v in zip(labels, np.vstack((values.T, values.mean(1)))):
            print(label, group, *(f"{x:.12f}" for x in v))
    print("excluded contrast estimate SE lower upper omit_min omit_max direction")
    means = []
    for j, name in enumerate(("L-A", "B-A")):
        for i, label in enumerate(labels):
            d = omitted[:, j, i]
            values = point[j, i], se[j, i], *limits[:, j, i], d.min(), d.max()
            sign = direction(se[j, i], *limits[:, j, i])
            print(label, name, *(f"{x:.12f}" for x in values), sign)
            if label == "mean":
                means.append(sign)
    largest = rows[:, 4:6].sum(1).argmax()
    print("omitting largest", int(rows[largest, 0]), *(f"{x:.12f}" for x in omitted[largest, :, -1]))
    print("full prediction", decision(*means))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    args = parser.parse_args()
    if args.blocks and args.blocks.exists():
        parser.error("choose a new block path")
    run = partial(block, triples=other_means())
    starts = range(FIRST, FIRST+BLOCKS*BLOCK, BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((BLOCKS, WIDTH))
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

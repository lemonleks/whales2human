"""Separate histories that stayed above or crossed the cutoff. See above29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1
from choice import choose
from common import GATE
from near import SHIFT, angles, check, projection, restore, summarize
from retain29 import direction, other_means
from rms import H
from same30 import BLOCK, BLOCKS, REPEATS, RUNS, losses


FIRST = 7633078336
CRITICAL = 3.8497752522317668
POPS = ("HH45", "HH50", "LH45", "LH50", "ALL45", "ALL50")
NAMES = ("HH45", "HH50", "LH50", "ALL45", "ALL50", "HHchange", "Difference50",
         "ALLchange", "partHH45", "partHL45", "partHH50", "partLH50", "partHHchange")
LL, LH, HL, HH = range(4)
WIDTH = 10 + 4*2*2*RUNS


def groups(gap):
    """Encode the 0.45 group first, with equality assigned to high."""
    return 2*choose(gap[:, 0]).astype(int) + choose(gap[:, 1])


def choices(triples, upper):
    low, high, constant = triples.T
    full = np.where(upper, high[:, None], low[:, None])
    return np.vstack((np.broadcast_to(constant[:, None], full.shape), full))


def block(first, triples, size=BLOCK, batch=16384):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    row = np.zeros(WIDTH)
    row[0] = first
    sums = row[10:].reshape(4, 2, 2, RUNS)
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        passed = angles(d) < .5
        row[1:3] += passed.sum(0)
        idx = np.flatnonzero(passed.all(1))
        row[3] += len(idx)
        if not len(idx):
            continue
        # Draw residuals only for IDs passing both angle tests.
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        gap, state = summarize(x)
        enough = gap >= GATE
        row[4:6] += enough.sum(0)
        k = np.flatnonzero(enough.all(1))
        if not len(k):
            continue
        group = groups(gap[k])
        row[6:10] += np.bincount(group, minlength=4)
        recent = state[k, :1]
        delta = x[k, :3*OLD].mean(1, keepdims=True)-recent
        upper = [choose(g) for g in gap[k].T]
        weights = [choices(triples, high) for high in upper]
        u = fresh.standard_normal((len(k)*REPEATS, NEW, 3))
        y = ar1(u, H, x[k, -1].repeat(REPEATS, axis=0))
        for j, shift in enumerate(SHIFT):
            # The scorer checks the constant directly. L equals B at every low gap.
            result = losses(y, recent, delta+shift, weights[j])
            constant, both = np.split(result, 2, axis=1)
            lower = np.where(upper[j][:, None], constant, both)
            for g in range(4):
                keep = group == g
                sums[g, j, 0] += lower[keep].sum(0)
                sums[g, j, 1] += both[keep].sum(0)
    return row


def contrasts(totals):
    n = totals[..., 6:10]
    size = n.sum(-1)
    if (n[..., [HH, LH]] <= 0).any():
        raise ValueError("missing upper group or new arrivals")
    sums = totals[..., 10:].reshape(*totals.shape[:-1], 4, 2, 2, RUNS)
    pooled = np.sqrt(sums.sum(-4)/size[..., None, None, None])
    hh = np.sqrt(sums[..., HH, :, :, :]/n[..., HH, None, None, None])
    lh = np.sqrt(sums[..., LH, :, :, :]/n[..., LH, None, None, None])
    rmse = np.concatenate([hh, lh, pooled], axis=-3)
    if not (rmse > 0).all():
        raise ValueError("nonpositive RMSE")
    # The same denominator for all groups makes the contributions additive.
    denom = size[..., None, None]*pooled.sum(-2)
    parts = (sums[..., 1, :]-sums[..., 0, :])/denom[..., None, :, :]
    gain = rmse[..., 1, :]-rmse[..., 0, :]
    check(parts.sum(-3), gain[..., -2:, :])
    h45, h50, _, new50, all45, all50 = np.moveaxis(gain, -2, 0)
    stay45, stay50 = np.moveaxis(parts[..., HH, :, :], -2, 0)
    values = np.stack([h45, h50, new50, all45, all50, h50-h45, new50-h50,
                       all50-all45, stay45, parts[..., HL, 0, :], stay50,
                       parts[..., LH, 1, :], stay50-stay45], axis=-2)
    return rmse, np.concatenate([values, values.mean(-1, keepdims=True)], axis=-1)


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != WIDTH or len(rows) < 2
            or not np.isfinite(rows).all() or (rows < 0).any()
            or (rows[:, :10] != np.floor(rows[:, :10])).any()):
        raise ValueError("invalid block table")
    common = rows[:, 6:10].sum(1)
    if ((rows[:, 1:3] > BLOCK).any() or (rows[:, 3:4] > rows[:, 1:3]).any()
            or (rows[:, 4:6] > rows[:, 3:4]).any() or (common[:, None] > rows[:, 4:6]).any()
            or (rows[:, 4:6].sum(1)-common > rows[:, 3]).any()):
        raise ValueError("inconsistent screen counts")
    loss = rows[:, 10:].reshape(len(rows), 4, 2, 2, RUNS)
    if ((loss.sum((2, 3, 4)) == 0) != (rows[:, 6:10] == 0)).any():
        raise ValueError("inconsistent group counts")
    for g, shift in ((LL, 0), (LL, 1), (LH, 0), (HL, 1)):
        check(loss[:, g, shift, 0], loss[:, g, shift, 1])
    total = rows.sum(0)
    scores, point = contrasts(total)
    omitted = contrasts(total-rows)[1]
    z = omitted-omitted[0]
    se = np.sqrt((len(rows)-1)/len(rows)*((z-z.mean(0))**2).sum(0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return scores, point, se, limits, omitted


def verdict(signs):
    expected = ["negative", "negative", "positive", "negative", "positive"]
    if any(s != "unresolved" and s != e for s, e in zip(signs, expected, strict=True)):
        return "failed"
    return "supported" if signs == expected else "unresolved"


def report(rows):
    if not np.array_equal(rows[:, 0], FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)):
        raise ValueError("wrong block IDs or order")
    rmse, point, se, limits, omitted = paired(rows)
    totals = rows[:, 1:10].sum(0).astype(np.int64)
    print("angle", *totals[:3])
    print("gap", *totals[3:5])
    print("groups", *totals[5:])
    labels = [*range(1, RUNS+1), "mean"]
    print("excluded population RMSE_L RMSE_B")
    for name, panel in zip(POPS, rmse):
        for label, values in zip(labels, np.vstack([panel.T, panel.mean(1)])):
            print(label, name, *(f"{x:.12f}" for x in values))
    print("excluded contrast estimate SE lower upper omit_min omit_max direction")
    signs = []
    for j, name in enumerate(NAMES):
        for k, label in enumerate(labels):
            d = omitted[:, j, k]
            values = point[j, k], se[j, k], *limits[:, j, k], d.min(), d.max()
            sign = direction(se[j, k], *limits[:, j, k])
            print(label, name, *(f"{x:.12f}" for x in values), sign)
            if label == "mean":
                signs.append(sign)
    largest = rows[:, 6:10].sum(1).argmax()
    print("omitting largest", int(rows[largest, 0]), *(f"{x:.12f}" for x in omitted[largest, :, -1]))
    print("full prediction", verdict(signs[:5]))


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

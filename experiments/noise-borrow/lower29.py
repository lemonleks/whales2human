"""Compare changing just the lower weight on separate and common histories. See lower29-plan.md."""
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
from retain29 import direction, other_means
from rms import H, scores
from same30 import BLOCK, BLOCKS, REPEATS, RUNS, losses


FIRST = 7213647936
CRITICAL = 3.8681009327044356
POPS = ("E45", "E50", "M45", "M50")
NAMES = [f"{panel}:{pair}" for panel in (*POPS, "S", "C", "R") for pair in ("P-L", "B-L")]
WIDTH = 13 + len(POPS)*3*RUNS


def groups(gap, cosine):
    """0 means out, 1 lower, 2 upper. Each shift must pass both screens."""
    return np.where(eligible(gap, cosine), 1+choose(gap).astype(int), 0)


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
    sums = row[13:].reshape(4, 3, RUNS)
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        cos = angles(d)
        passed = cos < .5
        row[1:3] += passed.sum(0)
        row[3] += passed.all(1).sum()
        idx = np.flatnonzero(passed.any(1))
        row[4] += len(d)-len(idx)
        if not len(idx):
            continue
        # One unshifted history per surviving ID. Neither shift can affect the last sample.
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        status = np.empty((len(x), 2), dtype=int)
        states = []
        for j, shift in enumerate(SHIFT):
            shifted = x.copy()
            shifted[:, :3*OLD] += shift
            gaps, recent, full = scores(shifted)
            status[:, j] = groups(gaps[:, 1], cos[idx, j])
            states.append((recent, (full-recent)/.75))
        row[4:13] += np.bincount(3*status[:, 0]+status[:, 1], minlength=9)
        ids = np.flatnonzero(status.any(1))
        if not len(ids):
            continue
        # Keep the union in ID order. All rules and both shifts use the same continuations.
        membership = status[ids]
        common = membership.all(1)
        panels = []
        for group in membership.T:
            take = np.flatnonzero(group)
            upper = group[take] == 2
            panels.append((take, upper, choices(triples, upper)))
        u = fresh.standard_normal((len(ids)*REPEATS, NEW, 3))
        y = ar1(u, H, x[ids, -1].repeat(REPEATS, axis=0)).reshape(len(ids), REPEATS, NEW, 3)
        for j, (take, upper, weights) in enumerate(panels):
            if not len(take):
                continue
            b, delta = states[j]
            k = ids[take]
            result = losses(y[take].reshape(-1, NEW, 3), b[k], delta[k], weights)
            p, both = np.split(result, 2, axis=1)
            lower = np.where(upper[:, None], p, both)
            values = np.stack([p, lower, both], axis=1)
            sums[j] += values.sum(0)
            sums[j+2] += values[common[take]].sum(0)
    return row


def counts(rows):
    transitions = rows[..., 4:13].reshape(*rows.shape[:-1], 3, 3)
    lower_upper = transitions[..., 1:, 1:]
    return np.stack([transitions[..., 1:, :].sum(-1), transitions[..., :, 1:].sum(-2),
                     lower_upper.sum(-1), lower_upper.sum(-2)], axis=-2)


def contrasts(totals):
    n = counts(totals)
    if (n <= 0).any() or (totals[..., 13:] <= 0).any():
        raise ValueError("missing gap group or nonpositive score")
    losses_sum = totals[..., 13:].reshape(*totals.shape[:-1], 4, 3, RUNS)
    rmse = np.sqrt(losses_sum / n.sum(-1)[..., None, None])
    effects = rmse[..., [0, 2], :] - rmse[..., 1:2, :]
    separate = effects[..., 1, :, :] - effects[..., 0, :, :]
    common = effects[..., 3, :, :] - effects[..., 2, :, :]
    changes = np.stack([separate, common, separate-common], axis=-3)
    values = np.concatenate([effects, changes], axis=-3).reshape(*totals.shape[:-1], 14, RUNS)
    return rmse, np.concatenate([values, values.mean(-1, keepdims=True)], axis=-1)


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != WIDTH or len(rows) < 2
            or not np.isfinite(rows).all() or (rows < 0).any()
            or (rows[:, :13] != np.floor(rows[:, :13])).any()):
        raise ValueError("invalid block table")
    n = counts(rows).sum(-1)
    if ((rows[:, 4:13].sum(1) != BLOCK).any() or (rows[:, 1:3] > BLOCK).any()
            or (rows[:, 3:4] > rows[:, 1:3]).any() or (n[:, :3] > rows[:, 1:4]).any()):
        raise ValueError("inconsistent screen counts")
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
    expected = ["positive", "negative", "positive", "positive"]
    if any(s != "unresolved" and s != e for s, e in zip(signs, expected, strict=True)):
        return "failed"
    return "supported" if signs == expected else "unresolved"


def report(rows):
    if not np.array_equal(rows[:, 0], FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)):
        raise ValueError("wrong block IDs or order")
    rmse, point, se, limits, omitted = paired(rows)
    totals = rows[:, 1:13].sum(0).astype(np.int64)
    print("angle", *totals[:3])
    for label, row in zip(("out", "low", "high"), totals[3:].reshape(3, 3)):
        print("transition", label, *row)
    labels = [*range(1, RUNS+1), "mean"]
    print("excluded population RMSE_P RMSE_L RMSE_B")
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
    largest = rows[:, 4].argmin()  # Equal block sizes, so the smallest out/out count wins.
    print("omitting largest", int(rows[largest, 0]), *(f"{x:.12f}" for x in omitted[largest, :, -1]))
    print("full prediction", verdict(signs[:4]))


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

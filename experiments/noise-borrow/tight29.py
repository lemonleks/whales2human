"""Test the tight RMS comparison on 256 independent pools. See tight29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rms29 import (BLOCK, LIMIT, NAMES, PER_POOL, POPS, RUNS, TIGHT, WIDTH,
                   contrasts, direction, other_means, pool_row, sizes, verdict)


FIRST, POOLS = 8891369536, 256
CRITICAL = 3.854873462052828


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != WIDTH or len(rows) != POOLS
            or not np.isfinite(rows).all() or (rows < 0).any()
            or not np.array_equal(rows[:, 0], FIRST+PER_POOL*BLOCK*np.arange(POOLS, dtype=np.int64))
            or (rows[:, :11] != np.floor(rows[:, :11])).any()):
        raise ValueError("invalid pool table")
    if ((rows[:, 1:3] > PER_POOL*BLOCK).any() or (rows[:, 3:4] > rows[:, 1:3]).any()
            or (rows[:, 5] < rows[:, 6:8].sum(1)).any() or (rows[:, 8:9] > rows[:, 6:8]).any()
            or (np.diff(rows[:, 3:6]) > 0).any() or (np.diff(rows[:, 8:11]) > 0).any()):
        raise ValueError("inconsistent screen counts")
    sums = rows[:, 17:].reshape(len(rows), len(POPS), 2, RUNS)
    if ((sums == 0) != (sizes(rows) == 0)[..., None, None]).any():
        raise ValueError("inconsistent loss sums")
    total = rows.sum(0)
    scores, point = contrasts(total)
    omitted = contrasts(total-rows)[1]
    z = omitted-omitted[0]
    se = np.sqrt((len(rows)-1)/len(rows)*((z-z.mean(0))**2).sum(0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return scores, point, se, limits, omitted


def primary(signs):
    return verdict(signs[NAMES.index("tightD")])


def report(rows, pairs):
    rmse, point, se, limits, omitted = paired(rows)
    total = rows.sum(0)
    counts = total[:11].astype(np.int64)
    print("angle", *counts[1:4])
    print("gap", *counts[4:6])
    print("groups", *counts[6:8])
    print("pairs", *counts[8:11])
    print("means", *(f"{v:.12f}" for v in total[11:17]/sizes(total)))
    if (pairs.shape != (counts[8], 4) or not np.isfinite(pairs).all()
            or len(np.unique(pairs[:, :2])) != 2*len(pairs)):
        raise ValueError("invalid pair table")
    diff = pairs[:, 2]-pairs[:, 3]
    for name, tol, count in zip(("wide", "tight"), (LIMIT, TIGHT), counts[9:11]):
        mask = abs(diff) <= tol
        g, d = pairs[mask, 2:], diff[mask]
        if len(g) != count:
            raise ValueError("pair counts disagree")
        stats = np.median(abs(d)), abs(d).max(), abs(d).mean(), d.mean(), g.min(), g.max()
        print("distance", name, *(f"{v:.12f}" for v in stats))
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
    largest = rows[:, 10].argmax()
    print("omitting largest", int(rows[largest, 0]), *(f"{x:.12f}" for x in omitted[largest, :, -1]))
    print("full prediction", primary(signs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    parser.add_argument("--pairs", type=Path)
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.blocks, args.pairs) if p]
    if len(set(paths)) != len(paths) or any(p.exists() for p in paths):
        parser.error("choose distinct new output paths")
    run = partial(pool_row, triples=other_means())
    starts = range(FIRST, FIRST+POOLS*PER_POOL*BLOCK, PER_POOL*BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((POOLS, WIDTH))
        pairs = []
        for i, (row, table) in enumerate(pool.map(run, starts), 1):
            rows[i-1] = row
            pairs.append(table)
            print(f"Pools {i}/{POOLS}", file=sys.stderr, flush=True)
    print("tight pairs by pool", *(int(n) for n in rows[:, 10]), file=sys.stderr)
    pairs = np.concatenate(pairs)
    report(rows, pairs)
    for path, values in ((args.blocks, rows), (args.pairs, pairs)):
        if path:
            with path.open("xb") as stream:
                np.save(stream, values, allow_pickle=False)


if __name__ == "__main__":
    main()

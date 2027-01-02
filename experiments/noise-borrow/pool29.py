"""Compare two averaged weights with one averaged constant. See pool29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from same30 import BLOCK, BLOCKS, RUNS, UNITS, block, frozen, paired, verdict


FIRST = 5535926336
TABLE = Path(__file__).with_name("refits-fit.txt")


def other_means():
    # frozen verifies the #5351 digest. Recover its five-decimal integer grid
    # before summation so the held-out entry cancels exactly in each column.
    original = frozen(TABLE)
    indices = np.rint(original*UNITS).astype(np.int64)
    if not np.array_equal(indices/UNITS, original):
        raise ValueError("weights outside the original grid")
    return (indices.sum(axis=0)-indices)/((RUNS-1)*UNITS)


def report(rows):
    expected = FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)
    if not np.array_equal(rows[:, 0], expected):
        raise ValueError("wrong block IDs or order")
    p, b, gain, se, limits, omitted = paired(rows)
    angle, low, high = rows[:, 1:4].sum(axis=0).astype(np.int64)
    print("candidates angle low high eligible", BLOCK*BLOCKS, angle, low, high, low+high)
    print("excluded RMSE_P RMSE_B gain SE lower upper omit_min omit_max verdict")
    for j in range(RUNS+1):
        scores = (p[j], b[j]) if j < RUNS else (p.mean(), b.mean())
        numbers = (*scores, gain[j], se[j], *limits[:, j], omitted[:, j].min(), omitted[:, j].max())
        print(j+1 if j < RUNS else "mean", *(f"{x:.12f}" for x in numbers),
              verdict(se[j], *limits[:, j]))
    print("min max exclusions", gain[:-1].argmin()+1, gain[:-1].argmax()+1)
    largest = rows[:, 2:4].sum(1).argmax()
    print("largest block ID and mean gain without it", int(rows[largest, 0]),
          f"{omitted[largest, -1]:.12f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    args = parser.parse_args()
    if args.blocks and args.blocks.exists():
        parser.error("choose a new block path")
    run = partial(block, triples=other_means())
    starts = range(FIRST, FIRST+BLOCKS*BLOCK, BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((BLOCKS, 4+2*RUNS))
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

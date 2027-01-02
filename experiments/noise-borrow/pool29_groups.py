"""Replay the descriptive breakdown on the 32 prespecified blocks."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pool29 import BLOCK, BLOCKS, FIRST, RUNS, block, other_means
from same30 import check


def groups(first):
    # Setting the other group's split weight equal to P makes its loss
    # difference exactly zero. All three passes use the same histories and futures.
    weights = other_means()
    lower, upper = weights.copy(), weights.copy()
    lower[:, 1] = upper[:, 0] = weights[:, 2]
    both = block(first, weights)
    left = block(first, lower)
    right = block(first, upper)
    check(left[:4+RUNS], both[:4+RUNS])
    check(right[:4+RUNS], both[:4+RUNS])
    return both, left, right


def contributions(rows):
    both, left, right = rows.sum(axis=0)
    n = both[2]+both[3]
    p, b = np.split(both[4:], 2)
    lower, upper = left[4+RUNS:], right[4+RUNS:]
    denom = n*(np.sqrt(p/n)+np.sqrt(b/n))
    parts = (p-np.stack([lower, upper]))/denom
    check(parts.sum(axis=0), np.sqrt(p/n)-np.sqrt(b/n))
    return both[2:4], parts.mean(axis=1)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(groups, range(FIRST, FIRST+BLOCK*BLOCKS, 40*BLOCK)))
    counts, parts = contributions(np.array(rows))
    print("lower upper histories", *map(int, counts))
    print("lower upper total gain", *(f"{v:.12f}" for v in (*parts, parts.sum())))

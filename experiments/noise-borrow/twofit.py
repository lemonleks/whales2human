"""Fit two constants on the #5290 table at the previously chosen cutoff."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import argparse
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice import CUT
from borrow import fmt
from entry import BLOCK, BLOCKS, FIRST, H
from tune import DIGEST, UNITS, grid, predict, replay


def select(sse):
    """One minimum on each side and one on the pooled surface. Prefer lower weights."""
    return np.argmin(np.vstack((sse, sse.sum(axis=0))), axis=1)


def fit(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("expected the original #5290 records with LF endings")
    rows = np.loadtxt(path, skiprows=1, usecols=(0, 6, 10, 11))
    blocks = np.split(rows, np.searchsorted(rows[:, 0], FIRST+BLOCK*np.arange(1, BLOCKS)))
    if len(rows) != 140206 or not all(map(len, blocks)):
        raise ValueError("unexpected development rows")
    high = rows[:, 1] >= CUT
    if not high.any() or high.all():
        raise ValueError("missing development group")
    with ProcessPoolExecutor(max_workers=4) as pool:
        coef = np.concatenate(list(pool.map(replay, blocks)), axis=1)
        print("verified rows", len(rows), flush=True)
        groups = [np.ascontiguousarray(coef[:, mask]) for mask in (~high, high)]
        tasks = [part for g in groups for part in np.array_split(g, 4, axis=1)]
        errors = np.array(list(pool.map(grid, tasks))).reshape(2, 4, -1).sum(axis=1)
    keys = select(errors)
    for name, k, size, sse in zip(("below", "at_or_above", "pooled"), keys,
                                  [groups[0].shape[1], groups[1].shape[1], len(rows)],
                                  [*errors, errors.sum(axis=0)]):
        print(name, size, "weight", k/UNITS, "RMSE", f"{np.sqrt(sse[k]/size):.15f}")
    lo, hi, pooled = keys/UNITS
    if pooled != .07806:
        raise ArithmeticError("pooled optimum changed")
    adaptive = predict(coef, np.where(high, hi, lo))
    constant = predict(coef, pooled)
    loss = (np.column_stack((adaptive, constant))-H)**2
    mse = loss.mean(axis=0)
    rmse = np.sqrt(mse)
    influence = (loss-mse)/(2*rmse)
    print("RMSE adaptive constant", fmt(*rmse))
    print("gain paired_SD", fmt(rmse[1]-rmse[0], np.diff(influence, axis=1).std(ddof=1)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    fit(parser.parse_args().records)

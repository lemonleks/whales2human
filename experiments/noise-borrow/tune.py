"""Replay only the #5290 development histories and fit one constant weight."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, fmt
from common import BLOCK, FIXED
from direction import H, normalize
from entry import FIRST, BLOCKS
from rms import scores


DIGEST = "539c7900f0bbb2a8e6110a1a5f91585cfa917ea89f4e052d48e881626167cbbe"
UNITS = 100000


def coefficients(y, recent, delta):
    """Subtracting w * delta changes endpoint energy but cancels in differences."""
    z = y-recent
    p, q = z[:, :-1], z[:, 1:]
    change = ((p-q)**2).sum(axis=(1, 2))
    a = (p*p+q*q).sum(axis=(1, 2))
    b = -2*((p+q)*delta).sum(axis=(1, 2))
    c = 2*(NEW-1)*(delta*delta).sum(axis=(1, 2))
    if (not np.isfinite([a, b, c, change]).all() or (change <= 0).any()
            or (c <= 0).any() or (a-b*b/(4*c) <= change/2).any()):
        raise ValueError("invalid energy or correlation")
    return np.array([a, b, c, change])


def predict(coef, weight):
    a, b, c, change = coef
    return 1-change/(a+weight*(b+weight*c))


def replay(rows):
    ids = rows[:, 0].astype(np.int64)
    first = FIRST + ((int(ids[0])-FIRST)//BLOCK)*BLOCK
    old, new, axis, slot = (np.random.default_rng([seed, first, 25])
                            for seed in (5135, 5143, 5214, 5238))
    d = normalize(axis.standard_normal((BLOCK, 3)))
    signs = 1-2*slot.integers(2, size=BLOCK, dtype=np.int64)
    # Consume every original innovation. Only retained IDs need the recursion.
    batch = 2048
    parts = []
    for start in range(first, first+BLOCK, batch):
        u = old.standard_normal((batch, 4*OLD, 3))
        idx = ids[(ids >= start) & (ids < start+batch)]-start
        parts.append(u[idx])
    x = ar1(np.concatenate(parts), H)
    x[:, :3*OLD] += (np.sqrt(3)*.50*signs[ids-first, None]*d[ids-first])[:, None]
    gap, recent, _ = scores(x)
    delta = x[:, :3*OLD].mean(axis=1, keepdims=True)-recent
    y = ar1(new.standard_normal((len(ids), NEW, 3)), H, x[:, -1])
    coef = coefficients(y, recent, delta)
    check = np.column_stack((gap[:, 1], predict(coef, 0.), predict(coef, FIXED)))
    if not np.allclose(check, rows[:, 1:], atol=1e-12, rtol=0):
        raise ArithmeticError("development replay disagrees with #5290")
    return coef


def grid(coef, units=UNITS):
    """Sum squared errors for every weight in order, including both endpoints."""
    result = np.empty(units+1)
    for k in range(units+1):
        err = predict(coef, k/units)-H
        result[k] = err @ err
    return result


def fit(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("expected the original #5290 records with LF endings")
    rows = np.loadtxt(path, skiprows=1, usecols=(0, 6, 10, 11))
    blocks = np.split(rows, np.searchsorted(rows[:, 0], FIRST+BLOCK*np.arange(1, BLOCKS)))
    if len(rows) != 140206 or not all(map(len, blocks)):
        raise ValueError("unexpected development rows")
    with ProcessPoolExecutor(max_workers=4) as pool:
        coef = np.concatenate(list(pool.map(replay, blocks)), axis=1)
        print("verified rows", len(rows), flush=True)
        sse = sum(pool.map(grid, np.array_split(coef, 4, axis=1)))
    k = int(sse.argmin())
    tuned = predict(coef, k/UNITS)
    switch = predict(coef, FIXED*(rows[:, 1] >= .580))
    loss = (np.column_stack((tuned, switch))-H)**2
    rmse = np.sqrt(loss.mean(axis=0))
    influence = (loss-loss.mean(axis=0))/(2*rmse)
    print("weights", len(sse), "best", k/UNITS, "RMSE tuned switch", fmt(*rmse))
    print("gain paired_SD", fmt(rmse[0]-rmse[1], np.diff(influence, axis=1).std(ddof=1)))
    for i in sorted({0, 24691, UNITS, max(k-1, 0), k, min(k+1, UNITS)}):
        print(i/UNITS, f"{np.sqrt(sse[i]/len(rows)):.15f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    fit(parser.parse_args().records)

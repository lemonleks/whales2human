"""Refit the two background weights and their pooled competitor. See refits-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from math import comb
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate
from choice import choose
from common import eligible
from near import SHIFT, angles, check, projection, restore
from rms import H, scores
from tune import UNITS, coefficients, predict


FIRST, BLOCK = 2232911936, 327680
RUNS, TRAIN, TEST, REPEATS = 30, 64, 16, 64
FIT_HEADER = "run angle lower upper k_low k_high k_pool"


def starts(run, training):
    if not 1 <= run <= RUNS:
        raise ValueError("invalid run")
    base = FIRST+(run-1)*(TRAIN+TEST)*BLOCK
    split = base+TRAIN*BLOCK
    return range(base, split, BLOCK) if training else range(split, split+TEST*BLOCK, BLOCK)


def measure(y, recent, delta, refs):
    if refs is None:
        coef = coefficients(y, recent, delta)
        for w in (0., 1.):
            check(predict(coef, w), estimate(y-(recent+w*delta)))
        return coef.T
    errors = []
    for ref in refs:
        err = estimate(y-ref.repeat(REPEATS, axis=0))-H
        errors.append((err**2).reshape(len(recent), REPEATS).mean(axis=1))
    return np.column_stack(errors)


def block(first, weights=None, size=BLOCK, batch=16384):
    repeats = 1 if weights is None else REPEATS
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    count = 0
    parts = []
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        # Only the first shift in near.py (0.45) determines either screen.
        c = angles(d)[:, 0]
        idx = np.flatnonzero(c < .5)
        count += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        x[:, :3*OLD] += SHIFT[0]
        gaps, recent, full = scores(x)
        g = gaps[:, 1]
        k = np.flatnonzero(eligible(g, c[idx]))
        if not len(k):
            continue
        b = recent[k]
        delta = (full[k]-b)/.75
        refs = None
        if weights is not None:
            low, high, pooled = weights
            switch = np.where(choose(g[k]), high, low)
            refs = b+pooled*delta, b+switch[:, None, None]*delta
        u = fresh.standard_normal((len(k)*repeats, NEW, 3))
        y = ar1(u, H, x[k, -1].repeat(repeats, axis=0))
        data = measure(y, b, delta, refs)
        ids = np.int64(first+i)+idx[k].astype(np.int64, copy=False)
        parts.append(np.column_stack((ids, g[k], c[idx[k]], data)))
    width = 7 if weights is None else 5
    return count, np.concatenate(parts) if parts else np.empty((0, width))


def collect(pool, starts, weights=None):
    run = partial(block, weights=weights)
    counts, parts = zip(*pool.map(run, starts))
    rows = np.concatenate(parts)
    if (not len(rows) or (np.diff(rows[:, 0]) <= 0).any()
            or not eligible(rows[:, 1], rows[:, 2]).all()):
        raise ValueError("selection or order changed")
    return sum(counts), rows


def best_index(coef, units=UNITS):
    """Prune only intervals whose total squared error has a strict slope sign."""
    a, b, c, v = coef
    vertex = -b/(2*c)

    def energy(w):
        return a+w*(b+w*c)

    def factor(e):
        # d(loss)/d(energy) reaches its maximum at 3v.
        return v*(e-2*v)/e**3

    def candidates(i, j):
        if j == i+1:
            return {i, j}
        left, right = i/units, j/units
        lo = energy(vertex.clip(left, right))
        hi = np.maximum(energy(left), energy(right))
        low = np.minimum(factor(lo), factor(hi))
        high = factor((3*v).clip(lo, hi))
        dl, dr = b+2*c*left, b+2*c*right
        products = (low*dl, high*dl, low*dr, high*dr)
        if np.minimum.reduce(products).sum() > 0:
            return {i}
        if np.maximum.reduce(products).sum() < 0:
            return {j}
        mid = (i+j)//2
        return candidates(i, mid) | candidates(mid, j)

    def loss(k):
        err = predict(coef, k/units)-H
        return err @ err

    k = min(sorted(candidates(0, units)), key=loss)
    if (k and loss(k-1) <= loss(k)) or (k < units and loss(k+1) < loss(k)):
        raise ArithmeticError("neighboring grid point preferred")
    return k


def fit(pool, rows, high):
    coef = rows[:, 3:].T.copy()
    return tuple(pool.map(best_index, (coef[:, ~high], coef[:, high], coef)))


def locked(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != RUNS+1 or lines[0] != FIT_HEADER:
        raise ValueError("invalid training table")
    weights = {}
    for run, line in enumerate(lines[1:], 1):
        number, angle, low, high, a, b, c = map(int, line.split())
        if (number != run or min(low, high) <= 0 or not low+high <= angle <= TRAIN*BLOCK
                or min(a, b, c) < 0 or max(a, b, c) > UNITS):
            raise ValueError("invalid training row")
        weights[run] = np.array([a, b, c])/UNITS
    return weights


def tail(k, p, n=RUNS):
    return sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(k, n+1))


def lower(k):
    """Exact binomial lower endpoint. Use symmetry for the upper endpoint."""
    if k == 0:
        return 0.
    a, b = 0., 1.
    for _ in range(60):
        p = (a+b)/2
        if tail(k, p) < .025:
            a = p
        else:
            b = p
    return (a+b)/2


def fmt(*values):
    return " ".join(f"{x:.12f}" for x in values)


def summarize(rmse):
    if rmse.shape != (RUNS, 2) or not np.isfinite(rmse).all():
        raise ValueError("incomplete test")
    g = rmse[:, 0]-rmse[:, 1]
    wins, losses = int((g > 0).sum()), int((g < 0).sum())
    p = min(1., 2*tail(max(wins, losses), .5))
    print("switch wins ties losses", wins, RUNS-wins-losses, losses)
    print("exact p", fmt(p), "win limits", fmt(lower(wins), 1-lower(RUNS-wins)))
    print("mean RMSE C U", fmt(*rmse.mean(axis=0)))
    mean, se = g.mean(), g.std(ddof=1)/np.sqrt(RUNS)
    band = 2.045229642*se
    print("gain SE t limits", fmt(mean, se, mean-band, mean+band))
    print("median", fmt(np.median(g)))
    print("min max by run", g.argmin()+1, fmt(g.min()), g.argmax()+1, fmt(g.max()))
    omitted = (g.sum()-g)/(RUNS-1)
    remaining = wins-(g > 0)
    print("omit wins", remaining.min(), remaining.max(), "means", fmt(omitted.min(), omitted.max()))
    print("winner", "switch" if wins >= 21 else "constant" if losses >= 21 else "unresolved")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["train", "test"])
    parser.add_argument("--records", type=Path)
    args = parser.parse_args()
    training = args.stage == "train"
    if not training:
        weights = locked(Path(__file__).with_name("refits-fit.txt"))
    if args.records:
        args.records.mkdir(exist_ok=True)
    print(FIT_HEADER if training else "run angle lower upper rmse_C rmse_U gain")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for run in range(1, RUNS+1):
            indices = starts(run, training)
            angle, rows = collect(pool, indices, None if training else weights[run])
            high = choose(rows[:, 1])
            counts = (run, angle, int((~high).sum()), int(high.sum()))
            if not min(counts) or not np.isfinite(rows).all():
                raise ValueError("invalid group")
            if training:
                print(*counts, *fit(pool, rows, high), flush=True)
            else:
                rmse = np.sqrt(rows[:, 3:].mean(axis=0))
                results.append(rmse)
                print(*counts, fmt(*rmse, rmse[0]-rmse[1]), flush=True)
            if args.records:
                with (args.records/f"{args.stage}-{run:02d}.npy").open("xb") as out:
                    np.save(out, rows, allow_pickle=False)
    if not training:
        summarize(np.array(results))


if __name__ == "__main__":
    main()

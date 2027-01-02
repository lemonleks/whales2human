"""Score the frozen #5351 rules on one shared panel. See same30-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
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


FIRST, BLOCK, BLOCKS = 3019343936, 327680, 1280
RUNS, REPEATS = 30, 64
CRITICAL = 3.160322968320392
TABLE = Path(__file__).with_name("same30-fit.txt")
DIGEST = "6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6"


def frozen(path=TABLE):
    # Normalize the checkout's line endings before checking the published LF digest.
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("expected the original #5351 weight table")
    rows = np.loadtxt(data.splitlines(), skiprows=1, dtype=np.int64)
    if (rows.shape != (RUNS, 7) or not np.array_equal(rows[:, 0], np.arange(1, RUNS+1))
            or (rows[:, 4:] < 0).any() or (rows[:, 4:] > UNITS).any()):
        raise ValueError("invalid frozen weights")
    return rows[:, 4:]/UNITS


def losses(y, recent, delta, weights, repeats=REPEATS):
    """Reuse the same continuation coefficients across all 60 estimates."""
    n = len(recent)
    if (y.shape != (n*repeats, NEW, 3) or recent.shape != (n, 1, 3)
            or delta.shape != recent.shape or weights.shape != (2*RUNS, n)):
        raise ValueError("inconsistent scoring shapes")
    b = recent.repeat(repeats, axis=0)
    d = delta.repeat(repeats, axis=0)
    coef = coefficients(y, b, d).reshape(4, n, repeats)
    direct = estimate(y-(b+weights[0, 0]*d))
    check(predict(coef, weights[0, 0]).ravel(), direct)
    result = np.empty((n, 2*RUNS))
    for j, w in enumerate(weights):
        r = predict(coef, w[:, None])
        if not np.isfinite(r).all() or (abs(r) >= 1).any():
            raise ValueError("invalid correlation")
        result[:, j] = ((r-H)**2).mean(axis=1)
    return result


def block(first, triples, size=BLOCK, batch=16384):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    low, high, pooled = triples.T
    row = np.zeros(4+2*RUNS)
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
        row[4:] += losses(y, b, (full[k]-b)/.75, weights).sum(axis=0)
    return row


def contrasts(totals):
    """Compute RMSE before averaging over triples, using actual group counts."""
    if (totals[..., 2:4] <= 0).any() or (totals[..., 4:] <= 0).any():
        raise ValueError("missing group or nonpositive RMSE")
    n = totals[..., 2:4].sum(axis=-1, keepdims=True)
    c, u = np.split(np.sqrt(totals[..., 4:]/n), 2, axis=-1)
    gain = c-u
    return c, u, np.concatenate((gain, gain.mean(axis=-1, keepdims=True)), axis=-1)


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != 4+2*RUNS or len(rows) < 2
            or not np.isfinite(rows).all() or (rows < 0).any()
            or (rows[:, 1] > BLOCK).any() or (rows[:, 2:4].sum(1) > rows[:, 1]).any()):
        raise ValueError("invalid block table")
    total = rows.sum(axis=0)
    c, u, point = contrasts(total)
    # Omitting the same block everywhere retains covariance across the 30 fits.
    omitted = contrasts(total-rows)[2]
    m = len(rows)
    # Center differences so identical omissions give exactly zero variance.
    z = omitted-omitted[0]
    se = np.sqrt((m-1)/m*((z-z.mean(axis=0))**2).sum(axis=0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return c, u, point, se, limits, omitted


def verdict(se, lower, upper):
    if se > 0 and lower > 0:
        return "switch"
    if se > 0 and upper < 0:
        return "constant"
    return "unresolved"


def report(rows):
    expected = FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)
    if not np.array_equal(rows[:, 0], expected):
        raise ValueError("wrong block IDs or order")
    c, u, point, se, limits, omitted = paired(rows)
    angle, low, high = rows[:, 1:4].sum(axis=0).astype(np.int64)
    print("candidates angle low high eligible", BLOCK*BLOCKS, angle, low, high, low+high)
    print("run RMSE_C RMSE_U gain SE lower upper omit_min omit_max verdict")
    for j in range(RUNS+1):
        values = (c[j], u[j]) if j < RUNS else (c.mean(), u.mean())
        numbers = (*values, point[j], se[j], *limits[:, j], omitted[:, j].min(), omitted[:, j].max())
        print(j+1 if j < RUNS else "mean", *(f"{x:.12f}" for x in numbers),
              verdict(se[j], *limits[:, j]))
    g = point[:-1]
    print("positive ties negative", (g > 0).sum(), (g == 0).sum(), (g < 0).sum())
    print("min max runs", g.argmin()+1, g.argmax()+1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    args = parser.parse_args()
    if args.blocks and args.blocks.exists():
        parser.error("choose a new block path")
    run = partial(block, triples=frozen())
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

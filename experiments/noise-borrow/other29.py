"""Test lower weights from the other 29 fits. Adapted from #5393, see other29-plan.md."""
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


FIRST, BLOCK, BLOCKS = 4697065536, 327680, 1280
RUN = np.arange(1, 31)
RUNS, REPEATS = len(RUN), 64
NAMES = ("M-A", "F-A")
CRITICAL = 3.3585955362650326
TABLE = Path(__file__).with_name("same30-fit.txt")
DIGEST = "6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6"


def frozen(path=TABLE):
    # Normalize the checkout's line endings before checking the published LF digest.
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("expected the original #5351 weight table")
    rows = np.loadtxt(data.splitlines(), skiprows=1, dtype=np.int64)
    if (rows.shape != (RUNS, 7) or not np.array_equal(rows[:, 0], RUN)
            or (rows[:, 4:] < 0).any() or (rows[:, 4:] > UNITS).any()):
        raise ValueError("invalid frozen weights")
    return rows[:, 4:]


def select(triples, upper):
    """Stack M, A and F in fit order, keeping all three upper weights identical."""
    if triples.shape != (RUNS, 3):
        raise ValueError("expected all 30 fitted triples")
    low, high, pooled = triples.T
    # Remove one integer index before dividing, with no rounding to the fit grid.
    others = (low.sum()-low)/((RUNS-1)*UNITS)
    below = np.concatenate(((pooled+low)/(2*UNITS), others, low/UNITS))
    above = np.tile(high/UNITS, 3)
    return np.where(upper, above[:, None], below[:, None])


def losses(y, recent, delta, weights, repeats=REPEATS):
    """Reuse the same continuation coefficients across all three rules."""
    n = len(recent)
    if (y.shape != (n*repeats, NEW, 3) or recent.shape != (n, 1, 3)
            or delta.shape != recent.shape or weights.shape != (3*RUNS, n)):
        raise ValueError("inconsistent scoring shapes")
    b = recent.repeat(repeats, axis=0)
    d = delta.repeat(repeats, axis=0)
    coef = coefficients(y, b, d).reshape(4, n, repeats)
    direct = estimate(y-(b+weights[0].repeat(repeats)[:, None, None]*d))
    check(predict(coef, weights[0, :, None]).ravel(), direct)
    result = np.empty((n, 3*RUNS))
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
    row = np.zeros(4+3*RUNS)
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
        weights = select(triples, upper)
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
    errors = np.sqrt(totals[..., 4:]/n)
    m, a, f = np.split(errors, 3, axis=-1)
    effects = np.stack([m-a, f-a], axis=-1)
    return errors, np.concatenate([effects, effects.mean(axis=-2, keepdims=True)], axis=-2)


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != 4+3*RUNS or len(rows) < 2
            or not np.isfinite(rows).all() or (rows < 0).any()
            or (rows[:, 1] > BLOCK).any() or (rows[:, 2:4].sum(1) > rows[:, 1]).any()):
        raise ValueError("invalid block table")
    total = rows.sum(axis=0)
    errors, point = contrasts(total)
    # Omitting the same block everywhere retains covariance across the 30 fits.
    omitted = contrasts(total-rows)[1]
    m = len(rows)
    # Center differences so identical omissions give exactly zero variance.
    z = omitted-omitted[0]
    se = np.sqrt((m-1)/m*((z-z.mean(axis=0))**2).sum(axis=0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return errors.reshape(3, RUNS).T, point, se, limits, omitted


def direction(se, lower, upper):
    if se > 0 and lower > 0:
        return "positive"
    if se > 0 and upper < 0:
        return "negative"
    return "unresolved"


def decision(ma, fa):
    if ma == fa == "positive":
        return "supported"
    if "negative" in (ma, fa):
        return "failed"
    return "unresolved"


def report(rows):
    expected = FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)
    if not np.array_equal(rows[:, 0], expected):
        raise ValueError("wrong block IDs or order")
    errors, point, se, limits, omitted = paired(rows)
    angle, low, high = rows[:, 1:4].sum(axis=0).astype(np.int64)
    print("candidates angle low high eligible", BLOCK*BLOCKS, angle, low, high, low+high)
    labels = [*RUN, "mean"]
    signs = [[direction(se[i, j], *limits[:, i, j]) for j in range(len(NAMES))]
             for i in range(RUNS+1)]
    print("run RMSE_M RMSE_A RMSE_F prediction")
    for label, scores3, row in zip(labels, np.vstack([errors, errors.mean(0)]), signs):
        print(label, *(f"{x:.12f}" for x in scores3), decision(*row))
    print("run contrast estimate SE lower upper omit_min omit_max direction")
    for j, name in enumerate(NAMES):
        for i, label in enumerate(labels):
            d = omitted[:, i, j]
            values = (point[i, j], se[i, j], *limits[:, i, j], d.min(), d.max())
            print(label, name, *(f"{x:.12f}" for x in values), signs[i][j])
        outcomes = [row[j] for row in signs[:-1]]
        print(name, "positive unresolved negative", outcomes.count("positive"),
              outcomes.count("unresolved"), outcomes.count("negative"))
        gain = point[:-1, j]
        print(name, "min max runs", RUN[gain.argmin()], RUN[gain.argmax()])
    print("mean prediction", decision(*signs[-1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    args = parser.parse_args()
    if args.blocks and args.blocks.exists():
        parser.error("choose a new block path")
    run = partial(block, triples=frozen())
    starts = range(FIRST, FIRST+BLOCKS*BLOCK, BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((BLOCKS, 4+3*RUNS))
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

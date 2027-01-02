"""Change one side of the frozen switch at a time. See sides45-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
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


FIRST, BLOCK, BLOCKS = 3438774336, 327680, 1280
REPEATS, CRITICAL = 64, 2.8119135814648994
# Rows 11 and 22 of #5351, in lower, upper, pooled order.
TRIPLES = np.array([[12487, 30387, 14180], [13512, 28204, 14413]])/UNITS
LABELS = ("L11", "H11", "D11", "L22", "H22", "D22",
          "delta_L", "delta_H", "delta_D", "delta_L_minus_H")


def assign(upper):
    """Return C, L, H and U for both runs before drawing continuations."""
    rows = []
    for low, high, pooled in TRIPLES:
        rows.extend((np.full(len(upper), pooled), np.where(upper, pooled, low),
                     np.where(upper, high, pooled), np.where(upper, high, low)))
    return np.array(rows)


def check_additivity(mse):
    c, low, high, both = np.moveaxis(mse, -1, 0)
    check((c-low)+(c-high), c-both)


def losses(y, recent, delta, weights, upper, repeats=REPEATS):
    n = len(recent)
    if (y.shape != (n*repeats, NEW, 3) or recent.shape != (n, 1, 3)
            or delta.shape != recent.shape or weights.shape != (8, n) or upper.shape != (n,)):
        raise ValueError("inconsistent scoring shapes")
    b = recent.repeat(repeats, axis=0)
    d = delta.repeat(repeats, axis=0)
    coef = coefficients(y, b, d).reshape(4, n, repeats)
    check(predict(coef, TRIPLES[0, 2]).ravel(), estimate(y-(b+TRIPLES[0, 2]*d)))
    result = np.empty((n, 8))
    for j, w in enumerate(weights):
        r = predict(coef, w[:, None])
        if not np.isfinite(r).all() or (abs(r) >= 1).any():
            raise ValueError("invalid correlation")
        result[:, j] = ((r-H)**2).mean(axis=1)
    c, low, high, both = result.reshape(n, 2, 4).T
    check(low[:, upper], c[:, upper])
    check(high[:, ~upper], c[:, ~upper])
    check(np.where(upper, high, low), both)
    return result


def block(first, size=BLOCK, batch=16384):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    row = np.zeros(12)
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
        weights = assign(upper)
        u = fresh.standard_normal((len(k)*REPEATS, NEW, 3))
        y = ar1(u, H, x[k, -1].repeat(REPEATS, axis=0))
        b = recent[k]
        row[4:] += losses(y, b, (full[k]-b)/.75, weights, upper).sum(axis=0)
    if row[2:4].sum():
        check_additivity(row[4:].reshape(2, 4)/row[2:4].sum())
    return row


def contrasts(totals):
    """Use the full eligible count for each component, including unchanged rows."""
    counts = totals[..., 2:4]
    if (counts <= 0).any():
        raise ValueError("missing group")
    mse = totals[..., 4:]/counts.sum(axis=-1, keepdims=True)
    mse = mse.reshape(*mse.shape[:-1], 2, 4)
    check_additivity(mse)
    gains = mse[..., :1]-mse[..., 1:]
    diff = gains[..., 1, :]-gains[..., 0, :]
    values = np.concatenate((gains[..., 0, :], gains[..., 1, :], diff,
                             diff[..., :1]-diff[..., 1:2]), axis=-1)
    return mse, values


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != 12 or len(rows) < 2
            or not np.isfinite(rows).all() or (rows < 0).any()
            or (rows[:, 1] > BLOCK).any() or (rows[:, 2:4].sum(1) > rows[:, 1]).any()):
        raise ValueError("invalid block table")
    total = rows.sum(axis=0)
    mse, point = contrasts(total)
    omitted = contrasts(total-rows)[1]
    # Subtraction before centering keeps identical omissions exactly tied.
    z = omitted-omitted[0]
    m = len(rows)
    se = np.sqrt((m-1)/m*((z-z.mean(axis=0))**2).sum(axis=0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return mse, point, se, limits, omitted


def signs(se, limits):
    return np.where((se > 0) & (limits[0] > 0), "positive",
                    np.where((se > 0) & (limits[1] < 0), "negative", "unresolved"))


def primary(low, high):
    if low == "negative" and high == "positive":
        return "supported"
    if low == "positive" or high == "negative":
        return "refuted"
    return "unresolved"


def fmt(*numbers):
    return " ".join(f"{x:.14f}" for x in numbers)


def report(rows):
    if not np.array_equal(rows[:, 0], FIRST+BLOCK*np.arange(BLOCKS, dtype=np.int64)):
        raise ValueError("wrong block IDs or order")
    mse, point, se, limits, omitted = paired(rows)
    angle, low, high = rows[:, 1:4].sum(axis=0).astype(np.int64)
    print("candidates angle low high eligible", BLOCK*BLOCKS, angle, low, high, low+high)
    print("run MSE_C MSE_L MSE_H MSE_U")
    for run, row in zip((11, 22), mse, strict=True):
        print(run, fmt(*row))
    decisions = signs(se, limits)
    print("contrast gain SE lower upper omit_min omit_max sign")
    for j, name in enumerate(LABELS):
        print(name, fmt(point[j], se[j], *limits[:, j], omitted[:, j].min(), omitted[:, j].max()),
              decisions[j])
    n = rows[:, 2:4].sum(axis=1)
    active = rows[n > 0]
    for run, col in ((11, 4), (22, 8)):
        gain = (active[:, col]-active[:, col+3])/n[n > 0]
        for label, i in (("min", gain.argmin()), ("max", gain.argmax())):
            print("block", run, label, int(active[i, 0]), fmt(gain[i]))
    print("offset_11", primary(*decisions[:2]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    args = parser.parse_args()
    if args.blocks and args.blocks.exists():
        parser.error("choose a new block path")
    starts = range(FIRST, FIRST+BLOCKS*BLOCK, BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((BLOCKS, 12))
        for i, row in enumerate(pool.map(block, starts), 1):
            rows[i-1] = row
            if i % 64 == 0:
                print(f"Blocks {i}/{BLOCKS}", file=sys.stderr, flush=True)
    report(rows)
    if args.blocks:
        with args.blocks.open("xb") as stream:
            np.save(stream, rows, allow_pickle=False)


if __name__ == "__main__":
    main()

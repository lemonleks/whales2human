"""Challenge the 0.45 constant with two fitted weights. See split45-plan.md."""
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
from tune import UNITS, coefficients, grid, predict
from tuned import primary, sensitivity, verdict


TRAIN, BLOCK = 1876396096, 327680
FIT_BLOCKS, TEST_BLOCKS = 64, 512
TEST = 2065139776
REPEATS = 64
POOLED = 14859
OLD_PAIR = (.07806, .21013)
DIGEST = "1b830093881a59887d4fa2dd700b9d7791caa2ec2100114bc244e6e4f6765ae1"


def fmt(*values):
    return " ".join(f"{x:.12f}" for x in values)


def locked_indices(path):
    key, low, high = path.read_text(encoding="utf-8").splitlines()[0].split()
    pair = int(low), int(high)
    if key != "grid_indices" or not all(0 <= k <= UNITS for k in pair):
        raise ValueError("invalid fitted indices")
    return pair


def measure(y, recent, delta, gap, pair, repeats):
    """Training also returns the four coefficients needed for the two grid searches."""
    n = len(gap)
    if (y.shape != (n*repeats, NEW, 3) or recent.shape != (n, 1, 3)
            or delta.shape != recent.shape or (pair is None and repeats != 1)):
        raise ValueError("inconsistent score inputs")
    low, high = OLD_PAIR if pair is None else pair
    switch = np.where(choose(gap), high, low)
    estimates = []
    for w in (POOLED/UNITS, switch[:, None, None]):
        ref = recent+w*delta
        estimates.append(estimate(y-ref.repeat(repeats, axis=0)))
    loss = ((np.column_stack(estimates)-H)**2).reshape(n, repeats, 2).mean(axis=1)
    if pair is not None:
        return loss
    coef = coefficients(y, recent, delta)
    check(estimates[0], predict(coef, POOLED/UNITS))
    check(estimates[1], predict(coef, switch))
    return np.column_stack((loss, coef.T))


def block(first, pair=None, size=BLOCK, batch=8192):
    repeats = 1 if pair is None else REPEATS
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
        u = fresh.standard_normal((len(k)*repeats, NEW, 3))
        y = ar1(u, H, x[k, -1].repeat(repeats, axis=0))
        data = measure(y, b, delta, g[k], pair, repeats)
        ids = np.int64(first+i)+idx[k].astype(np.int64, copy=False)
        parts.append(np.column_stack((ids, g[k], c[idx[k]], data)))
    width = 9 if pair is None else 5
    return count, np.concatenate(parts) if parts else np.empty((0, width))


def collect(pool, starts, pair=None):
    run = partial(block, pair=pair)
    counts, parts = zip(*pool.map(run, starts))
    sizes = np.array([len(part) for part in parts])
    rows = np.concatenate(parts)
    if (not len(rows) or (np.diff(rows[:, 0]) <= 0).any()
            or not eligible(rows[:, 1], rows[:, 2]).all()):
        raise ValueError("selection or order changed")
    return sum(counts), sizes, rows


def verify_training(rows, reference):
    high = choose(rows[:, 1])
    if (len(rows), high.sum()) != (158720, 9674):
        raise ValueError("unexpected training groups")
    if reference is not None:
        if sha256(reference.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("expected the original #5336 training table with LF endings")
        old = np.loadtxt(reference, skiprows=1)
        if (old.shape != rows[:, :5].shape or not np.array_equal(rows[:, 0], old[:, 0])
                or not np.array_equal(high, choose(old[:, 1]))):
            raise ValueError("training IDs or assignments changed")
        check(rows[:, 1:5], old[:, 1:5])
    return high


def select(curves):
    if curves.shape[0] != 2 or not np.isfinite(curves).all():
        raise ValueError("invalid training curves")
    # Sum squared errors before minimizing so each history gets equal weight.
    return curves.argmin(axis=1), curves.sum(axis=0).argmin()


def fit(pool, rows, reference):
    high = verify_training(rows, reference)
    coef = rows[:, 5:].T.copy()
    curves = []
    for mask in (~high, high):
        parts = np.array_split(coef[:, mask], 4, axis=1)
        curves.append(sum(pool.map(grid, parts)))
    pair, pooled = select(np.array(curves))
    if pooled != POOLED:
        raise ArithmeticError("pooled optimum disagrees with #5336")
    print("grid_indices", *pair)
    print("pooled", pooled)
    for label, k, curve, n in zip(("low", "high"), pair, curves,
                                   ((~high).sum(), high.sum()), strict=True):
        for j in sorted({max(0, k-1), k, min(UNITS, k+1), POOLED}):
            print(label, j, "RMSE", f"{np.sqrt(curve[j]/n):.15f}")
    out = rows[:, :5].copy()
    out[:, 4] = (predict(coef, np.where(high, pair[1], pair[0])/UNITS)-H)**2
    check(out[:, 4].sum()/len(rows), sum(c[k] for c, k in zip(curves, pair))/len(rows))
    return out


def report(rows, sizes, starts):
    high = choose(rows[:, 1])
    loss = rows[:, 3:]
    print("RMSE C U", fmt(*np.sqrt(loss.mean(axis=0))))
    for name, mask in (("below", ~high), ("at_or_above", high)):
        print(name, mask.sum(), "RMSE C U",
              fmt(*np.sqrt(loss[mask].mean(axis=0))) if mask.any() else "none")
    if starts.start == TRAIN:
        return
    # The #5326 helpers expect the switch before the constant.
    point, se, limits = primary(loss[:, ::-1])
    omitted, boot = sensitivity(loss[:, ::-1], sizes, first=starts.start)
    print("gain SE limits", fmt(point, se, *limits))
    save = loss[:, 0]-loss[:, 1]
    print("switch wins ties losses", (save > 0).sum(), (save == 0).sum(), (save < 0).sum())
    for kind, change in (("saving", save), ("cost", -save)):
        j = change.argmax()
        print(kind, f"{int(rows[j, 0])} {fmt(change[j])}" if change[j] > 0 else "none")
    print("omit range", fmt(omitted.min(), omitted.max()), "first ID",
          starts[abs(omitted-point).argmax()])
    print("bootstrap limits", fmt(*np.quantile(boot, [.025, .975])))
    print("winner", verdict(limits, se, high))


def save(path, rows):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        np.savetxt(f, rows, fmt=["%d"]+["%.15f"]*4, comments="",
                   header="id gap cosine mse_C mse_U")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["train", "test"])
    parser.add_argument("--reference", type=Path, help="optional #5336 training table")
    parser.add_argument("--records", type=Path)
    args = parser.parse_args()
    if args.records and args.records.exists():
        parser.error("choose a new records path")
    if args.reference and args.stage != "train":
        parser.error("reference is for training only")
    with ProcessPoolExecutor(max_workers=4) as pool:
        if args.stage == "train":
            starts = range(TRAIN, TRAIN+FIT_BLOCKS*BLOCK, BLOCK)
            count, sizes, training = collect(pool, starts)
            rows = fit(pool, training, args.reference)
        else:
            pair = locked_indices(Path(__file__).with_name("split45-fit.txt"))
            print("grid_indices", *pair)
            starts = range(TEST, TEST+TEST_BLOCKS*BLOCK, BLOCK)
            count, sizes, rows = collect(pool, starts, np.array(pair)/UNITS)
    print("candidates", BLOCK*len(starts), "angle", count, "eligible", len(rows))
    report(rows, sizes, starts)
    if args.records:
        save(args.records, rows)


if __name__ == "__main__":
    main()

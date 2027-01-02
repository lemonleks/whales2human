"""Train one constant at 0.45, then challenge the frozen switch. See local-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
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
TEST = TRAIN + FIT_BLOCKS*BLOCK
REPEATS = 64
LOW, HIGH = .07806, .21013


def fmt(*values):
    return " ".join(f"{x:.12f}" for x in values)


def locked_index(path):
    label, value = path.read_text(encoding="utf-8").splitlines()[0].split()
    if label != "grid_index" or not 0 <= int(value) <= UNITS:
        raise ValueError("invalid fitted grid index")
    return int(value)


def measure(y, recent, delta, gap, weight, repeats):
    """Average errors within histories. The array order is constant, switch."""
    n = len(gap)
    if (y.shape != (n*repeats, NEW, 3) or recent.shape != (n, 1, 3)
            or delta.shape != recent.shape or not 0 <= weight <= 1):
        raise ValueError("inconsistent score inputs")
    switch = np.where(choose(gap), HIGH, LOW)
    estimates = []
    for w in (weight, switch[:, None, None]):
        ref = recent+w*delta
        estimates.append(estimate(y-ref.repeat(repeats, axis=0)))
    if repeats == 1:
        # Check the fast training formula against direct centering at both decisions.
        coef = coefficients(y, recent, delta)
        check(estimates[0], predict(coef, weight))
        check(estimates[1], predict(coef, switch))
    loss = (np.column_stack(estimates)-H)**2
    return loss.reshape(n, repeats, 2).mean(axis=1)


def block(first, weight=None, repeats=1, size=BLOCK, batch=8192):
    """Return coefficients for the grid, or directly scored rows for a fixed weight."""
    if repeats < 1 or (weight is None and repeats != 1):
        raise ValueError("grid fitting requires one continuation")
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
        if weight is None:
            data = coefficients(y, b, delta).T
        else:
            data = measure(y, b, delta, g[k], weight, repeats)
        parts.append(np.column_stack((first+i+idx[k], g[k], c[idx[k]], data)))
    width = 7 if weight is None else 5
    return count, np.concatenate(parts) if parts else np.empty((0, width))


def collect(pool, starts, weight=None, repeats=1):
    run = partial(block, weight=weight, repeats=repeats)
    counts, parts = zip(*pool.map(run, starts))
    sizes = np.array([len(part) for part in parts])
    rows = np.concatenate(parts)
    if (not len(rows) or (np.diff(rows[:, 0]) <= 0).any()
            or not eligible(rows[:, 1], rows[:, 2]).all()):
        raise ValueError("selection or order changed")
    return sum(counts), sizes, rows


def fit(pool, starts):
    count, _, training = collect(pool, starts)
    coef = training[:, 3:].T.copy()
    sse = sum(pool.map(grid, np.array_split(coef, 4, axis=1)))
    if not np.isfinite(sse).all():
        raise ValueError("nonfinite grid loss")
    k = int(sse.argmin())
    print("grid_index", k)
    for j in sorted({max(0, k-1), k, min(UNITS, k+1), round(LOW*UNITS)}):
        print("grid", j, "RMSE", f"{np.sqrt(sse[j]/len(training)):.15f}")
    # Regenerate the same training sample instead of keeping all waveforms in RAM.
    angles_seen, sizes, rows = collect(pool, starts, k/UNITS)
    if angles_seen != count or not np.array_equal(training[:, :3], rows[:, :3]):
        raise ArithmeticError("training sample changed")
    check(rows[:, 3].mean(), sse[k]/len(rows))
    return angles_seen, sizes, rows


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["train", "test"])
    parser.add_argument("--records", type=Path)
    args = parser.parse_args()
    if args.records and args.records.exists():
        parser.error("choose a new records path")
    with ProcessPoolExecutor(max_workers=4) as pool:
        if args.stage == "train":
            starts = range(TRAIN, TEST, BLOCK)
            count, sizes, rows = fit(pool, starts)
        else:
            k = locked_index(Path(__file__).with_name("local-fit.txt"))
            print("grid_index", k)
            starts = range(TEST, TEST+TEST_BLOCKS*BLOCK, BLOCK)
            count, sizes, rows = collect(pool, starts, k/UNITS, REPEATS)
    print("candidates", BLOCK*len(starts), "angle", count, "eligible", len(rows))
    report(rows, sizes, starts)
    if args.records:
        with args.records.open("x", encoding="utf-8", newline="\n") as f:
            np.savetxt(f, rows, fmt=["%d"]+["%.15f"]*4, comments="",
                       header="id gap cosine mse_C mse_U")


if __name__ == "__main__":
    main()

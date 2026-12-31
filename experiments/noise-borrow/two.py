"""Test two frozen weights against the pooled constant. See two-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt
from choice import choose, cosine, projection, restore
from common import eligible
from rms import H, scores


FIRST, BLOCK, BLOCKS = 1272416320, 1 << 19, 512
LOW, HIGH, POOLED = .06191, .21013, .07806
Z = 1.959963984540054


def weights(gap):
    return np.where(choose(gap), HIGH, LOW)


def measure(y, b, delta, w):
    low, high, constant = [estimate(y-(b+k*delta)) for k in (LOW, HIGH, POOLED)]
    return np.column_stack((np.where(w == HIGH, high, low), constant, low, high))


def shuffled_rmse(both, share):
    """Root of expected MSE under uniform reassignment of the same decisions."""
    lo, hi = ((both-H)**2).mean(axis=0)
    return np.sqrt((1-share)*lo+share*hi)


def block(first, size=BLOCK, batch=32768):
    _, _, chol = projection()
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    count = 0
    parts = []
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        c = cosine(d)
        idx = np.flatnonzero(c < .5)
        count += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        gaps, recent, full = scores(x)
        g = gaps[:, 1]
        keep = eligible(g, c[idx])
        if not keep.any():
            continue
        w = weights(g[keep])
        b = recent[keep]
        # The full mean assigns 75% of its weight to the older segment.
        delta = (full[keep]-b)/.75
        y = ar1(fresh.standard_normal((len(w), NEW, 3)), H, x[keep, -1])
        parts.append(np.column_stack((first+i+idx[keep], g[keep], c[idx[keep]], w,
                                      measure(y, b, delta, w))))
    return count, np.concatenate(parts) if parts else np.empty((0, 8))


def primary(loss):
    """Columns are adaptive then constant. Positive gain favors two weights."""
    if (loss.shape != (len(loss), 2) or len(loss) < 2 or not np.isfinite(loss).all()
            or (loss < 0).any()):
        raise ValueError("invalid paired losses")
    mse = loss.mean(axis=0)
    rmse = np.sqrt(mse)
    if (rmse <= 0).any():
        raise ValueError("undefined RMSE derivative")
    influence = (loss[:, 1]-mse[1])/(2*rmse[1]) - (loss[:, 0]-mse[0])/(2*rmse[0])
    se = influence.std(ddof=1)/np.sqrt(len(loss))
    point = rmse[1]-rmse[0]
    return point, se, point + np.array([-Z, Z])*se


def verdict(limits, se, high):
    if se <= 0 or not high.any() or high.all():
        return "unresolved"
    if limits[0] > 0:
        return "adaptive"
    return "constant" if limits[1] < 0 else "unresolved"


def sensitivity(loss, sizes, draws=20000, first=FIRST):
    """Keep both decisions frozen and weight by the actual number of survivors."""
    if len(sizes) < 2 or min(sizes) <= 0 or sum(sizes) != len(loss):
        raise ValueError("invalid block counts")
    sums = np.add.reduceat(loss, np.cumsum(sizes)-sizes, axis=0)
    totals = np.column_stack((sizes, sums))
    omitted = totals.sum(axis=0)-totals
    rng = np.random.default_rng([5135, first, 90])
    sample = np.empty((draws, 3))
    for i in range(0, draws, 256):
        idx = rng.integers(len(sizes), size=(min(draws-i, 256), len(sizes)), dtype=np.int64)
        sample[i:i+256] = totals[idx].sum(axis=1)

    def gain(rows):
        return np.sqrt(rows[:, 2]/rows[:, 0])-np.sqrt(rows[:, 1]/rows[:, 0])

    return gain(omitted), gain(sample)


def report(rows, sizes, starts):
    ids = rows[:, 0].astype(np.int64)
    high = rows[:, 3] == HIGH
    if (not eligible(rows[:, 1], rows[:, 2]).all() or (np.diff(ids) <= 0).any()
            or not np.array_equal(rows[:, 3], weights(rows[:, 1]))
            or not np.array_equal(rows[:, 4], np.where(high, rows[:, 7], rows[:, 6]))):
        raise ValueError("selection or order changed")
    loss = (rows[:, 4:6]-H)**2
    point, se, limits = primary(loss)
    omitted, boot = sensitivity(loss, sizes)
    print("RMSE adaptive constant", fmt(*np.sqrt(loss.mean(axis=0))))
    print("root expected shuffled MSE", fmt(shuffled_rmse(rows[:, 6:], high.mean())))
    for name, mask in (("below", ~high), ("at_or_above", high)):
        print(name, mask.sum(), "RMSE adaptive constant",
              fmt(*np.sqrt(loss[mask].mean(axis=0))) if mask.any() else "none")
    print("gain SE limits", fmt(point, se, *limits))
    save = loss[:, 1]-loss[:, 0]
    print("adaptive wins ties losses", (save > 0).sum(), (save == 0).sum(), (save < 0).sum())
    for kind, change in (("saving", save), ("cost", -save)):
        k = change.argmax()
        print(kind, f"{ids[k]} {fmt(change[k])}" if change[k] > 0 else "none")
    print("omit range", fmt(omitted.min(), omitted.max()), "first ID",
          starts[abs(omitted-point).argmax()])
    print("bootstrap limits", fmt(*np.quantile(boot, [.025, .975])))
    print("winner", verdict(limits, se, high))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path)
    path = parser.parse_args().records
    if path and path.exists():
        parser.error("choose a new records path")
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        angles, parts = zip(*pool.map(block, starts))
    sizes = np.array([len(part) for part in parts])
    rows = np.concatenate(parts)
    del parts
    print("candidates", BLOCK*BLOCKS, "angle", sum(angles), "eligible", len(rows))
    report(rows, sizes, starts)
    if path:
        with path.open("x", encoding="utf-8", newline="\n") as f:
            np.savetxt(f, rows, fmt=["%d"]+["%.15f"]*7, comments="",
                       header="id gap cosine weight adaptive constant low high")


if __name__ == "__main__":
    main()

"""Change only the upper weight and test retention. See upper-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate
from choice import choose, cosine, projection, restore
from common import eligible
from rms import H, scores


FIRST, BLOCK, BLOCKS = 1540851776, 327680, 512
REPEATS = 64
LOW, HIGH, POOLED = .06191, .21013, .07806
RETENTION = .90
Z = 1.959963984540054
NAMES = ("full_gain", "upper_gain", "margin")
# Columns are C, F, U. Margin is upper_gain minus 90% of full_gain.
CONTRAST = np.array([[1., -1., 0.], [1., 0., -1.], [1.-RETENTION, RETENTION, -1.]])


def fmt(*values):
    return " ".join(f"{v:.12f}" for v in values)


def losses(u, last, recent, delta, high):
    """One row per history. Restart each continuation from the same last sample."""
    n = len(high)
    if (u.shape != (n, REPEATS, NEW, 3) or last.shape != (n, 3)
            or recent.shape != (n, 1, 3) or delta.shape != recent.shape
            or high.shape != (n,) or high.dtype != bool):
        raise ValueError("unmatched histories and continuations")
    y = ar1(u.reshape(-1, NEW, 3), H, last.repeat(REPEATS, axis=0))

    def mse(ref):
        r = estimate(y-ref.repeat(REPEATS, axis=0))
        return ((r-H)**2).reshape(n, REPEATS).mean(axis=1)

    constant = mse(recent+POOLED*delta)
    full = mse(recent+np.where(high, HIGH, LOW)[:, None, None]*delta)
    # Within an ID, the upper-only rule is identical to one of these two rules.
    return np.column_stack((constant, full, np.where(high, full, constant)))


def block(first, size=BLOCK, batch=32768, chunk=32):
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
        keep = np.flatnonzero(eligible(g, c[idx]))
        for j in range(0, len(keep), chunk):
            k = keep[j:j+chunk]
            high = choose(g[k])
            # The full mean assigns 75% of its weight to the older segment.
            delta = (full[k]-recent[k])/.75
            u = fresh.standard_normal((len(k), REPEATS, NEW, 3))
            loss = losses(u, x[k, -1], recent[k], delta, high)
            parts.append(np.column_stack((first+i+idx[k], g[k], c[idx[k]], loss)))
    return count, np.concatenate(parts) if parts else np.empty((0, 6))


def primary(loss):
    if (loss.shape != (len(loss), 3) or len(loss) < 2 or not np.isfinite(loss).all()
            or (loss < 0).any()):
        raise ValueError("invalid history losses")
    mse = loss.mean(axis=0)
    rmse = np.sqrt(mse)
    if (rmse <= 0).any():
        raise ValueError("undefined RMSE derivative")
    point = CONTRAST @ rmse
    contributions = ((loss-mse)/(2*rmse)) @ CONTRAST.T
    se = contributions.std(axis=0, ddof=1)/np.sqrt(len(loss))
    return rmse, point, se, point + np.array([[-Z], [Z]])*se


def verdict(bounds, se, high):
    if not high.any() or high.all() or se[0] <= 0 or se[2] <= 0 or bounds[0, 0] <= 0:
        return "unresolved"
    if bounds[0, 2] > 0:
        return "retained"
    return "below_target" if bounds[1, 2] < 0 else "unresolved"


def sensitivity(loss, sizes, draws=20000, first=FIRST):
    if len(sizes) < 2 or min(sizes) <= 0 or sum(sizes) != len(loss):
        raise ValueError("invalid block counts")
    sums = np.add.reduceat(loss, np.cumsum(sizes)-sizes, axis=0)
    totals = np.column_stack((sizes, sums))
    omitted = totals.sum(axis=0)-totals
    rng = np.random.default_rng([5135, first, 90])
    sample = np.empty((draws, 4))
    for i in range(0, draws, 256):
        idx = rng.integers(len(sizes), size=(min(draws-i, 256), len(sizes)), dtype=np.int64)
        sample[i:i+256] = totals[idx].sum(axis=1)

    def contrasts(rows):
        return np.sqrt(rows[:, 1:]/rows[:, :1]) @ CONTRAST.T

    return contrasts(omitted), contrasts(sample)


def report(rows, sizes, starts):
    ids = rows[:, 0].astype(np.int64)
    high = choose(rows[:, 1])
    loss = rows[:, 3:]
    if (not eligible(rows[:, 1], rows[:, 2]).all() or (np.diff(ids) <= 0).any()
            or not np.array_equal(loss[:, 2], np.where(high, loss[:, 1], loss[:, 0]))):
        raise ValueError("selection or order changed")
    rmse, point, se, bounds = primary(loss)
    omissions, boot = sensitivity(loss, sizes)
    limits = np.quantile(boot, [.025, .975], axis=0)
    print("RMSE C F U", fmt(*rmse))
    for name, mask in (("below", ~high), ("at_or_above", high)):
        print(name, mask.sum(), "RMSE C F U",
              fmt(*np.sqrt(loss[mask].mean(axis=0))) if mask.any() else "none")
    for j, name in enumerate(NAMES):
        out = omissions[:, j]
        print(name, "estimate SE limits", fmt(point[j], se[j], *bounds[:, j]))
        print(name, "omit range", fmt(out.min(), out.max()), "first ID",
              starts[abs(out-point[j]).argmax()], "bootstrap", fmt(*limits[:, j]))
    for j, name in enumerate(("C", "F")):
        save = loss[:, j]-loss[:, 2]
        print("U vs", name, "wins ties losses", (save > 0).sum(), (save == 0).sum(),
              (save < 0).sum())
        for kind, change in (("saving", save), ("cost", -save)):
            k = change.argmax()
            print(name, kind, f"{ids[k]} {fmt(change[k])}" if change[k] > 0 else "none")
    print("gain ratio", fmt(point[1]/point[0]) if bounds[0, 0] > 0 and se[0] > 0 else "none")
    print("retention", verdict(bounds, se, high))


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
            np.savetxt(f, rows, fmt=["%d"]+["%.15f"]*5, comments="",
                       header="id gap cosine mse_C mse_F mse_U")


if __name__ == "__main__":
    main()

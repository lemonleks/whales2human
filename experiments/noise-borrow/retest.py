"""One new comparison of a fixed rule with ten seconds. See retest-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt, verdict


FIRST, SIZE = 34880, 16384
H, CUTOFF = .5, .14
MAG = np.arange(11) / 20
STEPS = [0.] + [s for m in MAG[1:] for s in (m, -m)]


def innovations(ids, seed, length):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((length, 3))
                     for r in ids])


def choose(x):
    """Use only the observed history. The segment means are per axis."""
    if x.shape != (len(x), 4*OLD, 3) or not len(x) or not np.isfinite(x).all():
        raise ValueError("invalid history")
    early, recent = x[:, :-OLD], x[:, -OLD:]
    a = early.mean(1, keepdims=True)
    b = recent.mean(1, keepdims=True)
    energy = ((early-a)**2).sum((1, 2)) + ((recent-b)**2).sum((1, 2))
    scale = np.sqrt(energy / (4*OLD*3))
    if (scale <= 0).any() or not np.isfinite(scale).all():
        raise ValueError("invalid scale")
    gap = abs((a-b).mean((1, 2))) / scale
    if not np.isfinite(gap).all():
        raise ValueError("invalid gap")
    ten = gap >= CUTOFF
    return gap, ten, np.where(ten[:, None, None], b, (3*a+b)/4)


def evaluate(x, y):
    if x.shape != (len(x), 4*OLD, 3) or y.shape != (len(x), NEW, 3):
        raise ValueError("wrong segment lengths or unmatched records")
    tail, fresh = x[:, -OLD:].tobytes(), y.tobytes()
    baseline = estimate(y - x[:, -OLD:].mean(1, keepdims=True))
    gap = np.empty((len(x), len(STEPS)))
    ten = np.empty(gap.shape, dtype=bool)
    values = np.empty((*gap.shape, 2))
    values[..., 0] = baseline[:, None]
    shifted = x.copy()
    for j, step in enumerate(STEPS):
        shifted[:, :-OLD] = x[:, :-OLD] + step
        gap[:, j], ten[:, j], ref = choose(shifted)
        values[:, j, 1] = estimate(y-ref)
        if shifted[:, -OLD:].tobytes() != tail or y.tobytes() != fresh:
            raise ArithmeticError("recent or fresh samples changed")
    if not np.array_equal(values[ten, 0], values[ten, 1]):
        raise ArithmeticError("ten-second choices disagree with baseline")
    return gap, ten, values


def simulate():
    gap = np.empty((SIZE, len(STEPS)))
    ten = np.empty(gap.shape, dtype=bool)
    values = np.empty((*gap.shape, 2))
    for start in range(0, SIZE, 512):
        part = slice(start, min(start+512, SIZE))
        ids = range(FIRST+start, FIRST+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], ten[part], values[part] = evaluate(x, y)
    return gap, ten, values


def magnitudes(a):
    # Keep zero once and pair the signs before averaging magnitudes.
    pairs = a[:, 1:].reshape(len(a), len(MAG)-1, 2, *a.shape[2:])
    return np.concatenate((a[:, :1], pairs.mean(axis=2)), axis=1)


def gain(mse):
    return np.sqrt(mse[..., 0]) - np.sqrt(mse[..., 1])


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty(draws)
    for start in range(0, draws, 100):
        batch = result[start:start+100]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        # Each ID carries both losses and all signed steps into a draw.
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        batch[:] = gain(counts @ rows / n)
    return result


def summarize(ten, values):
    by_size = magnitudes((values-H)**2)
    rows = by_size.mean(1)
    mse = rows.mean(0)
    point = gain(mse)
    bounds = np.quantile(resample(rows), [.025, .975])
    omitted = gain((rows.sum(0)-rows)/(len(rows)-1))
    delta = rows[:, 1] - rows[:, 0]
    print("IDs", FIRST, FIRST+len(rows)-1, "n", len(rows), "h", H, "cutoff", CUTOFF)
    print("RMSE_B10_rule", fmt(*np.sqrt(mse)))
    print("Gain_low_high", fmt(point, *bounds), verdict(bounds[None, :]))
    print("Omit_min_max_ID", fmt(omitted.min(), omitted.max()),
          FIRST + np.argmax(abs(omitted-point)))
    print("Wins_ties_losses", (delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum())
    print("Best_ID_MSE_gain", FIRST+np.argmin(delta), fmt(-delta.min()))
    print("Worst_ID_MSE_cost", FIRST+np.argmax(delta), fmt(delta.max()))
    print("Weighted_ten_rate", fmt(magnitudes(ten).mean()))
    print("False_switches", ten[:, 0].sum(), len(rows), fmt(ten[:, 0].mean()))
    print("SD forty total B10_RMSE rule_RMSE contribution_to_MSE_gain")
    for j, (m, errors) in enumerate(zip(MAG, by_size.mean(0))):
        use = ten[:, max(0, 2*j-1):2*j+1]
        contribution = (errors[0]-errors[1])/len(MAG)
        print(m, (~use).sum(), use.size, fmt(*np.sqrt(errors), contribution))


def main(records):
    gap, ten, values = simulate()
    if not records:
        summarize(ten, values)
        return
    print("ID shift gap use10 B10 rule")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            print(FIRST+i, f"{step:+.2f}", f"{gap[i,j]:.12f}", int(ten[i, j]),
                  *(f"{a:.12f}" for a in values[i, j]))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: retest.py [records]")
    main(len(sys.argv) > 1)

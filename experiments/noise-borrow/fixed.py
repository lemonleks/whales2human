"""Compare one fixed weight with a linear taper. See fixed-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt, verdict
from retest import H, MAG, STEPS, gain, innovations, magnitudes


FIRST, SIZE, DRAWS = 165952, 65536, 25000
# Locked RMS cutoff from #5222 and rounded conditional weight from #5226.
T, FIXED = 0.22984382558050215, .24691


def average(a):
    return magnitudes(a).mean(axis=1)


def weights(gap):
    if gap.shape != (len(gap), len(STEPS)) or not np.isfinite(gap).all() or (gap < 0).any():
        raise ValueError("invalid RMS gaps")
    keep = gap < T
    taper = .75*np.maximum(0., 1-gap/T)
    if not np.array_equal(taper > 0, keep):
        raise ArithmeticError("discard decisions differ")
    return np.stack((FIXED*keep, taper), axis=-1)


def observe(x, d):
    if (x.shape != (len(x), 4*OLD, 3) or not len(x) or not np.isfinite(x).all()
            or d.shape != (len(x), 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., rtol=0, atol=1e-12)):
        raise ValueError("invalid history or unit direction")
    recent = x[:, -OLD:]
    b = recent.mean(1, keepdims=True)
    energy = ((recent-b)**2).sum((1, 2))
    gap = np.empty((len(x), len(STEPS)))
    a = np.empty((*gap.shape, 3))
    for j, step in enumerate(STEPS):
        delta = np.sqrt(3)*step*d
        if not np.allclose(np.linalg.norm(delta, axis=1), np.sqrt(3)*abs(step),
                           rtol=0, atol=1e-12):
            raise ArithmeticError("shift length changed")
        early = x[:, :-OLD] + delta[:, None]
        a[:, j] = early.mean(1)
        total = energy + ((early-a[:, j:j+1])**2).sum((1, 2))
        scale = np.sqrt(total / (4*OLD*3))
        if (scale <= 0).any() or not np.isfinite(scale).all():
            raise ValueError("invalid scale")
        gap[:, j] = np.sqrt(((a[:, j]-b[:, 0])**2).mean(1))/scale
    return gap, a, b


def evaluate(x, y, d):
    if y.shape != (len(x), NEW, 3):
        raise ValueError("unmatched fresh segments")
    tail, fresh = x[:, -OLD:].tobytes(), y.tobytes()
    gap, a, b = observe(x, d)
    w = weights(gap)
    # Blend per-axis means before computing any correlation.
    values = np.empty((*gap.shape, 3))
    values[..., 0] = estimate(y-b)[:, None]
    for j in range(len(STEPS)):
        for k in range(w.shape[-1]):
            share = w[:, j, k, None, None]
            ref = share*a[:, j:j+1] + (1-share)*b
            values[:, j, k+1] = estimate(y-ref)
    if x[:, -OLD:].tobytes() != tail or y.tobytes() != fresh:
        raise ArithmeticError("recent or fresh samples changed")
    if np.any((gap >= T)[..., None] & (values[..., 1:] != values[..., :1])):
        raise ArithmeticError("ten-second disagreement")
    return gap, w, values


def simulate():
    z = innovations(range(FIRST, FIRST+SIZE), 5214, 1)[:, 0]
    length = np.linalg.norm(z, axis=1, keepdims=True)
    if (length <= 0).any() or not np.isfinite(length).all():
        raise ValueError("invalid direction")
    d = z/length
    gap = np.empty((SIZE, len(STEPS)))
    w = np.empty((*gap.shape, 2))
    values = np.empty((*gap.shape, 3))
    for start in range(0, SIZE, 512):
        part = slice(start, min(start+512, SIZE))
        ids = range(FIRST+start, FIRST+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], w[part], values[part] = evaluate(x, y, d[part])
    return d, gap, w, values


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty(draws)
    for start in range(0, draws, 32):
        batch = result[start:start+32]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        batch[:] = gain(counts @ rows / n)
    return result


def inference(rows):
    point = gain(rows.mean(0))
    bounds = np.quantile(resample(rows), [.025, .975])
    omitted = gain((rows.sum(0)-rows)/(len(rows)-1))
    delta = rows[:, 0]-rows[:, 1]
    print("Gain_low_high", fmt(point, *bounds), verdict(bounds[None, :]))
    print("Omit_min_max_ID", fmt(omitted.min(), omitted.max()),
          FIRST + np.argmax(abs(omitted-point)))
    print("Wins_ties_losses", (delta > 0).sum(), (delta == 0).sum(), (delta < 0).sum())
    print("Best_ID_MSE_gain", FIRST+np.argmax(delta), fmt(delta.max()))
    print("Worst_ID_MSE_cost", FIRST+np.argmin(delta), fmt(-delta.min()))


def summarize(gap, w, values):
    squared = (values-H)**2
    rows = average(squared)
    ten = gap >= T
    kept = average(~ten).mean()
    means = average(w).mean(0)
    print("IDs", FIRST, FIRST+SIZE-1, "h", H, "cutoff", T)
    print("RMSE_B10_fixed_taper", fmt(*np.sqrt(rows.mean(0))))
    print("Ten_total_weighted_rate", ten.sum(), ten.size, fmt(average(ten).mean()))
    print("Weight_fixed_taper", fmt(*means))
    print("Taper_below_cutoff", fmt(means[1]/kept) if kept else "undefined")
    inference(rows[:, 1:])
    print("step ten total rate weights_fixed_taper RMSE_B10_fixed_taper")
    for j, m in enumerate(MAG):
        index = slice(max(0, 2*j-1), 2*j+1)
        short = ten[:, index]
        print(m, short.sum(), short.size, fmt(short.mean(), *w[:, index].mean((0, 1)),
                                               *np.sqrt(squared[:, index].mean((0, 1)))))
    print("gap_over_cutoff_lower share fixed_minus_taper_MSE_contribution")
    bins = np.searchsorted([.25, .5, .75, 1.], gap/T, side="right")
    delta = squared[..., 1]-squared[..., 2]
    for i in range(5):
        mask = bins == i
        print(i/4, fmt(average(mask).mean(), average(mask*delta).mean()))


def main(records):
    d, gap, w, values = simulate()
    if not records:
        summarize(gap, w, values)
        return
    print("ID step dx dy dz gap w_fixed w_taper B10 fixed taper")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            row = (*d[i], gap[i, j], *w[i, j], *values[i, j])
            print(FIRST+i, f"{step:+.2f}", *(f"{a:.12f}" for a in row))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: fixed.py [records]")
    main(len(sys.argv) > 1)

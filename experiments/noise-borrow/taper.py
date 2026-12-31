"""Linearly taper the older mean, holding the RMS cutoff fixed. See taper-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt, verdict
from retest import H, MAG, STEPS, innovations, magnitudes


FIRST, SIZE = 149568, 16384
# Fixed on stable histories in #5222. No calibration on these records.
T = 0.22984382558050215


def average(a):
    return magnitudes(a).mean(axis=1)


def weights(gap):
    if gap.shape != (len(gap), len(STEPS)) or not np.isfinite(gap).all() or (gap < 0).any():
        raise ValueError("invalid RMS gaps")
    keep = gap < T
    taper = .75*np.maximum(0., 1-gap/T)
    # Only this diagnostic uses other signed views of the same history.
    fraction = average(keep)
    mean = np.divide(average(taper), fraction, out=np.zeros_like(fraction), where=fraction > 0)
    control = keep*mean[:, None]
    if (not np.allclose(average(control), average(taper), atol=1e-12, rtol=0)
            or not np.array_equal(control > 0, keep) or not np.array_equal(taper > 0, keep)):
        raise ArithmeticError("weight check failed")
    return np.stack((.75*keep, taper, control), axis=-1)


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
    values = np.empty((*gap.shape, 4))
    values[..., 0] = estimate(y-b)[:, None]
    for j in range(len(STEPS)):
        for k in range(3):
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
    w = np.empty((*gap.shape, 3))
    values = np.empty((*gap.shape, 4))
    for start in range(0, SIZE, 512):
        part = slice(start, min(start+512, SIZE))
        ids = range(FIRST+start, FIRST+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], w[part], values[part] = evaluate(x, y, d[part])
    return d, gap, w, values


def gains(mse):
    error = np.sqrt(mse)
    return error[..., :2] - error[..., 2:3]


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty((draws, 2))
    for start in range(0, draws, 100):
        batch = result[start:start+100]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        batch[:] = gains(counts @ rows / n)
    return result


def inference(rows):
    point = gains(rows.mean(0))
    omitted = gains((rows.sum(0)-rows)/(len(rows)-1))
    bounds = np.quantile(resample(rows), [.0125, .9875], axis=0).T
    print("Comparator gain low high omit_min omit_max influential_ID decision")
    for j, label in enumerate(("B10", "hard")):
        x = omitted[:, j]
        print(label, fmt(point[j], *bounds[j], x.min(), x.max()),
              FIRST + np.argmax(abs(x-point[j])), verdict(bounds[j:j+1]))
        cost = rows[:, 2]-rows[:, j]
        print("Wins_ties_losses", (cost < 0).sum(), (cost == 0).sum(), (cost > 0).sum(),
              "best_ID_gain", FIRST+np.argmin(cost), fmt(-cost.min()),
              "worst_ID_cost", FIRST+np.argmax(cost), fmt(cost.max()))
    print("Joint", verdict(bounds))


def summarize(gap, w, values):
    squared = (values-H)**2
    rows = average(squared)
    errors = np.sqrt(rows.mean(0))
    print("IDs", FIRST, FIRST+SIZE-1, "h", H, "cutoff", T)
    print("RMSE_B10_hard_taper_control", fmt(*errors))
    print("Control_minus_taper", fmt(errors[3]-errors[2]))
    print("Weight_hard_taper_control_ten_rate", fmt(*average(w).mean(0), average(gap >= T).mean()))
    inference(rows[:, :3])
    print("step ten total rate weights_hard_taper_control RMSE_B10_hard_taper_control")
    for j, m in enumerate(MAG):
        index = slice(max(0, 2*j-1), 2*j+1)
        ten = gap[:, index] >= T
        print(m, ten.sum(), ten.size, fmt(ten.mean(), *w[:, index].mean((0, 1)),
                                         *np.sqrt(squared[:, index].mean((0, 1)))))
    print("gap_over_cutoff_lower share B10_MSE_contribution hard_MSE_contribution")
    bins = np.searchsorted([.25, .5, .75, 1.], gap/T, side="right")
    delta = squared[..., :2]-squared[..., 2:3]
    for i in range(5):
        mask = bins == i
        print(i/4, fmt(average(mask).mean(), *average(mask[..., None]*delta).mean(0)))


def main(records):
    d, gap, w, values = simulate()
    if not records:
        summarize(gap, w, values)
        return
    print("ID step dx dy dz gap w_hard w_taper w_control B10 hard taper control")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            row = (*d[i], gap[i, j], *w[i, j], *values[i, j])
            print(FIRST+i, f"{step:+.2f}", *(f"{a:.12f}" for a in row))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: taper.py [records]")
    main(len(sys.argv) > 1)

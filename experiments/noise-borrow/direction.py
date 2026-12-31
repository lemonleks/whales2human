"""Rotate the shift, keep its length. See direction-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt, verdict


FIRST, SIZE = 51264, 16384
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
    return gap, ten, (3*a+b)/4


def normalize(z):
    length = np.linalg.norm(z, axis=1, keepdims=True)
    if (length <= 0).any() or not np.isfinite(length).all():
        raise ValueError("invalid direction")
    return z/length


def evaluate(x, y, d):
    if (x.shape != (len(x), 4*OLD, 3) or y.shape != (len(x), NEW, 3)
            or d.shape != (len(x), 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., rtol=0, atol=1e-12)):
        raise ValueError("unmatched segments or invalid unit directions")
    tail, fresh = x[:, -OLD:].tobytes(), y.tobytes()
    short = estimate(y - x[:, -OLD:].mean(1, keepdims=True))
    gap = np.empty((len(x), len(STEPS), 2))
    ten = np.empty(gap.shape, dtype=bool)
    # Columns are B10, aligned, random and the diagnostic control.
    values = np.empty((len(x), len(STEPS), 4))
    values[..., 0] = short[:, None]
    shifted = x.copy()
    for j, step in enumerate(STEPS):
        for k, delta in enumerate((np.full_like(d, step), np.sqrt(3)*step*d)):
            if not np.allclose(np.linalg.norm(delta, axis=1), np.sqrt(3)*abs(step),
                               rtol=0, atol=1e-12):
                raise ArithmeticError("shift length changed")
            shifted[:, :-OLD] = x[:, :-OLD] + delta[:, None]
            gap[:, j, k], ten[:, j, k], full = choose(shifted)
            long = estimate(y-full)
            values[:, j, k+1] = np.where(ten[:, j, k], short, long)
            if k == 1:
                # Apply the aligned decision to the random-direction estimates.
                values[:, j, 3] = np.where(ten[:, j, 0], short, long)
            if shifted[:, -OLD:].tobytes() != tail or y.tobytes() != fresh:
                raise ArithmeticError("recent or fresh samples changed")
    if (np.any(ten[:, 0, 0] != ten[:, 0, 1]) or
            np.any(values[:, 0, 1:3] != values[:, 0, 3:4])):
        raise ArithmeticError("zero-shift disagreement")
    if np.any(ten & (values[..., 1:3] != values[..., :1])):
        raise ArithmeticError("ten-second disagreement")
    return gap, ten, values


def simulate():
    d = normalize(innovations(range(FIRST, FIRST+SIZE), 5214, 1)[:, 0])
    gap = np.empty((SIZE, len(STEPS), 2))
    ten = np.empty(gap.shape, dtype=bool)
    values = np.empty((SIZE, len(STEPS), 4))
    for start in range(0, SIZE, 512):
        part = slice(start, min(start+512, SIZE))
        ids = range(FIRST+start, FIRST+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], ten[part], values[part] = evaluate(x, y, d[part])
    return d, gap, ten, values


def magnitudes(a):
    # Keep zero once and pair the signs before averaging magnitudes.
    pairs = a[:, 1:].reshape(len(a), len(MAG)-1, 2, *a.shape[2:])
    return np.concatenate((a[:, :1], pairs.mean(axis=2)), axis=1)


def gain(mse):
    b, a, r = np.moveaxis(np.sqrt(mse), -1, 0)
    return np.stack((b-r, b-a, a-r), axis=-1)


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty((draws, 3))
    for start in range(0, draws, 100):
        batch = result[start:start+100]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        # Each ID carries all losses and all signed steps into a draw.
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        batch[:] = gain(counts @ rows / n)
    return result


def diagnostics(d, ten, rows):
    q = np.minimum(abs(d.sum(1))/np.sqrt(3), 1.)
    a, r = ten[..., 0], ten[..., 1]
    changes = magnitudes(np.stack((a & ~r, ~a & r), axis=-1)).mean(1)
    print("q_bin n B10_minus_random ten_to_forty forty_to_ten choice_MSE estimate_MSE")
    bins = np.minimum((4*q).astype(int), 3)
    for label in ("all", 0, 1, 2, 3):
        mask = bins >= 0 if label == "all" else bins == label
        if not mask.any():
            print(label, 0, "NA")
            continue
        b, aligned, random, control = rows[mask].mean(0)
        print(label, mask.sum(), fmt(np.sqrt(b)-np.sqrt(random), *changes[mask].mean(0),
                                     random-control, control-aligned))


def summarize(d, ten, values):
    by_size = magnitudes((values-H)**2)
    rows = by_size.mean(1)
    primary = rows[:, :3]
    point = gain(primary.mean(0))
    bounds = np.quantile(resample(primary), [.025, .975], axis=0).T
    omitted = gain((primary.sum(0)-primary)/(len(rows)-1))[:, 0]
    delta = rows[:, 2] - rows[:, 0]
    print("IDs", FIRST, FIRST+len(rows)-1, "n", len(rows), "h", H, "cutoff", CUTOFF)
    print("RMSE_B10_aligned_random_control", fmt(*np.sqrt(rows.mean(0))))
    for j, name in enumerate(("B10-random", "B10-aligned", "aligned-random")):
        print(name, fmt(point[j], *bounds[j]), verdict(bounds[:1]) if not j else "descriptive")
    print("Omit_min_max_ID", fmt(omitted.min(), omitted.max()),
          FIRST + np.argmax(abs(omitted-point[0])))
    print("Wins_ties_losses", (delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum())
    print("Best_ID_MSE_gain", FIRST+np.argmin(delta), fmt(-delta.min()))
    print("Worst_ID_MSE_cost", FIRST+np.argmax(delta), fmt(delta.max()))
    print("Ten_rate_aligned_random", fmt(*magnitudes(ten).mean((0, 1))))
    print("False_switches", ten[:, 0, 0].sum(), len(rows), fmt(ten[:, 0, 0].mean()))
    print("step forty_aligned forty_random total RMSE_B10 aligned random")
    for j, (m, errors) in enumerate(zip(MAG, by_size.mean(0))):
        use = ten[:, max(0, 2*j-1):2*j+1]
        print(m, *(~use).sum((0, 1)), use[..., 0].size, fmt(*np.sqrt(errors[:3])))
    diagnostics(d, ten, rows)


def main(records):
    d, gap, ten, values = simulate()
    if not records:
        summarize(d, ten, values)
        return
    print("ID step dx dy dz gap_A gap_R ten_A ten_R B10 aligned random control")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            print(FIRST+i, f"{step:+.2f}", *(f"{a:.12f}" for a in (*d[i], *gap[i, j])),
                  *ten[i, j].astype(int), *(f"{a:.12f}" for a in values[i, j]))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: direction.py [records]")
    main(len(sys.argv) > 1)

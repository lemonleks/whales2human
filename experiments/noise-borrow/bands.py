"""Compare two references on either side of a fixed cutoff. See bands-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt, verdict
from direction import H, MAG, STEPS, innovations, normalize


FIRST, SIZE, DRAWS = 231488, 65536, 25000
T, FIXED = 0.22984382558050215, .24691
NAMES = ("lower", "upper")
# One unshifted view gets the same total weight as a pair of signs.
WEIGHT = np.array([2]+[1]*(len(STEPS)-1))


def classify(gap):
    if not np.isfinite(gap).all() or (gap < 0).any():
        raise ValueError("invalid RMS gap")
    return np.select([(.75*T <= gap) & (gap < T), (T <= gap) & (gap < 1.25*T)],
                     [0, 1], default=-1)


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
    values = np.empty((*gap.shape, 2))
    values[..., 0] = estimate(y-b)[:, None]
    for j in range(len(STEPS)):
        # The fixed weight applies on both sides of T.
        ref = FIXED*a[:, j:j+1] + (1-FIXED)*b
        values[:, j, 1] = estimate(y-ref)
    if x[:, -OLD:].tobytes() != tail or y.tobytes() != fresh:
        raise ArithmeticError("recent or fresh samples changed")
    return gap, values


def simulate():
    d = normalize(innovations(range(FIRST, FIRST+SIZE), 5214, 1)[:, 0])
    gap = np.empty((SIZE, len(STEPS)))
    values = np.empty((*gap.shape, 2))
    for start in range(0, SIZE, 512):
        part = slice(start, min(start+512, SIZE))
        ids = range(FIRST+start, FIRST+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], values[part] = evaluate(x, y, d[part])
    return d, gap, values


def group(band, squared):
    """For each ID and band retain mass and both sums, even for empty IDs."""
    rows = np.empty((len(band), 2, 3))
    for j in range(2):
        weight = (band == j)*WEIGHT
        rows[:, j, 0] = weight.sum(1)
        rows[:, j, 1:] = (squared*weight[..., None]).sum(1)
    return rows


def errors(totals):
    if not np.isfinite(totals).all() or (totals[..., 0] <= 0).any():
        raise ValueError("empty band or invalid totals")
    return np.sqrt(totals[..., 1:]/totals[..., :1])


def gain(totals):
    rmse = errors(totals)
    return rmse[..., 0]-rmse[..., 1]


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty((draws, 2))
    for start in range(0, draws, 32):
        batch = result[start:start+32]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        # Each sampled ID carries its two denominators into the same draw.
        totals = counts @ rows.reshape(n, 6)
        batch[:] = gain(totals.reshape(-1, 2, 3))
    return result


def summarize(band, values):
    squared = (values-H)**2
    rows = group(band, squared)
    totals = rows.sum(0)
    point = gain(totals)
    omitted = gain(totals-rows)
    bounds = np.quantile(resample(rows), [.0125, .9875], axis=0).T
    present = rows[..., 0] > 0
    print("IDs", FIRST, FIRST+SIZE-1, "h", H, "cutoff", T, "fixed", FIXED)
    print("Shared_IDs neither_IDs outside_views total_views",
          present.all(1).sum(), (~present.any(1)).sum(), (band < 0).sum(), band.size)
    print("Joint", verdict(bounds))
    for j, label in enumerate(NAMES):
        ids = np.flatnonzero(present[:, j])
        diff = rows[ids, j, 1]-rows[ids, j, 2]
        x = omitted[:, j]
        weight = totals[j, 0]
        print(label, "IDs_views_mass_share", len(ids), (band == j).sum(), int(weight),
              fmt(weight/(len(rows)*WEIGHT.sum())))
        print("RMSE_zero_fixed_gain_low_high", fmt(*errors(totals[j]), point[j], *bounds[j]),
              verdict(bounds[j:j+1]))
        print("Omit_min_max_ID", fmt(x.min(), x.max()), FIRST+np.argmax(abs(x-point[j])))
        print("Wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
        print("Best_ID_weighted_gain", FIRST+ids[diff.argmax()], fmt(diff.max()))
        print("Worst_ID_weighted_cost", FIRST+ids[diff.argmin()], fmt(-diff.min()))
        print("magnitude views share MSE_contribution")
        summed = 0.
        for m in MAG:
            mask = (band == j) & (np.abs(STEPS) == m)
            w = mask*WEIGHT
            part = (w*(squared[..., 0]-squared[..., 1])).sum()/weight
            print(m, mask.sum(), fmt(w.sum()/weight, part))
            summed += part
        if abs(summed-diff.sum()/weight) > 1e-12:
            raise ArithmeticError("inconsistent magnitude contributions")


def main(records):
    d, gap, values = simulate()
    band = classify(gap)
    if not records:
        summarize(band, values)
        return
    print("ID step dx dy dz gap band zero fixed")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            print(FIRST+i, f"{step:+.2f}", *(f"{v:.12f}" for v in d[i]),
                  f"{gap[i, j]:.12f}", band[i, j], *(f"{v:.12f}" for v in values[i, j]))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: bands.py [records]")
    main(len(sys.argv) > 1)

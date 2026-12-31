"""Test half-to-half direction agreement beyond the RMS gap. See heading-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt, verdict
from direction import H, innovations, normalize
from retest import gain
from rms import scores
from selector import STEPS, weighted


TRAIN, TEST, SIZE, DRAWS = 362560, 428096, 65536, 25000
GRID = np.r_[np.arange(151)/200, np.inf]
FIXED = .24691
FIT_HEADER = f"Train {TRAIN} {TEST-1} RMS agree other"


def cosine(x):
    # Drop the two central rows for the angle only. Both means and g retain them.
    u = x[:, :187].mean(1) - x[:, 375:437].mean(1)
    v = x[:, 188:375].mean(1) - x[:, 438:].mean(1)
    length = np.linalg.norm(u, axis=1)*np.linalg.norm(v, axis=1)
    c = np.divide((u*v).sum(1), length, out=np.zeros_like(length), where=length > 0)
    if not np.isfinite(c).all() or not np.isfinite(length).all():
        raise ValueError("invalid direction comparison")
    return np.clip(c, -1., 1.)


def evaluate(x, y, d):
    if (x.shape != (len(x), 4*OLD, 3) or y.shape != (len(x), NEW, 3)
            or d.shape != (len(x), 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., atol=1e-12, rtol=0)):
        raise ValueError("unmatched history or invalid direction")
    gap = np.empty((len(x), len(STEPS)))
    angle = np.empty_like(gap)
    values = np.empty((*gap.shape, 2))
    tail, fresh = x[:, -OLD:].tobytes(), y.tobytes()
    values[..., 0] = estimate(y-x[:, -OLD:].mean(1, keepdims=True))[:, None]
    shifted = x.copy()
    for j, step in enumerate(STEPS):
        delta = np.sqrt(3)*step*d
        if not np.allclose(np.linalg.norm(delta, axis=1), np.sqrt(3)*abs(step),
                           atol=1e-12, rtol=0):
            raise ArithmeticError("shift length changed")
        shifted[:, :-OLD] = x[:, :-OLD]+delta[:, None]
        gaps, b, full = scores(shifted)
        gap[:, j] = gaps[:, 1]
        angle[:, j] = cosine(shifted)
        # full - b equals .75 times the difference between segment means.
        values[:, j, 1] = estimate(y-(b+(FIXED/.75)*(full-b)))
        if shifted[:, -OLD:].tobytes() != tail or y.tobytes() != fresh:
            raise ArithmeticError("recent or fresh samples changed")
    return gap, angle, values


def simulate(first):
    d = normalize(innovations(range(first, first+SIZE), 5214, 1)[:, 0])
    gap = np.empty((SIZE, len(STEPS)))
    angle = np.empty_like(gap)
    values = np.empty((*gap.shape, 2))
    for start in range(0, SIZE, 512):
        part = slice(start, min(start+512, SIZE))
        ids = range(first+start, first+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], angle[part], values[part] = evaluate(x, y, d[part])
    return d, gap, angle, values


def costs(gap, loss):
    # Bucket by the first strictly greater threshold. Each view changes sides once.
    first = np.searchsorted(GRID, gap, side="right")
    change = np.bincount(first, loss[:, 1]-loss[:, 0], minlength=len(GRID)).cumsum()
    zero, fixed = loss[:, 0].sum(), loss[:, 1].sum()
    change[-1] = fixed-zero  # The infinite cutoff always uses the same reference.
    return np.r_[zero+change, fixed-change]


def fit(gap, angle, values):
    loss = (values-H)**2
    loss[:, 0] *= 2
    agree = angle >= .5
    cuts = []
    for group in (np.ones_like(agree), agree, ~agree):
        if not group.any():
            cuts.append(cuts[0])
            continue
        sse = costs(gap[group], loss[group])
        cuts.append(np.flatnonzero(sse <= sse.min()+1e-10)[0])
    return np.array(cuts)


def locked():
    lines = Path(__file__).with_name("heading-fit.txt").read_text(encoding="utf-8").splitlines()
    if len(lines) != 2 or lines[0] != FIT_HEADER:
        raise ValueError("wrong training split")
    cuts = np.array([int(v) for v in lines[1].split()])
    if cuts.shape != (3,) or (cuts < 0).any() or (cuts >= 2*len(GRID)).any():
        raise ValueError("invalid fitted indices")
    return cuts


def keep(gap, index):
    return (gap < GRID[index % len(GRID)]) ^ (index >= len(GRID))


def choices(gap, angle, cuts):
    global_cut, agree, other = cuts
    split = np.where(angle >= .5, agree, other)
    return np.stack((keep(gap, global_cut), keep(gap, split)), axis=-1)


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, TEST, 90])
    n = len(rows)
    result = np.empty(draws)
    for start in range(0, draws, 32):
        batch = result[start:start+32]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        batch[:] = gain(counts @ rows / n)
    return result


def summarize(angle, values, use):
    squared = (values-H)**2
    chosen = np.where(use, squared[..., 1:], squared[..., :1])
    rows = weighted(chosen)
    point = gain(rows.mean(0))
    omitted = gain((rows.sum(0)-rows)/(len(rows)-1))
    bounds = np.quantile(resample(rows), [.025, .975])
    diff = rows[:, 0]-rows[:, 1]
    print("Test", TEST, TEST+SIZE-1, "h", H, "fixed", FIXED)
    print("RMSE_zero_fixed", fmt(*np.sqrt(weighted(squared).mean(0))))
    print("RMSE_RMS_direction", fmt(*np.sqrt(rows.mean(0))))
    print("Gain_low_high", fmt(point, *bounds), verdict(bounds[None, :]))
    print("Omit_min_max_ID", fmt(omitted.min(), omitted.max()),
          TEST+np.argmax(abs(omitted-point)))
    print("Wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
    for label, change in (("Best_ID_MSE_gain", diff), ("Worst_ID_MSE_cost", -diff)):
        if change.max() > 0:
            print(label, TEST+change.argmax(), fmt(change.max()))
        else:
            print(label, "absent")
    changed = use[..., 0] != use[..., 1]
    print("Weighted_agree_keep_RMS_keep_direction",
          fmt(weighted(angle >= .5).mean(), *weighted(use).mean(0)))
    print("Changed_views_total_IDs", changed.sum(), changed.size, changed.any(1).sum())
    print("Switch views weighted_share MSE_contribution")
    total = 0.
    for k, label in enumerate(("Drop", "Keep")):
        mask = changed & use[..., k]
        contribution = weighted(mask*(chosen[..., 0]-chosen[..., 1])).mean()
        total += contribution
        print(label, mask.sum(), fmt(weighted(mask).mean(), contribution))
    if abs(total-diff.mean()) > 1e-12:
        raise ArithmeticError("inconsistent switch contributions")


def main(mode):
    if mode == "fit":
        _, gap, angle, values = simulate(TRAIN)
        print(FIT_HEADER)
        print(*fit(gap, angle, values))
        return
    cuts = locked()
    d, gap, angle, values = simulate(TEST)
    use = choices(gap, angle, cuts)
    if mode != "records":
        summarize(angle, values, use)
        return
    print("ID step dx dy dz gap cosine agree zero fixed keep_RMS keep_direction")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            a = angle[i, j]
            print(TEST+i, f"{step:+.2f}", *(f"{v:.12f}" for v in (*d[i], gap[i, j], a)),
                  int(a >= .5), *(f"{v:.12f}" for v in values[i, j]), *map(int, use[i, j]))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["fit"], ["records"]):
        raise SystemExit("usage: heading.py [fit|records]")
    main(sys.argv[1] if len(sys.argv) > 1 else "test")

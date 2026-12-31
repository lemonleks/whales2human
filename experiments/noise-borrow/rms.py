"""Compare the RMS and signed mean gaps at a fixed calibration. See rms-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt, verdict
from selector import MAG, STEPS, locked, weighted


CAL, N_CAL = 67648, 65536
FIRST, SIZE = CAL + N_CAL, 16384
TARGET = N_CAL * 2874 // 16384
H, BATCH = .5, 512


def innovations(ids, seed, length):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((length, 3))
                     for r in ids])


def scores(x):
    """Both rules see the same history and use the same residual scale."""
    if x.shape != (len(x), 4*OLD, 3) or not len(x) or not np.isfinite(x).all():
        raise ValueError("invalid history")
    early, recent = x[:, :-OLD], x[:, -OLD:]
    a = early.mean(1, keepdims=True)
    b = recent.mean(1, keepdims=True)
    energy = ((early-a)**2).sum((1, 2)) + ((recent-b)**2).sum((1, 2))
    scale = np.sqrt(energy / (4*OLD*3))
    if (scale <= 0).any() or not np.isfinite(scale).all():
        raise ValueError("invalid scale")
    diff = (a-b)[:, 0]
    gap = np.column_stack((abs(diff.mean(1)), np.sqrt((diff**2).mean(1))))
    gap /= scale[:, None]
    if not np.isfinite(gap).all():
        raise ValueError("invalid gap")
    return gap, b, (3*a+b)/4


def split_at(values, count):
    if not 0 < count < len(values) or not np.isfinite(values).all():
        raise ValueError("invalid calibration")
    split = len(values)-count
    low, high = np.sort(values)[split-1:split+1]
    cutoff = (low+high)/2
    if not low < cutoff < high or (values >= cutoff).sum() != count:
        raise ValueError("cannot separate scores at target rank")
    return low, high, cutoff


def stable_scores():
    # No direction or fresh segment enters calibration.
    gap = np.empty((N_CAL, 2))
    for start in range(0, N_CAL, BATCH):
        ids = range(CAL+start, min(CAL+start+BATCH, FIRST))
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        gap[start:start+BATCH] = scores(x)[0]
    return gap


def calibrate():
    gap = stable_scores()
    low, high, cutoff = split_at(gap[:, 1], TARGET)
    print("Calibration", CAL, FIRST-1, N_CAL)
    old = locked()
    print("Old", old, (gap[:, 0] >= old).sum())
    print("RMS", TARGET, TARGET/N_CAL)
    print("Boundary", low, high)
    print("Cutoff", cutoff)


def thresholds():
    lines = Path(__file__).with_name("rms-cutoff.txt").read_text(encoding="utf-8").splitlines()
    old = locked()
    low, high = map(float, lines[3].split()[1:])
    cut = float(lines[4].split()[1])
    if (old != .14 or lines[0] != f"Calibration {CAL} {FIRST-1} {N_CAL}"
            or lines[2] != f"RMS {TARGET} {TARGET/N_CAL}"
            or not 0 < low < cut < high or cut != (low+high)/2):
        raise ValueError("inconsistent calibration")
    return np.array([old, cut])


def evaluate(x, y, d, cuts):
    if (x.shape != (len(x), 4*OLD, 3) or y.shape != (len(x), NEW, 3)
            or d.shape != (len(x), 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., rtol=0, atol=1e-12)):
        raise ValueError("unmatched segments or invalid unit directions")
    tail, fresh = x[:, -OLD:].tobytes(), y.tobytes()
    short = estimate(y - x[:, -OLD:].mean(1, keepdims=True))
    gap = np.empty((len(x), len(STEPS), 2))
    long = np.empty(gap.shape[:2])
    shifted = x.copy()
    for j, step in enumerate(STEPS):
        delta = np.sqrt(3)*step*d
        if not np.allclose(np.linalg.norm(delta, axis=1), np.sqrt(3)*abs(step),
                           rtol=0, atol=1e-12):
            raise ArithmeticError("shift length changed")
        shifted[:, :-OLD] = x[:, :-OLD] + delta[:, None]
        gap[:, j], _, full = scores(shifted)
        long[:, j] = estimate(y-full)
        if shifted[:, -OLD:].tobytes() != tail or y.tobytes() != fresh:
            raise ArithmeticError("recent or fresh samples changed")
    ten = gap >= cuts
    values = np.empty((*long.shape, 3))
    values[..., 0] = short[:, None]
    values[..., 1:] = np.where(ten, short[:, None, None], long[..., None])
    same = ten[..., 0] == ten[..., 1]
    if (np.any(ten & (values[..., 1:] != values[..., :1])) or
            np.any(same & (values[..., 1] != values[..., 2]))):
        raise ArithmeticError("identical choices disagree")
    return gap, ten, values


def simulate(cuts):
    z = innovations(range(FIRST, FIRST+SIZE), 5214, 1)[:, 0]
    length = np.linalg.norm(z, axis=1, keepdims=True)
    if (length <= 0).any() or not np.isfinite(length).all():
        raise ValueError("invalid direction")
    d = z/length
    gap = np.empty((SIZE, len(STEPS), 2))
    ten = np.empty(gap.shape, dtype=bool)
    values = np.empty((SIZE, len(STEPS), 3))
    for start in range(0, SIZE, BATCH):
        part = slice(start, min(start+BATCH, SIZE))
        ids = range(FIRST+start, FIRST+part.stop)
        x = ar1(innovations(ids, 5135, 4*OLD), H)
        y = ar1(innovations(ids, 5143, NEW), H, x[:, -1])
        gap[part], ten[part], values[part] = evaluate(x, y, d[part], cuts)
    return d, gap, ten, values


def gains(rows):
    # Last column is the paired switch difference at zero, outside the roots.
    rmse = np.sqrt(rows[..., :3])
    return rmse[..., :2] - rmse[..., 2:3]


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty((draws, 3))
    for start in range(0, draws, 100):
        batch = result[start:start+100]
        ids = rng.integers(n, size=(len(batch), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        means = counts @ rows / n
        batch[:, :2] = gains(means)
        batch[:, 2] = means[:, 3]
    return result


def decision(bounds, rate):
    matched = rate[0] > -.01 and rate[1] < .01
    result = verdict(bounds)
    if result == "supported" and not matched:
        result = "unresolved"
    return matched, result


def inference(rows):
    point = gains(rows.mean(0))
    omitted = gains((rows.sum(0)-rows)/(len(rows)-1))
    draws = resample(rows)
    bounds = np.quantile(draws[:, :2], [.0125, .9875], axis=0).T
    rate = np.quantile(draws[:, 2], [.025, .975])
    matched, result = decision(bounds, rate)
    print("Rate_RMS_minus_old", fmt(rows[:, 3].mean(), *rate), "matched", matched)
    print("Comparator gain low high omit_min omit_max influential_ID decision")
    for j, label in enumerate(("B10", "old")):
        x = omitted[:, j]
        print(label, fmt(point[j], *bounds[j], x.min(), x.max()),
              FIRST + np.argmax(abs(x-point[j])), verdict(bounds[j:j+1]))
        cost = rows[:, 2]-rows[:, j]
        print("Wins_ties_losses", (cost < 0).sum(), (cost == 0).sum(), (cost > 0).sum(),
              "best_ID_gain", FIRST+np.argmin(cost), fmt(-cost.min()),
              "worst_ID_cost", FIRST+np.argmax(cost), fmt(cost.max()))
    print("Joint", result)


def summarize(d, ten, values):
    old, rms = ten[:, 0].T
    squared = (values-H)**2
    rows = np.column_stack((weighted(squared), rms.astype(int)-old))
    rates = weighted(ten)
    print("RMSE_B10_old_RMS", fmt(*np.sqrt(rows[:, :3].mean(0))))
    print("Weighted_ten_old_RMS", fmt(*rates.mean(0)))
    print("Stable_old_RMS", old.sum(), rms.sum(), len(old), fmt(old.mean(), rms.mean()))
    print("Both_old_only_RMS_only_neither", (old & rms).sum(), (old & ~rms).sum(),
          (~old & rms).sum(), (~old & ~rms).sum())
    inference(rows)
    print("step ten_old ten_RMS total RMSE_B10 old RMS")
    for j, m in enumerate(MAG):
        index = slice(max(0, 2*j-1), 2*j+1)
        use = ten[:, index]
        print(m, *use.sum((0, 1)), use[..., 0].size,
              fmt(*np.sqrt(squared[:, index].mean((0, 1)))))
    print("q_lower n B10_gain old_gain ten_old ten_RMS")
    bins = np.minimum((4*abs(d.sum(1))/np.sqrt(3)).astype(int), 3)
    for i in range(4):
        mask = bins == i
        if mask.any():
            print(i/4, mask.sum(), fmt(*gains(rows[mask].mean(0)), *rates[mask].mean(0)))
        else:
            print(i/4, 0, "NA")


def main(records):
    cuts = thresholds()
    d, gap, ten, values = simulate(cuts)
    if not records:
        print("IDs", FIRST, FIRST+SIZE-1, "h", H, "cutoffs", *cuts)
        summarize(d, ten, values)
        return
    print("ID step dx dy dz gap_old gap_RMS ten_old ten_RMS B10 old RMS")
    for i in range(SIZE):
        for j, step in enumerate(STEPS):
            print(FIRST+i, f"{step:+.2f}", *(f"{a:.12f}" for a in (*d[i], *gap[i, j])),
                  *ten[i, j].astype(int), *(f"{a:.12f}" for a in values[i, j]))


if __name__ == "__main__":
    if sys.argv[1:] == ["calibrate"]:
        calibrate()
    elif sys.argv[1:] in ([], ["records"]):
        main(len(sys.argv) > 1)
    else:
        raise SystemExit("usage: rms.py [calibrate|records]")

"""Select a centering window before seeing the fresh noise. See selector-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt, verdict


TRAIN, TEST, SIZE = 26688, 30784, 4096
H = (.3, .5)
MAG = np.arange(11) / 20
STEPS = [0.] + [s for m in MAG[1:] for s in (m, -m)]
GRID = np.r_[np.arange(61) / 100, np.inf]
BASELINES = ("B10", "B40", "matched")


def innovations(first, seed, length):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((length, 3))
                     for r in range(first, first + SIZE)])


def observe(x):
    """Only the previous forty seconds enter the decision."""
    if x.shape != (len(x), 4*OLD, 3) or not len(x) or not np.isfinite(x).all():
        raise ValueError("invalid history")
    early, recent = x[:, :-OLD], x[:, -OLD:]
    a = early.mean(1, keepdims=True)
    b = recent.mean(1, keepdims=True)
    energy = ((early-a)**2).sum((1, 2)) + ((recent-b)**2).sum((1, 2))
    scale = np.sqrt(energy / (4*OLD*3))
    if (scale <= 0).any() or not np.isfinite(scale).all():
        raise ValueError("invalid scale")
    signal = abs((a-b).mean((1, 2))) / scale
    if not np.isfinite(signal).all():
        raise ValueError("invalid gap")
    return signal, b, (3*a+b)/4


def histories(x):
    shifted = x.copy()
    tail = x[:, -OLD:].tobytes()
    for step in STEPS:
        shifted[:, :-OLD] = x[:, :-OLD] + step
        if shifted[:, -OLD:].tobytes() != tail:
            raise ArithmeticError("recent samples changed")
        yield observe(shifted)


def simulate(first):
    x = ar1(innovations(first, 5135, 4*OLD), .5)
    v = innovations(first, 5143, NEW)
    fresh = [ar1(v, h, x[:, -1]) for h in H]
    before = [y.tobytes() for y in fresh]
    signals = np.empty((SIZE, len(STEPS)))
    values = np.empty((*signals.shape, len(H), 2))
    for j, (gap, short, long) in enumerate(histories(x)):
        signals[:, j] = gap
        for i, y in enumerate(fresh):
            values[:, j, i, 0] = estimate(y-short)
            values[:, j, i, 1] = estimate(y-long)
    if before != [y.tobytes() for y in fresh]:
        raise ArithmeticError("fresh samples changed")
    return signals, values


def weighted(a):
    # Zero occurs once. Each of the other magnitudes has two signs.
    return (a[:, 0] + .5*a[:, 1:].sum(axis=1)) / len(MAG)


def select(gap, threshold, values):
    use_ten = gap >= threshold
    selected = np.where(use_ten[..., None], values[..., 0], values[..., 1])
    return use_ten, selected


def best(risks):
    if risks.shape != GRID.shape or not np.isfinite(risks).all():
        raise ValueError("invalid training risks")
    return GRID[risks == risks.min()][-1]


def train():
    gap, values = simulate(TRAIN)
    risks = []
    print("threshold training_MSE")
    for t in GRID:
        _, selected = select(gap, t, values)
        risk = weighted((selected-H)**2).mean()
        print(t, f"{risk:.17g}")
        risks.append(risk)
    print("Selected", best(np.array(risks)))


def locked():
    path = Path(__file__).with_name("selection.txt")
    lines = path.read_text(encoding="utf-8").splitlines()
    grid, risks = np.loadtxt(lines[1:-1], unpack=True)
    t = best(risks)
    if not np.array_equal(grid, GRID) or lines[-1] != f"Selected {t}":
        raise ValueError("inconsistent training table")
    return t


def losses(use_ten, estimates):
    squared = (estimates - np.array(H)[:, None])**2
    grouped = weighted(squared)
    # Match each ID's switching probability independently of which view it saw.
    p = weighted(use_ten)[:, None]
    matched = p*grouped[..., 0] + (1-p)*grouped[..., 1]
    return np.concatenate((grouped, matched[..., None]), axis=2)


def contrasts(mse):
    error = np.sqrt(mse)
    return error[..., [0, 1, 3]] - error[..., 2:3]


def resample(rows, draws=DRAWS):
    n = len(rows)
    rng = np.random.default_rng([5135, TEST, 90])
    values = np.empty((draws, len(H), len(BASELINES)))
    for start in range(0, draws, 250):
        part = values[start:start+250]
        ids = rng.integers(n, size=(len(part), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        mse = counts @ rows.reshape(n, -1) / n
        part[:] = contrasts(mse.reshape(len(part), *rows.shape[1:]))
    return values


def inference(rows):
    point = contrasts(rows.mean(axis=0))
    omitted = contrasts((rows.sum(axis=0)-rows)/(len(rows)-1))
    tail = .025 / point.size
    bounds = np.quantile(resample(rows), [tail, 1-tail], axis=0).transpose(1, 2, 0)
    print("h comparator gain low high omit_min omit_max influential_ID decision")
    for i, h in enumerate(H):
        for j, name in enumerate(BASELINES):
            x = omitted[:, i, j]
            print(h, name, fmt(point[i, j], *bounds[i, j], x.min(), x.max()),
                  TEST + np.argmax(abs(x-point[i, j])), verdict(bounds[i, j:j+1]))
        print(h, "both_fixed", verdict(bounds[i, :2]))
    print("All_six", verdict(bounds.reshape(-1, 2)))


def describe(use_ten, estimates, rows):
    n = len(rows)
    rate = weighted(use_ten).mean()
    p = use_ten[:, 0].mean()
    z = 1.96
    center = p + z*z/(2*n)
    half = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))
    print("Weighted_switch_rate", fmt(rate))
    print("False_switches", use_ten[:, 0].sum(), n, fmt(p), "Wilson95",
          fmt((center-half)/(1+z*z/n), (center+half)/(1+z*z/n)))
    print("h RMSE B10 B40 selector matched")
    for h, error in zip(H, np.sqrt(rows.mean(0))):
        print(h, "RMSE", fmt(*error))
    pooled = rows.mean((0, 1))
    independent = rate*pooled[0] + (1-rate)*pooled[1]
    print("Pooled RMSE", fmt(*np.sqrt(pooled)), "global", fmt(np.sqrt(independent)))
    print("SD ten total B10_03 B40_03 selector_03 B10_05 B40_05 selector_05")
    for j, m in enumerate(MAG):
        index = slice(max(0, 2*j-1), 2*j+1)
        take = use_ten[:, index]
        squared = (estimates[:, index] - np.array(H)[:, None])**2
        print(m, take.sum(), take.size, fmt(*np.sqrt(squared.mean((0, 1))).ravel()))
    print("h comparator wins ties losses worst_ID excess_MSE")
    for i, h in enumerate(H):
        for j, name in enumerate(BASELINES[:2]):
            delta = rows[:, i, 2] - rows[:, i, j]
            k = np.argmax(delta)
            print(h, name, (delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum(),
                  TEST+k, fmt(delta[k]))


def evaluate(records):
    t = locked()
    gap, values = simulate(TEST)
    use_ten, selected = select(gap, t, values)
    estimates = np.concatenate((values, selected[..., None]), axis=-1)
    if records:
        print("ID shift gap use10 B10_03 B40_03 selector_03 B10_05 B40_05 selector_05")
        for r in range(SIZE):
            for j, step in enumerate(STEPS):
                print(TEST+r, f"{step:+.2f}", f"{gap[r,j]:.12f}", int(use_ten[r, j]),
                      *(f"{a:.12f}" for a in estimates[r, j].ravel()))
        return
    print("Threshold", t)
    rows = losses(use_ten, estimates)
    describe(use_ten, estimates, rows)
    inference(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["train"]:
        train()
    elif sys.argv[1:] in ([], ["records"]):
        evaluate(len(sys.argv) > 1)
    else:
        raise SystemExit("usage: selector.py [train|records]")

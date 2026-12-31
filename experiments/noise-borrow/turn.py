"""Test whether the better weight changes between two shifts. See turn-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt, verdict
from direction import H, normalize
from rms import scores


FIRST, BLOCK, BLOCKS = 14125120, 65536, 256
GATE, FIXED = .475, .24691
SLOTS = np.array([.45, -.45, .50, -.50])
MAG = SLOTS[::2]


def cosine(x):
    # Only the angle omits the middle row of each segment.
    u = x[:, :187].mean(1) - x[:, 375:437].mean(1)
    v = x[:, 188:375].mean(1) - x[:, 438:].mean(1)
    length = np.linalg.norm(u, axis=1)*np.linalg.norm(v, axis=1)
    if (length <= 0).any() or not np.isfinite(length).all():
        raise ValueError("undefined angle")
    return np.clip((u*v).sum(1)/length, -1., 1.)


def disagreeing(c):
    return np.flatnonzero(c < .5)


def large(gap):
    return gap >= GATE


def select(x, d, step):
    """Shift the older segment in place. Only evaluate RMS after angle selection."""
    if (x.shape != (len(x), 4*OLD, 3) or not np.isfinite(x).all()
            or step.shape != (len(x),) or d.shape != (len(x), 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., atol=1e-12, rtol=0)):
        raise ValueError("invalid histories or directions")
    delta = np.sqrt(3)*step[:, None]*d
    if not np.allclose(np.linalg.norm(delta, axis=1), np.sqrt(3)*abs(step),
                       atol=1e-12, rtol=0):
        raise ArithmeticError("shift length changed")
    recent = x[:, -OLD:].copy()
    x[:, :-OLD] += delta[:, None]
    if not np.array_equal(x[:, -OLD:], recent):
        raise ArithmeticError("recent samples changed")
    c = cosine(x)
    idx = disagreeing(c)
    if not len(idx):
        return idx, idx, c[idx], c[idx], recent[:0, :1], recent[:0, :1]
    gaps, b, full = scores(x[idx])
    keep = large(gaps[:, 1])
    # The full mean gives the older segment three quarters of the weight.
    fixed = b[keep]+(FIXED/.75)*(full[keep]-b[keep])
    return idx, idx[keep], gaps[keep, 1], c[idx[keep]], b[keep], fixed


def block(first, size=BLOCK, batch=1024):
    old, new, axis, slot = (np.random.default_rng([seed, first, 25])
                            for seed in (5135, 5143, 5214, 5238))
    parts = []
    counts = np.zeros((2, 3), dtype=np.int64)
    for start in range(first, first+size, batch):
        n = min(batch, first+size-start)
        x = ar1(old.standard_normal((n, 4*OLD, 3)), H)
        d = normalize(axis.standard_normal((n, 3)))
        step = SLOTS[slot.integers(len(SLOTS), size=n, dtype=np.int64)]
        angle, idx, gap, c, b, fixed = select(x, d, step)
        for j, mag in enumerate(MAG):
            group = abs(step) == mag
            counts[j] += (group.sum(), group[angle].sum(), group[idx].sum())
        if not len(idx):
            continue
        y = ar1(new.standard_normal((len(idx), NEW, 3)), H, x[idx, -1])
        fresh = y.tobytes()
        values = np.column_stack((estimate(y-b), estimate(y-fixed)))
        if y.tobytes() != fresh:
            raise ArithmeticError("fresh samples changed")
        parts.append((start+idx, step[idx], d[idx], gap, c, values))
    return counts, parts


def simulate():
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        counts, batches = zip(*pool.map(block, starts))
    parts = [part for batch in batches for part in batch]
    totals = sum(counts)
    if (totals[:, 2] < 2).any():
        raise ValueError("need two eligible histories per magnitude")
    return totals, *(np.concatenate(col) for col in zip(*parts))


def gain(mse):
    return np.sqrt(mse[..., 1])-np.sqrt(mse[..., 0])


def contrasts(a, b):
    return np.stack((a, b, b-a), axis=-1)


def bootstrap(loss, k, draws):
    rng = np.random.default_rng([5135, FIRST, k])
    n = len(loss)
    out = np.empty(draws)
    for i in range(draws):
        # A history's multiplicity applies to both columns.
        counts = np.bincount(rng.integers(n, size=n, dtype=np.int64), minlength=n)
        out[i] = gain(counts @ loss / n)
    return out


def analyze(step, loss, draws=24000):
    groups = abs(step)[None, :] == MAG[:, None]
    if not groups.any(0).all() or (groups.sum(1) < 2).any():
        raise ValueError("need both magnitudes and two eligible pairs each")
    samples = []
    point = []
    omitted = np.empty((2, len(step)))
    for j, group in enumerate(groups):
        pair = loss[group]
        n = len(pair)
        point.append(gain(pair.mean(0)))
        samples.append(bootstrap(pair, 90+j, draws))
        # Removing a history leaves the other magnitude unchanged.
        omitted[j, ~group] = point[j]
        omitted[j, group] = gain((pair.sum(0)-pair)/(n-1))
    return contrasts(*point), contrasts(*samples), contrasts(*omitted)


def decision(bounds):
    # Express all three predictions as positive. Only D45 should be negative.
    directed = bounds.T.copy()
    directed[0] = -bounds[::-1, 0]
    return verdict(directed)


def summarize(counts, ids, step, values):
    loss = (values-H)**2
    point, samples, omitted = analyze(step, loss)
    bounds = np.quantile(samples, [1/120, 119/120], axis=0)
    print("IDs", FIRST, FIRST+BLOCK*BLOCKS-1, "h", H, "gate", GATE, "fixed", FIXED)
    for mag, row in zip(MAG, counts):
        group = abs(step) == mag
        if row[2] != group.sum():
            raise ArithmeticError("eligibility count mismatch")
        pair = loss[group]
        diff = pair[:, 1]-pair[:, 0]
        print("Shift_total_angle_eligible", mag, *row)
        print("RMSE_zero_fixed", fmt(*np.sqrt(pair.mean(0))))
        print("Zero_wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
        for label, change in (("Best_ID_gain", diff), ("Worst_ID_cost", -diff)):
            if change.max() > 0:
                print(label, ids[group][change.argmax()], fmt(change.max()))
            else:
                print(label, "absent")
    print("Effect estimate low high omit_min omit_max influential_ID")
    for j, label in enumerate(("D45", "D50", "D50-D45")):
        left = omitted[:, j]
        print(label, fmt(point[j], *bounds[:, j], left.min(), left.max()),
              ids[np.argmax(abs(left-point[j]))])
    print("Reversal", decision(bounds))


def write_records(path, ids, step, d, gap, c, values):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        print("ID step dx dy dz gap cosine zero fixed", file=f)
        for i, key in enumerate(ids):
            row = (*d[i], gap[i], c[i], *values[i])
            print(key, f"{step[i]:+.2f}", *(f"{v:.12f}" for v in row), file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, help="save the eligible pairs to a new file")
    args = parser.parse_args()
    if args.records and (args.records.exists() or not args.records.parent.is_dir()):
        parser.error("--records needs a new path in an existing directory")
    counts, ids, step, d, gap, c, values = simulate()
    summarize(counts, ids, step, values)
    if args.records:
        write_records(args.records, ids, step, d, gap, c, values)

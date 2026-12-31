"""Test dropping the older mean in the disagreement group. See drops-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt, verdict
from direction import H, MAG, STEPS, normalize
from rms import scores


FIRST, BLOCK, BLOCKS = 1542208, 65536, 192
GATE, FIXED = .475, .24691
SLOTS = np.array([0., *STEPS])  # Two zero slots give each magnitude equal probability.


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
        return 0, idx, c[idx], c[idx], recent[:0, :1], recent[:0, :1]
    gaps, b, full = scores(x[idx])
    keep = large(gaps[:, 1])
    # The full mean gives the older segment three quarters of the weight.
    fixed = b[keep]+(FIXED/.75)*(full[keep]-b[keep])
    return len(idx), idx[keep], gaps[keep, 1], c[idx[keep]], b[keep], fixed


def block(first, size=BLOCK, batch=1024):
    old, new, axis, slot = (np.random.default_rng([seed, first, 25])
                            for seed in (5135, 5143, 5214, 5238))
    parts = []
    disagree = 0
    for start in range(first, first+size, batch):
        n = min(batch, first+size-start)
        x = ar1(old.standard_normal((n, 4*OLD, 3)), H)
        d = normalize(axis.standard_normal((n, 3)))
        step = SLOTS[slot.integers(len(SLOTS), size=n, dtype=np.int64)]
        count, idx, gap, c, b, fixed = select(x, d, step)
        disagree += count
        if not len(idx):
            continue
        y = ar1(new.standard_normal((len(idx), NEW, 3)), H, x[idx, -1])
        fresh = y.tobytes()
        values = np.column_stack((estimate(y-b), estimate(y-fixed)))
        if y.tobytes() != fresh:
            raise ArithmeticError("fresh samples changed")
        parts.append((start+idx, step[idx], d[idx], gap, c, values))
    return disagree, parts


def simulate():
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        counts, batches = zip(*pool.map(block, starts))
    parts = [part for batch in batches for part in batch]
    if sum(len(part[0]) for part in parts) < 2:
        raise ValueError("need at least two eligible histories")
    return sum(counts), *(np.concatenate(col) for col in zip(*parts))


def gain(mse):
    return np.sqrt(mse[..., 1])-np.sqrt(mse[..., 0])


def bootstrap(loss, draws=25000):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(loss)
    out = np.empty(draws)
    for i in range(draws):
        counts = np.bincount(rng.integers(n, size=n, dtype=np.int64), minlength=n)
        out[i] = gain(counts @ loss / n)
    return out


def omit(loss):
    return gain((loss.sum(0)-loss)/(len(loss)-1))


def summarize(disagree, ids, step, values):
    loss = (values-H)**2
    point = gain(loss.mean(0))
    bounds = np.quantile(bootstrap(loss), [.025, .975])
    omitted = omit(loss)
    diff = loss[:, 1]-loss[:, 0]
    print("IDs", FIRST, FIRST+BLOCK*BLOCKS-1, "h", H, "gate", GATE, "fixed", FIXED)
    print("Angle_pass_eligible_excluded", disagree, len(ids), BLOCK*BLOCKS-len(ids))
    print("RMSE_zero_fixed", fmt(*np.sqrt(loss.mean(0))))
    print("Gain_low_high", fmt(point, *bounds), verdict(bounds[None, :]))
    print("Omit_min_max_ID", fmt(omitted.min(), omitted.max()),
          ids[np.argmax(abs(omitted-point))])
    print("Wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
    for label, change in (("Best_ID_gain", diff), ("Worst_ID_cost", -diff)):
        if change.max() > 0:
            print(label, ids[change.argmax()], fmt(change.max()))
        else:
            print(label, "absent")
    print("Magnitude count RMSE_zero_fixed")
    for mag in MAG:
        subset = loss[abs(step) == mag]
        print(f"{mag:.2f}", len(subset), fmt(*np.sqrt(subset.mean(0))) if len(subset) else "-")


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
    disagree, ids, step, d, gap, c, values = simulate()
    summarize(disagree, ids, step, values)
    if args.records:
        write_records(args.records, ids, step, d, gap, c, values)

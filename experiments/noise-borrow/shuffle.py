"""Test the locked direction rule against shuffles at similar gaps. See shuffle-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt, verdict
from direction import H, STEPS, normalize
from rms import scores


FIRST, SIZE = 493632, 1048576
GATE, FIXED = .475, .24691
SLOTS = np.array([0., *STEPS])  # Double the unshifted step, one draw per history.


def cosine(x):
    # Drop the two central rows for the angle only. Both means and g retain them.
    u = x[:, :187].mean(1) - x[:, 375:437].mean(1)
    v = x[:, 188:375].mean(1) - x[:, 438:].mean(1)
    length = np.linalg.norm(u, axis=1)*np.linalg.norm(v, axis=1)
    c = np.divide((u*v).sum(1), length, out=np.zeros_like(length), where=length > 0)
    if not np.isfinite(c).all() or not np.isfinite(length).all():
        raise ValueError("invalid direction comparison")
    return np.clip(c, -1., 1.)


def evaluate(x, y, d, step):
    if (x.shape != (len(x), 4*OLD, 3) or y.shape != (len(x), NEW, 3)
            or not np.isfinite(y).all() or step.shape != (len(x),)
            or d.shape != (len(x), 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., atol=1e-12, rtol=0)):
        raise ValueError("invalid segments or directions")
    delta = np.sqrt(3)*step[:, None]*d
    if not np.allclose(np.linalg.norm(delta, axis=1), np.sqrt(3)*abs(step),
                       atol=1e-12, rtol=0):
        raise ArithmeticError("shift length changed")
    fresh = y.tobytes()
    shifted = x.copy()
    shifted[:, :-OLD] += delta[:, None]
    gaps, b, full = scores(shifted)
    mask = gaps[:, 1] >= GATE
    c = cosine(shifted[mask])
    values = np.empty((mask.sum(), 2))
    if mask.any():
        # The full mean puts 75% of its weight on the older segment.
        values[:, 0] = estimate(y[mask]-b[mask])
        ref = b[mask]+(FIXED/.75)*(full[mask]-b[mask])
        values[:, 1] = estimate(y[mask]-ref)
    if shifted[:, -OLD:].tobytes() != x[:, -OLD:].tobytes() or y.tobytes() != fresh:
        raise ArithmeticError("recent or fresh samples changed")
    return mask, gaps[mask, 1], c, values


def simulate(first=FIRST, size=SIZE, batch=1024):
    # Streams run continuously across batches in ID order.
    old, new, axis, slot = (np.random.default_rng([seed, first, 25])
                            for seed in (5135, 5143, 5214, 5238))
    parts = []
    for start in range(first, first+size, batch):
        n = min(batch, first+size-start)
        x = ar1(old.standard_normal((n, 4*OLD, 3)), H)
        y = ar1(new.standard_normal((n, NEW, 3)), H, x[:, -1])
        d = normalize(axis.standard_normal((n, 3)))
        step = SLOTS[slot.integers(len(SLOTS), size=n, dtype=np.int64)]
        mask, gap, c, values = evaluate(x, y, d, step)
        parts.append((np.arange(start, start+n)[mask], step[mask], d[mask], gap, c, values))
    return tuple(np.concatenate(col) for col in zip(*parts))


def bins(gap, scale=200):
    if len(gap) < 2 or not np.isfinite(gap).all() or (gap < GATE).any():
        raise ValueError("need at least two eligible gaps")
    return np.floor(scale*gap).astype(int)-int(scale*GATE)


def compare(group, keep, loss):
    n = np.bincount(group)
    k = np.bincount(group, keep)
    p = k/np.maximum(1, n)
    # A uniform permutation assigns each ID the bin's fixed-weight probability.
    observed = np.where(keep, loss[:, 1], loss[:, 0])
    expected = p[group]*loss[:, 1]+(1-p[group])*loss[:, 0]
    return n, k, p, observed, expected


def omit(group, keep, loss):
    n, k, p, observed, expected = compare(group, keep, loss)
    delta = loss[:, 1]-loss[:, 0]
    total = np.bincount(group, delta)[group]
    # Recompute the affected bin. A removed singleton leaves zero contribution.
    after = (k[group]-keep)/np.maximum(1, n[group]-1)
    shuffled = expected.sum()-loss[:, 0]-p[group]*total+after*(total-delta)
    return np.sqrt(shuffled/(len(group)-1))-np.sqrt((observed.sum()-observed)/(len(group)-1))


def bootstrap(group, keep, loss, draws=10000):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(group)
    observed = np.where(keep, loss[:, 1], loss[:, 0])
    delta = loss[:, 1]-loss[:, 0]
    out = np.empty(draws)
    for i in range(draws):
        count = np.bincount(rng.integers(n, size=n, dtype=np.int64), minlength=n)
        size = np.bincount(group, count)
        p = np.bincount(group, count*keep)/np.maximum(1, size)
        shuffled = count @ loss[:, 0] + p @ np.bincount(group, count*delta)
        out[i] = np.sqrt(shuffled/n)-np.sqrt((count @ observed)/n)
    return out


def permutations(group, keep, loss, draws=999):
    rng = np.random.default_rng([5238, FIRST, 91])
    n, k, _, _, _ = compare(group, keep, loss)
    groups = [np.flatnonzero(group == j) for j in np.flatnonzero((k > 0) & (k < n))]
    out = np.empty(draws)
    shuffled = keep.copy()
    for i in range(draws):
        for ids in groups:
            shuffled[ids] = rng.permutation(keep[ids])
        if not np.array_equal(np.bincount(group, shuffled), k):
            raise ArithmeticError("a bin changed its drop count")
        out[i] = np.where(shuffled, loss[:, 1], loss[:, 0]).mean()
    return out


def summarize(ids, gap, group, keep, values):
    loss = (values-H)**2
    n, k, p, actual, expected = compare(group, keep, loss)
    mixed = (k > 0) & (k < n)
    rmse = np.sqrt(actual.mean())
    point = np.sqrt(expected.mean())-rmse
    bounds = np.quantile(bootstrap(group, keep, loss), [.025, .975])
    omitted = omit(group, keep, loss)
    fine = compare(bins(gap, 400), keep, loss)[-1]
    mc = permutations(group, keep, loss)
    diff = expected-actual
    print("IDs", FIRST, FIRST+SIZE-1, "h", H, "gate", GATE, "fixed", FIXED)
    print("Eligible_excluded_drops", len(ids), SIZE-len(ids), (~keep).sum())
    print("Bins_mixed_mixed_IDs_expected_changes", (n > 0).sum(), mixed.sum(),
          n[mixed].sum(), fmt((2*k*(1-p)).sum()))
    print("RMSE_zero_fixed", fmt(*np.sqrt(loss.mean(0))))
    print("RMSE_observed_shuffle", fmt(rmse, np.sqrt(expected.mean())))
    print("Gain_low_high", fmt(point, *bounds), verdict(bounds[None, :]))
    print("Omit_min_max_ID", fmt(omitted.min(), omitted.max()),
          ids[np.argmax(abs(omitted-point))])
    print("Wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
    for label, change in (("Best_ID_gain", diff), ("Worst_ID_cost", -diff)):
        if change.max() > 0:
            print(label, ids[change.argmax()], fmt(change.max()))
        else:
            print(label, "absent")
    print("Exact_MSE_MC_mean_SE", fmt(expected.mean(), mc.mean(), mc.std(ddof=1)/np.sqrt(len(mc))))
    print("Gain_width_0.0025", fmt(np.sqrt(fine.mean())-rmse))


def decisions(gap, cosine_values):
    return bins(gap), cosine_values >= .5


def main(records):
    ids, step, d, gap, c, values = simulate()
    group, keep = decisions(gap, c)
    if not records:
        summarize(ids, gap, group, keep, values)
        return
    print("ID step dx dy dz gap cosine bin agree zero fixed")
    for i, key in enumerate(ids):
        print(key, f"{step[i]:+.2f}", *(f"{v:.12f}" for v in (*d[i], gap[i], c[i])),
              group[i], int(keep[i]), *(f"{v:.12f}" for v in values[i]))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: shuffle.py [records]")
    main(len(sys.argv) > 1)

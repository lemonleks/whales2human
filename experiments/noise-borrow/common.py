"""Compare common and separately selected histories. See common-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt
from direction import H, normalize
from rms import scores


FIRST, BLOCK, BLOCKS = 30902336, 65536, 256
MAG = np.array([.45, .50])
GATE, FIXED = .475, .24691


def eligible(gap, cosine):
    return (gap >= GATE) & (cosine < .5)


def select(x, sign, d):
    """Check both angles first. Shift each candidate from its original history."""
    n = len(x)
    if (x.shape != (n, 4*OLD, 3) or not np.isfinite(x).all()
            or sign.shape != (n,) or (abs(sign) != 1).any() or d.shape != (n, 3)
            or not np.allclose(np.linalg.norm(d, axis=1), 1., atol=1e-12, rtol=0)):
        raise ValueError("invalid histories, signs or directions")
    delta = np.sqrt(3)*MAG[None, :, None]*(sign[:, None]*d)[:, None]
    if not np.allclose(np.linalg.norm(delta, axis=2), np.sqrt(3)*MAG, atol=1e-12, rtol=0):
        raise ArithmeticError("shift length changed")
    # Adding a constant to the older samples shifts both half means by that constant.
    u = (x[:, :187].mean(1)-x[:, 375:437].mean(1))[:, None]+delta
    v = (x[:, 188:375].mean(1)-x[:, 438:].mean(1))[:, None]+delta
    length = np.linalg.norm(u, axis=2)*np.linalg.norm(v, axis=2)
    if (length <= 0).any() or not np.isfinite(length).all():
        raise ValueError("undefined angle")
    c = np.clip((u*v).sum(2)/length, -1., 1.)
    angle = c < .5
    idx = np.flatnonzero(angle.any(1))
    if not len(idx):
        return angle.sum(0), None
    gaps, recent, fixed = [], [], []
    for j in range(2):
        view = x[idx]  # Advanced indexing gives an independent copy for each shift.
        view[:, :-OLD] += delta[idx, j, None]
        if not np.array_equal(view[:, -OLD:], x[idx, -OLD:]):
            raise ArithmeticError("recent samples changed")
        gap, b, full = scores(view)
        gaps.append(gap[:, 1])
        recent.append(b)
        fixed.append(b+(FIXED/.75)*(full-b))
    gap = np.column_stack(gaps)
    keep = eligible(gap, c[idx])
    use = keep.any(1)
    if not use.any():
        return angle.sum(0), None
    selected = idx[use]
    refs = [ref[use] for ref in recent+fixed]
    return angle.sum(0), (selected, gap[use], c[selected], keep[use], refs)


def paired(y, refs):
    if y.shape != (len(y), NEW, 3) or any(b.shape != (len(y), 1, 3) for b in refs):
        raise ValueError("unmatched continuations or references")
    fresh = y.tobytes()
    a, b, f45, f50 = [estimate(y-ref) for ref in refs]
    if not np.array_equal(a, b) or y.tobytes() != fresh:
        raise ArithmeticError("zero estimates differ or fresh samples changed")
    return np.column_stack((a, f45, f50))


def block(first, size=BLOCK, batch=1024):
    old, new, axis, slot = (np.random.default_rng([seed, first, 25])
                            for seed in (5135, 5143, 5214, 5238))
    angles = np.zeros(2, dtype=np.int64)
    parts = []
    for start in range(first, first+size, batch):
        n = min(batch, first+size-start)
        x = ar1(old.standard_normal((n, 4*OLD, 3)), H)
        d = normalize(axis.standard_normal((n, 3)))
        sign = 1-2*slot.integers(2, size=n, dtype=np.int64)
        counts, data = select(x, sign, d)
        angles += counts
        if data is None:
            continue
        idx, gap, c, keep, refs = data
        y = ar1(new.standard_normal((len(idx), NEW, 3)), H, x[idx, -1])
        parts.append((start+idx, sign[idx], d[idx], gap, c, keep, paired(y, refs)))
    return angles, parts


def simulate():
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        counts, batches = zip(*pool.map(block, starts))
    parts = [part for batch in batches for part in batch]
    if not parts:
        raise ValueError("no eligible history")
    return sum(counts), *(np.concatenate(col) for col in zip(*parts))


def contributions(keep, loss):
    """Store one count and the matching loss sums per set, before resampling."""
    common = keep.all(1)
    if common.sum() < 2 or not keep.any(1).all():
        raise ValueError("need two common IDs and only union rows")
    a, b = keep.T
    zero, x, y = loss.T
    return np.column_stack((common, common*zero, common*x, common*y,
                            a, a*zero, a*x, b, b*zero, b*y))


def contrasts(total):
    m, z, x, y, a, za, xa, b, zb, yb = np.moveaxis(total, -1, 0)
    if (m <= 0).any() or (a <= 0).any() or (b <= 0).any():
        raise ValueError("empty comparison group")
    d45 = np.sqrt(x/m)-np.sqrt(z/m)
    d50 = np.sqrt(y/m)-np.sqrt(z/m)
    change = d50-d45
    if not np.allclose(change, np.sqrt(y/m)-np.sqrt(x/m), atol=1e-12, rtol=0):
        raise ArithmeticError("shared zero reference did not cancel")
    separate = (np.sqrt(yb/b)-np.sqrt(zb/b))-(np.sqrt(xa/a)-np.sqrt(za/a))
    return np.stack((d45, d50, change, separate, separate-change), axis=-1)


def analyze(keep, loss, draws=20000):
    rows = contributions(keep, loss)
    total = rows.sum(0)
    n = len(rows)
    rng = np.random.default_rng([5135, FIRST, 90])
    samples = np.empty((draws, rows.shape[1]))
    for i in range(draws):
        # Every view of a history receives exactly the same multiplicity.
        counts = np.bincount(rng.integers(n, size=n, dtype=np.int64), minlength=n)
        samples[i] = counts @ rows
    return contrasts(total), contrasts(samples), contrasts(total-rows)


def summarize(angles, ids, keep, values):
    loss = (values-H)**2
    point, samples, omitted = analyze(keep, loss)
    bounds = np.quantile(samples, [.005, .995], axis=0)
    common = keep.all(1)
    print("IDs", FIRST, FIRST+BLOCK*BLOCKS-1, "h", H, "gate", GATE, "fixed", FIXED)
    print("Angle45_angle50_pass45_pass50", *angles, *keep.sum(0))
    print("Only45_only50_both_union_neither", *(keep.sum(0)-common.sum()),
          common.sum(), len(ids), BLOCK*BLOCKS-len(ids))
    print("Shift common_zero_fixed separate_zero_fixed D_separate_minus_common")
    for j, mag in enumerate(MAG):
        pair = loss[:, [0, j+1]]
        base = np.sqrt(pair[common].mean(0))
        other = np.sqrt(pair[keep[:, j]].mean(0))
        print(mag, fmt(*base, *other, other[1]-other[0]-point[j]))
        diff = pair[common, 1]-pair[common, 0]
        print("Common_zero_wins_ties_losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
    delta = loss[common, 2]-loss[common, 1]
    for label, change in (("Fixed_improved_ID_by", -delta), ("Fixed_worsened_ID_by", delta)):
        if change.max() > 0:
            print(label, ids[common][change.argmax()], fmt(change.max()))
        else:
            print(label, "absent")
    print("Effect estimate low high omit_min omit_max influential_ID")
    for j, label in enumerate(("D45", "D50", "C", "S", "R")):
        left = omitted[:, j]
        print(label, fmt(point[j], *bounds[:, j], left.min(), left.max()),
              ids[np.argmax(abs(left-point[j]))])


def write_records(path, ids, sign, d, gap, cosine, keep, values):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        print("ID sign dx dy dz g45 g50 c45 c50 pass45 pass50 zero fixed45 fixed50", file=f)
        for i, key in enumerate(ids):
            row = (*d[i], *gap[i], *cosine[i])
            print(key, sign[i], *(f"{v:.12f}" for v in row), *keep[i].astype(int),
                  *(f"{v:.12f}" for v in values[i]), file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, help="save the union to a new file")
    args = parser.parse_args()
    if args.records and (args.records.exists() or not args.records.parent.is_dir()):
        parser.error("--records needs a new path in an existing directory")
    angles, ids, sign, d, gap, cosine, keep, values = simulate()
    summarize(angles, ids, keep, values)
    if args.records:
        write_records(args.records, ids, sign, d, gap, cosine, keep, values)

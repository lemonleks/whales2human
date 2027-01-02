"""Test one current-gap switch against both constant weights. See choice-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt
from common import FIXED, eligible
from rms import H, scores


FIRST, BLOCK, BLOCKS = 601327680, 1 << 18, 512
CUT = .580
Z = 2.241402727604947
PILOT = "539c7900f0bbb2a8e6110a1a5f91585cfa917ea89f4e052d48e881626167cbbe"
SHIFT = np.array([np.sqrt(3)*.50, 0., 0.])
NAMES = ("zero", "fixed")


def choose(gap):
    if gap.ndim != 1 or not np.isfinite(gap).all():
        raise ValueError("invalid current gaps")
    return gap >= CUT


def development(path):
    """Optional old-data replay only. It cannot update the frozen switch."""
    if sha256(path.read_bytes()).hexdigest() != PILOT:
        raise ValueError("expected the original #5290 table with LF endings")
    g, c, a, b = np.loadtxt(path, skiprows=1, usecols=(6, 8, 10, 11)).T
    if len(g) != 140206 or not eligible(g, c).all():
        raise ValueError("unexpected development sample")
    for k in range(500, 651, 5):
        fixed = g >= k/1000
        print(k/1000, fixed.sum(), fmt(np.sqrt(np.mean((np.where(fixed, b, a)-H)**2))))


def check(a, b):
    if not np.allclose(a, b, atol=1e-12, rtol=0):
        raise ArithmeticError("conditional simulation check failed")


@cache
def projection():
    """Angle screen from #5293, independent of that branch and its matching step."""
    i = np.arange(4*OLD)
    l = np.zeros((2, len(i)))
    l[0, :187], l[0, 375:437] = 1/187, -1/62
    l[1, 188:375], l[1, 438:] = 1/187, -1/62
    r = H**abs(i[:, None]-i)
    k = l @ r @ l.T
    p = np.linalg.solve(k, l @ r).T
    q = np.eye(len(i)) - p @ l
    check(l @ p, np.eye(2))
    check(q @ r @ q.T + p @ k @ p.T, r)
    return l, p, np.linalg.cholesky(k)


def check_shift(shift):
    if shift.shape != (3,) or not np.isfinite(shift).all():
        raise ValueError("expected one finite three-axis shift")


def cosine(d, shift=SHIFT):
    check_shift(shift)
    if d.shape != (len(d), 2, 3) or not np.isfinite(d).all():
        raise ValueError("invalid mean differences")
    a, b = d[:, 0]+shift, d[:, 1]+shift
    norm = np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1)
    if (norm <= 0).any() or not np.isfinite(norm).all():
        raise ValueError("undefined angle")
    return np.clip((a*b).sum(axis=1)/norm, -1., 1.)


def restore(d, u, shift=SHIFT):
    check_shift(shift)
    if u.shape != (len(d), 4*OLD, 3) or d.shape != (len(d), 2, 3):
        raise ValueError("wrong history dimensions")
    l, p, _ = projection()
    x0 = ar1(u, H)
    x = x0 + p @ (d - l @ x0)
    check(l @ x, d)
    x[:, :3*OLD] += shift
    return x


def block(first, size=BLOCK, batch=32768):
    _, _, chol = projection()
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    count = 0
    parts = []
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        c = cosine(d)
        idx = np.flatnonzero(c < .5)
        count += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        gaps, recent, full = scores(x)
        g = gaps[:, 1]
        keep = eligible(g, c[idx])
        if not keep.any():
            continue
        fixed = choose(g[keep])
        b = recent[keep]
        # The 40-second mean gives the older segment 75% weight.
        ref = b + (FIXED/.75)*(full[keep]-b)
        y = ar1(fresh.standard_normal((len(b), NEW, 3)), H, x[keep, -1])
        zero, old = estimate(y-b), estimate(y-ref)
        parts.append(np.column_stack((first+i+idx[keep], g[keep], c[idx[keep]],
                                      FIXED*fixed, zero, old, np.where(fixed, old, zero))))
    return count, np.concatenate(parts) if parts else np.empty((0, 7))


def gains(mse):
    rmse = np.sqrt(mse)
    return rmse[..., :2]-rmse[..., 2:]


def primary(loss):
    if (loss.shape != (len(loss), 3) or len(loss) < 2 or not np.isfinite(loss).all()
            or (loss < 0).any()):
        raise ValueError("invalid paired losses")
    mse = loss.mean(axis=0)
    rmse = np.sqrt(mse)
    if (rmse <= 0).any():
        raise ValueError("undefined RMSE derivative")
    influence = (loss-mse)/(2*rmse)
    se = (influence[:, :2]-influence[:, 2:]).std(axis=0, ddof=1)/np.sqrt(len(loss))
    point = gains(mse)
    bounds = point + np.array([[-Z], [Z]])*se
    return rmse, point, se, bounds


def verdict(bounds, se, fixed):
    if (se <= 0).any() or not fixed.any() or fixed.all():
        return "unresolved"
    if (bounds[0] > 0).all():
        return "supported"
    return "contradicted" if (bounds[1] < 0).any() else "unresolved"


def sensitivity(loss, sizes, draws=20000, first=FIRST):
    """Repeat blocks with their actual counts. Never average block RMSEs."""
    if len(sizes) < 2 or min(sizes) <= 0 or sum(sizes) != len(loss):
        raise ValueError("invalid block counts")
    sums = np.add.reduceat(loss, np.cumsum(sizes)-sizes, axis=0)
    totals = np.column_stack((sizes, sums))
    omitted = totals.sum(axis=0)-totals
    rng = np.random.default_rng([5135, first, 90])
    sample = np.empty((draws, 4))
    for i in range(0, draws, 256):
        idx = rng.integers(len(sizes), size=(min(draws-i, 256), len(sizes)), dtype=np.int64)
        sample[i:i+256] = totals[idx].sum(axis=1)
    return (gains(omitted[:, 1:]/omitted[:, :1]), gains(sample[:, 1:]/sample[:, :1]))


def report(rows, sizes, starts):
    ids = rows[:, 0].astype(np.int64)
    fixed = choose(rows[:, 1])
    if (not eligible(rows[:, 1], rows[:, 2]).all() or (np.diff(ids) <= 0).any()
            or not np.array_equal(rows[:, 3], FIXED*fixed)
            or not np.array_equal(rows[:, 6], np.where(fixed, rows[:, 5], rows[:, 4]))):
        raise ValueError("invalid records or selections")
    loss = (rows[:, 4:]-H)**2
    rmse, point, se, bounds = primary(loss)
    omitted, boot = sensitivity(loss, sizes)
    limits = np.quantile(boot, [1/80, 79/80], axis=0)
    print("RMSE zero fixed switch", fmt(*rmse))
    print("root expected shuffled MSE", fmt(np.sqrt(np.where(fixed, rmse[1]**2,
                                                              rmse[0]**2).mean())))
    for j, name in enumerate(NAMES):
        branch = fixed == j
        if branch.any():
            print("choose", name, branch.sum(), "RMSE zero fixed",
                  fmt(*np.sqrt(loss[branch, :2].mean(axis=0))))
        else:
            print("choose", name, 0)
        save = loss[:, j]-loss[:, 2]
        print(name, "gain SE limits", fmt(point[j], se[j], *bounds[:, j]))
        print(name, "switch wins ties losses", (save > 0).sum(), (save == 0).sum(),
              (save < 0).sum())
        for kind, change in (("saving", save), ("cost", -save)):
            k = change.argmax()
            print(name, kind, f"{ids[k]} {fmt(change[k])}" if change[k] > 0 else "none")
        out = omitted[:, j]
        print(name, "omit range", fmt(out.min(), out.max()), "first ID",
              starts[abs(out-point[j]).argmax()], "bootstrap", fmt(*limits[:, j]))
    print("Beats_both", verdict(bounds, se, fixed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--records", type=Path)
    mode.add_argument("--development", type=Path)
    args = parser.parse_args()
    if args.development:
        return development(args.development)
    if args.records and args.records.exists():
        parser.error("choose a new records path")
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        angles, parts = zip(*pool.map(block, starts))
    sizes = np.array([len(part) for part in parts])
    rows = np.concatenate(parts)
    del parts
    print("candidates", BLOCK*BLOCKS, "angle", sum(angles), "eligible", len(rows))
    report(rows, sizes, starts)
    if args.records:
        with args.records.open("x", encoding="utf-8", newline="\n") as f:
            np.savetxt(f, rows, fmt=["%d"]+["%.15f"]*6, comments="",
                       header="id gap cosine weight zero fixed switch")


if __name__ == "__main__":
    main()

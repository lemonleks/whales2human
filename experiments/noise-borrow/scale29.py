"""Balance observed noise scales within fixed pairs. See scale29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from near import check
from rms29 import (BLOCK, FIXED, GATE, H, NEW, PER_POOL, REPEATS, RUNS, TIGHT, ar1,
                   block, choose, combine, direction, losses, other_means, selections, verdict)


FIRST, POOLS = 10569091136, 256
STRIDE = PER_POOL*BLOCK
OLD = [8891369536+i*STRIDE for i in (0, 64, 128, 192)]
CRITICAL = 3.952000404000467
WIDTH = 16+3*2*2*RUNS
CASES = ("own", "mix", "swap", "center")
POPS = [c+g for c in CASES for g in ("LH", "HH")]
NAMES = [c+g for c in CASES for g in ("LH", "HH", "D")]+["effect", "exchange", "centers", "endpoint"]
EXTRA = ["scale", "rank"]


def innovations(first, lengths, indices):
    """Preserve the original stream for all high IDs, retaining only the paired ones."""
    out = np.empty((len(indices), REPEATS, NEW, 3))
    offset = 0
    for j, n in enumerate(lengths):
        select = (indices >= offset) & (indices < offset+n)
        if select.any():
            rng = np.random.default_rng([5143, first+j*BLOCK, 25])
            u = rng.standard_normal((n, REPEATS, NEW, 3))
            out[select] = u[indices[select]-offset]
        offset += n
    if (indices < 0).any() or (indices >= offset).any():
        raise ValueError("invalid paired index")
    return out.reshape(-1, NEW, 3)


def scales(state, gaps):
    """Recover the RMS of the 1,500 residuals from the raw and normalized gaps."""
    delta = (state[:, 1]-state[:, 0])/FIXED
    s = np.sqrt((delta**2).mean(1))/gaps
    if not np.isfinite(s).all() or (s <= 0).any():
        raise ValueError("invalid residual scale")
    return delta, s


def score(state, delta, s, u, triples):
    n = len(s)
    if not n or n % 2 or u.shape != (n*REPEATS, NEW, 3):
        raise ValueError("expected pairs in LH, HH order")
    recent, last = state[:, 0], state[:, 2]
    partner = s.reshape(-1, 2)[:, ::-1].reshape(n, 1)
    ratio = partner/s[:, None]
    moved = ratio*delta
    check(np.sqrt((moved**2).mean(1))/partner[:, 0], np.sqrt((delta**2).mean(1))/s)
    weights = np.broadcast_to(triples[:, [2, 1]].T.reshape(-1, 1), (2*RUNS, n))
    y = ar1(u, H, last.repeat(REPEATS, axis=0))
    shifted = recent+ratio*(last-recent)
    z = ar1(u, H, shifted.repeat(REPEATS, axis=0))

    def sums(samples, d):
        error = losses(samples, recent[:, None], d[:, None], weights)
        return error.reshape(-1, 2, 2, RUNS).sum(0)

    return np.stack([sums(y, delta), sums(z, moved), sums(y, moved)])


def pool_row(first, triples):
    row = np.zeros(WIDTH)
    row[0] = first
    parts = []
    for j in range(PER_POOL):
        counts, (ids, gap, _, state) = block(first+j*BLOCK, BLOCK, 16384)
        row[1:4] += counts
        row[4] += len(ids)
        common = gap[:, 0] >= GATE
        row[5] += common.sum()
        keep = common & choose(gap[:, 1])
        parts.append((ids[keep], gap[keep], state[keep]))
    ids, gap, state = combine(parts)
    groups, mutual = selections(ids, gap)
    idx = np.column_stack(groups[4:6])
    row[6:10] = len(groups[0]), len(groups[1]), len(mutual), len(idx)
    if not len(idx):
        return row, np.empty((0, 6))
    flat = idx.ravel()
    paired = state[flat]
    g = gap[idx, 1]
    delta, s = scales(paired, g.ravel())
    a, b = s.reshape(-1, 2).T
    row[10:16] = *g.sum(0), a.sum(), b.sum(), (a < b).sum(), (a == b).sum()
    u = innovations(first, [len(x[0]) for x in parts], flat)
    row[16:] = score(paired, delta, s, u, triples).ravel()
    return row, np.column_stack([ids[idx], g, a, b])


def contrasts(total):
    n = total[..., 9]
    sums = total[..., 16:].reshape(*n.shape, 3, 2, 2, RUNS)
    if (n <= 0).any() or (sums <= 0).any():
        raise ValueError("insufficient coverage or nonpositive loss")
    own, swap, center = np.moveaxis(sums, -4, 0)
    # Each side sees both observed scales. Mix the losses before taking square roots.
    combined = np.stack([own, (own+swap)/2, swap, center], axis=-4)
    rmse = np.sqrt(combined/n[..., None, None, None, None])
    gain = rmse[..., 1, :]-rmse[..., 0, :]
    d = gain[..., 0, :]-gain[..., 1, :]
    o, m, w, c = np.moveaxis(d, -2, 0)
    by_case = np.concatenate([gain, d[..., None, :]], axis=-2).reshape(*n.shape, 12, RUNS)
    values = np.concatenate([by_case, np.stack([m-o, w-o, c-o, w-c], axis=-2)], axis=-2)
    check(values[..., 13, :], values[..., 14, :]+values[..., 15, :])
    extras = np.stack([(total[..., 12]-total[..., 13])/n,
                       (total[..., 14]+total[..., 15]/2)/n-.5], axis=-1)
    full = np.concatenate([values, values.mean(-1, keepdims=True)], axis=-1)
    return rmse.reshape(*n.shape, 8, 2, RUNS), np.concatenate([full.reshape(*n.shape, -1), extras], axis=-1)


def paired(rows):
    if (rows.shape != (POOLS, WIDTH) or not np.isfinite(rows).all() or (rows < 0).any()
            or not np.array_equal(rows[:, 0], FIRST+STRIDE*np.arange(POOLS, dtype=np.int64))
            or (rows[:, :10] != np.floor(rows[:, :10])).any()
            or (rows[:, 14:16] != np.floor(rows[:, 14:16])).any()):
        raise ValueError("invalid pool table")
    if ((rows[:, 1:3] > STRIDE).any() or (rows[:, 3:4] > rows[:, 1:3]).any()
            or (rows[:, 5] < rows[:, 6:8].sum(1)).any() or (rows[:, 8:9] > rows[:, 6:8]).any()
            or (np.diff(rows[:, 3:6]) > 0).any() or (rows[:, 9] > rows[:, 8]).any()
            or (rows[:, 14:16].sum(1) > rows[:, 9]).any()
            or ((rows[:, 16:] == 0) != (rows[:, 9:10] == 0)).any()):
        raise ValueError("inconsistent counts or losses")
    total = rows.sum(0)
    rmse, point = contrasts(total)
    omitted = contrasts(total-rows)[1]
    z = omitted-omitted[0]
    se = np.sqrt((POOLS-1)/POOLS*((z-z.mean(0))**2).sum(0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return rmse, point, se, limits, omitted


def report(rows, pairs, old=False):
    total = rows.sum(0)
    counts = total[:10].astype(np.int64)
    if (pairs.shape != (counts[9], 6) or not np.isfinite(pairs).all()
            or len(np.unique(pairs[:, :2])) != 2*len(pairs)
            or (abs(pairs[:, 2]-pairs[:, 3]) > TIGHT).any()):
        raise ValueError("invalid pair table")
    print("angle", *counts[1:4])
    print("gap", *counts[4:6])
    print("groups", *counts[6:8])
    print("pairs", *counts[8:10])
    print("means", *(f"{v:.12f}" for v in total[10:14]/total[9]))
    mean = np.r_[np.arange(RUNS, len(NAMES)*(RUNS+1), RUNS+1), -2, -1]
    if old:
        for name, value in zip(NAMES+EXTRA, contrasts(total)[1][mean]):
            print("exploratory", name, f"{value:.12f}")
        return
    rmse, point, se, limits, omitted = paired(rows)
    labels = [*range(1, RUNS+1), "mean"]
    print("excluded population RMSE_L RMSE_B")
    for name, panel in zip(POPS, rmse):
        for label, values in zip(labels, np.vstack([panel.T, panel.mean(1)])):
            print(label, name, *(f"{x:.12f}" for x in values))
    print("excluded contrast estimate SE lower upper omit_min omit_max direction")
    primary = None
    keys = [(name, label) for name in NAMES for label in labels]+[(name, "mean") for name in EXTRA]
    for k, (name, label) in enumerate(keys):
        d = omitted[:, k]
        values = point[k], se[k], *limits[:, k], d.min(), d.max()
        sign = direction(se[k], *limits[:, k])
        print(label, name, *(f"{x:.12f}" for x in values), sign)
        if name == "effect" and label == "mean":
            primary = verdict(sign)
    largest = rows[:, 9].argmax()
    print("omitting largest", int(rows[largest, 0]), *(f"{x:.12f}" for x in omitted[largest, mean]))
    print("full prediction", primary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    parser.add_argument("--pairs", type=Path)
    parser.add_argument("--old", action="store_true")
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.blocks, args.pairs) if p]
    if len(set(paths)) != len(paths) or any(p.exists() for p in paths):
        parser.error("choose distinct new output paths")
    run = partial(pool_row, triples=other_means())
    starts = OLD if args.old else range(FIRST, FIRST+POOLS*STRIDE, STRIDE)
    with ProcessPoolExecutor(max_workers=min(8, len(starts))) as pool:
        rows = np.empty((len(starts), WIDTH))
        pairs = []
        for i, (row, table) in enumerate(pool.map(run, starts), 1):
            rows[i-1] = row
            pairs.append(table)
            print(f"Pools {i}/{len(starts)}", file=sys.stderr, flush=True)
    print("tight pairs by pool", *(int(n) for n in rows[:, 9]), file=sys.stderr)
    pairs = np.concatenate(pairs)
    report(rows, pairs, args.old)
    for path, values in ((args.blocks, rows), (args.pairs, pairs)):
        if path:
            with path.open("xb") as stream:
                np.save(stream, values, allow_pickle=False)


if __name__ == "__main__":
    main()

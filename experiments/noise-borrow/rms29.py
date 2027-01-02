"""Match histories from the two upper groups at shift 0.50. See rms29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, ar1
from choice import choose
from common import FIXED, GATE
from near import block, closest, combine
from retain29 import direction, other_means
from rms import H
from same30 import BLOCK, REPEATS, RUNS, losses


FIRST, POOLS, PER_POOL = 8052508736, 128, 20
LIMIT, TIGHT = .00005, .00001
CRITICAL = 3.9151071869739544
POPS = ("allLH", "allHH", "matchLH", "matchHH", "tightLH", "tightHH")
NAMES = ("allLH", "allHH", "allD", "matchLH", "matchHH", "matchD",
         "tightLH", "tightHH", "tightD", "attenuation", "sensitivity")
WIDTH = 17 + len(POPS)*2*RUNS


def match(ids, g, high):
    """LH queries HH and vice versa. Only reciprocal first choices survive."""
    if (g.shape != ids.shape or high.shape != ids.shape or high.dtype != bool
            or not np.isfinite(g).all() or (np.diff(ids) <= 0).any()):
        raise ValueError("expected finite gaps and ordered IDs")
    lh, hh = np.flatnonzero(~high), np.flatnonzero(high)
    if not len(lh) or not len(hh):
        return np.empty((0, 2), dtype=int)
    partner = closest(lh, hh, g, ids)
    back = np.full(len(ids), -1)
    back[hh] = closest(hh, lh, g, ids)
    both = back[partner] == lh
    pairs = np.column_stack([lh[both], partner[both]])
    if len(np.unique(pairs)) != pairs.size:
        raise ArithmeticError("reused history")
    return pairs


def selections(ids, gap):
    high = choose(gap[:, 0])
    g = gap[:, 1]
    pairs = match(ids, g, high)
    d = abs(g[pairs[:, 0]]-g[pairs[:, 1]])
    groups = (np.flatnonzero(~high), np.flatnonzero(high),
              *pairs[d <= LIMIT].T, *pairs[d <= TIGHT].T)
    return groups, np.column_stack((ids[pairs], g[pairs]))


def score(first, state, triples):
    if not len(state):
        return np.empty((0, 2, RUNS))
    rng = np.random.default_rng([5143, first, 25])
    recent = state[:, :1]
    # Recover O-T from the two centers returned by the #5293 generator.
    delta = (state[:, 1:2]-recent)/FIXED
    weights = np.broadcast_to(triples[:, [2, 1]].T.reshape(-1, 1), (2*RUNS, len(state)))
    y = ar1(rng.standard_normal((len(state)*REPEATS, NEW, 3)), H,
            state[:, 2].repeat(REPEATS, axis=0))
    return losses(y, recent, delta, weights).reshape(-1, 2, RUNS)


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
    ids, gap, _ = combine(parts)
    groups, pairs = selections(ids, gap)
    row[6:11] = len(groups[0]), len(groups[1]), len(pairs), len(groups[2]), len(groups[4])
    values = np.concatenate([score(first+j*BLOCK, s, triples) for j, (_, _, s) in enumerate(parts)])
    sums = row[17:].reshape(len(POPS), 2, RUNS)
    for i, idx in enumerate(groups):
        row[11+i] = gap[idx, 1].sum()
        sums[i] = values[idx].sum(0)
    return row, pairs


def sizes(rows):
    return rows[..., [6, 7, 9, 9, 10, 10]]


def contrasts(totals):
    n = sizes(totals)
    sums = totals[..., 17:].reshape(*n.shape, 2, RUNS)
    if (n <= 0).any() or (sums <= 0).any():
        raise ValueError("insufficient coverage or nonpositive loss")
    rmse = np.sqrt(sums/n[..., None, None])
    a, b, c, d, e, f = np.moveaxis(rmse[..., 1, :]-rmse[..., 0, :], -2, 0)
    raw, matched, tight = a-b, c-d, e-f
    values = np.stack([a, b, raw, c, d, matched, e, f, tight, raw-matched, tight-matched], axis=-2)
    return rmse, np.concatenate([values, values.mean(-1, keepdims=True)], axis=-1)


def paired(rows):
    if (rows.ndim != 2 or rows.shape[1] != WIDTH or len(rows) != POOLS
            or not np.isfinite(rows).all() or (rows < 0).any()
            or not np.array_equal(rows[:, 0], FIRST+PER_POOL*BLOCK*np.arange(POOLS, dtype=np.int64))
            or (rows[:, :11] != np.floor(rows[:, :11])).any()):
        raise ValueError("invalid pool table")
    if ((rows[:, 1:3] > PER_POOL*BLOCK).any() or (rows[:, 3:4] > rows[:, 1:3]).any()
            or (rows[:, 5] < rows[:, 6:8].sum(1)).any() or (rows[:, 8:9] > rows[:, 6:8]).any()
            or (np.diff(rows[:, 3:6]) > 0).any() or (np.diff(rows[:, 8:11]) > 0).any()):
        raise ValueError("inconsistent screen counts")
    sums = rows[:, 17:].reshape(len(rows), len(POPS), 2, RUNS)
    if ((sums == 0) != (sizes(rows) == 0)[..., None, None]).any():
        raise ValueError("inconsistent loss sums")
    total = rows.sum(0)
    scores, point = contrasts(total)
    omitted = contrasts(total-rows)[1]
    z = omitted-omitted[0]
    se = np.sqrt((len(rows)-1)/len(rows)*((z-z.mean(0))**2).sum(0))
    limits = np.array([point-CRITICAL*se, point+CRITICAL*se])
    if not np.isfinite(limits).all():
        raise ArithmeticError("invalid intervals")
    return scores, point, se, limits, omitted


def verdict(sign):
    return {"positive": "supported", "negative": "failed", "unresolved": "unresolved"}[sign]


def report(rows, pairs):
    rmse, point, se, limits, omitted = paired(rows)
    total = rows.sum(0)
    counts = total[:11].astype(np.int64)
    print("angle", *counts[1:4])
    print("gap", *counts[4:6])
    print("groups", *counts[6:8])
    print("pairs", *counts[8:11])
    print("means", *(f"{v:.12f}" for v in total[11:17]/sizes(total)))
    if (pairs.shape != (counts[8], 4) or not np.isfinite(pairs).all()
            or len(np.unique(pairs[:, :2])) != 2*len(pairs)):
        raise ValueError("invalid pair table")
    diff = pairs[:, 2]-pairs[:, 3]
    for name, tol, count in zip(("main", "tight"), (LIMIT, TIGHT), counts[9:11]):
        mask = abs(diff) <= tol
        g, d = pairs[mask, 2:], diff[mask]
        if len(g) != count:
            raise ValueError("pair counts disagree")
        stats = np.median(abs(d)), abs(d).max(), abs(d).mean(), d.mean(), g.min(), g.max()
        print("distance", name, *(f"{v:.12f}" for v in stats))
    labels = [*range(1, RUNS+1), "mean"]
    print("excluded population RMSE_L RMSE_B")
    for name, panel in zip(POPS, rmse):
        for label, values in zip(labels, np.vstack([panel.T, panel.mean(1)])):
            print(label, name, *(f"{x:.12f}" for x in values))
    print("excluded contrast estimate SE lower upper omit_min omit_max direction")
    signs = []
    for j, name in enumerate(NAMES):
        for k, label in enumerate(labels):
            d = omitted[:, j, k]
            values = point[j, k], se[j, k], *limits[:, j, k], d.min(), d.max()
            sign = direction(se[j, k], *limits[:, j, k])
            print(label, name, *(f"{x:.12f}" for x in values), sign)
            if label == "mean":
                signs.append(sign)
    largest = rows[:, 9].argmax()
    print("omitting largest", int(rows[largest, 0]), *(f"{x:.12f}" for x in omitted[largest, :, -1]))
    print("full prediction", verdict(signs[NAMES.index("matchD")]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path)
    parser.add_argument("--pairs", type=Path)
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.blocks, args.pairs) if p]
    if len(set(paths)) != len(paths) or any(p.exists() for p in paths):
        parser.error("choose distinct new output paths")
    run = partial(pool_row, triples=other_means())
    starts = range(FIRST, FIRST+POOLS*PER_POOL*BLOCK, PER_POOL*BLOCK)
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = np.empty((POOLS, WIDTH))
        pairs = []
        for i, (row, table) in enumerate(pool.map(run, starts), 1):
            rows[i-1] = row
            pairs.append(table)
            print(f"Pools {i}/{POOLS}", file=sys.stderr, flush=True)
    print("accepted pairs by pool", *(int(n) for n in rows[:, 9]), file=sys.stderr)
    pairs = np.concatenate(pairs)
    report(rows, pairs)
    for path, values in ((args.blocks, rows), (args.pairs, pairs)):
        if path:
            with path.open("xb") as stream:
                np.save(stream, values, allow_pickle=False)


if __name__ == "__main__":
    main()

"""Fit a scale cutoff or keep a fixed choice. See cut29-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1
from near import H, SHIFT, angles, projection, restore
from retain29 import direction, other_means
from same30 import BLOCK, BLOCKS, REPEATS, RUNS, losses


FIRST, TRAIN = 12666243136, 640
TEST = FIRST+TRAIN*BLOCK
LOWER, UPPER = .60133, .63386


# Same observed summaries as #5473. No past evaluation records are inputs.
def observe(x):
    """Use only the 40 observed seconds. Return the denominator as well as the gap."""
    if x.shape != (len(x), 4*OLD, 3) or not len(x):
        raise ValueError("invalid history")
    earlier, recent = x[:, :3*OLD], x[:, 3*OLD:]
    o, t = earlier.mean(1, keepdims=True), recent.mean(1, keepdims=True)
    energy = ((earlier-o)**2).sum((1, 2)) + ((recent-t)**2).sum((1, 2))
    s = np.sqrt(energy/(12*OLD))
    if (s <= 0).any() or not np.isfinite(s).all():
        raise ValueError("invalid residual scale")
    gap = np.sqrt(((o-t)**2).mean(2)[:, 0])/s
    if not np.isfinite(gap).all():
        raise ValueError("invalid gap")
    return gap, s, t, o-t


def block(first, triples, size=BLOCK, batch=16384):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    fixed = triples[:, [2, 1]].T.reshape(-1, 1)
    row = np.zeros(5, dtype=np.int64)
    row[0] = first
    parts = []
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        # Only the current (0.50) column enters the screen.
        idx = np.flatnonzero(angles(d)[:, 1] < .5)
        row[1] += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        x[:, :3*OLD] += SHIFT[1]
        gap, s, recent, delta = observe(x)
        keep = (gap >= LOWER) & (gap <= UPPER)
        row[2] += (gap < LOWER).sum()
        row[3] += (gap > UPPER).sum()
        n = keep.sum()
        if not n:
            continue
        weights = np.broadcast_to(fixed, (2*RUNS, n))
        u = fresh.standard_normal((n*REPEATS, NEW, 3))
        y = ar1(u, H, x[keep, -1].repeat(REPEATS, axis=0))
        error = losses(y, recent[keep], delta[keep], weights)
        ids = first+i+idx[keep].astype(np.int64)
        parts.append(np.column_stack((ids, s[keep], error)))
        row[4] += n
    return row, np.concatenate(parts) if parts else np.empty((0, 2+2*RUNS))


def sample(first, blocks):
    run = partial(block, triples=other_means())
    starts = range(first, first+blocks*BLOCK, BLOCK)
    rows, parts = [], []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for i, (row, part) in enumerate(pool.map(run, starts), 1):
            rows.append(row)
            parts.append(part)
            if i % 64 == 0:
                print(f"Blocks {i}/{blocks}", file=sys.stderr, flush=True)
    counts, data = np.stack(rows), np.concatenate(parts)
    if (not np.array_equal(counts[:, 0], np.array(starts, dtype=np.int64))
            or (counts[:, 1] > BLOCK).any() or (counts < 0).any()
            or (counts[:, 1] != counts[:, 2:].sum(1)).any()):
        raise ValueError("invalid screen counts")
    if (not len(data) or data.shape != (counts[:, 4].sum(), 2+2*RUNS)
            or not np.isfinite(data).all() or (data[:, 1:] <= 0).any()
            or (np.diff(data[:, 0]) <= 0).any()
            or not np.array_equal((data[:, 0]-first)//BLOCK, np.arange(blocks).repeat(counts[:, 4]))):
        raise ValueError("invalid or empty sample")
    return counts, data


def candidates(data):
    """One score per realizable assignment. The order here breaks exact ties."""
    order = np.lexsort((data[:, 0], data[:, 1]))
    x = data[order]
    n = len(x)
    cuts = np.r_[n, 0, np.flatnonzero(np.diff(x[:, 1]) > 0)+1]
    totals = np.zeros((n+1, RUNS))
    totals[1:] = x[:, 2:2+RUNS].cumsum(0)
    totals[:-1] += x[::-1, 2+RUNS:].cumsum(0)[::-1]
    scores = np.sqrt(totals[cuts]/n).mean(1)
    if not np.isfinite(scores).all():
        raise ArithmeticError("invalid fit")
    return x, cuts, scores


def fit(data):
    x, cuts, scores = candidates(data)
    ranking = np.argsort(scores, kind="stable")
    best, runner = ranking[:2]
    print("choices", len(cuts))
    print("fixed L B", *(f"{v:.15f}" for v in scores[:2]))
    print("best fixed", "LB"[np.argmin(scores[:2])])
    for name, j in (("winner", best), ("runner", runner)):
        i = cuts[j]
        rule = "LB"[j] if j < 2 else "switch"
        print(name, rule, i, len(x)-i, f"{scores[j]:.15f}")
    if best < 2:
        print("stop fixed", "LB"[best])
        return
    i = cuts[best]
    for label, row in zip(("last_L", "first_B"), x[i-1:i+1]):
        print(label, int(row[0]), f"{row[1]:.17g}")
    print("cutoff", float(x[i, 1]).hex())


CRITICAL = 2.5012441662865204
FLOOR = .0001
NAMES = ("L-A", "B-A", "margin_L", "margin_B")
FIT_DIGEST = "c42c949935226b3448fa3d9b8c05c693cc92431449eec4f74b5f5a9a3df77ac3"


def locked(path, digest=FIT_DIGEST):
    result = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(result).hexdigest() != digest:
        raise ValueError("fit does not match the frozen result")
    last = result.decode().splitlines()[-1].split()
    if len(last) != 2 or last[0] != "cutoff":
        raise ValueError("no fitted switch")
    cut = float.fromhex(last[1])
    if not np.isfinite(cut) or cut <= 0:
        raise ValueError("invalid cutoff")
    return cut


def totals(data, cut):
    ids = data[:, 0].astype(np.int64)
    block_ids = (ids-TEST)//BLOCK
    if (not np.array_equal(ids, data[:, 0]) or (block_ids < 0).any()
            or (block_ids >= BLOCKS).any() or (np.diff(ids) <= 0).any()):
        raise ValueError("expected independent test IDs")
    group = (data[:, 1] >= cut).astype(int)
    n = np.zeros((BLOCKS, 2), dtype=np.int64)
    sums = np.zeros((BLOCKS, 2, 2, RUNS))
    np.add.at(n, (block_ids, group), 1)
    np.add.at(sums, (block_ids, group), data[:, 2:].reshape(-1, 2, RUNS))
    return n, sums


def contrasts(n, sums):
    if (n <= 0).any():
        raise ValueError("insufficient coverage")
    # The selected rule takes L below the cutoff and B otherwise.
    chosen = sums[..., 0, 0, :]+sums[..., 1, 1, :]
    combined = np.concatenate((sums.sum(axis=-3), chosen[..., None, :]), axis=-2)
    rmse = np.sqrt(combined/n[..., None, None])
    fixed, rule = rmse[..., :2, :], rmse[..., 2:, :]
    return rmse, np.concatenate((fixed-rule, (1-FLOOR)*fixed-rule), axis=-2)


def paired(n, sums):
    sizes = n.sum(1)
    total = sums.sum(0)
    errors, values = contrasts(sizes.sum(), total)
    omitted = contrasts(sizes.sum()-sizes, total-sums)[1].mean(-1)
    z = omitted-omitted[0]
    se = np.sqrt((BLOCKS-1)/BLOCKS*((z-z.mean(0))**2).sum(0))
    point = values.mean(-1)
    intervals = np.stack((point-CRITICAL*se, point+CRITICAL*se))
    if not np.isfinite(intervals).all():
        raise ArithmeticError("invalid intervals")
    return errors, values, se, intervals, omitted


def decision(left, right):
    if "negative" in (left, right):
        return "failed"
    if left == right == "positive":
        return "supported"
    return "unresolved"


def evaluate(data, cut):
    n, sums = totals(data, cut)
    errors, values, se, intervals, omitted = paired(n, sums)
    print("cutoff", cut.hex())
    print("groups", *n.sum(0))
    for j, label in enumerate(("low", "high")):
        size = n[:, j].sum()
        if size:
            scores = np.sqrt(sums[:, j].sum(0)/size).mean(-1)
            print(label, *(f"{v:.12f}" for v in scores))
        else:
            print(label, "empty, collapsed to a fixed choice")
    print("excluded L B A", *NAMES)
    table = np.vstack((errors, values))
    for i, row in enumerate(np.column_stack((table, table.mean(1))).T):
        print(i+1 if i < RUNS else "mean", *(f"{v:.12f}" for v in row))
    print("contrast estimate SE lower upper omit_min omit_max direction")
    signs = []
    for i, key in enumerate(NAMES):
        d = omitted[:, i]
        vals = values[i].mean(), se[i], *intervals[:, i], d.min(), d.max()
        signs.append(direction(se[i], *intervals[:, i]))
        print(key, *(f"{x:.12f}" for x in vals), signs[-1])
    sizes = n.sum(1)
    largest = sizes.argmax()
    print("omitting largest", TEST+BLOCK*int(largest), sizes[largest],
          *(f"{x:.12f}" for x in omitted[largest]))
    valid = np.flatnonzero(sizes)
    gains = contrasts(sizes[valid], sums[valid])[1][:, :2].mean(-1)
    print("nonempty win_both lose_both", len(valid), (gains > 0).all(1).sum(), (gains < 0).all(1).sum())
    for i in range(2):
        g = gains[:, i]
        print("wins losses", NAMES[i], (g > 0).sum(), (g < 0).sum())
        for key, k in (("min", g.argmin()), ("max", g.argmax())):
            b = int(valid[k])
            print(key, NAMES[i], TEST+BLOCK*b, sizes[b], *(f"{x:.12f}" for x in gains[k]))
    print("raw comparison", decision(*signs[:2]))
    print("practical prediction", decision(*signs[2:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fit", "test"))
    parser.add_argument("--save", type=Path, metavar="PREFIX")
    args = parser.parse_args()
    paths = [Path(str(args.save)+tail) for tail in (".npy", "-counts.npy")] if args.save else []
    if any(p.exists() for p in paths):
        parser.error("choose a new output prefix")
    if args.stage == "test":
        cut = locked(Path(__file__).with_name("cut29-fit.txt"))
        counts, data = sample(TEST, BLOCKS)
    else:
        counts, data = sample(FIRST, TRAIN)
    print("screen angle below above eligible", *counts[:, 1:].sum(0))
    if args.stage == "test":
        evaluate(data, cut)
    else:
        fit(data)
    for path, values in zip(paths, (data, counts)):
        with path.open("xb") as stream:
            np.save(stream, values, allow_pickle=False)


if __name__ == "__main__":
    main()

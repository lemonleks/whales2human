"""Decompose quiet window edges and check alignment after removing a linear trend."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def load_positions(ref):
    path = ref.resolve() / "four-positions" / "four_positions.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "de483abb7b2db48fd5c8ea4244d1826bad42ea90985d251ae771bc63fd4dbc3a":
        raise ValueError("changed #5510 scorer")
    sys.path.insert(0, str(path.parent))
    import four_positions
    return four_positions


def decompose(ticks, db):
    """Last axis is pulse position. Fit on the three non-target pulses only."""
    if ticks.shape != db.shape or ticks.shape[-1] != 4 or not np.all(np.diff(ticks) > 0):
        raise ValueError("expected four increasing local ticks per window and buoy")
    if not np.isfinite(ticks).all() or not np.isfinite(db).all():
        raise ValueError("nonfinite tick or level")
    times = (ticks - ticks[..., :1]).astype(float)
    drop, trend, residual, scale = (np.empty_like(times) for _ in range(4))
    for j in range(4):
        t = np.delete(times, j, axis=-1)
        y = np.delete(db, j, axis=-1)
        u = t.mean(axis=-1, keepdims=True)
        x = t - u
        w = 1/3 + (times[..., j:j+1] - u) * x / (x*x).sum(axis=-1, keepdims=True)
        m = y.mean(axis=-1)
        prediction = (w * y).sum(axis=-1)
        drop[..., j] = m - db[..., j]
        trend[..., j] = m - prediction
        residual[..., j] = prediction - db[..., j]
        # Match the squared coefficient norm of mean(other three) minus target.
        scale[..., j] = np.sqrt((4/3) / (1 + (w*w).sum(axis=-1)))
    if not np.isfinite([drop, trend, residual, scale]).all():
        raise ValueError("nonfinite trend calculation")
    return drop, trend, residual, scale


def components(hits, drop, trend, residual):
    """Count votes by position. Split votes or a tie on any buoy go to mixed."""
    line = hits & (trend > drop / 2).all(axis=1)
    local = hits & (residual > drop / 2).all(axis=1)
    mixed = hits & ~(line | local)
    return np.stack([line, local, mixed], axis=-1)


def majority(totals):
    for j, label in enumerate(("trend", "residual")):
        if all(2 * counts[j] > sum(counts) for counts in totals):
            return label
    return "unresolved"


def transitions(name, original, new, edge_only=False):
    for j in ((0, 3) if edge_only else range(4)):
        a, b = original[:, j], new[:, j]
        print(name, j+1, a.sum(), b.sum(), (a & b).sum(), (a & ~b).sum(),
              (~a & b).sum(), (~a & ~b).sum())


def report(histories, labels, kept, levels, blocks, four, positions):
    ends = blocks.fourth(histories)
    order = sorted(histories, key=lambda i: (ends[i][0][1], i))
    group = np.array([blocks.LABEL[labels[i]] for i in order])
    block = np.array([blocks.cell(ends[i][0])[1] for i in order])
    disjoint = np.isin(order, kept)
    if len(set(block)) != 7 or len({k for i in kept for k in histories[i]}) != 624:
        raise ValueError("changed blocks or disjoint set")

    values = np.array([[levels[k] for k in histories[i]] for i in order]).reshape(99, 4, 4)
    ticks = np.array([[t for _, t in histories[i]] for i in order]).reshape(99, 4, 4)
    drop, trend, residual, scale = decompose(ticks, values)
    hits = (drop >= four.LIMIT).all(axis=1)
    if (hits.sum(axis=0).tolist() != [14, 4, 4, 18]
            or hits[disjoint].sum(axis=0).tolist() != [5, 3, 1, 5]):
        raise ValueError("changed #5510 hits")

    votes = components(hits, drop, trend, residual)
    panels = {"all": np.ones(len(order), dtype=bool), "disjoint": disjoint}
    omissions = {f"omit_{t}": block != t for t in np.unique(block)}
    print("panel edge hits trend residual mixed")
    totals = []
    for name, keep in (panels | omissions).items():
        first, last = votes[keep].sum(axis=0)[[0, 3]]
        totals.append(first + last)
        for edge, counts in (("first", first), ("last", last), ("both", first + last)):
            print(name, edge, counts.sum(), *counts)
    print("Stable majority", majority(totals))

    adjusted = residual * scale >= four.LIMIT
    raw = (residual >= four.LIMIT).all(axis=1)
    below = adjusted.copy()
    below[:, :, 0] &= values[:, :, 0] < values[:, :, 1]
    below[:, :, 3] &= values[:, :, 3] < values[:, :, 2]
    print("position scale_min scale_max")
    for j in range(4):
        print(j+1, f"{scale[:, :, j].min():.6f}", f"{scale[:, :, j].max():.6f}")
    print("panel position original new retained lost gained neither")
    for name, keep in panels.items():
        transitions(name + "_scaled", hits[keep], adjusted[keep].all(axis=1))
        transitions(name + "_raw", hits[keep], raw[keep])
        transitions(name + "_neighbour", hits[keep], below[keep].all(axis=1), edge_only=True)

    print("panel score observed min max expected excess upper_tail")
    full, left_out = positions.evaluate("all", adjusted, group, block, four, omit=True)
    positions.evaluate("common", adjusted, group, block, four, common=True)
    subset, _ = positions.evaluate("disjoint", adjusted[disjoint], group[disjoint],
                                   block[disjoint], four)
    shared, _ = positions.decisions(full, [*left_out, subset])
    print("Aligned after adjustment", *shared)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned files through #5510, see replay")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    positions = load_positions(args.experiments)
    four = positions.load_four(args.experiments)
    blocks = four.load_blocks(args.experiments)
    level = blocks.load_level(args.experiments)
    loss = level.load_loss(args.experiments)
    prior = loss.load_prior(args.experiments)
    windows = prior.windows
    events, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    histories = {i: [(b, t) for b, ticks in zip(windows.BUOYS, row, strict=True) for t in ticks]
                 for i, row in enumerate(events)}
    levels, low = {}, set()
    for k, cut in zip(keys, cuts, strict=True):
        p, n = level.pressure(cut, prior.SOS)
        levels[k] = np.mean(20 * np.log10(p))
        if np.any(p < 3 * n[0]):
            low.add(k)
    if (len(levels), len(low), len(kept)) != (759, 12, 39):
        raise ValueError("changed #5504 inputs")
    report(histories, labels, kept, levels, blocks, four, positions)

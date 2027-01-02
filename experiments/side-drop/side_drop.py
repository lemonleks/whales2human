"""Decompose the fourth-position pressure gap on the frozen Norway pairs."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from math import log10
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np


def load_blocks(ref):
    path = ref.resolve() / "side-blocks" / "side_blocks.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "0b6157c21113c73338ed9bc6304bc33e3617c22168eab921ba38854d1fa9cbfa":
        raise ValueError("changed #5506 scorer")
    sys.path.insert(0, str(path.parent))
    import side_blocks
    return side_blocks


def sequences(histories):
    paths, owners = {}, {}
    for i, row in histories.items():
        for j in range(0, 16, 4):
            seq = tuple(row[j:j+4])
            if seq[-1] in paths or len({b for b, t in seq}) != 1:
                raise ValueError("ambiguous endpoint or mixed buoy")
            paths[seq[-1]], owners[seq[-1]] = seq, i
    return paths, owners


class Stats(NamedTuple):
    dx: float
    df: float
    excess: float
    initial: float
    final: float
    ratio: float
    step_x: float
    step_diff: float


def effects(position):
    # Dimensions are group (X,F), position (1..4), level (centre, background).
    p, n = position[:, :, 0], position[:, :, 1]
    early = p[:, :3].mean(axis=1)
    dx, df = early - p[:, 3]
    g = early[1] - early[0]
    h = p[1, 3] - p[0, 3]
    if abs(h - g - (dx - df)) > 1e-9:
        raise ArithmeticError("pressure gap does not close")
    r = p - n
    qx, qf = r[:, :3].mean(axis=1) - r[:, 3]
    ax, af = p[:, 2] - p[:, 3] - (p[:, 0] - p[:, 2]) / 2
    return Stats(dx, df, dx - df, g, h, qx - qf, ax, ax - af)


def average(pairs, values, cell):
    # All reported effects are linear. Average the same profiles for every term.
    if not pairs:
        return None
    partners = defaultdict(list)
    cells = defaultdict(list)
    blocks = defaultdict(list)
    for x, f in pairs:
        partners[x].append(values[f])
    for x, controls in partners.items():
        cells[cell(x)].append((values[x], np.mean(controls, axis=0)))
    for (_, block), rows in cells.items():
        blocks[block].append(np.mean(rows, axis=0))
    return np.mean([np.mean(v, axis=0) for v in blocks.values()], axis=0)


def touches(pair, key, paths):
    return any(key in paths[end] for end in pair)


def overlaps(pair, paths):
    x, f = pair
    return any(abs(t - u) < 8000 for _, t in paths[x] for _, u in paths[f])


def describe(pairs, paths):
    ends = [set(col) for col in zip(*pairs)]
    x, f = [Counter(k for end in side for k in paths[end]) for side in ends]
    common = sum(not set(paths[a]).isdisjoint(paths[b]) for a, b in pairs)
    print("group distinct_marks uses max_reuse")
    for name, counts in (("X", x), ("F", f), ("union", x + f)):
        print(name, len(counts), sum(counts.values()), max(counts.values()))
    print("shared_marks pairs_sharing_mark pairs_overlapping", len(x.keys() & f.keys()),
          common, sum(overlaps(pair, paths) for pair in pairs))


def summary(name, pairs, values, owners, cell):
    position = average(pairs, values, cell)
    if position is None:
        print(name, "unavailable")
        return None
    x, f = [set(col) for col in zip(*pairs)]
    cells = {cell(k) for k in x}
    row = effects(position)
    print(name, len(pairs), len(x), len(f), len({owners[k] for k in x}),
          len({owners[k] for k in f}), len(cells), len({t for b, t in cells}),
          *(f"{value:.6f}" for value in row))
    if name == "full":
        for label, profile in zip(("X", "F"), position):
            for part, col in zip(("centre", "background"), profile.T):
                print(label, part, "positions_dB", *(f"{v:.6f}" for v in col))
    return row


def decision(main, omissions):
    margin = 10 * log10(2)
    stable = all(r is not None and min(r.dx, r.excess, r.ratio) > 0 for r in omissions)
    if (main.dx >= margin and main.excess >= margin and
            min(main.ratio, main.step_x, main.step_diff) > 0 and stable):
        return "supported here"
    return "unresolved"


def report(pairs, paths, owners, levels, kept, cell):
    values = {end: np.array([levels[k] for k in seq]) for end, seq in paths.items()}
    cells = {cell(x) for x, f in pairs}
    buoys, blocks = map(set, zip(*cells))
    if (len(paths), len({x for x, f in pairs}), len({f for x, f in pairs}),
            len(pairs), len(cells), len(blocks), len(buoys)) != (396, 33, 178, 276, 17, 5, 4):
        raise ValueError("changed fourth-position comparison")

    def show(name, subset):
        return summary(name, subset, values, owners, cell)

    # Check the decomposition before averaging as well as on every summary.
    for x, f in pairs:
        effects(np.stack((values[x], values[f])))
    describe(pairs, paths)
    print("panel pairs X F histories_X histories_F cells blocks dX dF E G H Q aX A")
    main = show("full", pairs)
    if abs(main.final - 3.437698) > 1e-6:
        raise ValueError("changed #5506 pressure gap")
    omissions = []
    for t in sorted(blocks):
        show(f"block_{t}", [p for p in pairs if cell(p[0])[1] == t])
        omissions.append(show(f"omit_block_{t}", [p for p in pairs if cell(p[0])[1] != t]))
    for b in sorted(buoys):
        omissions.append(show(f"omit_buoy_{b}", [p for p in pairs if p[0][0] != b]))

    keys = {k for pair in pairs for end in pair for k in paths[end]}
    influential, = {x for x, f in pairs if cell(x) == ("C", 237)}
    deleted = []
    for key in sorted(keys):
        rest = [p for p in pairs if not touches(p, key, paths)]
        if key == influential:
            show("omit_C237_mark", rest)
        profile = average(rest, values, cell)
        deleted.append(effects(profile) if profile is not None else None)
    print("mark_deletions empty", len(deleted), deleted.count(None))
    print("effect min max nonpositive")
    for field in ("dx", "excess", "ratio"):
        v = [getattr(r, field) for r in deleted if r is not None]
        if v:
            print(field, f"{min(v):.6f} {max(v):.6f}", sum(x <= 0 for x in v))
    show("no_overlap", [p for p in pairs if not overlaps(p, paths)])
    show("disjoint", [p for p in pairs if all(owners[end] in kept for end in p)])
    print("Specific fourth fall", decision(main, omissions + deleted))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5493, #5498, #5502, #5503, #5504 and #5506 files")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    blocks = load_blocks(args.experiments)
    level = blocks.load_level(args.experiments)
    loss = level.load_loss(args.experiments)
    prior = loss.load_prior(args.experiments)
    windows = prior.windows
    events, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    histories = {i: [(b, t) for b, ticks in zip(windows.BUOYS, row, strict=True) for t in ticks]
                 for i, row in enumerate(events)}
    groups = blocks.membership(histories, labels)
    ends = blocks.fourth(histories)
    matches = blocks.match([k for row in ends.values() for k in row], groups, nearest=False)
    paths, owners = sequences(histories)
    levels, low = {}, set()
    for k, cut in zip(keys, cuts, strict=True):
        p, n = level.pressure(cut, prior.SOS)
        levels[k] = np.mean(20 * np.log10([p, n[0]]), axis=1)
        if np.any(p < 3 * n[0]):
            low.add(k)
    if (len(levels), len(low), len(kept)) != (759, 12, 39):
        raise ValueError("changed #5504 inputs")
    print("marks low disjoint_histories", len(levels), len(low), len(kept))
    report([pair for ps in matches.values() for pair in ps], paths, owners,
           levels, set(kept), blocks.cell)

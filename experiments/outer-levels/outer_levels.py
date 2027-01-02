"""Receiver directions in covered comparisons at the edges of Norway windows."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def load_edges(ref):
    path = ref.resolve() / "edge-neighbours" / "edge_neighbours.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "8f4a7e8d58640ae9ddf38d0b48d7ae5866744f808f3c451d9a67bdb617dc3b1e":
        raise ValueError("changed #5513 scorer")
    sys.path.insert(0, str(path.parent))
    import edge_neighbours
    return edge_neighbours


def block(key):
    return 5 + 29*((key[0] - 500000)//2900000)


def gap(links, levels, key, side):
    # Outward is earlier at the first pulse and later at the fourth.
    outside, = (links.before if side == 0 else links.after)[key]
    return levels[key] - levels[outside]


def choose(links, levels, adjusted):
    edges = [(i, j) for i in range(len(links.windows)) for j in (0, 3)]
    nominees = links.pool((i, j) for i, j in edges if adjusted[i, j])
    inward, selected, others = [], [], []
    for i, j in edges:
        row = links.windows[i]
        k = row[j]
        if len(links.before[k]) > 1 or len(links.after[k]) > 1:
            continue
        if not np.all(levels[k] < levels[row[1 if j == 0 else 2]]):
            continue
        if adjusted[i, j]:
            inward.append((i, j))
            if links.exact[i, j]:
                selected.append((i, j))
        elif k not in nominees and links.exact[i, j]:
            others.append((i, j))

    def sides(items):
        return [sum(j == side for _, j in items) for side in (0, 3)]

    if (adjusted[:, [0, 3]].sum(axis=0).tolist() != [10, 7] or len(nominees) != 17
            or sides(inward) != [9, 6] or sides(selected) != [5, 2] or len(links.pool(selected)) != 7):
        raise ValueError("changed #5513 selection")
    pool = links.pool(others)
    both = sum(len({j for _, j in slots}) == 2 for slots in pool.values())

    # Fix control orientation before consulting the outside level.
    def order(slot):
        i, j = slot
        return links.windows[i][3][0], i, j

    print("control_slots keys both_orientations", len(others), len(pool), both)
    return ({links.windows[i][j]: (i, j) for i, j in selected},
            {k: min(v, key=order) for k, v in pool.items()}, links.pool(inward))


def summary(name, values, limit):
    rows = np.array(list(values.values())).reshape(-1, 4)
    positive = rows > 0
    counts = np.bincount(positive.sum(axis=1), minlength=5)
    ties = (rows == 0).any(axis=1)
    mixed = ~ties & positive.any(axis=1) & (rows < 0).any(axis=1)
    print(name, len(rows), *counts, *positive.sum(axis=0), *(rows == 0).sum(axis=0),
          ties.sum(), mixed.sum(), (rows >= limit).all(axis=1).sum())
    return int(counts[4]), len(rows)


def bounds(values, unknown, masked):
    lower = sum(bool((v > 0).all()) for k, v in values.items() if k not in masked)
    return lower, lower + unknown + len(set(values) & masked), len(values) + unknown


def pairs(selected, controls, used):
    return {k: [c for c, (_, side) in controls.items()
                if side == j and block(k) == block(c) and used[k].isdisjoint(used[c])]
            for k, (_, j) in selected.items()}


def paired_rates(matches, values):
    reuse = Counter(c for ids in matches.values() for c in ids)
    hits, expected, n = 0, Fraction(), 0
    for k, ids in matches.items():
        if ids:
            n += 1
            hits += int((values[k] > 0).all())
            expected += Fraction(sum(bool((values[c] > 0).all()) for c in ids), len(ids))
    return (n, len(matches)-n, len(reuse), reuse.total(), max(reuse.values(), default=0),
            Fraction(hits, n) if n else None, expected/n if n else None)


def verdict(checks):
    if any(n == 0 for _, n in checks):
        return "open"
    return "stable" if all(2*s > n for s, n in checks) else "not stable"


def report(links, levels, trend, limit, kept, edges):
    ticks = np.asarray(links.windows).transpose(0, 2, 1)
    db = np.asarray([[levels[k] for k in row] for row in links.windows]).transpose(0, 2, 1)
    _, _, residual, scale = trend.decompose(ticks, db)
    selected, controls, inward = choose(links, levels, (residual * scale >= limit).all(axis=1))
    slots = selected | controls
    triples = {k: links.before[k] | {k} | links.after[k] for k in slots}
    used = {k: edges.marks(keys) for k, keys in triples.items()}
    masked = {k for k in selected if triples[k] & links.collisions}
    disjoint = links.disjoint({k: [slot] for k, slot in selected.items()})
    values = {k: gap(links, levels, k, j) for k, (_, j) in slots.items()}
    main = {k: values[k] for k in selected}
    if len(masked) != 1 or any((v < 0).all() for v in main.values()):
        raise ValueError("changed outside failures or partial collisions")

    print("panel n positive_0 1 2 3 4 positive_B C D A ties_B C D A any_tie mixed_no_tie all_at_margin")
    checks = [summary("selected", main, limit)]
    for j, label in ((0, "first"), (3, "fourth")):
        summary(label, {k: main[k] for k, (_, s) in selected.items() if j == s}, limit)
    summary("prior39", {k: main[k] for k, (i, _) in selected.items() if i in kept}, limit)
    checks.append(summary("disjoint", {k: main[k] for k in disjoint}, limit))
    for t in sorted(set(map(block, main))):
        left = {k: v for k, v in main.items() if block(k) != t}
        checks.append(summary(f"omit_{t}", left, limit))
    print("sorted_minimum_dB", *(f"{v:.6f}" for v in sorted(min(v) for v in main.values())))
    print("drop_buoy remaining_all_positive remaining_all_negative")
    for b, buoy in enumerate("BCDA"):
        other = np.delete(np.array(list(main.values())), b, axis=1)
        print(buoy, (other > 0).all(axis=1).sum(), (other < 0).all(axis=1).sum())

    missing = len(inward) - len(selected)
    print("panel lower upper denominator")
    for label, count in (("covered", 0), ("inward", missing)):
        print(label, *bounds(main, count, set()))
        print(label + "_masked", *bounds(main, count, masked))
    checks.append((bounds(main, 0, masked)[0], len(selected)))
    print("Covered majority", 2*checks[0][0] > checks[0][1])
    print("Across checks", verdict(checks))

    failed = {k: slot for k, slot in controls.items() if (values[k] >= 0).any()}
    for label, subset in (("controls", controls), ("failed_controls", failed)):
        summary(label, {k: values[k] for k in subset}, limit)
        print("matched omitted controls pairs max_reuse selected_rate control_rate")
        print(*paired_rates(pairs(selected, subset, used), values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned files through #5513, see replay")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    edges = load_edges(args.experiments)
    trend = edges.load_trend(args.experiments)
    positions = trend.load_positions(args.experiments)
    four = positions.load_four(args.experiments)
    blocks = four.load_blocks(args.experiments)
    level = blocks.load_level(args.experiments)
    loss = level.load_loss(args.experiments)
    prior = loss.load_prior(args.experiments)
    windows = prior.windows
    events, _, kept = windows.panel(args.directory, args.experiments, args.track)
    links = edges.Links([tuple(zip(*row, strict=True)) for row in events])
    links.describe()
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    pressure, low = {}, set()
    for k, cut in zip(keys, cuts, strict=True):
        p, n = level.pressure(cut, prior.SOS)
        pressure[k] = np.mean(20 * np.log10(p))
        if np.any(p < 3 * n[0]):
            low.add(k)
    if (len(pressure), len(low), len(kept)) != (759, 12, 39):
        raise ValueError("changed #5504 inputs")
    levels = {k: np.array([pressure[b, t] for b, t in zip(windows.BUOYS, k, strict=True)])
              for row in links.windows for k in row}
    report(links, levels, trend, four.LIMIT, kept, edges)

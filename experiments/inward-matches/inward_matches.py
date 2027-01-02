"""Check overlap of four-receiver initial drops before comparing outside pulses."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np


def load_outer(ref):
    path = ref.resolve() / "outer-levels" / "outer_levels.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "c13218af0de42b316ae0904f0861988c13b0e3c7ae49f8996c23086f1b16e5dc":
        raise ValueError("changed #5514 scorer")
    sys.path.insert(0, str(path.parent))
    import outer_levels
    return outer_levels


def initial(row, position, levels):
    inside = row[1 if position == 0 else 2]
    change = levels[inside] - levels[row[position]]
    if not np.isfinite(change).all() or not (change > 0).all():
        raise ValueError("invalid inward comparison")
    return change


def distance(a, b):
    return float(np.sqrt(np.mean((a - b)**2)))


def assignments(pairs, used=None):
    # Six matchable targets. Include every omission, even for a target with controls.
    options = defaultdict(list)
    for t, c in sorted(pairs):
        options[t].append(c)
    targets = sorted(options)
    for choices in product(*([None, *options[t]] for t in targets)):
        row = tuple((t, c) for t, c in zip(targets, choices, strict=True) if c is not None)
        if len({c for _, c in row}) != len(row):
            continue
        if used is not None:
            sets = [used[k] for pair in row for k in pair]
            if sum(map(len, sets)) != len(set().union(*sets)):
                continue
        yield row


def composition(pairs, side, block):
    targets = {t for t, _ in pairs}
    return (len(pairs), len(targets), len({c for _, c in pairs}),
            len({side[t] for t in targets}), len({block[t] for t in targets}))


def solve(distances, side, block, limit, used=None):
    largest = largest_close = 0
    needed = best = None
    for row in assignments(distances, used):
        n = len(row)
        largest = max(largest, n)
        worst = max((distances[p] for p in row), default=0)
        if worst <= limit:
            largest_close = max(largest_close, n)
        if n < 5 or len({side[t] for t, _ in row}) < 2 or len({block[t] for t, _ in row}) < 3:
            continue
        if needed is None or worst < needed:
            needed = worst
        if worst <= limit:
            rank = (-n, sum(distances[p]**2 for p in row), row)
            if best is None or rank < best:
                best = rank
    return largest, largest_close, needed, best[2] if best else ()


def audit(label, distances, side, block, limit, used=None):
    close = [p for p, d in distances.items() if d <= limit]
    largest, largest_close, needed, chosen = solve(distances, side, block, limit, used)
    print(label, *composition(distances, side, block), *composition(close, side, block),
          largest, largest_close, "NA" if needed is None else f"{needed:.6f}", len(chosen))
    return chosen


def compare(chosen, unanimous, block, warned):
    # The callable is deliberately unreachable when the assignment fails.
    if not chosen:
        print("Insufficient coverage. No outside comparison.")
        return
    outcomes = {(t, c): (unanimous(t), unanimous(c)) for t, c in chosen}

    def difference(name, pairs):
        counts = Counter(outcomes[p] for p in pairs)
        both, target, control, neither = (counts[k] for k in ((1, 1), (1, 0), (0, 1), (0, 0)))
        print(name, both, target, control, neither, (target-control)/len(pairs) if pairs else "NA")
        return target > control if pairs else None

    print("outcomes both target_only control_only neither difference")
    passed = [difference("all", chosen)]
    for b in sorted({block[t] for t, _ in chosen}):
        passed.append(difference(f"omit_{b}", [p for p in chosen if block[p[0]] != b]))
    passed.append(difference("unflagged", [p for p in chosen if warned.isdisjoint(p)]))
    print("Stable target advantage", "open" if None in passed else all(passed))


def report(links, levels, trend, margin, kept, edges, outer):
    ticks = np.asarray(links.windows).transpose(0, 2, 1)
    db = np.asarray([[levels[k] for k in row] for row in links.windows]).transpose(0, 2, 1)
    _, _, residual, scale = trend.decompose(ticks, db)
    targets, controls, _ = outer.choose(links, levels, (residual * scale >= margin).all(axis=1))
    slots = targets | controls
    triples = {k: links.before[k] | {k} | links.after[k] for k in slots}
    used = {k: edges.marks(keys) for k, keys in triples.items()}
    warned = {k for k, keys in triples.items() if keys & links.collisions}
    matches = outer.pairs(targets, controls, used)
    pairs = [(k, c) for k, ids in matches.items() for c in ids]
    side = {k: j for k, (_, j) in slots.items()}
    block = {k: outer.block(k) for k in slots}
    if len(controls) != 46 or composition(pairs, side, block)[:3] != (39, 6, 23):
        raise ValueError("changed #5514 controls")

    x = {k: initial(links.windows[i], j, levels) for k, (i, j) in slots.items()}
    distances = {(t, c): distance(x[t], x[c]) for t, c in pairs}
    limit = margin / 2
    near = sorted(min(distances[k, c] for c in ids) for k, ids in matches.items() if ids)
    scalar = [p for p in pairs if abs(x[p[0]].mean() - x[p[1]].mean()) <= limit]
    print("targets controls tolerance_dB", len(targets), len(controls), f"{limit:.9f}")
    print("sorted_nearest_rms_dB", *(f"{v:.6f}" for v in near))
    print("mean_only_pairs extra_over_rms", len(scalar), sum(distances[p] > limit for p in scalar))
    print("panel pairs targets controls sides blocks close_pairs targets controls sides blocks",
          "max_unique max_close min_required_dB chosen")
    chosen = audit("primary", distances, side, block, limit)
    clean = {p: d for p, d in distances.items() if warned.isdisjoint(p)}
    audit("unflagged", clean, side, block, limit)
    audit("no_reused_marks", distances, side, block, limit, used)
    prior = {p: d for p, d in distances.items() if targets[p[0]][0] in kept}
    audit("prior39", prior, side, block, limit)

    print("chosen_first_fourth", *(sum(side[t] == j for t, _ in chosen) for j in (0, 3)))

    def unanimous(k):
        return bool((outer.gap(links, levels, k, side[k]) > 0).all())

    compare(chosen, unanimous, block, warned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned files through #5514, see replay")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    outer = load_outer(args.experiments)
    edges = outer.load_edges(args.experiments)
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
    report(links, levels, trend, four.LIMIT, kept, edges, outer)

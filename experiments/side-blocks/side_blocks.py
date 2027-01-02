"""Compare central pressure and background in matched Norway buoy and time cells."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from math import log10
from pathlib import Path
import sys

import numpy as np

MARGIN = 10 * log10(2)
LABEL = {"excluded": "X", "feasible": "F", "open": "O"}


def load_level(ref):
    path = ref.resolve() / "side-level" / "side_level.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "30e6daa335aea444c0666fb6ac3cd173bc2423e027304fc0f6d8bb7bb49f971f":
        raise ValueError("changed #5504 scorer")
    sys.path.insert(0, str(path.parent))
    import side_level
    return side_level


def membership(histories, labels):
    groups = defaultdict(set)
    for i, row in histories.items():
        for key in row:
            groups[key].add(LABEL[labels[i]])
    return {k: "".join(g for g in "XFO" if g in group) for k, group in groups.items()}


def fourth(histories):
    # Each row is four consecutive marks per buoy, in BCDA order.
    if any(len(row) != 16 for row in histories.values()):
        raise ValueError("expected four positions on each buoy")
    return {i: row[3::4] for i, row in histories.items()}


def cell(key):
    buoy, t = key
    return buoy, 5 + 29 * ((t - 500000) // 2900000)


def match(keys, groups, nearest):
    buckets = defaultdict(list)
    for k in sorted(keys):
        buckets[cell(k)].append(k)
    pairs = {}
    for loc, row in buckets.items():
        options = [(x, f) for x in row if groups[x] == "X" for f in row
                   if groups[f] == "F" and abs(x[1] - f[1]) >= 8000]
        if not options:
            continue
        if nearest:
            used = set()
            chosen = []
            for x, f in sorted(options, key=lambda p: (abs(p[0][1] - p[1][1]), *p)):
                if x not in used and f not in used:
                    chosen.append((x, f))
                    used.update((x, f))
            options = chosen
        pairs[loc] = options
    return pairs


def contrast(x, f):
    # x and f each contain central and background dB on the three like sensors.
    px, nx = x
    pf, nf = f
    centre = np.mean(pf - px)
    background = np.mean(nx - nf)
    # With a changing limiting sensor the two substitution orders matter.
    total = min(pf - nf) - min(px - nx)
    diff = min(pf - nx) - min(px - nf)
    return np.array([centre, background, (total + diff) / 2, (total - diff) / 2])


def score(pairs, levels):
    by_x = defaultdict(list)
    for x, f in pairs:
        by_x[x].append(contrast(levels[x], levels[f]))
    return np.mean([np.mean(row, axis=0) for row in by_x.values()], axis=0)


def average(cells, omit_buoy=None, omit_block=None):
    blocks = defaultdict(list)
    for (buoy, block), value in cells.items():
        if buoy != omit_buoy and block != omit_block:
            blocks[block].append(value)
    if not blocks:
        return None
    return np.mean([np.mean(row, axis=0) for row in blocks.values()], axis=0)


def decision(full, omissions, nblocks, nbuoys, nhist):
    if nblocks < 3 or nbuoys < 3 or nhist < 5:
        return "limited overlap"
    for j, name in enumerate(("centre", "background")):
        if full[j] >= MARGIN and all(v[j] > 0 and v[j] > v[1-j] and v[0] + v[1] > 0
                                    for v in [full, *omissions]):
            return name
    return "unresolved"


def show(name, values):
    if values is None:
        print(name, "unavailable")
    else:
        a, b, c, d = values
        print(name, *(f"{v:.6f}" for v in (a, b, a+b, c, d, c+d)))


def analyze(name, histories, groups, levels, low, nearest=False):
    uses = Counter(k for row in histories.values() for k in row)
    print(name, "marks uses low", len(uses), sum(uses.values()), len(low.intersection(uses)))
    for g in sorted({groups[k] for k in uses}):
        part = {k for k in uses if groups[k] == g}
        print(g, len(part), sum(uses[k] for k in part), len(low & part))
    pairs = match(uses, groups, nearest)
    blocks = sorted({t for b, t in pairs})
    buoys = sorted({b for b, t in pairs})
    print("occupied_cells matched_cells blocks buoys pairs", len(set(map(cell, uses))),
          len(pairs), len(blocks), len(buoys), sum(map(len, pairs.values())))
    print("group paired unpaired paired_low represented_histories max_pair_uses")
    coverage = {}
    for j, g in enumerate("XF"):
        matched = Counter(pair[j] for ps in pairs.values() for pair in ps)
        missing = sum(groups[k] == g and k not in matched for k in uses)
        coverage[g] = sum(any(k in matched for k in row) for row in histories.values())
        print(g, len(matched), missing, len(low.intersection(matched)),
              coverage[g], max(matched.values(), default=0))
    cells = {loc: score(ps, levels) for loc, ps in pairs.items()}
    print("dB centre background deficit min_centre min_background min_deficit")
    overall = average(cells)
    show(name, overall)
    for t in blocks:
        subset = {loc: v for loc, v in cells.items() if loc[1] == t}
        print("block_s cells pairs", t, len(subset), sum(len(pairs[k]) for k in subset))
        group = [p for loc in subset for p in pairs[loc]]
        print("buoys unique_X unique_F", "".join(sorted(b for b, _ in subset)),
              len({x for x, f in group}), len({f for x, f in group}))
        show(f"block_{t}", average(subset))
    omissions = []
    for t in blocks:
        omissions.append(average(cells, omit_block=t))
        show(f"omit_block_{t}", omissions[-1])
    for b in buoys:
        omissions.append(average(cells, omit_buoy=b))
        show(f"omit_buoy_{b}", omissions[-1])
    if name == "full":
        return decision(overall, omissions, len(blocks), len(buoys), coverage["X"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5493, #5498, #5502, #5503 and #5504 files")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    level = load_level(args.experiments)
    loss = level.load_loss(args.experiments)
    prior = loss.load_prior(args.experiments)
    windows = prior.windows
    events, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    histories = {i: [(b, t) for b, ticks in zip(windows.BUOYS, row, strict=True) for t in ticks]
                 for i, row in enumerate(events)}
    groups = membership(histories, labels)
    disjoint = {i: histories[i] for i in kept}
    if (len(groups) != 759 or len(kept) != 39
            or len({k for row in disjoint.values() for k in row}) != 39 * 16):
        raise ValueError("unexpected roster")
    levels, low = {}, set()
    for k, cut in zip(keys, cuts, strict=True):
        p, n = level.pressure(cut, prior.SOS)
        levels[k] = 20 * np.log10([p, n[0]])
        if np.any(p < 3 * n[0]):
            low.add(k)
    if len(low) != 12:
        raise ValueError("changed #5504 level count")
    verdict = analyze("full", histories, groups, levels, low)
    analyze("nearest", histories, groups, levels, low, nearest=True)
    analyze("fourth", fourth(histories), groups, levels, low)
    analyze("disjoint", disjoint, groups, levels, low)
    print("Within-block prediction", verdict)

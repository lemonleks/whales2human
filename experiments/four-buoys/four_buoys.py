"""Four-buoy concurrence on the original aligned Norway histories."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import log10, prod
from pathlib import Path
import sys

import numpy as np

LIMIT = 10 * log10(2)


def load_blocks(ref):
    path = ref.resolve() / "side-blocks" / "side_blocks.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "0b6157c21113c73338ed9bc6304bc33e3617c22168eab921ba38854d1fa9cbfa":
        raise ValueError("changed #5506 scorer")
    sys.path.insert(0, str(path.parent))
    import side_blocks
    return side_blocks


def rotations(flags):
    # Each bit represents one history. Include the unchanged order and all ties.
    n = len(flags)
    mask = sum(int(value) << i for i, value in enumerate(flags))
    return [((mask >> s) | (mask << (n-s))) & ((1 << n) - 1) for s in range(n)]


def reference(rows, common=False):
    n = len(rows)
    b, c, d, a = [rotations(col) for col in zip(*rows, strict=True)]
    if common:
        shifts = zip(c, d, a)
        expected = Fraction(b[0].bit_count() * (c[0] & d[0] & a[0]).bit_count(), n)
        ways = n
    else:
        shifts = product(c, d, a)
        expected = Fraction(prod(r[0].bit_count() for r in (b, c, d, a)), n**3)
        ways = n**3
    hist = Counter((b[0] & x & y & z).bit_count() for x, y, z in shifts)
    if hist.total() != ways or sum(k*v for k, v in hist.items()) != expected * ways:
        raise ArithmeticError("incorrect rotation distribution")
    return hist


def combine(hists):
    joint = Counter({0: 1})
    for hist in hists:
        new = Counter()
        for (a, x), (b, y) in product(joint.items(), hist.items()):
            new[a + b] += x * y
        if new.total() != joint.total() * hist.total():
            raise ArithmeticError("lost mass in convolution")
        joint = new
    return joint


def stats(hist, observed):
    expected = Fraction(sum(k*v for k, v in hist.items()), hist.total())
    tail = Fraction(sum(v for k, v in hist.items() if k >= observed), hist.total())
    return observed - expected, tail


def summarize(name, rows, hists):
    hist = combine(hists)
    counts = Counter(sum(row) for row in rows)
    hit = counts[4]
    excess, tail = stats(hist, hit)
    print(name, len(rows), *(counts[j] for j in range(5)), *map(sum, zip(*rows)),
          len(hists), sum(len(h) > 1 for h in hists), min(hist), max(hist),
          f"{float(hit-excess):.6f} {float(excess):.6f} {float(tail):.10g}")
    return excess, tail


def evaluate(name, rows, group, block, roster, common=False):
    cells = defaultdict(list)
    for i in roster:
        cells[block[i], group[i]].append(rows[i])
    hists = {k: reference(v, common) for k, v in cells.items()}

    def show(label, keys):
        selected = list(keys)
        return summarize(name + "_" + label, [r for k in selected for r in cells[k]],
                         [hists[k] for k in selected])

    overall = show("all", cells)
    for g in "XFO":
        show(g, (k for k in cells if k[1] == g))
    omissions = []
    for t in sorted({k[0] for k in cells}):
        show(str(t), (k for k in cells if k[0] == t))
        if name == "primary":
            result = show(f"omit_{t}", (k for k in cells if k[0] != t))
            omissions.append(result[0])
    return overall, omissions


def bounds(falls, masks):
    available = Counter(sum(m) for m in masks)
    upper = sum(all(f or not m for f, m in zip(row, mask, strict=True))
                for row, mask in zip(falls, masks, strict=True))
    lower = sum(all(row) and all(mask) for row, mask in zip(falls, masks, strict=True))
    return [*(available[k] for k in range(5)), lower, upper, sum(map(all, falls))]


def coverage(name, falls, masks, group):
    for g in ("all", "X", "F", "O"):
        ids = [i for i, label in enumerate(group) if g == "all" or g == label]
        print(name, g, *bounds([falls[i] for i in ids], [masks[i] for i in ids]))


def decision(tail, omissions, disjoint):
    if tail <= Fraction(1, 20) and min(omissions) > 0 and disjoint > 0:
        return "enriched here"
    return "unresolved"


def report(histories, labels, kept, levels, supported, blocks):
    group = [blocks.LABEL[g] for g in labels]
    ends = blocks.fourth(histories)
    block = [blocks.cell(ends[i][0])[1] for i in histories]
    roster = sorted(histories, key=lambda i: (ends[i][0][1], i))
    if len(set(block)) != 7 or len({k for i in kept for k in histories[i]}) != 624:
        raise ValueError("changed blocks or disjoint set")
    uses = Counter(k for row in histories.values() for k in row)
    times = defaultdict(set)
    for i, row in histories.items():
        for k in row:
            times[k].add(block[i])
    print("uses keys repeated max_reuse spanning_blocks", uses.total(), len(uses),
          sum(n > 1 for n in uses.values()), max(uses.values()),
          sum(len(ts) > 1 for ts in times.values()))

    # Keep the four aligned sequences together. No matching on the outcome.
    y = np.array([[levels[k] for k in histories[i]] for i in histories]).reshape(99, 4, 4, 2)
    drop = y[:, :, :3].mean(axis=2) - y[:, :, 3]
    falls = (drop[:, :, 0] >= LIMIT).tolist()
    sign = (drop[:, :, 0] > 0).tolist()
    ratio = (drop[:, :, 0] - drop[:, :, 1] >= LIMIT).tolist()
    print("sample n 0 1 2 3 4 B C D A cells variable min max expected excess upper_tail")
    (_, tail), omissions = evaluate("primary", falls, group, block, roster)
    evaluate("common", falls, group, block, roster, common=True)
    (excess, _), _ = evaluate("disjoint", falls, group, block, [i for i in roster if i in kept])
    evaluate("sign", sign, group, block, roster)
    evaluate("ratio", ratio, group, block, roster)

    delay = [[all(k in supported for k in row[j:j+4]) for j in range(0, 16, 4)]
             for row in histories.values()]
    groups = blocks.membership(histories, labels)
    matches = blocks.match([k for row in ends.values() for k in row], groups, nearest=False)
    pairs = [p for ps in matches.values() for p in ps]
    matched = {k for p in pairs for k in p}
    participation = [[k in matched for k in row] for row in ends.values()]
    if (len(supported), sum(map(all, delay)), len(pairs), len({x for x, f in pairs}),
            len({f for x, f in pairs})) != (741, 83, 276, 33, 178):
        raise ValueError("earlier masks changed")
    print("mask group available_0 1 2 3 4 lower upper observed_all_pressure")
    coverage("delay", falls, delay, group)
    coverage("participation", falls, participation, group)
    print("Four-way falls", decision(tail, omissions, excess))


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
    levels, low, supported = {}, set(), set()
    for k, cut in zip(keys, cuts, strict=True):
        p, n = level.pressure(cut, prior.SOS)
        levels[k] = np.mean(20 * np.log10([p, n[0]]), axis=1)
        if np.any(p < 3 * n[0]):
            low.add(k)
        if prior.measure(cut) is not None:
            supported.add(k)
    if (len(levels), len(low), len(kept)) != (759, 12, 39):
        raise ValueError("changed #5504 inputs")
    report(histories, labels, kept, levels, supported, blocks)

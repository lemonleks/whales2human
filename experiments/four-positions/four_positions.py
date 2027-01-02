"""Compare shared pressure dips at each position of the same four-pulse windows."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
import sys

import numpy as np

SCORES = ("H1", "H2", "H3", "H4", "D1", "D2", "D3", "Dsum")


def load_four(ref):
    path = ref.resolve() / "four-buoys" / "four_buoys.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "82c955ac4deeb68d5eb0e3acdbaa7d8d816f9efb424b4a6c00eb99d423e0c200":
        raise ValueError("changed #5509 scorer")
    sys.path.insert(0, str(path.parent))
    import four_buoys
    return four_buoys


def dips(db, limit):
    # Axes are history, buoy, position. More than one position can qualify.
    return np.stack([np.delete(db, j, axis=2).mean(axis=2) - db[:, :, j] >= limit
                     for j in range(4)], axis=2)


def scores(h):
    gaps = [h[3] - x for x in h[:3]]
    return [*h, *gaps, sum(gaps)]


def reference(rows, common, four):
    n = len(rows)
    masks = [[four.rotations(rows[:, b, j]) for b in range(4)] for j in range(4)]
    expected = []
    for b, c, d, a in masks:
        if common:
            expected.append(Fraction(b[0].bit_count() * (c[0] & d[0] & a[0]).bit_count(), n))
        else:
            expected.append(Fraction(prod(m[0].bit_count() for m in (b, c, d, a)), n**3))

    # The same offset triple must supply all positions in each paired contrast.
    shifts = ((s, s, s) for s in range(n)) if common else product(range(n), repeat=3)
    hists = [Counter() for _ in SCORES]
    for x, y, z in shifts:
        hits = [(b[0] & c[x] & d[y] & a[z]).bit_count() for b, c, d, a in masks]
        for hist, value in zip(hists, scores(hits), strict=True):
            hist[value] += 1
    for hist, mean in zip(hists, scores(expected), strict=True):
        ways = n if common else n**3
        if hist.total() != ways or sum(k*v for k, v in hist.items()) != mean * ways:
            raise ArithmeticError("incorrect cell mass or expectation")
    return hists


def describe(name, rows, groups, blocks):
    hit = rows.all(axis=1)
    print(name, "n", len(rows), "histories_with_0_to_4_hits",
          *np.bincount(hit.sum(axis=1), minlength=5))
    print("position B C D A total_hits")
    for j in range(4):
        print(j+1, *rows[:, :, j].sum(axis=0), hit[:, j].sum())
    print("group_or_block n H1 H2 H3 H4")
    for values in groups, blocks:
        for value in np.unique(values):
            subset = hit[values == value]
            print(value, len(subset), *subset.sum(axis=0))
    print("position fourth_only earlier_only both neither")
    for j in range(3):
        a, b = hit[:, 3], hit[:, j]
        print(j+1, (a & ~b).sum(), (~a & b).sum(), (a & b).sum(), (~a & ~b).sum())


def evaluate(name, rows, groups, blocks, four, common=False, omit=False):
    cells = defaultdict(list)
    for i, key in enumerate(zip(blocks, groups, strict=True)):
        cells[key].append(i)
    tables = {k: reference(rows[ids], common, four) for k, ids in cells.items()}

    def summarize(label, omit_block=None):
        keep = np.ones(len(rows), dtype=bool) if omit_block is None else blocks != omit_block
        observed = scores(rows[keep].all(axis=1).sum(axis=0).tolist())
        subset = [v for (block, _), v in tables.items() if block != omit_block]
        result = []
        for j, value in enumerate(observed):
            hist = four.combine([v[j] for v in subset])
            excess, tail = four.stats(hist, value)
            print(label, SCORES[j], value, min(hist), max(hist), f"{float(value-excess):.6f}",
                  f"{float(excess):.6f}", f"{float(tail):.10g}")
            result.append((value, excess, tail))
        return result

    full = summarize(name)
    omissions = [summarize(f"omit_{t}", t) for t in np.unique(blocks)] if omit else []
    return full, omissions


def decisions(primary, checks):
    shared = [primary[j][2] <= Fraction(1, 80) and all(r[j][1] > 0 for r in checks)
              for j in range(4)]
    lead = all(primary[j][2] <= Fraction(1, 20)
               and all(r[j][0] > 0 and r[j][1] > 0 for r in [primary, *checks])
               for j in range(4, 7))
    return shared, lead


def report(histories, labels, kept, levels, blocks, four):
    ends = blocks.fourth(histories)
    order = sorted(histories, key=lambda i: (ends[i][0][1], i))
    group = np.array([blocks.LABEL[labels[i]] for i in order])
    block = np.array([blocks.cell(ends[i][0])[1] for i in order])
    disjoint = np.isin(order, kept)
    if len(set(block)) != 7 or len({k for i in kept for k in histories[i]}) != 624:
        raise ValueError("changed blocks or disjoint set")

    values = np.array([[levels[k] for k in histories[i]] for i in order]).reshape(99, 4, 4)
    rows = dips(values, four.LIMIT)
    if (rows[:, :, 3].all(axis=1).sum(), rows[disjoint, :, 3].all(axis=1).sum()) != (18, 5):
        raise ValueError("changed #5509 counts")
    for name, keep in (("all", np.ones(99, dtype=bool)), ("disjoint", disjoint)):
        uses = defaultdict(list)
        for i, t, take in zip(order, block, keep, strict=True):
            if take:
                for k in histories[i]:
                    uses[k].append(t)
        print(name, "uses keys repeated spanning_blocks", sum(map(len, uses.values())),
              len(uses), sum(len(v) > 1 for v in uses.values()),
              sum(len(set(v)) > 1 for v in uses.values()))
        describe(name, rows[keep], group[keep], block[keep])

    print("panel score observed min max expected excess upper_tail")
    full, omissions = evaluate("all", rows, group, block, four, omit=True)
    evaluate("common", rows, group, block, four, common=True)
    subset, _ = evaluate("disjoint", rows[disjoint], group[disjoint], block[disjoint], four)
    shared, lead = decisions(full, [*omissions, subset])
    print("Shared dips by position", *shared)
    print("Fourth-position lead", "supported here" if lead else "unresolved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5493, #5498, #5502, #5503, #5504, #5506 and #5509 files")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    four = load_four(args.experiments)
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
    report(histories, labels, kept, levels, blocks, four)

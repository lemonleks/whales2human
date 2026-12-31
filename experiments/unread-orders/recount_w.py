"""Independent aggregate check of availability-w.md. Python 3.12.7."""
import csv
import hashlib
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path
from random import Random
from statistics import fmean, stdev

MODES = ("wide16", "near16", "equal16")
DESIGN = tuple(product((-1, 1), repeat=4))
PAIRS = tuple((i, i + 1) for i in range(0, 16, 4))
CONTRASTS = ((0, 1), (1, 2), (3, 4))
N = 8192


def masks_from_summary():
    data = Path(__file__).resolve().with_name("channel-masks-w.txt").read_bytes()
    assert hashlib.sha256(data).hexdigest() == (
        "e3d09060eb976911b8f6b20ff82bca1f940b99408ef057500ac3892e333e2ae0"
    )
    masks = {}
    for row in csv.DictReader(data.decode("ascii").splitlines()):
        mode = row["mode"]
        if mode in MODES and row["method"] == "S" and row["family"] == "P5":
            assert mode not in masks and int(row["wrong"]) == 0
            masks[mode] = [m for m in ("CC", "CR", "RC", "RR")
                           for _ in range(int(row[m]))]
            assert len(masks[mode]) == 400
    assert set(masks) == set(MODES)
    return masks


def stream(seed, size, masks, world):
    rng = Random(seed)
    for _ in range(size):
        g = 2 * rng.randrange(2) - 1
        a = rng.randrange(32)
        mask = masks[rng.randrange(400)]
        group = []
        for e, m, family, order in DESIGN:
            u, t = rng.randrange(100), 11 + rng.randrange(100)
            # Passive C has the same latent signs as the observed assignment.
            s, o = (0, 0) if world == "N" else (family, order)
            if u < 6 + 2 * o:
                start = 8
            elif u < 42 + 6*m + 7*e + 4*g + 7*s + 12*o:
                start = t
            else:
                start = 999  # sentinel beyond both windows, in deciseconds
            branch = 0 if not a else 1 + (mask[order == -1] == "C")
            group.append((branch, start))
        yield a, group


def cells(i, branch, early):
    e, m, s, o = DESIGN[i]
    base = ("base", e, m, early)
    if branch == 0:
        return (base,) * 5
    family = ("family", e, m, early, s)
    adjusted = ("availability", e, m, early, s, branch)
    if branch == 1:
        return base, family, family, adjusted, adjusted
    # In a cell with order, availability is always true, so the two
    # order estimates have identical training rows and predictions.
    order = ("order", e, m, early, s, o)
    return base, family, order, adjusted, order


def fit(masks, world):
    totals, positives = Counter(), Counter()
    for _, group in stream(9160351, 2048, masks, world):
        for i, (branch, start) in enumerate(group):
            keys = set(cells(i, branch, start == 8))
            totals.update(keys)
            if 10 < start <= 110:
                positives.update(keys)
    assert sum(n for k, n in totals.items() if k[0] == "base") == 2048 * 16
    table = {}
    for i, branch, early, y in product(range(16), range(3), range(2), range(2)):
        p = [(positives[k] + 1) / (totals[k] + 2)
             for k in cells(i, branch, early)]
        if branch < 2:
            assert p[1] == p[2] and p[3] == p[4]
        if branch == 0:
            assert len(set(p)) == 1
        losses = [(v - y)**2 for v in p]
        gains = [losses[j] - losses[k] for j, k in CONTRASTS]
        table[i, branch, early, y] = losses, gains
    return table


def movement(a, group):
    # For each joint clock, enumerate the attainable signed sums for S=-1.
    support = set()
    for shift in range(2 if a == 1 else 1):
        outcomes = [int(100*t + 50*shift <= 10000) for _, t in group]
        sums = {0}
        for minus, plus in PAIRS:
            d = outcomes[plus] - outcomes[minus]
            if a in (0, 2):
                allowed = (-1, 0, 1)
            elif group[minus][0] == 2 or group[plus][0] == 2:
                allowed = (d,)
            else:
                allowed = (d, -d)
            sums = {v + w for v in sums for w in allowed}
        support.update(sums)
        if shift == 0:
            actual = sum(outcomes[p] - outcomes[m] for m, p in PAIRS)
    assert actual in support
    return actual, min(support), max(support)


def invert(bounds):
    # With one optional inversion, either keep the previous solution or
    # invert the new group and start from the previous unflipped sum.
    low = high = low1 = high1 = 0
    for left, right in bounds:
        low1 = min(low1 + left, low - right)
        high1 = max(high1 + right, high - left)
        low += left
        high += right
    return [low, high, low1, high1]


def score(masks, world):
    lookup = fit(masks, world)
    branches = [0] * 3
    loss = [0.] * 5
    reads = [0.] * 3
    grouped = [[], [], []]
    motion = []
    for a, group in stream(9160352, N, masks, world):
        motion.append(movement(a, group))
        exact = [0.] * 3
        lower = [0.] * 3
        upper = [0.] * 3
        for i, (branch, start) in enumerate(group):
            branches[branch] += 1
            early = start == 8
            y = int(10 < start <= 110)
            losses, diffs = lookup[i, branch, early, y]
            for j, v in enumerate(losses):
                loss[j] += v
            if a in (0, 2) or (a == 1 and start == 110):
                alt = lookup[i, branch, early, 1-y][1]
            else:
                alt = diffs
            for j, v in enumerate(diffs):
                exact[j] += v
                if branch == 2:
                    reads[j] += v
                if a in (0, 2):
                    lower[j] += min(v, alt[j])
                    upper[j] += max(v, alt[j])
                else:
                    lower[j] += alt[j]   # common alternative clock
                    upper[j] += v
        for j in range(3):
            values = (exact[j], lower[j], upper[j])
            grouped[j].append((exact[j]/16, min(values)/16, max(values)/16))

    assert sum(branches) == N * 16
    loss = [v / (16*N) for v in loss]
    gains = []
    for j, (first, second) in enumerate(CONTRASTS):
        row = []
        for values in zip(*grouped[j]):
            row.extend((fmean(values), stdev(values) / sqrt(N)))
        row.append(reads[j] / branches[2])
        assert abs(row[0] - (loss[first] - loss[second])) < 1e-10
        assert row[2] <= row[0] <= row[4]
        gains.append(row)
    rd = [sum(v for v, _, _ in motion)] + invert((l, r) for _, l, r in motion)
    assert -4*N <= rd[3] <= rd[1] <= rd[0] <= rd[2] <= rd[4] <= 4*N
    return dict(branches=branches, loss=loss, rd=rd, gains=gains)


def checks():
    assert invert([(2, 4), (1, 2)]) == [3, 6, -3, 6]
    assert invert([(-4, -2), (-2, -1)]) == [-6, -3, -6, 3]
    assert invert([(1, 4), (-3, -2)]) == [-2, 2, -7, 7]
    assert movement(1, [(2, 101), (2, 100)] * 8) == (4, 0, 4)
    assert movement(1, [(2, 100), (2, 101), (2, 999), (2, 999),
                        (2, 101), (2, 100), (2, 999), (2, 999)] * 2) == (0, 0, 0)
    assert movement(3, [(1, 101), (1, 100)] * 8) == (4, -4, 4)
    assert movement(3, [(2, 101), (1, 100)] * 8) == (4, 4, 4)
    assert movement(2, [(2, 8)] * 16) == (0, -4, 4)


if __name__ == "__main__":
    checks()
    masks = masks_from_summary()
    result = {}
    for mode in MODES:
        for world in "RCN":
            result[f"{mode}/{world}"] = score(masks[mode], world)
        assert result[f"{mode}/R"] == result[f"{mode}/C"]
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )

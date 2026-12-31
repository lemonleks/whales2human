"""Independent recount of the preregistered synthetic polarity comparison."""

import argparse
from collections import Counter
from heapq import nlargest
from itertools import product
import json
from pathlib import Path

import numpy as np


E, U, P, J = range(4)
RULES = {"B": U, "H": P, "R": J}
SIZES = {"dev": 1000, "check": 2000}


def read_scores(path, shape):
    with np.load(path, allow_pickle=False) as archive:
        scores = archive["scores"]
    if scores.shape != shape or scores.dtype != np.float64:
        raise ValueError(f"{path.name}: expected float64 {shape}")
    if not np.isfinite(scores).all():
        raise ValueError(f"{path.name}: nonfinite score")
    return scores


def calibrate(scores):
    cells = list(product(range(2), range(2), range(4)))
    return [
        max(nlargest(6, scores[p, a, :, k, j].tolist())[-1] for p, a, k in cells)
        for j in range(4)
    ]


def attainable(background, cuts, j):
    """For each possible union size, retain the first strict cutoff attaining it."""
    fixed = 0
    extras = Counter()
    for row in background.values():
        if row[E] > cuts[E]:
            fixed += 1
        elif row[j] > cuts[j]:
            extras[row[j]] += 1
    count = fixed + extras.total()
    levels = {count: cuts[j]}
    for score in sorted(extras):
        count -= extras[score]
        levels[count] = score
    return levels


def votes(rows, cuts, j, threshold):
    return {key for key, row in rows.items()
            if row[E] > cuts[E] or row[j] > threshold}


def compare(cuts, weak, strong, background):
    rows = (weak, strong, background)
    hits = {name: [votes(group, cuts, j, cuts[j]) for group in rows]
            for name, j in RULES.items()}
    totals = {name: [len(w), len(s), len(b), len(b & weak.keys())]
              for name, (w, s, b) in hits.items()}
    paired = {}
    for name in ("H", "R"):
        changes = []
        for new, old in zip(hits[name], hits["B"], strict=True):
            changes.extend((len(new - old), len(old - new)))
        paired[name] = changes

    levels = {name: attainable(background, cuts, j) for name, j in RULES.items()}
    equal = {}
    for other in ("B", "R"):
        cost = max(levels["H"].keys() & levels[other].keys())
        h = votes(weak, cuts, P, levels["H"][cost])
        alt = votes(weak, cuts, RULES[other], levels[other][cost])
        equal[other] = [cost, len(h), len(alt), len(h - alt), len(alt - h)]
    return dict(cuts=cuts, totals=totals, paired=paired, equal=equal)


def recount(cuts, scores):
    weak, strong, background = {}, {}, {}
    # Both split starts are even. Match label 0 and label 1 by the same view key.
    for p, a, i, k in product(range(2), range(2), range(scores.shape[2]), range(4)):
        key = (p, a, i, k)
        background[key] = scores[p, a, i, 0, k, :].tolist()
        targets = weak if i % 2 == 0 else strong
        targets[key] = scores[p, a, i, 1, k, :].tolist()
    return compare(cuts, weak, strong, background)


def examples():
    # The last cell controls one cutoff. A tie across ranks five and six is out.
    cal = np.zeros((2, 2, 7, 4, 4))
    cal[1, 1, :, 3, P] = [9, 8, 7, 6, 5, 5, 1]
    if calibrate(cal) != [0, 0, 5, 0]:
        raise ArithmeticError("sixth-rank example")

    # H can spend 3 or 1, B can spend 2 or 1. An E overlap costs nothing.
    # H and R start at the same cost and retain their original thresholds.
    x = np.zeros((2, 2, 2, 2, 4, 4))
    x[1, 1, 0, 0, 3] = [1, 4, 4, 4]
    x[0, 0, 0, 0, 0] = [0, 1, 2, 1]
    x[0, 0, 1, 0, 0] = [0, 0, 2, 1]
    x[1, 1, 0, 1, 3] = [0, 1, 0, 0]
    x[0, 0, 0, 1, 0] = [0, 0, 2, 0]
    x[1, 0, 0, 1, 1] = [0, 0, 3, 0]
    x[0, 1, 1, 1, 2] = [0, 0, 1, 0]
    result = recount([0] * 4, x)
    if (result["totals"] != {"B": [1, 0, 2, 2], "H": [2, 1, 3, 2], "R": [0, 0, 3, 2]}
            or result["paired"] != {"H": [2, 1, 1, 0, 1, 0], "R": [0, 1, 0, 0, 1, 0]}
            or result["equal"] != {"B": [1, 1, 0, 1, 0], "R": [3, 2, 0, 2, 0]}):
        raise ArithmeticError("paired, parity or matched-cost example")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("split", choices=SIZES)
    args = parser.parse_args()
    examples()
    cuts = calibrate(read_scores(args.directory / "cal.npz", (2, 2, 2000, 4, 4)))
    shape = (2, 2, SIZES[args.split], 2, 4, 4)
    scores = read_scores(args.directory / f"{args.split}.npz", shape)
    print(json.dumps(recount(cuts, scores), allow_nan=False))


if __name__ == "__main__":
    main()
"""Recount synthetic D2 readings by matched background and direction."""
import csv
from itertools import combinations
import sys

import numpy as np


HEADER = (
    "ms,lag,family,drop,arm,plus,minus,both,cleared,added,kept,neither,"
    "swap_plus,swap_minus,swap_cleared,swap_added,paired,only_plus,only_minus,"
    "wrong,refused,lost,gained,vs_solo_lost,vs_solo_gained,bg,edges"
).split(",")


def order(times):
    gaps = [b - a for a, b in zip(times, times[1:])]
    return tuple((a > b) - (a < b) for a, b in combinations(gaps, 2))


def pair_partition(labels, times, reference, first):
    groups = [set() for _ in range(5)]
    for i, (lab, clock, target) in enumerate(zip(labels, times, reference)):
        valid = []
        for form in (first, first + 1):
            row = 2 + form
            if lab[row] < 0:
                continue
            if lab[row] != form or order(clock[row]) != order(target[form]):
                groups[3].add(i)
                break
            valid.append(form)
        else:
            group = 0 if len(valid) == 2 else 1 + valid[0] - first if valid else 4
            groups[group].add(i)
    assert sum(map(len, groups)) == len(labels)
    return groups


def reports(labels, rows):
    return [{i for i, lab in enumerate(labels) if lab[r] >= 0} for r in rows]


def transitions(before, after):
    return (sum(len(a - b) for a, b in zip(before, after)),
            sum(len(b - a) for a, b in zip(before, after)))


def recount(label, time, truth):
    n = len(label)
    assert n and label.shape == (n, 3, 2, 5, 18)
    assert time.shape == label.shape + (5,) and truth.shape == (n, 3, 8, 5)
    assert np.isin(label, [-2, -1, 0, 1, 2, 3]).all()
    unused = np.zeros((5, 18), dtype=bool)
    unused[3, 7:14:2] = unused[4, 6:14:2] = True
    assert ((label == -2) == unused).all()

    for d, ms in enumerate((198, 200, 202)):
        target = truth[:, d].tolist()
        for j, lag in enumerate((4, 8)):
            for scene in target:
                for train in scene[:4]:
                    centers = [train[0] + 16 * (lag + t) for t in (0, 41, 93, 140, 200)]
                    for p in (3, 4):
                        # The second tuple field selects the earlier center on ties.
                        _, nearest = min((abs(train[p] - c), k) for k, c in enumerate(centers))
                        assert nearest == p
            labs = [label[:, d, j, a].tolist() for a in range(5)]
            times = [time[:, d, j, a].tolist() for a in range(5)]
            for first, family in ((0, "W2"), (2, "P5")):
                groups = [pair_partition(x, t, target, first) for x, t in zip(labs, times)]
                swaps = [reports(x, (14 + first, 15 + first)) for x in labs]
                for drop in (4, 5):
                    start = 6 + 2 * first + drop - 4
                    old = reports(labs[1], (start, start + 2))
                    for arm, a in (("solo", 0), ("full", 1), ("third", 2), ("near", drop - 1)):
                        new = reports(labs[a], (start, start + 2))
                        cleared, added = transitions(old, new)
                        kept = sum(len(x & y) for x, y in zip(old, new))
                        neither = 2 * n - cleared - added - kept
                        assert kept + added == sum(map(len, new)) and neither >= 0
                        pair = groups[a][0]
                        yield (ms, lag, family, drop, arm, *map(len, new), len(new[0] & new[1]),
                               cleared, added, kept, neither, *map(len, swaps[a]),
                               *transitions(swaps[1], swaps[a]), *map(len, groups[a]),
                               len(groups[1][0] - pair), len(pair - groups[1][0]),
                               len(groups[0][0] - pair), len(pair - groups[0][0]),
                               *map(len, reports(labs[a], (0, 1))))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run python -B third_check.py third-test.npz with assertions enabled")
    with np.load(sys.argv[1], allow_pickle=False) as data:
        rows = list(recount(data["label"], data["time"], data["truth"]))
    assert len(rows) == 96 and all(len(row) == len(HEADER) for row in rows)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)

"""Recount synthetic D2 decisions one background at a time. Usage: python recount.py run.npz"""
import csv
import sys
from itertools import combinations

import numpy as np


def order(centers):
    """All six pairwise comparisons of four gaps, with ties distinct."""
    gaps = [b - a for a, b in zip(centers, centers[1:])]
    return tuple((a > b) - (a < b) for a, b in combinations(gaps, 2))


def outcome(labels, times, true, first):
    # 0 neither, 1 forward only, 2 reverse only, 3 both, 4 any error.
    code = 0
    for form in (first, first + 1):
        row = 2 + form
        if labels[row] == -1:
            continue
        if labels[row] != form or order(times[row]) != order(true[form]):
            return 4
        code += 1 if form == first else 2
    return code


def count(label, time, truth, span):
    n = len(label)
    if not n or label.shape != (n, 3, 12, 30) or span.shape != label.shape:
        raise ValueError("Expected 3 durations, 12 source conditions, 30 windows")
    if time.shape != label.shape + (5,) or truth.shape != (n, 3, 8, 5):
        raise ValueError("Expected five sample times per train")
    if not np.isin(label, [-1, 0, 1, 2, 3]).all():
        raise ValueError("Invalid form code")

    for d, ms in enumerate((198, 200, 202)):
        target = truth[:, d].tolist()
        baseline = label[:, d, 0].tolist()
        solo_time = time[:, d, 0].tolist()
        for j, delay in enumerate(range(-1, 11)):
            labels = label[:, d, j].tolist()
            times = time[:, d, j].tolist()
            spans = span[:, d, j].tolist()
            for first, family in ((0, "W2"), (2, "P5")):
                bins = [0] * 5
                gained = lost = bg = edges = swaps = 0
                # One vector per omitted position, pooled over backgrounds.
                omissions = [[0] * 7 for _ in range(5)]
                for i, (lab, t, true) in enumerate(zip(labels, times, target)):
                    prev = outcome(baseline[i], solo_time[i], true, first)
                    now = outcome(lab, t, true, first)
                    bins[now] += 1
                    gained += prev != 3 and now == 3
                    lost += prev == 3 and now != 3
                    bg += lab[0] >= 0
                    edges += lab[1] >= 0
                    swaps += sum(x >= 0 for x in lab[26 + first:28 + first])
                    other = [true[0][0] + 16 * (delay + x) for x in (0, 41, 93, 140, 200)]
                    for k, counts in enumerate(omissions):
                        row = 6 + 5 * first + k
                        counts[2] += lab[row] >= 0 and lab[row + 5] >= 0
                        for rev, window in enumerate((row, row + 5)):
                            if lab[window] < 0:
                                counts[4] += baseline[i][window] >= 0
                                continue
                            counts[rev] += 1
                            counts[3] += baseline[i][window] < 0
                            peak = t[window][k]
                            if delay >= 0 and any(abs(x - peak) <= 20 for x in other):
                                train = true[first + rev]
                                counts[5] += all(abs(x - peak) > 20 for p, x in enumerate(train) if p != k)
                            counts[6] += abs(spans[i][window] - 16 * ms) <= 8
                neither, plus, minus, paired, wrong = bins
                for drop, counts in enumerate(omissions, 1):
                    yield (ms, delay, family, drop, *counts, paired, plus, minus,
                           wrong, neither, gained, lost, bg, edges, swaps)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("ms,delay,family,drop,plus,minus,both,added,lost,near,accurate,"
                    "paired,only_plus,only_minus,wrong,neither,gained_pairs,lost_pairs,"
                    "bg,edges,swaps".split(","))
    with np.load(sys.argv[1], allow_pickle=False) as data:
        writer.writerows(count(data["label"], data["time"], data["truth"], data["span"]))

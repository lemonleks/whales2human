"""Independently rebuild the survey cells and fit ridge in the dual system."""

from collections import Counter, defaultdict
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
SCORE = Path(__file__).with_name("score.py")
TOL = 1e-10


def rows(path, digest):
    raw = subprocess.check_output(["git", "cat-file", "blob", f"{BASE}:{path}"])
    assert hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest() == digest
    return csv.DictReader(raw.decode("utf-8").splitlines())


def inputs():
    read = rows("experiments/neighbour_style_points.csv", "fa36a224bfa83d73470c7aec783d30d001b5a082")
    evidence = {
        (r["first_clan"], r["second_clan"]): (float(r["overlap"]), float(r["distance_other_codas"]))
        for r in read
    }
    clans = sorted({c for edge in evidence for c in edge})
    assert len(clans) == 7 and len(evidence) == 42
    assert set(evidence) == set(itertools.permutations(clans, 2))
    read = rows("experiments/galapagos-ocean/extensions/pacific/coverage.csv",
                "bd809103b733c030efb65e76f26f3c0a8e94e9fd")
    by_cell = defaultdict(list)
    days = 0
    for row in read:
        if row["clan"] not in clans or not row["region"] or not row["year"].isdigit() \
                or len(row["year"]) != 4 or int(row["dates"]) <= 0:
            continue
        cell = (row["region"], int(row["year"]))
        assert row["clan"] not in by_cell[cell]
        by_cell[cell].append(row["clan"])
        days += int(row["dates"])
    return clans, evidence, by_cell, days


def design(clans, evidence, by_cell):
    maps = {
        clan: [{cell[0] for cell in by_cell if clan in by_cell[cell]},
               {cell[1] for cell in by_cell if clan in by_cell[cell]},
               {cell for cell in by_cell if clan in by_cell[cell]}]
        for clan in clans
    }
    return {
        (a, b): [published,
                 len(maps[a][0] & maps[b][0]) / len(maps[a][0]),
                 len(maps[a][1] & maps[b][1]) / len(maps[a][1]),
                 math.log(len(maps[a][2])), math.log(len(maps[b][2])),
                 sum(a in group and b in group for group in by_cell.values()) / len(maps[a][2])]
        for (a, b), (published, _) in evidence.items()
    }


def mean(values):
    values = list(values)
    return math.fsum(values) / len(values)


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def dual_fit(train, evaluate, x, evidence, width):
    # With z centered, solve (I + zz^T) alpha = y - mean(y), then beta = z^T alpha.
    axis = []
    for column in range(width):
        values = [x[key][column] for key in train]
        center = mean(values)
        scale = math.sqrt(mean((v - center) ** 2 for v in values)) if len(set(values)) > 1 else 0.0
        axis.append((center, scale))

    def z(key):
        return [(x[key][i] - avg) / sd if sd else 0.0 for i, (avg, sd) in enumerate(axis)]

    X = [z(key) for key in train]
    y = [evidence[k][1] for k in train]
    center = mean(y)
    n = len(y)
    lower = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            left = dot(X[i], X[j]) + (i == j) - dot(lower[i][:j], lower[j][:j])
            lower[i][j] = math.sqrt(left) if i == j else left / lower[j][j]
    u = []
    for i in range(n):
        u.append((y[i] - center - dot(lower[i][:i], u)) / lower[i][i])
    alpha = [0.0] * n
    for i in reversed(range(n)):
        alpha[i] = (u[i] - math.fsum(lower[j][i] * alpha[j] for j in range(i + 1, n))) / lower[i][i]
    beta = [dot(column, alpha) for column in zip(*X)]
    return {key: center + dot(z(key), beta) for key in evaluate}, [center] + beta


def check_evaluation(clans, evidence, x, scored):
    observed = {(r["held"], r["source"], r["target"]): r for r in scored["predictions"]}
    assert len(observed) == len(scored["predictions"]) == 2 * len(clans) * (len(clans) - 1)
    totals = defaultdict(lambda: [[], []])
    negative = 0
    max_diff = 0.0
    for held in clans:
        train, test = [], []
        for edge in itertools.permutations(clans, 2):
            (test if held in edge else train).append(edge)
        comparisons = [dual_fit(train, test, x, evidence, n) for n in (5, 6)]
        negative += int(comparisons[1][1][-1] < 0)
        for actual, (_, coeff) in zip(scored["coefficients"][held], comparisons):
            max_diff = max(max_diff, *(abs(a - b) for a, b in zip(actual, coeff)))
        for a, b in test:
            point = observed[(held, a, b)]
            distance = evidence[a, b][1]
            assert point["observed"] == distance and point["features"] == x[a, b]
            pair = tuple(sorted((a, b)))
            for model, (predictions, _) in enumerate(comparisons):
                prediction = predictions[a, b]
                loss = abs(prediction - distance)
                totals[pair][model].append(loss)
                max_diff = max(max_diff, abs(prediction - point["predicted"][model]),
                               abs(loss - point["error"][model]))
    assert negative == scored["negative_fits"]
    won = Counter()
    pair_scores = {tuple(r["pair"]): r["mae"] for r in scored["pairs"]}
    assert set(totals) == set(pair_scores)
    before, after = [], []
    for pair in totals:
        assert list(map(len, totals[pair])) == [4, 4]
        a, b = map(mean, totals[pair])
        before.append(a)
        after.append(b)
        won["tie" if abs(a - b) <= TOL else "win" if a > b else "loss"] += 1
        max_diff = max(max_diff, abs(a - pair_scores[pair][0]), abs(b - pair_scores[pair][1]))
    assert [won["win"], won["tie"], won["loss"]] == scored["wins_ties_losses"]
    mae = mean(before), mean(after)
    gain = 100 * (mae[0] - mae[1]) / mae[0]
    assert math.isclose(gain, scored["gain_pct"], rel_tol=0, abs_tol=TOL)
    max_diff = max(max_diff, *(abs(a - b) for a, b in zip(mae, scored["mae"])))
    assert max_diff <= TOL, max_diff
    return max_diff, gain, negative


def main():
    clans, evidence, by_cell, days = inputs()
    x = design(clans, evidence, by_cell)
    result = json.loads(subprocess.check_output([sys.executable, "-I", "-B", "-X", "utf8",
                                                 str(SCORE), "--json"], encoding="utf-8"))
    unordered = list(itertools.combinations(clans, 2))
    assert result["coverage"] == {
        "clan_cells": sum(map(len, by_cell.values())), "days": days,
        "regions": len({r for r, _ in by_cell}), "years": len({y for _, y in by_cell}),
        "shared_cells": sum(len(v) >= 2 for v in by_cell.values()),
        "pairs_sharing_region": sum(x[edge][1] > 0 for edge in unordered),
        "pairs_sharing_cell": sum(x[edge][5] > 0 for edge in unordered),
    }
    difference, gain, negative = check_evaluation(clans, evidence, x, result["primary"])
    deletions = [check_evaluation([c for c in clans if c != omitted], evidence, x, report)
                 for omitted, report in result["deletions"].items()]
    removed = sorted(by_cell, key=lambda cell: (-math.comb(len(by_cell[cell]), 2), cell))[0]
    assert [removed[0], str(removed[1])] == result["removed_cell"]
    assert len(by_cell[removed]) == result["removed_occupancy"]
    by_cell.pop(removed)
    sensitivity, _, _ = check_evaluation(clans, evidence, design(clans, evidence, by_cell),
                                         result["sensitivity"])
    expected = "missed" if gain <= 0 else "inconclusive"
    if gain >= 5 and negative >= 6 and all(view[1] > 0 for view in deletions):
        expected = "supported"
    assert expected == result["verdict"]
    pred_count = sum(len(view["predictions"]) for view in result["deletions"].values())
    diff = max(difference, sensitivity, *(view[0] for view in deletions))
    print(f"CHECK PASS primary_predictions=84 deletion_predictions={pred_count} "
          f"sensitivity_predictions=84 max_diff={diff:.3e}")


if __name__ == "__main__":
    main()

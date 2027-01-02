"""Replay the frozen Figure 4 comparison from the two pinned summary tables."""

import argparse
import csv
import io
import itertools
import json
import math
from pathlib import Path
import statistics
import subprocess

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
PAIR_PATH = "experiments/neighbour_style_points.csv"
PAIR_SHA = "fa36a224bfa83d73470c7aec783d30d001b5a082"
COVER_PATH = "experiments/galapagos-ocean/extensions/pacific/coverage.csv"
COVER_SHA = "bd809103b733c030efb65e76f26f3c0a8e94e9fd"


def table(path, expected):
    ref = f"{PIN}:{path}"
    got = subprocess.check_output(["git", "rev-parse", ref], encoding="ascii").strip()
    if got != expected:
        raise ValueError(f"{path}: expected {expected}, got {got}")
    data = subprocess.check_output(["git", "show", ref]).decode("utf-8")
    return list(csv.DictReader(io.StringIO(data)))


def load():
    coverage = {clan: set() for clan in CLANS}
    days = 0
    for row in table(COVER_PATH, COVER_SHA):
        clan, region, year = row["clan"], row["region"], row["year"]
        if clan not in coverage or not region or len(year) != 4 or not year.isdecimal():
            continue
        count = int(row["dates"])
        if count < 1:
            continue
        cell = (region, year)
        if cell in coverage[clan]:
            raise ValueError(f"duplicate coverage key: {clan}, {cell}")
        coverage[clan].add(cell)
        days += count
    if not all(coverage.values()):
        raise ValueError("missing coverage for at least one clan")
    points = {}
    for row in table(PAIR_PATH, PAIR_SHA):
        edge = (row["first_clan"], row["second_clan"])
        overlap, distance = float(row["overlap"]), float(row["distance_other_codas"])
        if edge in points or not all(map(math.isfinite, (overlap, distance))):
            raise ValueError(f"duplicate pair or non-finite field: {edge}")
        points[edge] = (overlap, distance)
    if set(points) != set(itertools.permutations(CLANS, 2)):
        raise ValueError("Figure 4 pairs are incomplete or clan labels disagree")
    return coverage, points, days


def share(first, second):
    return len(first & second) / len(first)


def features(coverage, points):
    regions = {clan: {r for r, _ in cells} for clan, cells in coverage.items()}
    years = {clan: {y for _, y in cells} for clan, cells in coverage.items()}
    return {
        (a, b): (overlap, share(regions[a], regions[b]), share(years[a], years[b]),
                 math.log(len(coverage[a])), math.log(len(coverage[b])),
                 share(coverage[a], coverage[b]))
        for (a, b), (overlap, _) in points.items()
    }


def solve(matrix, rhs):
    """Solve the small ridge normal system with pivoted elimination."""
    augmented = [row.copy() + [y] for row, y in zip(matrix, rhs)]
    size = len(rhs)
    for column in range(size):
        best = max(range(column, size), key=lambda i: abs(augmented[i][column]))
        augmented[column], augmented[best] = augmented[best], augmented[column]
        row = augmented[column]
        diagonal = row[column]
        augmented[column] = row = [x / diagonal for x in row]
        for i in range(column + 1, size):
            factor = augmented[i][column]
            augmented[i] = [x - factor * y for x, y in zip(augmented[i], row)]
    solution = [0.0] * size
    for i in reversed(range(size)):
        solution[i] = augmented[i][-1] - sum(
            augmented[i][j] * solution[j] for j in range(i + 1, size)
        )
    return solution


def fit(train, design, points, width):
    values = [design[edge][:width] for edge in train]
    columns = list(zip(*values))
    means = [statistics.mean(col) for col in columns]
    scales = [statistics.pstdev(col) for col in columns]

    def standardized(row):
        return [(x - m) / s if s else 0.0 for x, m, s in zip(row, means, scales)]

    x_rows = [standardized(row) for row in values]
    y_rows = [points[edge][1] for edge in train]
    intercept = statistics.mean(y_rows)
    normal = [
        [sum(row[i] * row[j] for row in x_rows) + (i == j) for j in range(width)]
        for i in range(width)
    ]
    rhs = [sum(row[i] * (y - intercept) for row, y in zip(x_rows, y_rows)) for i in range(width)]
    coef = solve(normal, rhs)

    def predict(edge):
        return intercept + sum(c * x for c, x in zip(coef, standardized(design[edge])))

    return predict, [intercept] + coef


def evaluate(clans, design, points):
    edges = list(itertools.permutations(clans, 2))
    prediction_rows = []
    coefficients = {}
    for held in clans:
        train = [edge for edge in edges if held not in edge]
        baseline, base_coef = fit(train, design, points, 5)
        augmented, aug_coef = fit(train, design, points, 6)
        coefficients[held] = [base_coef, aug_coef]
        for edge in edges:
            if held in edge:
                outcome = points[edge][1]
                forecasts = [baseline(edge), augmented(edge)]
                error = [abs(prediction - outcome) for prediction in forecasts]
                prediction_rows.append({
                    "held": held, "source": edge[0], "target": edge[1], "features": design[edge],
                    "observed": outcome, "predicted": forecasts, "error": error,
                })
    groups = {}
    for row in prediction_rows:
        pair = tuple(sorted((row["source"], row["target"])))
        groups.setdefault(pair, []).append(row["error"])
    expected = 2 * len(clans) * (len(clans) - 1)
    assert len(prediction_rows) == expected
    assert all(len(group) == 4 for group in groups.values())
    pairs = [{"pair": pair, "mae": [statistics.mean(col) for col in zip(*rows)]}
             for pair, rows in sorted(groups.items())]
    scores = [statistics.mean(col) for col in zip(*(row["mae"] for row in pairs))]
    deltas = [row["mae"][0] - row["mae"][1] for row in pairs]
    return {
        "mae": scores,
        "gain_pct": 100 * (scores[0] - scores[1]) / scores[0] if scores[0] else None,
        "negative_fits": sum(aug[-1] < 0 for _, aug in coefficients.values()),
        "wins_ties_losses": [sum(v > 1e-10 for v in deltas), sum(abs(v) <= 1e-10 for v in deltas),
                             sum(v < -1e-10 for v in deltas)],
        "coefficients": coefficients, "predictions": prediction_rows, "pairs": pairs,
    }


def synthetic():
    singleton = {clan: {("A", "2000")} for clan in CLANS}
    constant = {(a, b): (1.0, float(i % 5)) for i, (a, b) in enumerate(itertools.permutations(CLANS, 2))}
    first = evaluate(CLANS, features(singleton, constant), constant)
    assert first["mae"][0] == first["mae"][1]
    opposite = {("A", "2001"), ("B", "2000")}
    staggered = {
        clan: {("A", "2000"), ("B", "2001")} if i < 4 else opposite
        for i, clan in enumerate(CLANS)
    }
    planted = {(a, b): (1.0, 3.0 - 2.0 * share(staggered[a], staggered[b]))
               for a, b in itertools.permutations(CLANS, 2)}
    second = evaluate(CLANS, features(staggered, planted), planted)
    assert second["gain_pct"] > 5.0 and second["negative_fits"] == 7
    return first["mae"], second["mae"]


def replay():
    controls = synthetic()
    coverage, points, days = load()
    design = features(coverage, points)
    primary = evaluate(CLANS, design, points)
    deletions = {c: evaluate(tuple(x for x in CLANS if x != c), design, points) for c in CLANS}
    cells = set().union(*coverage.values())
    occupancy = {cell: sum(cell in group for group in coverage.values()) for cell in cells}
    largest = min(cells, key=lambda cell: (-occupancy[cell] * (occupancy[cell] - 1), cell))
    reduced = {clan: group - {largest} for clan, group in coverage.items()}
    sensitivity = evaluate(CLANS, features(reduced, points), points) if all(reduced.values()) else None
    gain = primary["gain_pct"]
    if gain is None:
        verdict = "inconclusive"
    elif gain <= 0:
        verdict = "missed"
    elif gain >= 5.0 and primary["negative_fits"] >= 6 and all(
        result["gain_pct"] is not None and result["gain_pct"] > 0 for result in deletions.values()
    ):
        verdict = "supported"
    else:
        verdict = "inconclusive"
    return {
        "coverage": {"clan_cells": sum(map(len, coverage.values())), "days": days,
                     "regions": len({r for r, _ in cells}), "years": len({y for _, y in cells}),
                     "shared_cells": sum(count > 1 for count in occupancy.values()),
                     "pairs_sharing_region": sum(design[edge][1] > 0 for edge in itertools.combinations(CLANS, 2)),
                     "pairs_sharing_cell": sum(design[edge][5] > 0 for edge in itertools.combinations(CLANS, 2))},
        "removed_cell": largest, "removed_occupancy": occupancy[largest],
        "synthetic": controls, "verdict": verdict, "primary": primary,
        "deletions": deletions, "sensitivity": sensitivity,
    }


def summary(label, result):
    if result is None:
        print(f"{label} undefined")
        return
    before, after = result["mae"]
    gain = result["gain_pct"]
    gain_text = f"{gain:+.3f}%" if gain is not None else "undefined"
    print(f"{label} MAE={before:.6f}->{after:.6f} improvement={gain_text} "
          f"pairs={len(result['pairs'])} negative_fits={result['negative_fits']} "
          f"wins_ties_losses={'/'.join(map(str, result['wins_ties_losses']))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit full prediction records for independent checking")
    parser.add_argument("--cases", type=Path, help="write full prediction records to a private path")
    args = parser.parse_args()
    result = replay()
    if args.cases:
        args.cases.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(result))
        return
    print("COVERAGE " + " ".join(f"{k}={v}" for k, v in result["coverage"].items()))
    summary("PRIMARY", result["primary"])
    for omitted, deletion in result["deletions"].items():
        summary(f"DELETE {omitted}", deletion)
    region, year = result["removed_cell"]
    summary(f"OMIT_CELL {region} {year} clans={result['removed_occupancy']}", result["sensitivity"])
    print("VERDICT " + result["verdict"])


if __name__ == "__main__":
    main()

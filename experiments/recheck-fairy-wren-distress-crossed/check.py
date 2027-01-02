"""Check playback counts and solve the contrast in the balanced edge space."""

import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
from itertools import groupby
from operator import itemgetter
from pathlib import Path
import runpy

INPUT = Path("../private/data.Camerlenghi et al.2023.csv")
EXPECTED_DIGEST = "a62a502d4ddca304bd3c311e8c46bc0af849ce6d29ff810580d3eb21439824eb"


def parse():
    data = INPUT.read_bytes()
    assert hashlib.sha256(data).hexdigest() == EXPECTED_DIGEST
    lines = []
    with INPUT.open(encoding="utf-8-sig", newline="") as file:
        for entry in csv.DictReader(file):
            row = {field: value.strip() for field, value in entry.items()}
            group = row["GROUP"]
            if group in ("", "NA"):
                continue
            try:
                day, time, order = [int(row[field]) for field in ("DATE.EXPERIMENT", "TIME", "ORDER")]
            except ValueError:
                continue
            if day >= 0 and 0 <= time < 1440 and order in (1, 2, 3):
                lines.append(((group, day, time, order), row))
    keys = {key for key, _ in lines}
    order_keys = defaultdict(set)
    time_keys = defaultdict(set)
    for group, day, time, order in keys:
        order_keys[group, order].add((day, time))
        time_keys[group, day, time].add(order)
    cases = []
    for key, block in groupby(sorted(lines, key=itemgetter(0)), key=itemgetter(0)):
        group, day, time, order = key
        records = [row for _, row in block]
        callers = {row["CALLER.ID"] for row in records}
        tiers = {row["FAMILIARITY"] for row in records}
        if len(order_keys[group, order]) > 1 or len(time_keys[group, day, time]) > 1:
            continue
        if len(callers) != 1 or callers <= {"", "NA"} or len(tiers) != 1:
            continue
        if not tiers <= {"CORE-UNIT", "COMMUNITY", "UNFAMILIAR"}:
            continue
        caller = callers.pop()
        grouped = defaultdict(list)
        for row in records:
            focal = row["FOCAL.ID"]
            if focal in ("", "NA", caller):
                continue
            try:
                value = Decimal(row["ORDERED.RESPONSE"])
                score = int(value) if value.is_finite() and value in (0, 1, 2, 3) else None
            except InvalidOperation:
                score = None
            grouped[focal].append(score)
        roster = [first for first, *rest in grouped.values() if first is not None and all(v == first for v in rest)]
        if roster:
            cases.append((group, day, time, order, caller, tiers.pop(), sum(v >= 2 for v in roster), len(roster)))
    return cases


def inner(a, b):
    return sum(x * y for x, y in zip(a, b))


def reduced(matrix, width):
    matrix = [[Fraction(value) for value in row] for row in matrix]
    pivot_columns = []
    for column in range(width):
        current = len(pivot_columns)
        pivot = next((i for i in range(current, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[current], matrix[pivot] = matrix[pivot], matrix[current]
        matrix[current] = [value / matrix[current][column] for value in matrix[current]]
        for index, row in enumerate(matrix):
            if index != current and (scale := row[column]):
                matrix[index] = [value - scale * ref for value, ref in zip(row, matrix[current])]
        pivot_columns.append(column)
    return matrix, pivot_columns


def balanced_projection(cases):
    """Weights must conserve each caller, group, order and the middle tier."""
    size = len(cases)
    constraints = []
    for index in (0, 4, 3):
        for level in sorted({case[index] for case in cases}):
            constraints.append([int(case[index] == level) for case in cases])
    constraints.append([int(case[5] == "COMMUNITY") for case in cases])
    matrix, pivots = reduced(constraints, size)
    basis = []
    for free in sorted(set(range(size)) - set(pivots)):
        vector = [Fraction(0)] * size
        vector[free] = Fraction(1)
        for index, pivot in enumerate(pivots):
            vector[pivot] = -matrix[index][free]
        basis.append(vector)
    z = [int(case[5] == "CORE-UNIT") for case in cases]
    if not any(inner(z, vector) for vector in basis):
        return None, []
    gram_matrix = [[inner(left, right) for right in basis] + [inner(left, z)] for left in basis]
    solved, columns = reduced(gram_matrix, len(basis))
    assert len(columns) == len(basis)
    residual = [sum(row[-1] * vector[i] for row, vector in zip(solved, basis)) for i in range(size)]
    mass = inner(residual, z)
    weights = [value / mass for value in residual]
    fractions = [Fraction(high, n) for _, _, _, _, _, _, high, n in cases]
    return inner(weights, fractions), weights


def examples():
    for example, expected in (("tier", Fraction(1, 2)), ("caller", Fraction(0)), ("alias", None)):
        cases = []
        for group in (1, 2):
            for caller in (1, 2):
                core = group == caller
                tier = "CORE-UNIT" if core else "UNFAMILIAR"
                order = 2 if example == "alias" and not core else 1
                high = 3 if (caller == 1 if example == "caller" else core) else 1
                cases.append((str(group), 1, 600, order, str(caller), tier, high, 4))
        assert balanced_projection(cases)[0] == expected, example
        assert compare(cases)[0] == expected, example


def compare(cases):
    plays = [
        scorer["Playback"](group, day, time, order, caller, tier, Fraction(high, n))
        for group, day, time, order, caller, tier, high, n in cases
    ]
    independent = balanced_projection(cases)
    estimate, weights, _ = scorer["contrast"](plays)
    assert independent == (estimate, weights)
    return independent


if __name__ == "__main__":
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    examples()
    print("Synthetic checks: crossed difference, additive agreement, period alias")
    cases = parse()
    plays, _, _, source_cases, close_groups = scorer["read_playbacks"](INPUT)
    expected_rows = [
        (group, day, time, order, case["caller"], case["tier"], case["high"], case["n"])
        for case in source_cases
        for group, day, time, order in [case["key"]]
    ]
    assert cases == expected_rows
    estimate, weights = compare(cases)
    summary, reported_weights, deletions = scorer["audit"](plays, close_groups)
    assert estimate == summary["beta"] and weights == reported_weights
    for dimension, index in (("group", 0), ("caller", 4), ("day", 1)):
        for key in sorted({case[index] for case in cases}):
            subset = [case for case in cases if case[index] != key]
            assert compare(subset)[0] == deletions[dimension][key]
    subset = [case for case in cases if case[0] not in close_groups]
    assert compare(subset)[0] == summary["spacing"]["beta"]
    print(f"Independent playback recount: {len(cases)}")
    print(f"Independent exact adjusted contrast: {estimate}")
    print("Playback weights, every deletion and spacing estimate agree exactly")

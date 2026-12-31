"""Verify unique control bounds with rectangular integer assignment."""
import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

PIN = "e325cfd019d4cf9d34087abb77ee57c7d9791593"


def parse():
    content = subprocess.check_output(["git", "cat-file", "blob", PIN])
    if hashlib.sha1(f"blob {len(content)}\x00".encode() + content).hexdigest() != PIN:
        raise ValueError("wrong source")
    groups = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(content.decode("utf-8"))):
        options = zip(row["control_rows"].split(";"), row["control_outcomes"].split(";"), strict=True)
        controls = {int(control): int(outcome) for control, outcome in options}
        groups[row["date"], row["recording"]][int(row["focal_row"])] = (
            int(row["entering_row"]), int(row["k"]), int(row["early_ending"]), controls
        )
    return groups


def hungarian(cost):
    """Minimum rectangular assignment by dual potentials and augmenting columns."""
    n, m = len(cost), len(cost[0])
    row_potential = [0] * (n + 1)
    col_potential = [0] * (m + 1)
    owner = [0] * (m + 1)
    predecessor = [0] * (m + 1)
    for row in range(1, n + 1):
        owner[0] = row
        current = 0
        slack = [float("inf")] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[current] = True
            assigned_row = owner[current]
            next_column = 0
            delta = float("inf")
            for col in range(1, m + 1):
                if used[col]:
                    continue
                reduced = cost[assigned_row - 1][col - 1] - row_potential[assigned_row] - col_potential[col]
                if reduced < slack[col]:
                    slack[col], predecessor[col] = reduced, current
                if slack[col] < delta:
                    delta, next_column = slack[col], col
            for col in range(m + 1):
                if used[col]:
                    row_potential[owner[col]] += delta
                    col_potential[col] -= delta
                else:
                    slack[col] -= delta
            current = next_column
            if owner[current] == 0:
                break
        while current:
            previous = predecessor[current]
            owner[current] = owner[previous]
            current = previous
    assignment = [(row - 1, col - 1) for col, row in enumerate(owner[1:], 1) if row]
    assert len(assignment) == n
    assert sum(cost[row][col] for row, col in assignment) == -col_potential[0]
    return assignment


def optimize(rows, direction):
    entries = sorted(rows.items())
    if not entries:
        return 0, 0
    controls = sorted({control for _, (_, _, _, options) in entries for control in options})
    count = len(entries)
    bonus = 2 * count + 1
    cost = [
        [direction * (hit - options[control]) - bonus if control in options else bonus
         for control in controls] + [0] * count
        for _, (_, _, hit, options) in entries
    ]
    assigned = [(row, controls[col]) for row, col in hungarian(cost) if col < len(controls)]
    for index, control in assigned:
        assert control in entries[index][1][3]
    return len(assigned), sum(entries[index][1][2] - entries[index][1][3][control]
                              for index, control in assigned)


def scenarios(groups):
    all_targets = {focal for block in groups.values() for focal in block}
    yield "primary", groups
    disjoint = {}
    known = {}
    for group, rows in groups.items():
        disjoint[group] = {
            focal: (entering, k, hit, {ref: result for ref, result in options.items()
                                      if ref not in all_targets})
            for focal, (entering, k, hit, options) in rows.items()
        }
        known[group] = {}
        for focal, (entering, k, hit, options) in rows.items():
            if {focal, entering} & {52, 129}:
                continue
            allowed = {ref: result for ref, result in options.items() if ref not in {52, 129}}
            if allowed:
                known[group][focal] = entering, k, hit, allowed
    yield "disjoint", disjoint
    yield "missing-marks", known


def validate_witness(groups, report, all_ids, expected):
    for label in ("blind", "minimum", "maximum"):
        rows = report[label]["assignments"]
        focal_ids = set()
        references = set()
        signed = 0
        for day, recording, focal, control, position, hit, reference in rows:
            _, planned_position, focal_hit, options = groups[day, recording][focal]
            assert focal not in focal_ids and control not in references
            assert planned_position == position and hit == focal_hit and reference == options[control]
            focal_ids.add(focal)
            references.add(control)
            signed += hit - reference
        assert set(report[label]["unmatched_focals"]) == all_ids - focal_ids
        assert len(rows) == expected[0]
        if label == "minimum":
            assert signed == expected[1]
        elif label == "maximum":
            assert signed == expected[2]
        else:
            assert expected[1] <= signed <= expected[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witnesses", type=Path)
    args = parser.parse_args()
    groups = parse()
    all_ids = {focal for block in groups.values() for focal in block}
    reference = Fraction()
    for block in groups.values():
        for _, _, hit, options in block.values():
            reference += hit - Fraction(sum(options.values()), len(options))
    print(f"Independent published signed total: {reference} over {len(all_ids)} cases")
    saved = json.loads(args.witnesses.read_text(encoding="utf-8")) if args.witnesses else None
    for label, scenario in scenarios(groups):
        day_bounds = defaultdict(lambda: [0, 0, 0])
        for (day, _), rows in scenario.items():
            size, low = optimize(rows, +1)
            size_check, high = optimize(rows, -1)
            assert size == size_check
            daily = day_bounds[day]
            for index, value in enumerate((size, low, high)):
                daily[index] += value
        count, lo, hi = (sum(values) for values in zip(*day_bounds.values()))
        print(f"Independent {label}: {count} assigned, sums {lo} to {hi}")
        if label == "primary":
            for day, (size, low, high) in sorted(day_bounds.items()):
                print(f"Independent {day}: {size} assigned, sums {low} to {high}")
        if saved:
            validate_witness(scenario, saved[label], all_ids, (count, lo, hi))
    if saved:
        print("Verified nine feasible assignment witnesses and their unmatched focal rows")


if __name__ == "__main__":
    main()

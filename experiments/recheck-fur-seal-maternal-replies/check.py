"""Score the fixed paired pup playback test without publishing workbook rows."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
from pathlib import Path
import random
from statistics import mean
import xml.etree.ElementTree as ET
from zipfile import ZipFile


DIGEST = "c4cbc64b5a4cc5419fe4abf582ae2c53ca02a5286517d676e05d1457de4edd2a"
AGES = ("[4h-6h)", "[6h-12h)", "[12h-24h]", "(24h-48h]")
ROLES = ("Mother", "Non-mother")
METRICS = ("mother", "stranger", "difference")


def worksheet(book, sheet_number):
    shared = ET.fromstring(book.read("xl/sharedStrings.xml"))
    strings = ["".join(part.text or "" for part in item.findall(".//{*}t")) for item in shared]
    sheet = ET.fromstring(book.read(f"xl/worksheets/sheet{sheet_number}.xml"))
    for row in sheet.findall(".//{*}row")[1:]:
        cells = {}
        for cell in row:
            address = cell.attrib["r"]
            column = address.rstrip("0123456789")
            value = cell.findtext("{*}v")
            if value is not None and cell.get("t") == "s":
                value = strings[int(value)]
            cells[column] = value
        if any(cells.get(column) for column in "BCDEF"):
            yield int(row.attrib["r"]), cells


def elapsed_minutes(value):
    if ":" in value:
        hours, minutes = value.split(":")
        return 60 * int(hours) + int(minutes)
    return round(Decimal(value) * 1440)


def trials(rows):
    groups = defaultdict(list)
    for number, cells in rows:
        stamp = datetime.strptime(cells["B"], "%d_%m_%y").date()
        key = (stamp, cells["C"], elapsed_minutes(cells["D"]), cells["E"])
        groups[key].append((number, cells))
    return groups


def call_flag(value):
    if value is None:
        return None
    try:
        count = Decimal(value)
    except InvalidOperation:
        return None
    if not count.is_finite() or count < 0 or count != count.to_integral_value():
        return None
    return int(count > 0)


def case(key, rows):
    roles = {cells["F"]: (number, cells["G"], call_flag(cells.get("I"))) for number, cells in rows}
    if len(rows) != 2 or set(roles) != set(ROLES):
        return None
    mother, stranger = (roles[role] for role in ROLES)
    if {mother[1], stranger[1]} != {"1", "2"}:
        return None
    stamp, pup, elapsed, age = key
    return {
        "date": stamp, "pup": pup, "elapsed_minutes": elapsed, "age": age,
        "mother_row": mother[0], "stranger_row": stranger[0],
        "mother_order": int(mother[1]), "mother": mother[2], "stranger": stranger[2],
    }


def bounds(outcome):
    return (0, 1) if outcome is None else (outcome, outcome)


def measures(item):
    mother_lo, mother_hi = bounds(item["mother"])
    stranger_lo, stranger_hi = bounds(item["stranger"])
    return (mother_lo, mother_hi, stranger_lo, stranger_hi,
            mother_lo - stranger_hi, mother_hi - stranger_lo)


def aggregate(cases):
    totals = [[0] * 7 for _ in range(2)]
    for item in cases:
        group = totals[item["mother_order"] - 1]
        group[0] += 1
        for column, value in enumerate(measures(item), 1):
            group[column] += value
    return totals


def mean_bounds(group):
    if not group[0]:
        return (0, 1, 0, 1, -1, 1)
    return tuple(value / group[0] for value in group[1:])


def standardized(totals):
    return tuple(mean(parts) for parts in zip(*(mean_bounds(group) for group in totals)))


def draw_intervals(by_date):
    blocks = [aggregate(group) for group in by_date.values()]
    rng = random.Random(870031)
    samples = []
    absent = [0, 0]
    for _ in range(20_000):
        selected = rng.choices(blocks, k=len(blocks))
        totals = [tuple(map(sum, zip(*(block[order] for block in selected)))) for order in range(2)]
        for order, counts in enumerate(totals):
            absent[order] += counts[0] == 0
        samples.append(standardized(totals))
    for metric, lows, highs in zip(METRICS, list(zip(*samples))[::2], list(zip(*samples))[1::2]):
        yield metric, (sorted(lows)[int(0.025 * (len(lows) - 1))],
                       sorted(highs)[int(0.975 * (len(highs) - 1))])
    yield "missing orders", tuple(absent)


def fmt(value):
    return f"{value:+.6f}"


def interval(values):
    return f"[{fmt(values[0])}, {fmt(values[1])}]"


def metric_range(stats, metric):
    index = 2 * METRICS.index(metric)
    return stats[index:index + 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.workbook.read_bytes()).hexdigest() != DIGEST:
        parser.error("workbook SHA-256 does not match the plan")
    with ZipFile(args.workbook) as book:
        mothers = trials(worksheet(book, 1))
        pups = trials(worksheet(book, 2))
    structure_faults = sum(len(rows) != 2 for rows in mothers.values())
    bad_pup_trials = [key for key, rows in pups.items() if case(key, rows) is None]
    coverage = len(mothers) + len(pups) == 162 and structure_faults == 0 and not bad_pup_trials
    print(f"Trial keys: mothers={len(mothers)}, pups={len(pups)}, total={len(mothers) + len(pups)}")
    print(f"Structural faults: maternal pair sizes={structure_faults}, pup trials={len(bad_pup_trials)}")
    print(f"All pup-sheet call flags: {dict(Counter(call_flag(cells.get('I')) for rows in pups.values() for _, cells in rows))}")
    print(f"Pup trials with two explicit zero counts: {sum(len(rows) == 2 and all(call_flag(cells.get('I')) == 0 for _, cells in rows) for rows in pups.values())}")

    eligible = defaultdict(list)
    for key in pups:
        if key[3] in AGES:
            eligible[key[1]].append(key)
    selected = []
    missing_pairs = 0
    for keys in eligible.values():
        earliest = min(key[2] for key in keys)
        first = [key for key in keys if key[2] == earliest]
        item = case(first[0], pups[first[0]]) if len(first) == 1 else None
        if item is None:
            missing_pairs += 1
        else:
            selected.append(item)
    if not selected:
        parser.error("no eligible paired opportunities")
    coverage = coverage and missing_pairs == 0
    by_date = defaultdict(list)
    for item in sorted(selected, key=lambda row: row["date"]):
        by_date[item["date"]].append(item)
    totals = aggregate(selected)
    print(f"Eligible pairs={sum(map(len, eligible.values()))}; selected={len(selected)}; dates={len(by_date)}; unresolved selections={missing_pairs}")
    labels = ((1, 1), (1, 0), (0, 1), (0, 0))
    for order, group in enumerate(totals, 1):
        pairs = Counter((item["mother"], item["stranger"]) for item in selected if item["mother_order"] == order)
        counts = "/".join(str(pairs[label]) for label in labels)
        print(f"Mother order {order}: n={group[0]}; both/mother only/stranger only/neither={counts}; "
              f"unresolved={group[0] - sum(pairs[label] for label in labels)}; "
              f"difference={interval(metric_range(mean_bounds(group), 'difference'))}")
    combined = tuple(map(sum, zip(*totals)))
    print(f"Raw difference={interval(metric_range(mean_bounds(combined), 'difference'))}")
    if missing_pairs or not coverage:
        known_missing = missing_pairs + max(0, 162 - len(mothers) - len(pups))
        denominator = combined[0] + known_missing
        print(f"Unweighted bounds with {known_missing} countable missing pairs: "
              f"{interval(((combined[5] - known_missing) / denominator, (combined[6] + known_missing) / denominator))}")
    stats = standardized(totals)
    uncertainty = dict(draw_intervals(by_date))
    for metric in METRICS:
        print(f"Order-standardized {metric}={interval(metric_range(stats, metric))}; 95%={interval(uncertainty[metric])}")
    print(f"Date bootstrap replicates without order 1/order 2: {uncertainty['missing orders']}")
    for label, cohort in (("4–6 h", [x for x in selected if x["age"] == AGES[0]]),
                          ("later", [x for x in selected if x["age"] != AGES[0]])):
        subgroup = aggregate(cohort)
        if all(group[0] for group in subgroup):
            print(f"Age {label}: n={len(cohort)}; standardized difference={interval(metric_range(standardized(subgroup), 'difference'))}")
    deleted = []
    for stamp in by_date:
        reduced = aggregate(item for item in selected if item["date"] != stamp)
        deleted.append((stamp, metric_range(standardized(reduced), "difference")))
    print(f"Leave-one-date-out difference={interval((min(pair[0] for _, pair in deleted), max(pair[1] for _, pair in deleted)))}")
    print(f"Largest date block: {max(map(len, by_date.values()))} trials")
    delta = metric_range(stats, "difference")
    delta_ci = uncertainty["difference"]
    positive_orders = all(metric_range(mean_bounds(group), "difference")[0] > 0 for group in totals)
    if coverage and delta[0] >= 0.10 and delta_ci[0] > 0 and positive_orders and all(pair[0] > 0 for _, pair in deleted):
        verdict = "HOLDS"
    elif coverage and delta_ci[1] < 0.10:
        verdict = "USEFUL GAIN RULED OUT"
    else:
        verdict = "INCONCLUSIVE"
    print(f"Coverage and order: {'pass' if coverage else 'unresolved'}")
    print(f"Verdict: {verdict}")
    if args.private_cases:
        fields = list(selected[0]) + ["contrast_weight", "difference_lower", "difference_upper"]
        with args.private_cases.open("w", encoding="utf-8", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=fields)
            writer.writeheader()
            for item in selected:
                lo, hi = measures(item)[-2:]
                writer.writerow(dict(item, contrast_weight=0.5 / totals[item["mother_order"] - 1][0],
                                     difference_lower=lo, difference_upper=hi))


if __name__ == "__main__":
    main()

"""Audit the deadline of each nominally timely T-3250 Gulf warning."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
import io
from pathlib import Path
from statistics import median
import subprocess


PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
HASHES = (
    "a559654b55335acf80512ca3ace4cc79962a5852de3d80b960468659daea2e37",
    "91f85e1351313b2e1130f8111285c97d76c4de61955b257d3fbbf072ed3a972a",
    "53b7efb11ac4bb2301c0387385a1d88ebf6b602ca02ca585e1d4f30df86ca540",
)
CATEGORIES = ("pre-seed", "rounding band", "seed earlier")


def rows():
    for part, expected in enumerate(HASHES, start=1):
        path = f"experiments/own-clicks/live-{part}.csv"
        raw = subprocess.check_output(["git", "show", f"{PIN}:{path}"])
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path}")
        yield from csv.DictReader(io.StringIO(raw.decode("utf-8")))


def nominal(row):
    return (
        row["kind"] != "lost"
        and bool(row["second_click"])
        and row["second_after"] == "0"
        and row["second_sure"] == "1"
        and row["second_left"] != ""
    )


def ticks(value):
    tenth_ms = Decimal(value) * 10
    if tenth_ms != tenth_ms.to_integral_value():
        raise ValueError(f"Unexpected sub-grid timestamp {value}")
    return int(tenth_ms)


def audit(source):
    all_rows = Counter()
    unique = set()
    retained = []
    for row in source:
        if row["sea"] != "gulf":
            continue
        key = tuple(row[field] for field in ("deployment", "encounter", "file", "start", "kind"))
        if key in unique:
            raise ValueError(f"Repeated Gulf row key: {key}")
        unique.add(key)
        date = datetime.strptime(row["file"], "%Y%m%d_%H%M%S").date().isoformat()
        excluded = row["deployment"] == "dep04_s9" and date >= "2020-04-02"
        all_rows["gulf"] += 1
        all_rows["fault rows"] += excluded
        if not nominal(row):
            continue
        right = int(row["second_left"]) <= 2
        all_rows["nominal"] += 1
        all_rows["right"] += right
        if excluded:
            all_rows["fault nominal"] += 1
            continue
        deficit = ticks(row["since_ms"]) - ticks(row["second_end_ms"])
        category = CATEGORIES[0] if deficit > 1 else CATEGORIES[2] if deficit < -1 else CATEGORIES[1]
        retained.append((int(row["encounter"]), date, category, right, deficit, key))
    if (all_rows["right"], all_rows["nominal"]) != (733, 1226):
        raise ValueError(f"Cannot reproduce the published Gulf totals: {all_rows}")
    return all_rows, retained


def counts(data):
    totals = Counter(row[2] for row in data)
    hits = Counter(row[2] for row in data if row[3])
    return tuple((hits[category], totals[category]) for category in CATEGORIES)


def compact(data):
    return " | ".join(f"{hit}/{total}" for hit, total in counts(data))


def groups(data, index):
    grouped = defaultdict(list)
    for row in data:
        grouped[row[index]].append(row)
    return grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exceptions", type=Path, help="optional private path for pre-seed warnings and misses")
    options = parser.parse_args()
    all_rows, data = audit(rows())
    print(f"Parent nominal sure and timely: {all_rows['right']}/{all_rows['nominal']} right")
    print(f"Gulf rows: {all_rows['gulf']}; S9 fault exclusions: {all_rows['fault rows']} rows, "
          f"{all_rows['fault nominal']} nominal forecasts")
    print(f"Pre-seed | rounding band | seed earlier, right/nominal: {compact(data)}")
    n = len(data)
    for category, (_, total) in zip(CATEGORIES, counts(data)):
        print(f"{category}: {total}/{n} ({total / n:.2%})")
    earlier = sum(row[2] == "seed earlier" for row in data)
    band = sum(row[2] == "rounding band" for row in data)
    print(f"Share surviving the necessary clock check: {earlier}/{n} to {earlier + band}/{n}")
    positive = [row[4] for row in data if row[4] > 0]
    if positive:
        print(f"Positive displayed deficit: median {median(positive) / 10:g} ms, "
              f"maximum {max(positive) / 10:g} ms across {len(positive)} rows")
    for label, index in (("encounter", 0), ("UTC file date", 1)):
        grouped = groups(data, index)
        affected = sum(any(row[2] == "pre-seed" for row in bucket) for bucket in grouped.values())
        print(f"Groups with a definite pre-seed row by {label}: {affected}/{len(grouped)}")
        for group, bucket in sorted(grouped.items()):
            print(f"{label} {group}: {compact(bucket)}")
    by_encounter = groups(data, 0)
    largest = min(by_encounter, key=lambda group: (-len(by_encounter[group]), group))
    print(f"Without largest encounter {largest} ({len(by_encounter[largest])} forecasts): "
          + compact([row for row in data if row[0] != largest]))
    if options.exceptions:
        with options.exceptions.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("deployment", "encounter", "file", "start", "kind",
                             "clock", "parent_right", "deficit_tenths_ms"))
            for _, _, category, right, deficit, key in data:
                if category == "pre-seed" or not right:
                    writer.writerow((*key, category, int(right), deficit))


if __name__ == "__main__":
    main()

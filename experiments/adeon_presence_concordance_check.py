#!/usr/bin/env python3
"""Independently recount ADEON worksheet marks from the pinned CSVs."""

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import pathlib
import sys


FILE_HASHES = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATE_HASH = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"


def digest(file):
    h = hashlib.sha256()
    with open(file, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def checked_binary(text):
    v = text.strip()
    if v == "":
        return None
    if v not in {"0", "1"}:
        raise ValueError("non-binary source label")
    return int(v)


def read_table(folder, dates_path):
    if digest(dates_path) != DATE_HASH:
        raise ValueError("date manifest digest mismatch")
    with dates_path.open(encoding="utf-8-sig", newline="") as source:
        manifest = list(csv.DictReader(source))
    dev = {(row["site"], row["date"]) for row in manifest if row["part"] == "dev"}
    held = [dt.date.fromisoformat(row["date"]) for row in manifest if row["part"] == "held"]
    excluded = {key for key in dev if any(abs((dt.date.fromisoformat(key[1]) - day).days) <= 2 for day in held)}
    selected = dev - excluded
    source_rows = []
    worksheet_cells = collections.Counter()
    headers = {}
    origins = collections.Counter()
    for filename, expected in FILE_HASHES.items():
        path = folder / filename
        if digest(path) != expected:
            raise ValueError(f"wrong digest: {filename}")
        dep, _, site = path.stem.split("_")
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            columns = next(reader)
            utc_idx = columns.index("Time(UTC)")
            local_idx = columns.index("Time(local centered on noon)")
            sperm = columns.index("ValidatedSpermWhale")
            auto, = [i for i, text in enumerate(columns) if text.startswith("AutomatedSpermWhale")]
            if site == "BLE":
                porpoise = columns.index("ValidatedPorpoiseKogia")
                por_auto, = [i for i, text in enumerate(columns) if text.startswith("AutomatedPorpoiseKogia")]
                entire_sperm = collections.Counter()
                entire_porpoise = collections.Counter()
            for row in reader:
                day, clock = row[utc_idx].strip().split()
                included = (site, day) in selected
                if site == "SAV" and not included:
                    continue
                local_hour = int(row[local_idx].split()[1].split(":")[0])
                part = "day" if local_hour in range(6, 18) else "night"
                quarter = (int(day[5:7]) + 2) // 3
                pair = checked_binary(row[sperm]), checked_binary(row[auto])
                if site == "BLE":
                    worksheet_cells[dep, quarter, part] += int(pair[0] == 1)
                    entire_sperm[pair] += 1
                    entire_porpoise[checked_binary(row[porpoise]), checked_binary(row[por_auto])] += 1
                if included:
                    hour = (site, day, int(clock.split(":")[0]))
                    source_rows.append((hour, dep, quarter, part, pair))
                    origins[dep + "_" + site] += 1
            if site == "BLE":
                for taxon, label, counts in (("SpermWhale", columns[auto], entire_sperm),
                                             ("PorpoiseKogia", columns[por_auto], entire_porpoise)):
                    headers[dep + "_" + taxon] = {
                        "worksheet_header": label,
                        "both_marked": counts[1, 1],
                        "automated_positive": sum(n for (_, a), n in counts.items() if a == 1),
                        "validated_marked": sum(n for (v, _), n in counts.items() if v == 1),
                    }
    copies = collections.Counter(row[0] for row in source_rows)
    unique_rows = [row for row in source_rows if copies[row[0]] == 1]
    inventory = {
        "dev_site_dates": len(dev),
        "dev_dates_excluded_near_held": len(excluded),
        "selected_source_rows": len(source_rows),
        "selected_rows_by_deployment_site": dict(origins),
        "duplicate_site_hour_keys_excluded": sum(count > 1 for count in copies.values()),
        "source_rows_removed_for_duplicate_keys": len(source_rows) - len(unique_rows),
        "retained_unique_site_hours": len(unique_rows),
        "retained_site_dates": len({hour[:2] for hour, *_ in unique_rows}),
        "retained_calendar_date_clusters": len({hour[1] for hour, *_ in unique_rows}),
    }
    blanks = sum(None in row[-1] for row in source_rows)
    if blanks:
        inventory["blank_paired_label_rows"] = blanks
    archive = {
        "validated_marks_by_cell": [{"deployment": dep, "quarter": q, "local_daypart": part,
                                     "validated_marked": count}
                                    for (dep, q, part), count in sorted(worksheet_cells.items())],
        "worksheet_header_check": headers,
    }
    return unique_rows, inventory, archive


def recount(rows):
    counts = collections.Counter(row[-1] for row in rows)
    return {
        "automated_positive_validated_mark": counts[1, 1],
        "automated_positive_no_validated_mark": counts[0, 1],
        "automated_zero_no_validated_mark": counts[0, 0],
        "automated_zero_validated_mark": counts[1, 0],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=pathlib.Path)
    parser.add_argument("--dates", required=True, type=pathlib.Path)
    parser.add_argument("--score", required=True, type=pathlib.Path)
    args = parser.parse_args()
    rows, inventory, archive = read_table(args.inputs, args.dates)
    scored = json.loads(args.score.read_text(encoding="utf-8-sig"))
    assert inventory == scored["inventory"]
    assert archive == scored["full_ble_worksheet_audit"]
    assert scored["planned_marked_hour_minimum_per_cell"] == 10
    paired = [row for row in rows if None not in row[-1]]
    ble = [row for row in paired if row[0][0] == "BLE"]
    sav = [row for row in paired if row[0][0] == "SAV"]
    assert len(paired) == scored["paired_rows"]
    assert len({row[0][1] for row in ble}) == scored["ble_primary_site_dates"]
    assert {"counts": recount(sav), "dates": len({row[0][1] for row in sav})} == scored["sav_descriptive_only"]
    cells = []
    for dep, quarter, part in sorted({row[1:4] for row in ble}):
        members = [row for row in ble if row[1:4] == (dep, quarter, part)]
        marked = sum(row[-1][0] == 1 for row in members)
        cells.append({"deployment": dep, "quarter": quarter, "local_daypart": part,
                      "counts": recount(members), "dates": len({row[0][1] for row in members}),
                      "validated_marked": marked, "meets_marked_hour_minimum": marked >= 10})
    assert cells == scored["ble_cells"]
    largest = max(cell["validated_marked"] for cell in archive["validated_marks_by_cell"])
    print(json.dumps({"checked": "independent worksheet mark counts, full BLE support and header counts",
                      "cells": len(cells), "largest_full_ble_marked_cell": largest}, sort_keys=True))


if __name__ == "__main__":
    main()

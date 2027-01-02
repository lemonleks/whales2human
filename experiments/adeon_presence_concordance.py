#!/usr/bin/env python3
"""Count ADEON worksheet marks and audit manual-review coverage limits."""

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import pathlib
import sys


EXPECTED = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATES_SHA256 = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"
MIN_MARKED_HOURS = 10


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_dates(path):
    if sha256(path) != DATES_SHA256:
        raise ValueError("dates.csv SHA-256 mismatch")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    dev = {(x["site"], dt.date.fromisoformat(x["date"])) for x in rows if x["part"] == "dev"}
    held = {dt.date.fromisoformat(x["date"]) for x in rows if x["part"] == "held"}
    near_held = {key for key in dev if any(abs((key[1] - h).days) <= 2 for h in held)}
    return dev - near_held, dev, near_held


def binary(value, label, row_id):
    value = value.strip()
    if value == "":
        return None
    if value not in ("0", "1"):
        raise ValueError(f"{label} is not binary at {row_id}")
    return int(value)


def load_rows(input_dir, dates_path):
    selected, dev, near_held = read_dates(dates_path)
    rows = []
    source_count = collections.Counter()
    missing = collections.Counter()
    archive_cells = collections.Counter()
    header_totals = {}
    for filename, expected_hash in EXPECTED.items():
        path = input_dir / filename
        if sha256(path) != expected_hash:
            raise ValueError(f"SHA-256 mismatch: {filename}")
        deployment = filename.split("_", 1)[0]
        site = filename.rsplit("_", 1)[1].split(".", 1)[0]
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            fields = set(reader.fieldnames or [])
            automated = next((x for x in fields if x.startswith("AutomatedSpermWhale")), None)
            if "Time(UTC)" not in fields or "Time(local centered on noon)" not in fields or "ValidatedSpermWhale" not in fields or automated is None:
                raise ValueError(f"required fields missing: {filename}")
            audit_columns = {}
            if site == "BLE":
                for species in ("SpermWhale", "PorpoiseKogia"):
                    validation_column = "Validated" + species
                    automated_column, = (field for field in fields if field.startswith("Automated" + species))
                    audit_columns[species] = (validation_column, automated_column)
                    header_totals[deployment + "_" + species] = {
                        "worksheet_header": automated_column,
                        "both_marked": 0,
                        "automated_positive": 0,
                        "validated_marked": 0,
                    }
            for line, raw in enumerate(reader, 2):
                when = dt.datetime.strptime(raw["Time(UTC)"].strip(), "%Y-%m-%d %H:%M")
                site_date = (site, when.date())
                if site != "BLE" and site_date not in selected:
                    continue
                row_id = f"{filename}:{line}"
                local = dt.datetime.strptime(raw["Time(local centered on noon)"].strip(), "%Y-%m-%d %H:%M")
                quarter = (when.month - 1) // 3 + 1
                part = "day" if 6 <= local.hour < 18 else "night"
                if site == "BLE":
                    archive_cells[deployment, quarter, part] += int(raw["ValidatedSpermWhale"].strip() == "1")
                    for species, (validation_column, automated_column) in audit_columns.items():
                        tally = header_totals[deployment + "_" + species]
                        v = binary(raw[validation_column], validation_column, row_id)
                        a = binary(raw[automated_column], automated_column, row_id)
                        tally["both_marked"] += int(v == 1 and a == 1)
                        tally["automated_positive"] += int(a == 1)
                        tally["validated_marked"] += int(v == 1)
                if site_date not in selected:
                    continue
                key = (site, when.replace(minute=0, second=0, microsecond=0))
                validation = binary(raw["ValidatedSpermWhale"], "ValidatedSpermWhale", row_id)
                auto = binary(raw[automated], automated, row_id)
                if validation is None or auto is None:
                    missing["blank_paired_label_rows"] += 1
                rec = {
                    "site": site,
                    "deployment": deployment,
                    "date": when.date(),
                    "hour": key[1],
                    "quarter": quarter,
                    "part": part,
                    "validated": validation,
                    "automated": auto,
                }
                rows.append(rec)
                source_count[(deployment, site)] += 1
    by_key = collections.defaultdict(list)
    for row in rows:
        by_key[(row["site"], row["hour"])].append(row)
    collisions = {key for key, values in by_key.items() if len(values) > 1}
    retained = [row for row in rows if (row["site"], row["hour"]) not in collisions]
    if len(rows) != 1704 or len(collisions) != 192 or len(retained) != 1320:
        raise ValueError("metadata selection or duplicate-key count changed; do not score")
    if len({(x["site"], x["date"]) for x in retained}) != 55:
        raise ValueError("retained site-date count changed; do not score")
    return retained, {
        "dev_site_dates": len(dev),
        "dev_dates_excluded_near_held": len(near_held),
        "selected_source_rows": len(rows),
        "selected_rows_by_deployment_site": {
            f"{deployment}_{site}": n for (deployment, site), n in sorted(source_count.items())
        },
        "duplicate_site_hour_keys_excluded": len(collisions),
        "source_rows_removed_for_duplicate_keys": sum(len(by_key[k]) for k in collisions),
        "retained_unique_site_hours": len(retained),
        "retained_site_dates": len({(x["site"], x["date"]) for x in retained}),
        "retained_calendar_date_clusters": len({x["date"] for x in retained}),
        **missing,
    }, {
        "validated_marks_by_cell": [
            {"deployment": dep, "quarter": q, "local_daypart": part, "validated_marked": count}
            for (dep, q, part), count in sorted(archive_cells.items())
        ],
        "worksheet_header_check": header_totals,
    }


LABELS = {
    (1, 1): "automated_positive_validated_mark",
    (0, 1): "automated_positive_no_validated_mark",
    (0, 0): "automated_zero_no_validated_mark",
    (1, 0): "automated_zero_validated_mark",
}


def count_labels(records):
    tallies = collections.Counter(LABELS[row["validated"], row["automated"]] for row in records)
    return {label: tallies[label] for label in LABELS.values()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=pathlib.Path, required=True)
    parser.add_argument("--dates", type=pathlib.Path, required=True)
    args = parser.parse_args()
    rows, inventory, archive = load_rows(args.inputs, args.dates)
    paired = [row for row in rows if row["validated"] is not None and row["automated"] is not None]
    groups = collections.defaultdict(list)
    sav = []
    for row in paired:
        if row["site"] == "BLE":
            groups[row["deployment"], row["quarter"], row["part"]].append(row)
        else:
            sav.append(row)
    cells = []
    for (dep, q, part), members in sorted(groups.items()):
        counts = count_labels(members)
        marked = counts["automated_positive_validated_mark"] + counts["automated_zero_validated_mark"]
        cells.append({"deployment": dep, "quarter": q, "local_daypart": part,
                      "counts": counts, "dates": len({row["date"] for row in members}),
                      "validated_marked": marked, "meets_marked_hour_minimum": marked >= MIN_MARKED_HOURS})
    result = {
        "status": "worksheet mark counts; manual-review coverage unavailable; detector contrasts not estimable",
        "validated_zero": "no validated mark in the worksheet; review status unknown",
        "inputs_verified": True,
        "grouping": "#1857 dev only; ±2 days from any held date excluded; duplicate site/UTC-hour keys all excluded",
        "inventory": inventory,
        "paired_rows": len(paired),
        "ble_primary_site_dates": len({row["date"] for rows in groups.values() for row in rows}),
        "sav_descriptive_only": {"dates": len({row["date"] for row in sav}), "counts": count_labels(sav)},
        "planned_marked_hour_minimum_per_cell": MIN_MARKED_HOURS,
        "ble_cells": cells,
        "full_ble_worksheet_audit": archive,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)

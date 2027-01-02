#!/usr/bin/env python3
"""Independent row-key and support recount for ADEON T-2039."""
import argparse
import csv
import datetime as dt
import hashlib
import json
from collections import Counter
from pathlib import Path

HASHES = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATES_SHA = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", type=Path, required=True)
    ap.add_argument("--dates", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()
    assert sha(args.dates) == DATES_SHA
    development, reserved = set(), set()
    with args.dates.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            item = (row["site"], dt.date.fromisoformat(row["date"]))
            if row["part"] == "dev":
                development.add(item)
            elif row["part"] == "held":
                reserved.add(item)
    development = {(site, day) for site, day in development
                   if all(abs((day - old).days) > 2 for _, old in reserved)}
    rows = []
    full = {}
    source_n = 0
    for filename, expected in HASHES.items():
        path = args.inputs / filename
        assert sha(path) == expected
        deployment = filename.split("_")[0]
        site = filename.split("_")[-1].split(".")[0]
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            at = {name: i for i, name in enumerate(header)}
            ias = next(i for name, i in at.items() if name.startswith("AutomatedSpermWhale"))
            iaf = next(i for name, i in at.items() if name.startswith("AutomatedFinWhale"))
            full_fin = Counter()
            full_mismatches = Counter()
            for row in reader:
                source_n += 1
                when = dt.datetime.strptime(row[at["Time(UTC)"]], "%Y-%m-%d %H:%M")
                selected = (site, when.date()) in development
                if not selected and site != "BLE":
                    continue
                local_hour = dt.datetime.strptime(row[at["Time(local centered on noon)"]], "%Y-%m-%d %H:%M").hour
                quarter = (when.month - 1) // 3 + 1
                period = "day" if 6 <= local_hour <= 17 else "night"
                flags = (row[at["ValidatedSpermWhale"]], row[ias],
                         row[at["ValidatedFinWhale"]], row[iaf])
                fin_pair = flags[2:]
                if site == "BLE" and set(fin_pair) <= {"0", "1"}:
                    full_fin[fin_pair] += 1
                    full_mismatches[quarter, period] += fin_pair[0] != fin_pair[1]
                if not selected:
                    continue
                assert all(v in ("0", "1") for v in flags)
                rows.append((site, when.replace(minute=0, second=0, microsecond=0), deployment,
                             when.date(), quarter, period, int(flags[0] != flags[1]),
                             int(flags[2] != flags[3]), fin_pair))
            if site == "BLE":
                full[deployment] = {
                    "automation_header": header[iaf],
                    "automated_positive": full_fin["0", "1"] + full_fin["1", "1"],
                    "automated_positive_with_mark": full_fin["1", "1"],
                    "mismatches_by_quarter": {
                        str(q): {p: full_mismatches[q, p] for p in ("day", "night")}
                        for q in range(1, 5)
                    },
                }
    key_counts = Counter((r[0], r[1]) for r in rows)
    duplicate = {key for key, count in key_counts.items() if count > 1}
    retained = [r for r in rows if (r[0], r[1]) not in duplicate]
    cells = []
    support_n = 0
    for dep in ("ADEON3", "ADEON4"):
        for quarter in range(1, 5):
            for period in ("day", "night"):
                group = [r for r in retained if r[0] == "BLE" and r[2] == dep and r[4] == quarter and r[5] == period]
                n = len(group)
                sw = sum(r[6] for r in group)
                fin = sum(r[7] for r in group)
                ndates = len({r[3] for r in group})
                supported = n >= 10 and sw >= 10 and n-sw >= 10 and fin >= 10 and n-fin >= 10 and ndates >= 5
                support_n += supported
                cells.append({"deployment": dep, "quarter": quarter, "period": period, "n": n,
                              "sw_mismatches": sw, "sw_agreements": n-sw, "fin_mismatches": fin,
                              "fin_agreements": n-fin, "dates": ndates, "supported": supported})
    primary = json.loads(args.primary_json.read_text(encoding="utf-8"))
    assert len(rows) == 1704 and len(duplicate) == 192 and len(retained) == 1320
    assert sum(r[0] == "BLE" for r in retained) == 1224 and source_n == 36746
    assert cells == primary["support"]["cells"] and support_n == primary["support"]["supported_cells"] == 0
    audit = primary["post_review_inventory"]
    retained_fin = Counter(r[8] for r in retained if r[0] == "BLE")
    assert audit["retained_ble_fin_no_mark"] == retained_fin["0", "0"] + retained_fin["0", "1"] == 1224
    assert audit["retained_ble_fin_automated_positive_no_mark"] == retained_fin["0", "1"] == 48
    assert audit["retained_ble_fin_automated_zero_with_mark"] == retained_fin["1", "0"] == 0
    assert audit["sperm_mismatch_floor_cells"] == sum(cell["sw_mismatches"] >= 10 for cell in cells) == 4
    assert audit["full_ble_fin"] == full
    assert full["ADEON4"]["automated_positive_with_mark"] == 7
    assert full["ADEON4"]["automated_positive"] == 389
    assert "P:0.78" in full["ADEON4"]["automation_header"]
    assert [q for q, p in full["ADEON3"]["mismatches_by_quarter"].items() if min(p.values()) >= 10] == ["1"]
    print("PASS: all 16 BLE cell margins, fin mismatch directions, and full-sheet support verified")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Audit ADEON sperm/fin worksheet-label disagreement on #2008 hours."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

SHEETS = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATES_SHA = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"
SEED = 20261223
BOOT = 10000


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def label(row, field):
    value = row.get(field, "").strip()
    if value == "":
        return None
    if value not in ("0", "1"):
        raise ValueError(f"non-binary {field}: {value!r}")
    return int(value)


def load_dates(path):
    if digest(path) != DATES_SHA:
        raise ValueError("dates.csv hash mismatch")
    dev, held = set(), set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["site"], dt.date.fromisoformat(row["date"]))
            if row["part"] == "dev":
                dev.add(key)
            elif row["part"] == "held":
                held.add(key)
    valid = set()
    for site, day in dev:
        if any(abs((day - hday).days) <= 2 for _, hday in held):
            continue
        valid.add((site, day))
    return valid


def load_rows(root, dates_path):
    allowed = load_dates(dates_path)
    for name, expected in SHEETS.items():
        if digest(root / name) != expected:
            raise ValueError(f"source hash mismatch: {name}")
    raw = []
    source_rows = 0
    for name in SHEETS:
        path = root / name
        deployment, site = name.split("_", 1)[0], name.split("_")[-1].split(".")[0]
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                source_rows += 1
                utc = dt.datetime.strptime(row["Time(UTC)"], "%Y-%m-%d %H:%M")
                day = utc.date()
                if (site, day) not in allowed:
                    continue
                key = (site, utc.replace(minute=0, second=0, microsecond=0))
                local = dt.datetime.strptime(row["Time(local centered on noon)"], "%Y-%m-%d %H:%M")
                hour = local.hour
                period = "day" if 6 <= hour <= 17 else "night"
                try:
                    v_sw = label(row, "ValidatedSpermWhale")
                    a_sw = label(row, "AutomatedSpermWhale" + next(k[len("AutomatedSpermWhale"):] for k in row if k.startswith("AutomatedSpermWhale")))
                    v_fin = label(row, "ValidatedFinWhale")
                    a_fin = label(row, "AutomatedFinWhale" + next(k[len("AutomatedFinWhale"):] for k in row if k.startswith("AutomatedFinWhale")))
                except (KeyError, StopIteration):
                    raise ValueError(f"required labels missing in {name}")
                raw.append({"key": key, "date": day.isoformat(), "site": site,
                            "deployment": deployment, "quarter": (utc.month - 1) // 3 + 1,
                            "period": period, "sw": None if v_sw is None or a_sw is None else int(v_sw != a_sw),
                            "fin": None if v_fin is None or a_fin is None else int(v_fin != a_fin),
                            "sw_missing": v_sw is None or a_sw is None,
                            "fin_missing": v_fin is None or a_fin is None,
                            "fin_automation": a_fin, "fin_mark": v_fin})
    counts = Counter(r["key"] for r in raw)
    dups = {k for k, n in counts.items() if n > 1}
    kept = [r for r in raw if r["key"] not in dups]
    return raw, kept, len(allowed), source_rows, len(dups)


def full_ble_fin_inventory(root):
    """Count printed labels only. Full-sheet rows do not enter the score."""
    inventory = {}
    for name in SHEETS:
        if not name.endswith("_BLE.csv"):
            continue
        deployment = name.split("_", 1)[0]
        quarters = defaultdict(Counter)
        counts = Counter()
        with (root / name).open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream)
            field = next(k for k in rows.fieldnames if k.startswith("AutomatedFinWhale"))
            for row in rows:
                automated = label(row, field)
                mark = label(row, "ValidatedFinWhale")
                if automated is None or mark is None:
                    continue
                counts["automated_positive"] += automated
                counts["automated_positive_with_mark"] += automated == 1 and mark == 1
                if automated != mark:
                    month = dt.datetime.strptime(row["Time(UTC)"], "%Y-%m-%d %H:%M").month
                    local_hour = dt.datetime.strptime(
                        row["Time(local centered on noon)"], "%Y-%m-%d %H:%M"
                    ).hour
                    quarter = str((month - 1) // 3 + 1)
                    period = "day" if 6 <= local_hour <= 17 else "night"
                    quarters[quarter][period] += 1
        inventory[deployment] = {
            **counts, "automation_header": field,
            "mismatches_by_quarter": {
                str(q): {p: quarters[str(q)][p] for p in ("day", "night")}
                for q in range(1, 5)
            },
        }
    return inventory


def stats(rows):
    if not rows:
        return None
    n = len(rows)
    ps = sum(r["sw"] for r in rows) / n
    pf = sum(r["fin"] for r in rows) / n
    joint = sum(r["sw"] and r["fin"] for r in rows) / n
    by = defaultdict(list)
    for r in rows:
        by[(r["deployment"], r["quarter"], r["period"])].append(r)
    exp_cond = sum(len(g) / n * (sum(x["sw"] for x in g) / len(g)) *
                   (sum(x["fin"] for x in g) / len(g)) for g in by.values())
    raw = joint - ps * pf
    cond = joint - exp_cond
    return raw, cond, raw - cond


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", type=Path, required=True)
    ap.add_argument("--dates", type=Path, required=True)
    ap.add_argument("--out-json", type=Path, required=True)
    args = ap.parse_args()
    raw, retained, n_dates, source_rows, n_dups = load_rows(args.inputs, args.dates)
    missing = Counter()
    paired = [r for r in retained if r["sw"] is not None and r["fin"] is not None and r["site"] == "BLE"]
    for r in retained:
        missing["sw_missing"] += r["sw_missing"]
        missing["fin_missing"] += r["fin_missing"]
    cells = []
    supported = []
    for dep in ("ADEON3", "ADEON4"):
        for q in range(1, 5):
            for period in ("day", "night"):
                g = [r for r in paired if r["deployment"] == dep and r["quarter"] == q and r["period"] == period]
                sw_e = sum(r["sw"] for r in g)
                fin_e = sum(r["fin"] for r in g)
                dates = len({r["date"] for r in g})
                ok = len(g) >= 10 and sw_e >= 10 and len(g)-sw_e >= 10 and fin_e >= 10 and len(g)-fin_e >= 10 and dates >= 5
                cells.append({"deployment": dep, "quarter": q, "period": period, "n": len(g),
                              "sw_mismatches": sw_e, "sw_agreements": len(g)-sw_e,
                              "fin_mismatches": fin_e, "fin_agreements": len(g)-fin_e,
                              "dates": dates, "supported": ok})
                if ok:
                    supported.append((dep, q, period))
    quarter_pairs = {dep: sum(1 for q in range(1,5) if (dep,q,"day") in supported and (dep,q,"night") in supported)
                     for dep in ("ADEON3", "ADEON4")}
    feasible = all(v >= 2 for v in quarter_pairs.values()) and len(supported) >= 8
    result = {"eligibility": {"date_groups": n_dates, "source_rows": source_rows,
                              "selected_rows_before_duplicate_removal": len(raw), "duplicate_keys_removed": n_dups,
                              "retained_rows": len(retained), "paired_ble_rows": len(paired),
                              "missing": dict(missing)},
              "support": {"cells": cells, "supported_cells": len(supported), "paired_quarters": quarter_pairs,
                          "estimable": feasible}}
    result["label_interpretation"] = (
        "Validated zero means no validated mark. Manual review coverage is unknown."
    )
    result["post_review_inventory"] = {
        "retained_ble_fin_no_mark": sum(r["fin_mark"] == 0 for r in paired),
        "retained_ble_fin_automated_positive_no_mark": sum(
            r["fin_automation"] == 1 and r["fin_mark"] == 0 for r in paired
        ),
        "retained_ble_fin_automated_zero_with_mark": sum(
            r["fin_automation"] == 0 and r["fin_mark"] == 1 for r in paired
        ),
        "sperm_mismatch_floor_cells": sum(cell["sw_mismatches"] >= 10 for cell in cells),
        "full_ble_fin": full_ble_fin_inventory(args.inputs),
    }
    if feasible:
        observed = stats(paired)
        by_date = defaultdict(list)
        for r in paired:
            by_date[r["date"]].append(r)
        rng = random.Random(SEED)
        draws = [[], [], []]
        dates = sorted(by_date)
        for _ in range(BOOT):
            sample = []
            for d in (rng.choice(dates) for _ in dates):
                sample.extend(by_date[d])
            s = stats(sample)
            for k in range(3):
                draws[k].append(s[k])
        ci = [[sorted(x)[int(.025*BOOT)], sorted(x)[int(.975*BOOT)]] for x in draws]
        result["metrics"] = {"D_raw": observed[0], "D_cond": observed[1], "A": observed[2],
                             "date_bootstrap_95pct": dict(zip(("D_raw", "D_cond", "A"), ci)),
                             "seed": SEED, "draws": BOOT}
        result["verdict"] = "suggested" if observed[0] >= .02 and observed[2] >= .02 and (ci[2][0] > 0 or ci[2][1] < 0) else "inconclusive_or_not_material"
    else:
        result["metrics"] = None
        result["verdict"] = "not_estimable_under_frozen_support"
    args.out_json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

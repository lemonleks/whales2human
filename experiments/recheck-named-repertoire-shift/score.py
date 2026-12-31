"""Decompose recorded unit profiles and compare equal-size samples by date."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re

PIN = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BAD_LABELS = {"", "0", "unk", "unknown", "na", "n/a", "nan", "zzz"}


def read_cells(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected catalogue digest")
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return screen(rows)


def integer(value):
    try:
        return int(value)
    except ValueError:
        return None


def date_value(value):
    try:
        return datetime.strptime(value.strip().replace("-", "/"), "%d/%m/%Y").date()
    except ValueError:
        return None


def intervals(row, size):
    active = []
    try:
        for i in range(1, 10):
            value = row[f"ICI{i}"].strip().lower()
            if i < size:
                gap = Decimal(value)
                if not gap.is_finite() or gap < Decimal("0.015"):
                    return None
                active.append(gap)
            elif value not in {"", "na", "nan"} and Decimal(value) != 0:
                return None
    except InvalidOperation:
        return None
    return tuple(active)


def screen(rows):
    flow = Counter()
    keys = Counter(integer(row["codaNUM2018"]) for row in rows)
    units = defaultdict(set)
    named = []
    for row in rows:
        key = integer(row["codaNUM2018"])
        day = date_value(row["Date"])
        unit = row["Unit"].strip()
        label = row["CodaType"].strip()
        caller = row["IDN"].strip()
        if key is None or not 1 <= key <= 4930 or keys[key] != 1:
            flow["key"] += 1
        elif day is None or not 2005 <= day.year <= 2012:
            flow["date"] += 1
        elif row["Clan"].strip() != "EC1":
            flow["clan"] += 1
        elif unit.lower() in BAD_LABELS or label.lower() in BAD_LABELS or "noise" in label.lower():
            flow["label"] += 1
        elif caller in {"0000", "9999"} or not re.fullmatch("[0-9]{4}", caller):
            flow["id"] += 1
        else:
            units[caller].add(unit)
            named.append((day, unit, caller, label, row))
    valid = []
    for day, unit, caller, label, row in named:
        size = integer(row["nClicks"])
        if len(units[caller]) != 1:
            flow["unit_conflict"] += 1
        elif size is None or not 3 <= size <= 10:
            flow["count"] += 1
        else:
            gaps = intervals(row, size)
            if gaps is None:
                flow["gaps"] += 1
            else:
                valid.append(((day, size, gaps), unit, caller, label))
    vectors = Counter(key for key, _, _, _ in valid)
    cells = defaultdict(Counter)
    for key, unit, caller, label in valid:
        if vectors[key] > 1:
            flow["duplicate"] += 1
        else:
            cells[unit, caller, key[0]][label] += 1
    for key in list(cells):
        if cells[key].total() < 3:
            flow["small_cell"] += cells.pop(key).total()
    flow["retained"] = sum(counts.total() for counts in cells.values())
    if flow.total() != len(rows):
        raise ArithmeticError("Screen does not account for all rows")
    return dict(cells), dict(flow)


def mean(values):
    values = list(values)
    return sum(values, F(0)) / len(values) if values else None


def year_profile(cells, callers):
    days = defaultdict(dict)
    for (caller, day), counts in cells.items():
        if caller in callers:
            days[day][caller] = counts
    joint = defaultdict(Counter)
    for on_day in days.values():
        denominator = len(days) * sum(counts.total() for counts in on_day.values())
        for caller, counts in on_day.items():
            for label, number in counts.items():
                joint[caller][label] += F(number, denominator)
    shares = {i: row.total() for i, row in joint.items()}
    profiles = {i: {label: value / shares[i] for label, value in row.items()}
                for i, row in joint.items()}
    pooled = Counter()
    for row in joint.values():
        pooled.update(row)
    return pooled, shares, profiles


def mix(shares, profiles, labels):
    return {t: sum(shares[i] * profiles[i].get(t, 0) for i in shares) for t in labels}


def decompose(early, late, returning):
    full_e, _, _ = year_profile(early, {i for i, _ in early})
    full_l, _, _ = year_profile(late, {i for i, _ in late})
    ret_e, w_e, p_e = year_profile(early, returning)
    ret_l, w_l, p_l = year_profile(late, returning)
    labels = sorted(full_e.keys() | full_l.keys())
    old_mix = mix(w_l, p_e, labels)
    share, within, coverage, shift, ret_shift = ({} for _ in range(5))
    for t in labels:
        share[t] = sum((w_l[i] - w_e[i]) * (p_l[i].get(t, 0) + p_e[i].get(t, 0)) / 2
                       for i in returning)
        within[t] = sum((w_l[i] + w_e[i]) * (p_l[i].get(t, 0) - p_e[i].get(t, 0)) / 2
                        for i in returning)
        ret_shift[t] = ret_l[t] - ret_e[t]
        shift[t] = full_l[t] - full_e[t]
        coverage[t] = shift[t] - ret_shift[t]
        if share[t] + within[t] != ret_shift[t]:
            raise ArithmeticError("Returner components do not close")

    def align(vector, axis):
        return sum((axis[t] > 0) * vector[t] - (axis[t] < 0) * vector[t]
                   for t in labels) / 2

    a_w, a_p, a_r = (align(vector, shift) for vector in (share, within, coverage))
    return {
        "wish": a_p - a_w - a_r,
        "share": a_w, "within": a_p, "coverage": a_r,
        "full_tv": sum(map(abs, shift.values())) / 2,
        "returner_tv": sum(map(abs, ret_shift.values())) / 2,
        "returner_within": align(within, ret_shift),
        "returner_share": align(share, ret_shift),
        "composition_error": sum(abs(ret_l[t] - old_mix[t]) for t in labels) / 2,
    }


def sampled_distance(a, b):
    def variance(counts, profile):
        n = counts.total()
        return F(n - 3, 3 * (n - 1)) * (1 - sum(x*x for x in profile.values()))

    p = defaultdict(F, {t: F(n, a.total()) for t, n in a.items()})
    q = defaultdict(F, {t: F(n, b.total()) for t, n in b.items()})
    raw = sum((p.get(t, 0) - q.get(t, 0))**2 for t in p.keys() | q.keys())
    return raw + variance(a, p) + variance(b, q)


def sampling(early, late, caller):
    e = [counts for (i, _), counts in early.items() if i == caller]
    l = [counts for (i, _), counts in late.items() if i == caller]
    same = [mean(sampled_distance(a, b) for a, b in combinations(side, 2))
            for side in (e, l) if len(side) >= 2]
    if not same:
        return None
    cross = mean(sampled_distance(a, b) for a, b in product(e, l))
    baseline = mean(same)
    return {"cross": cross, "baseline": baseline, "gain": cross - baseline,
            "both": len(same) == 2}


def compare(cells):
    annual = defaultdict(lambda: defaultdict(dict))
    for (unit, caller, day), counts in cells.items():
        annual[unit][day.year][caller, day] = counts
    cases, missing = [], []
    for unit, years in sorted(annual.items()):
        for e, l in combinations(sorted(years), 2):
            if l - e < 2:
                continue
            early, late = years[e], years[l]
            ids_e, ids_l = {i for i, _ in early}, {i for i, _ in late}
            returning = ids_e & ids_l
            metadata = {"unit": unit, "early": e, "late": l, "returners": sorted(returning),
                        "early_only": sorted(ids_e - ids_l), "late_only": sorted(ids_l - ids_e)}
            if len(returning) < 2:
                missing.append(metadata)
                continue
            samples = {i: sampling(early, late, i) for i in sorted(returning)}
            cases.append(metadata | decompose(early, late, returning) | {"sampling": samples})
    return cases, missing


def unit_mean(records):
    by_unit = defaultdict(list)
    for unit, value in records:
        if value is not None:
            by_unit[unit].append(value)
    return mean(mean(values) for values in by_unit.values())


def summarize(cases, stricter=False):
    sampling_metrics = {}
    for key in ("cross", "baseline", "gain"):
        sampling_metrics[key] = unit_mean(
            (case["unit"], mean(sample[key] for sample in case["sampling"].values()
                               if sample is not None and (not stricter or sample["both"])))
            for case in cases)
    return sampling_metrics


def synthetic():
    d1 = datetime(2005, 1, 1).date()
    d2 = datetime(2007, 1, 1).date()
    early = {("1", d1): Counter(a=3), ("2", d1): Counter(b=3)}
    share_late = {("1", d2): Counter(a=9), ("2", d2): Counter(b=3)}
    switch_late = {("1", d2): Counter(b=3), ("2", d2): Counter(b=3)}
    returning = {"1", "2"}
    assert decompose(early, share_late, returning)["wish"] == F(-1, 4)
    assert decompose(early, switch_late, returning)["wish"] == F(1, 2)
    assert decompose(early, early, returning)["wish"] == 0
    assert sampled_distance(Counter(a=2, b=2), Counter(b=3)) == F(5, 9)
    row = {"Date": "01/01/2005", "Unit": "F", "Clan": "EC1", "CodaType": "a",
           "nClicks": "3", "ICI1": "0.1", "ICI2": "0.2"}
    row.update({f"ICI{i}": "" for i in range(3, 10)})
    _, drops = screen([row | {"codaNUM2018": str(i), "IDN": f"{i:04d}"} for i in (1, 2)])
    assert drops["duplicate"] == 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        synthetic()
        print("SYNTHETIC PASS")
        return
    cells, flow = read_cells(args.catalogue)
    cases, missing = compare(cells)
    metrics = {key: unit_mean((case["unit"], case[key]) for case in cases)
               for key in ("wish", "share", "within", "coverage", "full_tv", "returner_tv",
                           "returner_within", "returner_share", "composition_error")}
    samples = summarize(cases)
    omissions = {}
    for axis, index in (("unit", 0), ("caller", 1), ("date", 2)):
        for value in sorted({key[index] for key in cells}):
            reduced, _ = compare({key: c for key, c in cells.items() if key[index] != value})
            omissions[f"{axis}:{value}"] = {
                "pairs": len(reduced),
                "wish": unit_mean((case["unit"], case["wish"]) for case in reduced),
                "sample_gain": summarize(reduced)["gain"],
            }
    all_samples = [(case["unit"], i, s) for case in cases for i, s in case["sampling"].items()
                   if s is not None]
    units = {case["unit"] for case in cases}
    sample_ids = {i for _, i, _ in all_samples}
    sample_units = {u for u, _, _ in all_samples}
    supported = len(units) >= 2 and len(cases) >= 6 and len(sample_ids) >= 4 and len(sample_units) >= 2
    complete = [r for r in omissions.values() if r["wish"] is not None and r["sample_gain"] is not None]
    robust = all(r["wish"] > 0 and r["sample_gain"] > 0 for r in complete)
    verdict = "coverage_gap"
    if supported:
        verdict = "within_caller_pass" if robust and metrics["wish"] > 0 and samples["gain"] > 0 else "direction_not_supported"
    summary = {
        "flow": flow, "cells": len(cells), "dates": len({key[2] for key in cells}),
        "pairs": len(cases), "missing_pairs": len(missing), "units": sorted(units),
        "samples_n": len(all_samples), "sample_ids": len(sample_ids), "sample_units": sorted(sample_units),
        "sample_both": sum(s["both"] for _, _, s in all_samples),
        "pair_nonpositive": sum(c["wish"] <= 0 for c in cases),
        "sample_nonpositive": sum(s["gain"] <= 0 for _, _, s in all_samples),
        "metrics": metrics, "sampling": samples, "sampling_both": summarize(cases, stricter=True),
        "omissions_undefined": len(omissions) - len(complete), "omissions_n": len(omissions),
        "verdict": verdict,
    }
    case_reports = [{k: v for k, v in case.items() if k not in {"early_only", "late_only", "returners", "sampling"}}
                    | {"early_only_n": len(case["early_only"]), "late_only_n": len(case["late_only"]),
                       "returners_n": len(case["returners"]),
                       "sample_gain": mean(s["gain"] for s in case["sampling"].values() if s is not None)}
                    for case in cases]
    print(json.dumps(summary | {"pair_metrics": case_reports}, default=float, sort_keys=True, indent=2))
    if args.cases:
        audit = {"summary": summary, "cases": cases, "missing_pairs": missing, "omissions": omissions,
                 "coverage": [{"unit": u, "id": i, "date": str(d), "marks": c.total()}
                              for (u, i, d), c in sorted(cells.items())]}
        args.cases.write_text(json.dumps(audit, default=str, sort_keys=True, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

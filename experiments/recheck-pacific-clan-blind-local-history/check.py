"""Independently reconstruct the target roster and per-date probability losses."""
import csv
from datetime import datetime
import hashlib
import json
from math import fsum, isclose, log
from pathlib import Path
from random import Random
from statistics import quantiles
import subprocess
import sys

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
COLUMNS = ("date", "year", "nclicks", "loc", "clan_name", "grpvar", "coda_number", "coda_type")


def read_source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Input digest does not match S02 v2")
    exclusions = {}
    kept = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        indices = [header.index(column) for column in COLUMNS]
        for line in reader:
            values = [line[i].strip() for i in indices]
            day, year, clicks, place, clan, group, number, kind = [
                value if value != "#N/A" else "" for value in values
            ]
            reason = None
            try:
                parsed = datetime.strptime(day, "%Y-%m-%d")
                saved_year = int(year)
                if parsed.date().isoformat() != day:
                    raise ValueError
            except ValueError:
                reason = "invalid_date_or_year"
            if reason is None and parsed.year != saved_year:
                reason = "year_conflict"
            if reason is None:
                try:
                    if int(clicks) not in range(3, 11):
                        raise ValueError
                except ValueError:
                    reason = "outside_click_scope"
            if reason is None and not (place and kind and group and number):
                reason = "missing_required_field"
            key = day, group, number
            if reason is None and key in kept:
                reason = "repeated_key"
            if reason is None:
                kept[key] = day, place, clan, kind
            else:
                exclusions[reason] = exclusions.get(reason, 0) + 1
    return list(kept.values()), exclusions


def add_row(table, key, form):
    table.setdefault(key, []).append(form)


def recount(path):
    rows, excluded = read_source(path)
    groups, locality = {}, {}
    for day, place, clan, kind in rows:
        if clan:
            add_row(groups, (day, place, clan), kind)
        add_row(locality, (day, place), kind)
    candidates = {key: forms for key, forms in groups.items() if len(forms) >= 20}
    abstained, dates = [], {}
    eligible_local_dates = {key for key, forms in locality.items() if len(forms) >= 20}
    area_opportunities = []
    for (day, area, clan), targets in sorted(candidates.items()):
        year = day[:4]
        local_other, area_only, clan_elsewhere = {}, {}, {}
        for (donor_day, place, label), forms in candidates.items():
            if donor_day[:4] >= year:
                continue
            if place == area and label != clan:
                local_other.setdefault(donor_day, []).extend(forms)
            if place != area and label == clan:
                clan_elsewhere.setdefault(donor_day, []).extend(forms)
        for (donor_day, place), forms in locality.items():
            if place == area and donor_day[:4] < year and len(forms) >= 20:
                area_only[donor_day] = forms
        arm_profiles = [local_other, area_only, clan_elsewhere]
        support = [{int(d[:4]) for d in profile} for profile in arm_profiles]
        year_keys = sorted(support[0] & support[1] & support[2])
        if not year_keys:
            abstained.append([day, area, clan, len(targets), [sorted(pool) for pool in support]])
            continue
        area_opportunities.append((area, year, set(year_keys)))
        vocab = {kind for donor_day, _, _, kind in rows if donor_day[:4] < year}
        expected = []
        donor_sizes = {y: [] for y in year_keys}
        for profile in arm_profiles:
            weights = {}
            for donor_year in year_keys:
                forms_by_date = [forms for d, forms in profile.items() if int(d[:4]) == donor_year]
                donor_sizes[donor_year].append(len(forms_by_date))
                for forms in forms_by_date:
                    weight = 1 / (len(year_keys) * len(forms_by_date) * len(forms))
                    for kind in forms:
                        weights[kind] = weights.get(kind, 0.0) + weight
            background = 1 / (len(vocab) + 1)
            expected.append(-fsum(log((20 * weights.get(kind, 0) + background) / 21)
                                  for kind in targets) / len(targets))
        if day in dates and dates[day]["area"] != area:
            raise ValueError("Ambiguous target calendar date")
        date_row = dates.setdefault(day, {"area": area, "calls": 0, "cells": []})
        date_row["calls"] += len(targets)
        date_row["cells"].append({
            "area": area, "clan": clan, "calls": len(targets), "losses": expected,
            "unseen_calls": sum(kind not in vocab for kind in targets),
            "donors": [[y, *donor_sizes[y]] for y in year_keys],
        })
    for row in dates.values():
        row["losses"] = [
            fsum(column) / len(row["cells"]) for column in zip(*(c["losses"] for c in row["cells"]))
        ]
    blocks = {}
    differences = {}
    for day, row in dates.items():
        blocks.setdefault((row["area"], day[:4]), []).append(day)
        old, local, oracle = row["losses"]
        differences[day] = local - oracle, old - oracle, old - local

    def averages(days, vectors):
        return [fsum(col) / len(days) for col in zip(*(vectors[d] for d in days))]

    rng = Random(20261230)
    ordered = sorted(blocks)
    draws = []
    for _ in range(10_000):
        date_sample = [d for _ in ordered for d in blocks[ordered[rng.randrange(len(ordered))]]]
        draws.append(averages(date_sample, differences))
    intervals = []
    for col in zip(*draws):
        cut = quantiles(col, n=40, method="inclusive")
        intervals.append([cut[0], cut[-1]])

    areas = {area for area, _ in blocks}
    omit_blocks = {
        "/".join(block): averages([d for d in dates if d not in blocks[block]], differences)[0]
        for block in blocks
    }
    omit_areas = {
        area: averages([d for d, row in dates.items() if row["area"] != area], differences)[0]
        for area in areas
    }
    if intervals[0][0] > .05 and all(d > .05 for d in omit_areas.values()):
        verdict = "ORACLE_ADVANTAGE_PERSISTS"
    elif intervals[0][1] <= .05 and all(d <= .05 for d in omit_areas.values()):
        verdict = "AREA_ALONE_COMPETITIVE"
    else:
        verdict = "UNRESOLVED"
    unlabelled = [(day, place) for day, place, clan, _ in rows if not clan]
    eligible = [(day, place) for day, place in unlabelled if (day, place) in eligible_local_dates]
    row_uses = [0] * len(eligible)
    targets_using_rows = 0
    for area, target_year, donor_years in area_opportunities:
        used_any = False
        for i, (day, place) in enumerate(eligible):
            if place == area and day[:4] < target_year and int(day[:4]) in donor_years:
                row_uses[i] += 1
                used_any = True
        targets_using_rows += used_any
    return {
        "unlabeled_donors": {
            "base_rows": len(unlabelled),
            "date_screen_rows": len(eligible),
            "matched_donor_rows": sum(n > 0 for n in row_uses),
            "matched_donor_date_areas": len({row for row, n in zip(eligible, row_uses) if n}),
            "target_cells_using_rows": targets_using_rows,
            "row_target_uses": sum(row_uses),
        },
        "counts": {
            "retained_rows": len(rows), "unknown_clan_rows": sum(not clan for _, _, clan, _ in rows),
            "small_known_cells": len(groups) - len(candidates), "candidate_cells": len(candidates),
            "target_cells": sum(len(row["cells"]) for row in dates.values()), "target_dates": len(dates),
            "areas": len(areas), "area_years": len(blocks),
            "target_calls": sum(row["calls"] for row in dates.values()),
        },
        "exclusions": excluded, "abstained": abstained, "dates": dates,
        "mean_losses": averages(list(dates), {d: row["losses"] for d, row in dates.items()}),
        "deltas": averages(list(dates), differences), "intervals": intervals,
        "omit_blocks": omit_blocks, "omit_areas": omit_areas, "verdict": verdict,
        "exclusion_accounts_for_gap": verdict == "AREA_ALONE_COMPETITIVE"
        and intervals[1][0] > .05 and intervals[2][0] > 0,
    }


def compare(expected, actual, key="report"):
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise AssertionError((key, expected.keys(), actual.keys()))
        return max((compare(v, actual[k], f"{key}.{k}") for k, v in expected.items()), default=0.0)
    if isinstance(expected, list):
        if len(expected) != len(actual):
            raise AssertionError((key, len(expected), len(actual)))
        return max((compare(x, y, f"{key}[{i}]") for i, (x, y) in enumerate(zip(expected, actual))), default=0.0)
    if isinstance(expected, float) and isclose(expected, actual, abs_tol=1e-10, rel_tol=0):
        return abs(expected - actual)
    if expected != actual:
        raise AssertionError((key, expected, actual))
    return 0.0


if __name__ == "__main__":
    path = Path(sys.argv[1])
    checked = recount(path)
    program = Path(__file__).with_name("score.py")
    scored = json.loads(subprocess.check_output([sys.executable, "-I", str(program), str(path), "--json"]))
    error = compare(checked, scored)
    print(f"Independent check passed on {checked['counts']['target_dates']} target dates")
    print(f"Roster, donor-year support, scores, bootstrap and omissions match within 1e-10 (max {error:.3g})")
    audit = checked["unlabeled_donors"]
    print(f"Unlabeled row recount matched: {audit['base_rows']} retained, "
          f"{audit['date_screen_rows']} date-eligible, {audit['matched_donor_rows']} used")

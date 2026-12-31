"""Frozen date-cell comparison for S02. Raw rows and cell audits stay private."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
import random
from statistics import fmean


DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "#N/A", "NAN", "UNK"}
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
GAPS = [f"ICI{i}" for i in range(1, 31)]


def parse_date(row):
    try:
        day = date.fromisoformat(row["date"])
        if day.isoformat() == row["date"] and day.year == int(row["year"]):
            return day
    except ValueError:
        pass
    return None


def gap_vector(row, count):
    try:
        gaps = tuple(Fraction(row[key]) for key in GAPS[:count - 1])
        trailing = [Fraction(row[key]) for key in GAPS[count - 1:]
                    if row[key].upper() not in MISSING]
    except (ValueError, ZeroDivisionError):
        return None
    if all(gap > 0 for gap in gaps) and not any(trailing):
        return gaps
    return None


def is_coarse(day, gaps):
    if not date(1992, 6, 1) <= day <= date(1993, 4, 30):
        return False
    ms = [gap * 1000 for gap in gaps]
    return all(abs(value - 5 * round(value / 5)) < Fraction(51, 1000) for value in ms)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S02 v2 checksum mismatch")
    counts = Counter()
    groups_by_year, dates_by_year = defaultdict(set), defaultdict(set)
    records = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, raw in enumerate(csv.DictReader(source), 2):
            row = {key: value.strip() for key, value in raw.items()}
            counts["input"] += 1
            day = parse_date(row)
            if day is None:
                counts["date"] += 1
                continue
            area, clan, group, label = (row[key] for key in ("loc", "clan_name", "grpvar", "coda_type"))
            dates_by_year[day.year].add(day)
            if group.upper() not in MISSING:
                groups_by_year[day.year].add(group)
            if clan not in CLANS or any(value.upper() in MISSING for value in (area, group, label)):
                counts["labels"] += 1
                continue
            try:
                click_count = int(row["nclicks"])
            except ValueError:
                click_count = 0
            if not 5 <= click_count <= 10:
                counts["click_count"] += 1
                continue
            gaps = gap_vector(row, click_count)
            if gaps is None:
                counts["gaps"] += 1
                continue
            if is_coarse(day, gaps):
                counts["coarse"] += 1
                continue
            records.append(((day, area, clan, (click_count, label)), group, gaps, line))
    return records, counts, groups_by_year, dates_by_year


def edge_pairs(rows):
    return [(gaps[0] / gaps[1], gaps[-1] / gaps[-2]) for _, gaps, _ in rows]


def edge_tau(rows):
    concordant = discordant = tie_x = tie_y = double = 0
    for (a, b), (c, d) in combinations(edge_pairs(rows), 2):
        x = (a > c) - (a < c)
        y = (b > d) - (b < d)
        if not x and not y:
            double += 1
        elif not x:
            tie_x += 1
        elif not y:
            tie_y += 1
        elif x == y:
            concordant += 1
        else:
            discordant += 1
    total = concordant + discordant
    product = (total + tie_x) * (total + tie_y)
    tau = (concordant - discordant) / sqrt(product) if product else None
    return tau, (concordant, discordant, tie_x, tie_y, double)


def pack(records, retain_repeats):
    rows_by_cell = defaultdict(list)
    seen = set()
    repeats = 0
    for key, group, gaps, line in records:
        signature = (key[0], gaps)
        if signature in seen and not retain_repeats:
            repeats += 1
            continue
        seen.add(signature)
        rows_by_cell[key].append((group, gaps, line))
    return rows_by_cell, repeats


def season(day):
    return date(2000, day.month, day.day).toordinal()


def select_donors(target, candidates, groups, dates, cell_groups):
    day, area, _, _ = target
    blocked = {near for when in dates[day.year]
               for near in (when - timedelta(days=1), when + timedelta(days=1))
               if near.year != day.year}
    local, outside = defaultdict(list), defaultdict(list)
    for key in candidates:
        when, place, _, _ = key
        if when.year == day.year or when in blocked or cell_groups[key] & groups[day.year]:
            continue
        (local if place == area else outside)[when.year].append(key)

    def distance(key):
        return abs(season(key[0]) - season(day)), key[0], key[1]

    return [(min(local[year], key=distance), min(outside[year], key=distance))
            for year in sorted(local.keys() & outside.keys())]


def fit(records, groups, dates, retain=False):
    by_cell, repeats = pack(records, retain)
    qualified, diagnostics, cell_groups = {}, {}, {}
    matching = defaultdict(list)
    for key, rows in sorted(by_cell.items()):
        if len(rows) < 6:
            diagnostics[key] = {"n": len(rows), "status": "small"}
            continue
        tau, ties = edge_tau(rows)
        diagnostics[key] = {"n": len(rows), "status": "constant" if tau is None else "eligible",
                            "tau": tau, "pairs": ties}
        if tau is None:
            continue
        qualified[key] = tau
        cell_groups[key] = {group for group, _, _ in rows}
        matching[key[2:]].append(key)
    scored = {}
    for target, tau in qualified.items():
        donors = select_donors(target, matching[target[2:]], groups, dates, cell_groups)
        if not donors:
            diagnostics[target]["status"] = "no_donors"
            continue
        local = fmean(qualified[a] for a, _ in donors)
        outside = fmean(qualified[b] for _, b in donors)
        scored[target] = (abs(tau - local), abs(tau - outside), abs(tau))
        diagnostics[target].update(status="scored", forecasts=(local, outside, 0),
                                   errors=scored[target], donors=donors)
    return scored, diagnostics, repeats


def date_losses(scored):
    days = defaultdict(list)
    for target, losses in scored.items():
        days[target[0]].append(losses)
    return {day: tuple(map(fmean, zip(*losses))) for day, losses in sorted(days.items())}


def differences(losses):
    local, outside, zero = losses
    return zero - local, zero - outside, local - outside


def assess(scored):
    days = date_losses(scored)
    years, areas, clans = sorted({day.year for day in days}), {key[1] for key in scored}, {key[2] for key in scored}
    support = len(scored) >= 20 and len(days) >= 10 and len(years) >= 4 and len(areas) >= 2
    summary = {"cells": len(scored), "dates": len(days), "years": len(years),
               "areas": len(areas), "clans": len(clans), "support": support, "verdict": "unresolved"}
    if not days:
        return summary
    values = tuple(map(fmean, zip(*days.values())))
    effects = differences(values)
    by_year = {year: [loss for day, loss in days.items() if day.year == year] for year in years}
    bootstrap = random.Random(65996)
    draws = [[], [], []]
    for _ in range(5000):
        losses = [value for _ in years for value in by_year[bootstrap.choice(years)]]
        for run, effect in zip(draws, differences(tuple(map(fmean, zip(*losses))))):
            run.append(effect)
    intervals = [(low[124], low[4874]) for low in (sorted(run) for run in draws)]
    summary.update(mae=values, effects=effects, intervals=intervals)
    if support and effects[1] >= .025 and intervals[1][0] > 0 and intervals[2][0] > -.025:
        summary["verdict"] = "transfer"
    if support and effects[0] >= .025 and -effects[2] >= .025 and intervals[0][0] > 0 and intervals[2][1] < 0:
        summary["verdict"] = "local"
    return summary


def analyze(path):
    records, counts, groups, dates = load(path)
    output, audits = {"input_counts": dict(counts)}, {}
    for mode in ("deduplicated", "retain_repeats"):
        scored, diagnostics, repeats = fit(records, groups, dates, retain=mode == "retain_repeats")
        scenarios = {"full": assess(scored)}
        if scored:
            cells_by_day = Counter(key[0] for key in scored)
            busiest = min(cells_by_day, key=lambda day: (-cells_by_day[day], day))
            scenarios["omit_busiest"] = assess({key: loss for key, loss in scored.items() if key[0] != busiest})
            scenarios["omit_busiest"]["omitted_cells"] = cells_by_day[busiest]
            if any(key[1] == "GAL" for key in scored):
                scenarios["omit_gal"] = assess({key: loss for key, loss in scored.items() if key[1] != "GAL"})
        matched_years = [len(value["donors"]) for value in diagnostics.values() if value["status"] == "scored"]
        output[mode] = {"retained_rows": len(records) - repeats, "exact_repeats_removed": repeats,
                        "cell_status": dict(Counter(d["status"] for d in diagnostics.values())),
                        "pairs_across_scored_cells": sum(matched_years), "scenarios": scenarios}
        audits[mode] = diagnostics
    verdicts = {case["verdict"] for mode in audits for case in output[mode]["scenarios"].values()}
    output["verdict"] = verdicts.pop() if len(verdicts) == 1 else "unresolved"
    return output, audits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    output, audits = analyze(args.input)
    if args.audit:
        private = {mode: [{"cell": key, **value} for key, value in cells.items()]
                   for mode, cells in audits.items()}
        args.audit.write_text(json.dumps(private, default=str, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

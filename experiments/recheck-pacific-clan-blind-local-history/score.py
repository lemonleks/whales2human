"""Compare three form forecasts on shared earlier donor years."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
ARMS = ("local_other", "area_alone", "oracle_clan")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Wrong S02 release")
    cells = defaultdict(Counter)
    areas = defaultdict(Counter)
    years = defaultdict(set)
    exclusions = Counter()
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for raw in csv.DictReader(source):
            row = {key: "" if val.strip() == "#N/A" else val.strip() for key, val in raw.items()}
            try:
                day = date.fromisoformat(row["date"])
                if day.isoformat() != row["date"]:
                    raise ValueError
                matches_year = day.year == int(row["year"])
            except ValueError:
                exclusions["invalid_date_or_year"] += 1
                continue
            if not matches_year:
                exclusions["year_conflict"] += 1
                continue
            try:
                if not 3 <= int(row["nclicks"]) <= 10:
                    raise ValueError
            except ValueError:
                exclusions["outside_click_scope"] += 1
                continue
            area, form = row["loc"], row["coda_type"]
            if not all((area, form, row["grpvar"], row["coda_number"])):
                exclusions["missing_required_field"] += 1
                continue
            key = day, row["grpvar"], row["coda_number"]
            if key in seen:
                exclusions["repeated_key"] += 1
                continue
            seen.add(key)
            years[day.year].add(form)
            areas[day, area][form] += 1
            cells[day, area, row["clan_name"]][form] += 1
    return cells, areas, years, exclusions


def donors(day, area, clan, candidates, local_dates):
    earlier = {
        "local_other": defaultdict(lambda: defaultdict(Counter)),
        "area_alone": defaultdict(dict),
        "oracle_clan": defaultdict(lambda: defaultdict(Counter)),
    }
    for (old, place), forms in local_dates.items():
        if old.year < day.year and place == area:
            earlier["area_alone"][old.year][old] = forms
    for (old, place, label), forms in candidates.items():
        if old.year >= day.year:
            continue
        if place == area and label != clan:
            earlier["local_other"][old.year][old].update(forms)
        if place != area and label == clan:
            earlier["oracle_clan"][old.year][old].update(forms)
    return earlier


def loss(target, history, years, vocabulary):
    smoothing = 1 / (len(vocabulary) + 1)
    sample_sizes = {day: sum(counts.values()) for year in years for day, counts in history[year].items()}
    total = 0.0
    for form, count in sorted(target.items()):
        probability = mean(
            mean((20 * forms[form] / sample_sizes[day] + smoothing) / 21
                 for day, forms in history[year].items())
            for year in years
        )
        total -= count * math.log(probability)
    return total / sum(target.values())


def contrast(losses):
    old, local, oracle = losses
    return local - oracle, old - oracle, old - local


def summarize(dates):
    blocks = defaultdict(list)
    for day, row in dates.items():
        blocks[row["area"], day[:4]].append(contrast(row["losses"]))
    areas = sorted({area for area, _ in blocks})
    sorted_blocks = sorted(blocks)
    differences = [row for block in sorted_blocks for row in blocks[block]]
    observed = [mean(column) for column in zip(*differences)]
    rng = random.Random(20261230)
    bootstrap = [[] for _ in observed]
    block_totals = [
        (len(blocks[block]), tuple(map(sum, zip(*blocks[block]))))
        for block in sorted_blocks
    ]
    for _ in range(10_000):
        draw = [rng.choice(block_totals) for _ in sorted_blocks]
        n_dates = sum(size for size, _ in draw)
        for index, column in enumerate(zip(*(totals for _, totals in draw))):
            bootstrap[index].append(sum(column) / n_dates)

    intervals = []
    for column in bootstrap:
        column.sort()
        pair = []
        for p in (0.025, 0.975):
            position = p * (len(column) - 1)
            lo = math.floor(position)
            fraction = position - lo
            pair.append(column[lo] + fraction * (column[lo + 1] - column[lo]))
        intervals.append(pair)

    omit_blocks = {
        "/".join(block): mean(row[0] for key in sorted_blocks if key != block for row in blocks[key])
        for block in sorted_blocks
    }
    omit_areas = {
        area: mean(row[0] for key in sorted_blocks if key[0] != area for row in blocks[key])
        for area in areas
    }
    primary_low, primary_high = intervals[0]
    if primary_low > .05 and min(omit_areas.values()) > .05:
        verdict = "ORACLE_ADVANTAGE_PERSISTS"
    elif primary_high <= .05 and max(omit_areas.values()) <= .05:
        verdict = "AREA_ALONE_COMPETITIVE"
    else:
        verdict = "UNRESOLVED"
    return {
        "mean_losses": list(map(mean, zip(*(row["losses"] for row in dates.values())))),
        "deltas": observed, "intervals": intervals, "omit_blocks": omit_blocks, "omit_areas": omit_areas,
        "verdict": verdict,
        "exclusion_accounts_for_gap": verdict == "AREA_ALONE_COMPETITIVE"
        and intervals[1][0] > .05 and intervals[2][0] > 0,
    }


def evaluate(path):
    all_cells, areas, year_forms, exclusions = load(path)
    cells = {key: counts for key, counts in all_cells.items() if key[2] and sum(counts.values()) >= 20}
    local_dates = {key: counts for key, counts in areas.items() if sum(counts.values()) >= 20}
    vocabulary = {
        year: set().union(*(forms for old, forms in year_forms.items() if old < year))
        for year in year_forms
    }
    scheduled = []
    abstained = []
    date_areas = defaultdict(set)
    for (day, area, clan), target in sorted(cells.items()):
        history = donors(day, area, clan, cells, local_dates)
        shared = sorted(set.intersection(*(set(history[arm]) for arm in ARMS)))
        if not shared:
            abstained.append([day.isoformat(), area, clan, sum(target.values()),
                              [[y for y in sorted(history[arm])] for arm in ARMS]])
            continue
        scheduled.append((day, area, clan, target, history, shared))
        date_areas[day].add(area)
    if any(len(places) > 1 for places in date_areas.values()):
        raise ValueError("Ambiguous area-year clustering: target date spans multiple areas")
    blocks = {(area, day.year) for day, area, *_ in scheduled}
    if len(date_areas) < 10 or len({area for area, _ in blocks}) < 3 or len(blocks) < 6:
        raise ValueError("Inadequate support before scoring")
    unlabeled_by_date = {
        (day, area): sum(counts.values())
        for (day, area, clan), counts in all_cells.items() if not clan
    }
    active_unlabeled_dates = set()
    unlabeled_forecasts = 0
    unlabeled_uses = 0
    records = defaultdict(list)
    for day, area, clan, target, history, shared in scheduled:
        matched_dates = {
            (old, area) for year in shared for old in history["area_alone"][year]
            if (old, area) in unlabeled_by_date
        }
        active_unlabeled_dates.update(matched_dates)
        unlabeled_forecasts += bool(matched_dates)
        unlabeled_uses += sum(unlabeled_by_date[key] for key in matched_dates)
        records[day.isoformat()].append({
            "area": area, "clan": clan, "calls": sum(target.values()),
            "unseen_calls": sum(count for form, count in target.items() if form not in vocabulary[day.year]),
            "donors": [[year, *(len(history[arm][year]) for arm in ARMS)] for year in shared],
            "losses": [loss(target, history[arm], shared, vocabulary[day.year]) for arm in ARMS],
        })
    dates = {
        day: {"area": rows[0]["area"], "calls": sum(row["calls"] for row in rows),
              "losses": [mean(column) for column in zip(*(row["losses"] for row in rows))], "cells": rows}
        for day, rows in records.items()
    }
    return {
        "counts": {"retained_rows": sum(sum(c.values()) for c in areas.values()),
                   "unknown_clan_rows": sum(sum(c.values()) for key, c in all_cells.items() if not key[2]),
                   "small_known_cells": sum(bool(key[2]) and sum(c.values()) < 20 for key, c in all_cells.items()),
                   "candidate_cells": len(cells), "target_cells": len(scheduled), "target_dates": len(dates),
                   "areas": len({area for area, _ in blocks}), "area_years": len(blocks),
                   "target_calls": sum(row["calls"] for row in dates.values())},
        "unlabeled_donors": {
            "base_rows": sum(unlabeled_by_date.values()),
            "date_screen_rows": sum(n for key, n in unlabeled_by_date.items() if key in local_dates),
            "matched_donor_rows": sum(unlabeled_by_date[key] for key in active_unlabeled_dates),
            "matched_donor_date_areas": len(active_unlabeled_dates),
            "target_cells_using_rows": unlabeled_forecasts,
            "row_target_uses": unlabeled_uses,
        },
        "exclusions": dict(exclusions), "abstained": abstained, "dates": dates,
        **summarize(dates),
    }


def render(report):
    print("S02 Pacific form forecasts, shared earlier donor years")
    for key, value in report["counts"].items():
        print(f"{key}: {value}")
    for key, value in sorted(report["exclusions"].items()):
        print(f"excluded {key}: {value}")
    for key, value in report["unlabeled_donors"].items():
        print(f"unlabeled {key}: {value}")
    for arm, value in zip(ARMS, report["mean_losses"]):
        print(f"{arm} mean loss: {value:.6f}")
    contrasts = ("area minus oracle", "other clans minus oracle", "other clans minus area")
    for label, delta, (low, high) in zip(contrasts, report["deltas"], report["intervals"]):
        print(f"{label}: {delta:+.6f} [{low:+.6f}, {high:+.6f}]")
    print(f'verdict: {report["verdict"]}')
    print(f'exclusion accounts for gap: {report["exclusion_accounts_for_gap"]}')
    for label in ("omit_areas", "omit_blocks"):
        for name, delta in report[label].items():
            print(f"{label} {name}: {delta:+.6f}")
    misses = [day for day, row in report["dates"].items() if contrast(row["losses"])[0] > 0]
    print(f"area-alone losses by date: {len(misses)}/{len(report['dates'])}")
    print("Date, area, clan, calls, unseen, local-other/area-alone/oracle losses, donor years with date counts in same order")
    for day, row in report["dates"].items():
        for cell in row["cells"]:
            losses = "/".join(f"{value:.6f}" for value in cell["losses"])
            history = " ".join(f"{yy}:" + "/".join(map(str, ns)) for yy, *ns in cell["donors"])
            print(f"{day} {cell['area']} {cell['clan']} {cell['calls']} {cell['unseen_calls']} {losses} {history}")
    print(f"Abstained {len(report['abstained'])} cells (date area clan calls, available donor years by arm)")
    for day, area, clan, calls, years in report["abstained"]:
        print(f"{day} {area} {clan} {calls} {years}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = evaluate(args.csv)
    if args.json:
        print(json.dumps(report))
    else:
        render(report)

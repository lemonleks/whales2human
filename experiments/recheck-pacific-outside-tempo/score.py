"""Pre-registered paired Pacific tempo comparison. See plan.md."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
import csv
from hashlib import sha256
from itertools import product
import json
from math import asin, cos, isfinite, log, radians, sin, sqrt
from pathlib import Path
from random import Random
from statistics import mean, median

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
COARSE = set("""
1992-06-24 1992-09-11 1992-09-12 1992-09-14 1992-10-02 1992-10-03
1992-10-04 1992-10-22 1993-01-11 1993-02-04 1993-02-26 1993-02-27
1993-03-28 1993-04-13 1993-04-15 1993-04-16 1993-04-23 1993-04-24
1993-04-26 1993-04-27 1993-04-28
""".split())
MISSING = {"", "NA", "#N/A", "NaN"}
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
GAP_FIELDS = [f"ICI{number}" for number in range(1, 31)]
MODES = {"primary": (False, False), "retain_repeats": (True, False),
         "unrestricted_nearest_clan": (False, True)}


@dataclass(frozen=True)
class Call:
    line: int
    number: str
    group: str
    latitude: float
    longitude: float
    tempo: float


@dataclass
class Cell:
    key: tuple
    calls: list

    def __post_init__(self):
        first = self.calls[0].longitude
        centered = [((call.longitude - first + 180) % 360) - 180 for call in self.calls]
        self.position = (median(call.latitude for call in self.calls),
                         ((first + median(centered) + 180) % 360) - 180)
        self.groups = {call.group for call in self.calls}
        self.tempo = median(call.tempo for call in self.calls)
        self.size = len(self.calls)

    @property
    def day(self):
        return self.key[0]

    @property
    def area(self):
        return self.key[1]

    @property
    def clan(self):
        return self.key[2]


def read_cells(path, retain_repeats):
    groups_by_year = defaultdict(set)
    grouped = defaultdict(list)
    source_keys = set()
    vectors = set()
    counts = Counter(dict.fromkeys(("input", "date", "coarse_date", "labels", "position",
                                    "click_count", "intervals", "repeat", "retained",
                                    "singleton_cells", "eligible_cells"), 0))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            counts["input"] += 1
            row = {key: value.strip() for key, value in raw.items()}
            try:
                day = date.fromisoformat(row["date"])
                if day.isoformat() != row["date"] or day.year != int(row["year"]):
                    raise ValueError
            except ValueError:
                counts["date"] += 1
                continue
            group, number = row["grpvar"], row["coda_number"]
            source_key = day, group, number
            if source_key in source_keys:
                raise ValueError(f"Duplicate source identifier on line {line}")
            source_keys.add(source_key)
            if group not in MISSING:
                groups_by_year[day.year].add(group)
            if row["date"] in COARSE:
                counts["coarse_date"] += 1
                continue
            area, clan, label = row["loc"], row["clan_name"], row["coda_type"]
            if clan not in CLANS or {area, label, group} & MISSING:
                counts["labels"] += 1
                continue
            try:
                latitude, longitude = float(row["latitude"]), float(row["longitude"])
                if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                    raise ValueError
            except ValueError:
                counts["position"] += 1
                continue
            try:
                click_count = int(row["nclicks"])
                if not 3 <= click_count <= 10:
                    raise ValueError
            except ValueError:
                counts["click_count"] += 1
                continue
            fields = [row[key] for key in GAP_FIELDS]
            try:
                gaps = tuple(map(float, fields[:click_count - 1]))
                if (not all(isfinite(gap) and gap > 0 for gap in gaps)
                        or any(value not in MISSING and float(value) != 0
                               for value in fields[click_count - 1:])):
                    raise ValueError
            except ValueError:
                counts["intervals"] += 1
                continue
            if (day, gaps) in vectors and not retain_repeats:
                counts["repeat"] += 1
                continue
            vectors.add((day, gaps))
            counts["retained"] += 1
            grouped[day, area, clan, click_count, label].append(
                Call(line, number, group, latitude, longitude, log(mean(gaps))))
    counts["singleton_cells"] = sum(len(calls) == 1 for calls in grouped.values())
    cells = [Cell(key, calls) for key, calls in sorted(grouped.items()) if len(calls) >= 2]
    counts["eligible_cells"] = len(cells)
    return cells, groups_by_year, dict(counts)


def distance_metres(p, q):
    a, b, c, d = map(radians, (*p, *q))
    value = sin((a - c) / 2)**2 + cos(a) * cos(c) * sin((b - d) / 2)**2
    return round(12_742_000 * asin(sqrt(min(1, max(0, value)))))


def donors_for(target, form_cells, groups_by_year, strict):
    by_year = defaultdict(lambda: ([], []))
    for donor in form_cells:
        if (donor.day.year >= target.day.year or donor.area == target.area
                or (target.day - donor.day).days <= 30
                or donor.groups & groups_by_year[target.day.year]):
            continue
        same = donor.clan == target.clan
        by_year[donor.day.year][same].append((distance_metres(target.position, donor.position), donor))

    for year, (other_clan, same_clan) in sorted(by_year.items()):
        if strict and same_clan:
            nearest = min(distance for distance, _ in same_clan)
            same_clan = [(distance, donor) for distance, donor in same_clan if distance == nearest]
        candidates = []
        for (geo_metres, geo), (clan_metres, clan) in product(other_clan, same_clan):
            separation = abs((geo.day - clan.day).days)
            if (geo_metres + 50_000 > clan_metres or 10 * geo_metres > 9 * clan_metres
                    or separation > 30 or max(geo.size, clan.size) > 2 * min(geo.size, clan.size)
                    or geo.groups & clan.groups):
                continue
            rank = (clan_metres, separation, abs(clan.size - geo.size), geo_metres, clan.key, geo.key)
            candidates.append((rank, geo, clan))
        if candidates:
            rank, geo, clan = min(candidates, key=lambda candidate: candidate[0])
            yield year, geo, clan, rank[3], rank[0]


def key_json(cell):
    return [cell.day.isoformat(), *cell.key[1:]]


def evidence(cell):
    return {
        "key": key_json(cell),
        "lines": [call.line for call in cell.calls],
        "numbers": [call.number for call in cell.calls],
        "groups": sorted(cell.groups),
        "tempo": cell.tempo,
    }


def comparison(target, year, geo, clan, geo_metres, clan_metres):
    predictions = [geo.tempo, clan.tempo, mean((geo.tempo, clan.tempo))]
    errors = [abs(prediction - target.tempo) for prediction in predictions]
    return {
        "target": evidence(target), "geo": evidence(geo), "clan": evidence(clan),
        "donor_year": year, "distance_metres": [geo_metres, clan_metres],
        "errors": errors, "gain": errors[1] - errors[0],
    }


def strata(cells, groups_by_year, strict):
    by_form = defaultdict(list)
    for cell in cells:
        by_form[cell.key[3:]].append(cell)
    return [comparison(cell, *pair) for cell in cells
            for pair in donors_for(cell, by_form[cell.key[3:]], groups_by_year, strict)]


def average_vectors(vectors):
    return list(map(mean, zip(*vectors)))


def weighted_losses(cases):
    by_cell = defaultdict(list)
    for row in cases:
        by_cell[tuple(row["target"]["key"])].append(row["errors"])
    by_day = defaultdict(list)
    for key, errors in by_cell.items():
        by_day[key[0]].append(average_vectors(errors))
    days = {day: average_vectors(errors) for day, errors in sorted(by_day.items())}
    by_year = defaultdict(list)
    for day, errors in days.items():
        by_year[int(day[:4])].append(errors)
    years = {year: average_vectors(errors) for year, errors in sorted(by_year.items())}
    overall = average_vectors(years.values()) if years else None
    return days, years, overall


def support(cases):
    keys = {tuple(row["target"]["key"]) for row in cases}
    return {
        "strata": len(cases), "cells": len(keys), "dates": len({key[0] for key in keys}),
        "target_years": len({key[0][:4] for key in keys}), "areas": len({key[1] for key in keys}),
        "forms": len({key[3:] for key in keys}),
        "donor_years": dict(sorted(Counter(row["donor_year"] for row in cases).items())),
    }


def summarize(cases):
    counts = support(cases)
    days, years, overall = weighted_losses(cases)
    report = {"counts": counts, "date_errors": days, "year_errors": years,
              "overall_errors": overall, "gain": None, "interval": None,
              "omissions": {}, "verdict": "UNRESOLVED"}
    if not cases:
        return report
    report["gain"] = overall[1] - overall[0]
    rng = Random(1298)
    year_gains = [errors[1] - errors[0] for errors in years.values()]
    draws = sorted(mean(rng.choice(year_gains) for _ in year_gains) for _ in range(10_000))
    report["interval"] = [draws[249], draws[9749]]

    def target_date(row):
        return row["target"]["key"][0]

    def target_area(row):
        return row["target"]["key"][1]

    def target_year(row):
        return int(target_date(row)[:4])

    def donor_year(row):
        return row["donor_year"]

    cell_keys = {tuple(row["target"]["key"]) for row in cases}
    day_counts = Counter(key[0] for key in cell_keys)
    largest_day = min(day_counts, key=lambda key: (-day_counts[key], key))
    area_counts = Counter(map(target_area, cases))
    largest_area = min(area_counts, key=lambda key: (-area_counts[key], key))
    donor_counts = counts["donor_years"]
    largest_donor = min(donor_counts, key=lambda key: (-donor_counts[key], key))
    report["largest_date"] = largest_day
    report["largest_area"] = largest_area
    report["largest_donor_year"] = largest_donor

    axes = (("target_date", target_date, [largest_day]),
            ("target_year", target_year, sorted(years)),
            ("target_area", target_area, sorted(area_counts)),
            ("donor_year", donor_year, sorted(donor_counts)))
    for name, get, keys in axes:
        for key in keys:
            remaining = [row for row in cases if get(row) != key]
            _, _, errors = weighted_losses(remaining)
            report["omissions"][f"{name}:{key}"] = {
                "counts": support(remaining), "overall_errors": errors,
                "gain": errors[1] - errors[0] if errors is not None else None,
            }
    dominant = (report["omissions"][f"donor_year:{largest_donor}"]["counts"],
                report["omissions"][f"target_area:{largest_area}"]["counts"])
    report["coverage_pass"] = (
        counts["dates"] >= 20 and counts["target_years"] >= 6 and counts["areas"] >= 2
        and len(donor_counts) >= 3 and all(c["dates"] >= 6 and c["target_years"] >= 3 for c in dominant))
    gain = report["gain"]
    direction = 1 if gain > 0 else -1
    intervals = report["interval"]
    consistent = all(entry["gain"] is not None and direction * entry["gain"] > 0
                     for entry in report["omissions"].values())
    if (report["coverage_pass"] and abs(gain) >= 0.03 and consistent
            and all(direction * boundary > 0 for boundary in intervals)):
        report["verdict"] = "NEAR_OTHER_CLAN" if direction == 1 else "FAR_SAME_CLAN"
    return report


def planted():
    target_day = date(2017, 7, 17)
    donor_day = date(2000, 7, 17)

    def make(day, area, clan, longitude, tempo, group):
        return Cell((day, area, clan, 5, "toy"),
                    [Call(number, str(number), group, 0, longitude, tempo) for number in (1, 2)])

    target = make(target_day, "target", "SH", 0, -2, "target")
    near = make(donor_day, "near", "REG", 1, -2, "near")
    far = make(donor_day, "far", "SH", 3, -1, "far")
    groups = {target_day.year: {"target"}}
    disagreement = strata([target, near, far], groups, False)[0]
    assert disagreement["errors"] == [0, 1, 0.5]
    far.tempo = near.tempo
    blocked = make(donor_day, "blocked", "PO", 0.5, -3, "target")
    agreement = strata([target, near, far, blocked], groups, False)[0]
    assert agreement["errors"] == [0, 0, 0] and agreement["geo"]["key"][1] == "near"
    print("PLANTED_CHECK_PASS disagreement=1.000000 agreement=0.000000 after group exclusion")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, nargs="?")
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--planted", action="store_true")
    args = parser.parse_args()
    if args.planted:
        planted()
        return
    if args.csv_path is None or sha256(args.csv_path.read_bytes()).hexdigest() != DIGEST:
        parser.error("A verified S02 v2 CSV is required")
    audit = {}
    for mode, (keep_repeats, strict) in MODES.items():
        cells, groups_by_year, counts = read_cells(args.csv_path, keep_repeats)
        cases = strata(cells, groups_by_year, strict)
        summary = summarize(cases)
        audit[mode] = {"screen": counts, "cases": cases, "summary": summary}
        coverage = summary["counts"]
        print(f"{mode}: {coverage['strata']} strata, {coverage['dates']} dates, "
              f"{coverage['target_years']} target years, {len(coverage['donor_years'])} donor years")
        print(f"  screening: {counts}")
        if cases:
            geo, clan, midpoint = summary["overall_errors"]
            lo, hi = summary["interval"]
            print(f"  errors: geography={geo:.6f} clan={clan:.6f} midpoint={midpoint:.6f}; "
                  f"gain={summary['gain']:+.6f}, 95% [{lo:+.6f}, {hi:+.6f}]")
            largest = summary["largest_donor_year"]
            omission = summary["omissions"][f"donor_year:{largest}"]
            omission_gain = "undefined" if omission["gain"] is None else f"{omission['gain']:+.6f}"
            print(f"  omit donor {largest}: {omission['counts']['dates']} dates, "
                  f"{omission['counts']['target_years']} target years, gain={omission_gain}")
        print(f"  verdict={summary['verdict']}")
    if args.audit:
        args.audit.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")


if __name__ == "__main__":
    main()

"""Seasonal comparison on the five T-2802 exports. Run from the repository root."""
import csv
from collections import defaultdict
from datetime import date
import hashlib
import json
import math
from statistics import mean
import subprocess

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
FOLDER = "experiments/twilight/pieces/"
INPUTS = {
    "dep02_s1.csv": (2019, "013324691caaf2e826c33ae5d470e36985f3fcc7"),
    "dep02_s3.csv": (2019, "83ffd5e7d92008293ad18a3fe368a0affbc44480"),
    "dep02_s9_2.csv": (2019, "9fc6acf20189d05eb1e535e2ccf73e97da53f517"),
    "dep04_s3.csv": (2020, "58a52a92dc6982f4d06494bd43940c86a54f8a39"),
    "s6-near/dep04_s6.csv": (2020, "a6cf58c74f5835b1a6610dedda696ae5a0b7eb0f"),
}
SLOTS = (-2.1, -1.5, -0.6, -0.45, -0.3, -0.15, 0.75, 1.35)
MONTHS = {1: 0, 2: 0, 4: 1}


def eligible_days():
    tables, excluded = {}, {}
    for name, (year, blob) in INPUTS.items():
        raw = subprocess.check_output(["git", "show", f"{BASE}:{FOLDER}{name}"])
        prefix = f"blob {len(raw)}\0".encode()
        if hashlib.sha1(prefix + raw).hexdigest() != blob:
            raise ValueError(f"Unexpected blob for {name}")
        days = defaultdict(list)
        for row in csv.DictReader(raw.decode("utf-8").splitlines()):
            day = date.fromisoformat(row["date"])
            if day.year == year and day.month in MONTHS:
                days[day].append(row)
        tables[name], excluded[name] = {}, [0, 0]
        for day, rows in days.items():
            try:
                parsed = {
                    float(row["offset_h"]): (
                        float(row["sec"]), float(row["noise"]), float(row["sperm"])
                    )
                    for row in rows
                }
                valid = all(
                    4 <= duration <= 12 and math.isfinite(noise)
                    and count >= 0 and count.is_integer()
                    for duration, noise, count in parsed.values()
                )
            except ValueError:
                parsed, valid = {}, False
            if valid and len(rows) == len(SLOTS) and parsed.keys() == set(SLOTS):
                tables[name][day] = parsed
            else:
                excluded[name][MONTHS[day.month]] += 1
    return tables, excluded


def two_sides():
    return [[], []]


def compare(tables, threshold=3, duration_bins=False, omit=None):
    groups = {2019: [], 2020: []}
    totals = {2019: [[0, 0], [0, 0]], 2020: [[0, 0], [0, 0]]}
    details = {}
    for name, days in tables.items():
        year = INPUTS[name][0]
        n_days = [0, 0]
        cells = {slot: defaultdict(two_sides) for slot in SLOTS}
        shortest = [math.inf, math.inf]
        longest = [-math.inf, -math.inf]
        for day, slots in days.items():
            if (day.year, day.month) == omit:
                continue
            phase = MONTHS[day.month]
            n_days[phase] += 1
            for slot, (seconds, noise, count) in slots.items():
                key = (math.floor(noise / 3),)
                if duration_bins:
                    key += (math.floor(seconds),)
                cells[slot][key][phase].append(count >= threshold)
                shortest[phase] = min(shortest[phase], seconds)
                longest[phase] = max(longest[phase], seconds)
        all_positive, kept_positive, kept_n = [0, 0], [0, 0], [0, 0]
        matched, support_bins, sparse_bins = [], 0, 0
        for bins in cells.values():
            pair_weights, pair_delta = 0, 0.0
            for winter, april in bins.values():
                for phase, values in enumerate((winter, april)):
                    all_positive[phase] += sum(values)
                weight = min(len(winter), len(april))
                if weight < 5:
                    sparse_bins += 1
                    continue
                support_bins += 1
                for phase, values in enumerate((winter, april)):
                    kept_positive[phase] += sum(values)
                    kept_n[phase] += len(values)
                pair_weights += weight
                pair_delta += weight * (mean(april) - mean(winter))
            if pair_weights:
                matched.append(pair_delta / pair_weights)
        rows = [n * len(SLOTS) for n in n_days]
        for phase in range(2):
            totals[year][phase][0] += kept_n[phase]
            totals[year][phase][1] += rows[phase]
        raw = all_positive[1] / rows[1] - all_positive[0] / rows[0] if min(rows) else None
        overlap = (
            kept_positive[1] / kept_n[1] - kept_positive[0] / kept_n[0] if min(kept_n) else None
        )
        adjusted = mean(matched) if len(matched) == len(SLOTS) else None
        groups[year].append((raw, overlap, adjusted))
        details[name] = {
            "days": n_days,
            "positive": all_positive,
            "rows": rows,
            "kept_positive": kept_positive,
            "kept": kept_n,
            "retained_bins": support_bins,
            "sparse_bins": sparse_bins,
            "matched_slots": len(matched),
            "seconds_range": [pair if n else None for n, pair in zip(rows, zip(shortest, longest))],
            "delta": [raw, overlap, adjusted],
        }

    by_year = {
        year: [mean(values) if None not in values else None for values in zip(*rows)]
        for year, rows in groups.items()
    }
    supported = (
        all(min(record["days"]) >= 10 and record["matched_slots"] == 8 for record in details.values())
        and all(5 * kept >= 3 * rows for phases in totals.values() for kept, rows in phases)
    )
    yearly_overlap = [contrasts[1] for contrasts in by_year.values()]
    yearly_adjusted = [contrasts[2] for contrasts in by_year.values()]
    verdict = "insufficient support"
    if supported:
        verdict = "inconclusive"
        for direction in (-1, 1):
            if all(direction * value >= 0.05 for value in yearly_adjusted):
                verdict = "material residual"
            if all(direction * value >= 0.05 for value in yearly_overlap) and all(
                abs(value) <= 0.025 for value in yearly_adjusted
            ):
                verdict = "attenuation"
    return dict(
        detail=details,
        totals=totals,
        yearly=by_year,
        pooled=[mean(values) if None not in values else None for values in zip(*by_year.values())],
        verdict=verdict,
    )


def run():
    tables, excluded = eligible_days()
    primary = compare(tables)
    five = compare(tables, threshold=5)
    duration = compare(tables, duration_bins=True)
    omits = {
        f"{year}-{month:02d}": compare(tables, omit=(year, month))
        for year in (2019, 2020)
        for month in (1, 2)
    }
    stable = all(
        trial["verdict"] in ("insufficient support", primary["verdict"])
        for trial in [five, *omits.values()]
    )
    return dict(primary=primary, excluded=excluded, five=five, duration=duration, omits=omits, stable=stable)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))

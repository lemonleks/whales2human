"""Independent MARS recount using ordinal dates, integer masks and rational weights."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
import gzip
import hashlib
import io
import json
from pathlib import Path
from random import Random
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PARENT = "experiments/killer-whales-monterey/"
CHANGES = [date.fromisoformat(day).toordinal() for day in ("2017-06-13", "2024-08-07", "2025-04-10")]
WIDTH = 180
MASK = (1 << WIDTH) - 1


def ordinal(text):
    return date.fromisoformat(text).toordinal()


def same_era(a, b):
    start, end = sorted((a, b))
    return all(not start < change <= end for change in CHANGES)


def ref_days(edge, complete, usable):
    year = date.fromordinal(edge).year
    for candidate in range(edge - 28, edge + 29):
        if candidate not in usable or date.fromordinal(candidate).year != year or not same_era(edge, candidate):
            continue
        if same_era(candidate - 3, candidate + 3) and set(range(candidate - 3, candidate + 4)) <= complete:
            yield candidate


def counts(text):
    value = int(text, 16)
    return [(value >> (1440 - start - WIDTH) & MASK).bit_count() for start in (0, 180, 1, 181)]


def recount(files):
    test = {ordinal(day) for day in files[PARENT + "days-test.txt"].decode("utf-8").split()}
    coverage = test | {ordinal(day) for day in files[PARENT + "days-development.txt"].decode("utf-8").split()}
    held = set()
    for row in csv.DictReader(files["experiments/monterey-accuracy-reserved.csv"].decode("utf-8").splitlines()):
        held.update(map(ordinal, row["dates"].split()))
    usable = test - held
    matched, excluded = {}, {}
    for edge in sorted(coverage):
        if edge == min(coverage) or edge - 1 in coverage:
            continue
        previous = edge - 2
        while previous not in coverage:
            previous -= 1
        controls = list(ref_days(edge, coverage, usable))
        if edge not in test:
            excluded[edge] = "development"
        elif edge in held:
            excluded[edge] = "reserved"
        elif not same_era(edge, previous):
            excluded[edge] = "era change"
        elif not controls:
            excluded[edge] = "no controls"
        else:
            matched[edge] = controls
    assert test <= coverage
    participating = set(matched) | {day for controls in matched.values() for day in controls}
    measurements = {}
    for year in range(2015, 2027):
        records = gzip.decompress(files[f"{PARENT}minutes/{year}.csv.gz"]).decode("utf-8").splitlines()
        for row in csv.DictReader(records):
            day = ordinal(row["day"])
            if day in participating:
                assert day not in measurements
                measurements[day] = {key: counts(row[key]) for key in ("laid", "whale")}
    assert measurements.keys() == participating
    return matched, excluded, measurements


def verify_cases(path, matched, excluded, measurements):
    case_data = json.loads(path.read_text(encoding="utf-8"))
    case_dates = [ordinal(row["day"]) for row in case_data["reentries"]]
    assert sorted(case_dates) == sorted(matched)
    assert {ordinal(row["day"]): row["reason"] for row in case_data["exclusions"]} == excluded
    for entry in case_data["reentries"]:
        day = ordinal(entry["day"])
        assert entry["counts"] == measurements[day]
        assert [ordinal(control["day"]) for control in entry["controls"]] == matched[day]
        for control in entry["controls"]:
            assert control["counts"] == measurements[ordinal(control["day"])]
    print("independent match: every case, control and bit count agrees")


def noise_floor(files, matched, measurements):
    """Exploratory only: count the parent noise estimator's exact lower limit."""
    days = set(matched) | {day for refs in matched.values() for day in refs}
    floor = {}
    for year in range(2015, 2027):
        data = gzip.decompress(files[f"{PARENT}minutes/{year}.csv.gz"]).decode("utf-8")
        for row in csv.DictReader(data.splitlines()):
            day = ordinal(row["day"])
            if day not in days:
                continue
            deltas = list(map(int, row["noise"].split()))
            assert len(deltas) == 1440
            noise, series = 0, []
            for delta in deltas[:2 * WIDTH]:
                noise += delta
                series.append(noise == -2400)
            floor[day] = (sum(series[:WIDTH]), sum(series[WIDTH:]))
    print("exploratory: exact -240.0 dB minute-noise floor")
    for i in range(2):
        boundary = sum(floor[edge][i] for edge in matched)
        control = sum(Fraction(sum(floor[c][i] for c in refs), len(refs)) for refs in matched.values())
        denom = len(matched) * WIDTH
        print(f"window {i + 1} boundary={boundary}/{denom} control_share={100 * float(control / denom):.4f}%")
    floor_edges = {edge for edge in matched if floor[edge] == (WIDTH, WIDTH)}
    no_recovery = {edge for edge in matched if measurements[edge]["laid"][:2] == [0, 0]}
    print(f"both windows entirely at floor={len(floor_edges)}/{len(matched)}")
    print(f"floor edges with no recovery in either window={len(floor_edges & no_recovery)}/{len(floor_edges)}")


def intervals(tallies, years):
    by_year = defaultdict(list)
    for day, value in tallies.items():
        by_year[date.fromordinal(day).year].append(value)
    total = [float(sum(by_year[year])) for year in years]
    count = [len(by_year[year]) for year in years]
    rng = Random(2734)
    values = []
    for _ in range(20_000):
        weight = Counter(rng.randrange(len(years)) for _ in years)
        denom = sum(count[pos] * n for pos, n in weight.items())
        values.append(sum(total[pos] * n for pos, n in weight.items()) / denom)
    values.sort()
    result = []
    for p in (.025, .975):
        x = p * (len(values) - 1)
        i = int(x)
        result.append(values[i] * (1 - x + i) + values[i + 1] * (x - i))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-cases", type=Path)
    parser.add_argument("--noise-floor", action="store_true", help="exploratory noise-floor recount")
    args = parser.parse_args()
    files = {}
    for line in Path(__file__).with_name("plan.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        path, expected = (field.strip().strip("`") for field in line.split("|")[1:3])
        data = subprocess.run(["git", "cat-file", "blob", BASE + ":" + path], capture_output=True, check=True).stdout
        if hashlib.file_digest(io.BytesIO(data), "sha256").hexdigest() != expected:
            raise ValueError(path)
        files[path] = data
    assert len(files) == 15
    matched, excluded, measurements = recount(files)
    years = sorted({date.fromordinal(day).year for day in matched})
    print(f"independent reentries={len(matched)} controls={len(measurements) - len(matched)} years={len(years)}")
    for label in ("laid", "whale"):
        delta = {day: measurements[day][label][0] - measurements[day][label][1] for day in measurements}
        contrasts = {day: (delta[day] - Fraction(sum(delta[c] for c in controls), len(controls))) / WIDTH
                     for day, controls in matched.items()}
        point = sum(contrasts.values()) / len(contrasts)
        lower, upper = intervals(contrasts, years)
        print(f"independent {label} contrast {100 * float(point):+.4f} pp [{100 * lower:+.4f} pp, {100 * upper:+.4f} pp]")
    if args.private_cases:
        verify_cases(args.private_cases, matched, excluded, measurements)
    if args.noise_floor:
        noise_floor(files, matched, measurements)


if __name__ == "__main__":
    main()

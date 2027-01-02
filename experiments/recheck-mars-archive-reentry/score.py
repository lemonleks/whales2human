"""Frozen primary score and optional private case audit for T-2734."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
import gzip
from hashlib import sha256
import json
from pathlib import Path
import random
import re
from statistics import mean
import subprocess

HERE = Path(__file__).resolve().parent
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
SOURCE = "experiments/killer-whales-monterey"
RESERVED = "experiments/monterey-accuracy-reserved.csv"
CHANGES = tuple(map(date.fromisoformat, ("2017-06-13", "2024-08-07", "2025-04-10")))
DAY = timedelta(days=1)
WINDOW = 180


def inputs():
    hashes = re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", (HERE / "plan.md").read_text(encoding="utf-8"), re.M)
    if len(hashes) != 15 or len(dict(hashes)) != len(hashes):
        raise ValueError("expected 15 unique input pins")
    files = {}
    for path, expected in hashes:
        blob = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
        if sha256(blob).hexdigest() != expected:
            raise ValueError(f"incorrect digest for {path}")
        files[path] = blob
    return files


def date_set(blob):
    dates = list(map(date.fromisoformat, blob.decode("utf-8").split()))
    if len(dates) != len(set(dates)):
        raise ValueError("duplicate manifest date")
    return set(dates)


def era(day):
    return sum(day >= change for change in CHANGES)


def panel(test, development, reserved):
    coverage = test | development
    usable = test - reserved
    inner = defaultdict(list)
    for day in sorted(usable):
        if all((neighbor := day + offset * DAY) in coverage and era(neighbor) == era(day)
               for offset in range(-3, 4)):
            inner[day.year, era(day)].append(day)
    excluded = {}
    matched = {}
    previous_complete = {}
    days = sorted(coverage)
    for previous, day in zip(days, days[1:]):
        if day - previous == DAY:
            continue
        previous_complete[day] = previous
        if day not in test:
            excluded[day] = "development"
        elif day in reserved:
            excluded[day] = "reserved"
        elif era(day) != era(previous):
            excluded[day] = "era change"
        else:
            controls = [ref for ref in inner[day.year, era(day)] if abs((ref - day).days) <= 28]
            if controls:
                matched[day] = controls
            else:
                excluded[day] = "no controls"
    return matched, excluded, previous_complete


def bit_counts(bits):
    if not re.fullmatch(r"[0-9a-fA-F]{360}", bits):
        raise ValueError("expected 360 hex digits")
    flags = [((byte >> bit) & 1) for byte in bytes.fromhex(bits) for bit in range(7, -1, -1)]
    return [sum(flags[start:start + WINDOW]) for start in (0, WINDOW, 1, WINDOW + 1)]


def outcomes(files, test, reserved):
    seen = set()
    values = {}
    for year in range(2015, 2027):
        rows = csv.DictReader(gzip.decompress(files[f"{SOURCE}/minutes/{year}.csv.gz"]).decode("utf-8").splitlines())
        for row in rows:
            day = date.fromisoformat(row["day"])
            if day.year != year or day in seen or day not in test or None in row or None in row.values():
                raise ValueError(f"unexpected minute table row {day}")
            seen.add(day)
            if day not in reserved:
                values[day] = {name: bit_counts(row[name]) for name in ("laid", "whale")}
    if seen != test:
        raise ValueError("minute tables disagree with test manifest")
    return values


def scores(boundary, controls):
    a, b, sa, sb = (number / WINDOW for number in boundary)
    ca, cb, csa, csb = (mean(column) / WINDOW for column in zip(*controls))
    return {
        "a": a, "b": b, "ca": ca, "cb": cb,
        "boundary": a - b, "control": ca - cb, "contrast": (a - b) - (ca - cb),
        "shift": (sa - sb) - (csa - csb),
    }


def self_test():
    flat = [90, 90, 90, 90]
    lower = [72, 90, 72, 90]
    for laid, whale, expected_laid, expected_whale in ((flat, lower, 0, -0.1), (lower, flat, -0.1, 0)):
        assert abs(scores(laid, [flat, flat])["contrast"] - expected_laid) < 1e-12
        assert abs(scores(whale, [flat, flat])["contrast"] - expected_whale) < 1e-12
    assert bit_counts("80" + "00" * 179) == [1, 0, 0, 0]


def quantile(sorted_values, p):
    position = (len(sorted_values) - 1) * p
    lower = int(position)
    return sorted_values[lower] + (position - lower) * (sorted_values[lower + 1] - sorted_values[lower])


def summarize(by_day):
    years = sorted({day.year for day in by_day})
    rows = list(by_day.values())
    fields = tuple((name, key) for name, record in rows[0].items() for key in record)
    counts = Counter(day.year for day in by_day)
    totals = {year: [sum(row[name][key] for day, row in by_day.items() if day.year == year)
                     for name, key in fields] for year in years}
    rng = random.Random(2734)
    draws = [[] for field in fields]
    for _ in range(20_000):
        sample = [years[rng.randrange(len(years))] for _ in years]
        size = sum(counts[year] for year in sample)
        for values, column in zip(draws, zip(*(totals[year] for year in sample))):
            values.append(sum(column) / size)
    result = {}
    for (name, key), values in zip(fields, draws):
        values.sort()
        result.setdefault(name, {})[key] = (mean(row[name][key] for row in rows),
                                           quantile(values, .025), quantile(values, .975))
    return result, years


def format_value(value):
    return f"{100 * value:+.4f} pp"


def display(by_day, matched, excluded, result, years):
    uses = Counter(ref for controls in matched.values() for ref in controls)
    print(f"reentries={len(matched)} years={len(years)} control_days={len(uses)} control_uses={sum(uses.values())} max_reuse={max(uses.values())}")
    print(f"excluded={len(excluded)} {dict(sorted(Counter(excluded.values()).items()))}")
    for name, stats in result.items():
        for label in ("a", "b", "ca", "cb", "boundary", "control", "contrast", "shift"):
            point, lower, upper = map(format_value, stats[label])
            print(f"{name} {label} {point} [{lower}, {upper}]")
    omit_year = [mean(row["laid"]["contrast"] for day, row in by_day.items() if day.year != year) for year in years]
    omit_case = [mean(row["laid"]["contrast"] for day, row in by_day.items() if day != excluded_day)
                 for excluded_day in by_day]
    print("laid omit-year " + " to ".join(map(format_value, (min(omit_year), max(omit_year)))))
    print("laid omit-reentry " + " to ".join(map(format_value, (min(omit_case), max(omit_case)))))
    for label, groups in (("year", {day: day.year for day in matched}), ("era", {day: era(day) for day in matched})):
        for group in sorted(set(groups.values())):
            rows = [by_day[day] for day, key in groups.items() if key == group]
            measures = " ".join(f"{name} {format_value(mean(row[name]['contrast'] for row in rows))}" for name in result)
            print(f"{label} {group} reentries={len(rows)} {measures}")
    point, lower, upper = result["laid"]["contrast"]
    if len(matched) < 24 or len(years) < 8:
        verdict = "inconclusive coverage"
    elif point <= -.05 and upper < 0 and max(omit_year) < 0:
        verdict = "planned decrease supported"
    elif lower > -.05:
        verdict = "planned decrease ruled out on this panel"
    else:
        verdict = "inconclusive"
    print(f"verdict: {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    self_test()
    files = inputs()
    test = date_set(files[f"{SOURCE}/days-test.txt"])
    development = date_set(files[f"{SOURCE}/days-development.txt"])
    if not test or not development or test & development:
        raise ValueError("coverage manifests must be nonempty and disjoint")
    reservations = csv.DictReader(files[RESERVED].decode("utf-8").splitlines())
    reserved = {date.fromisoformat(day) for row in reservations for day in row["dates"].split()}
    matched, excluded, previous = panel(test, development, reserved)
    values = outcomes(files, test, reserved)
    by_day = {day: {name: scores(values[day][name], [values[ref][name] for ref in refs]) for name in ("laid", "whale")}
              for day, refs in matched.items()}
    result, years = summarize(by_day)
    display(by_day, matched, excluded, result, years)
    if args.private_cases:
        audit = [dict(day=str(day), previous_complete=str(previous[day]), era=era(day),
                      counts=values[day], controls=[dict(day=str(ref), counts=values[ref]) for ref in refs],
                      scores=by_day[day]) for day, refs in matched.items()]
        exclusions = [dict(day=str(day), previous_complete=str(previous[day]), reason=reason) for day, reason in excluded.items()]
        args.private_cases.write_text(json.dumps({"reentries": audit, "exclusions": exclusions}, indent=2) + "\n",
                                      encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

"""Independently rebuild and verify the offset and matched-donor tables."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile


def read_hours(path):
    digest = "e933862e580d64c93ee85c03e9345f8deb6c6476344a77d724fe7b888a0be0a8"
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Wrong edition")
    data = {}
    seen = set()
    with ZipFile(path) as workbook:
        content = workbook.read("xl/worksheets/sheet1.xml").decode("utf-8")
    for row in re.findall(r"<row [^>]*>.*?</row>", content, re.S):
        entries = {}
        for column, attributes, value in re.findall(r'<c r="([A-E])\d+"([^>]*)>\s*<v>([^<]+)</v>', row):
            if 't="' not in attributes or 't="n"' in attributes:
                entries[column] = Fraction(value)
        if "A" not in entries:
            continue
        raw = entries["A"] * 24
        key = round(raw)
        if abs(raw - key) * 3600 > 1 or key in seen:
            raise ValueError("Non-unique or off-grid clock")
        seen.add(key)
        if any(col not in entries or not 0 <= entries[col] <= 60 for col in "BCDE"):
            continue
        data[key] = tuple(entries[col] for col in "BCDE")
    return data


def is_week(hour):
    value = (datetime(1899, 12, 30) + timedelta(hours=hour)).isocalendar()
    return f"{value.year:04d}-W{value.week:02d}"


def rebuild(data):
    groups = defaultdict(list)
    block = {}
    previous = -2
    for time in sorted(data):
        if time != previous + 1:
            track = time
        block[time] = track
        previous = time

    boat = {key for key, (_, engine, echo, _) in data.items() if engine or echo}
    hull = {key for key, (_, _, _, ultrasound) in data.items() if ultrasound}
    detected = {key for key, (whale, _, _, _) in data.items() if whale}
    profiles = {}
    for hour in sorted(data):
        neighborhood = set(range(hour - 3, hour + 2))
        if neighborhood - data.keys() or neighborhood & hull or hour in detected or hour + 1 in boat:
            continue
        detections = sorted(detected & set(range(hour - 3, hour)))
        age = hour - detections[-1] if detections else 4
        amount = data[detections[-1]][0] if detections else 0
        level = sum(amount > cut for cut in (0, 15, 30))
        profile = (len(detections), age, level)
        key = (block[hour], hour % 24, profile)
        profiles[hour] = key
        if not neighborhood & boat:
            groups[key, "quiet"].append(hour)
        if {hour - 1, hour} <= boat:
            pattern = tuple(bool(value) for value in data[hour - 1][1:3])
            groups[key, pattern].append(hour)

    eligible = {}
    passed = {}
    for hour in sorted({h + 1 for h in boat} & (data.keys() - boat)):
        start = hour - 1
        while start - 1 in boat:
            start -= 1
        if start - 1 not in data or hour not in profiles or hull & set(range(start - 1, hour + 1)):
            continue
        key = profiles[hour]
        pattern = tuple(bool(value) for value in data[hour - 1][1:3])
        quiet, ongoing = (
            [donor for donor in groups[key, typ] if 48 <= abs(donor - hour) <= 720]
            for typ in ("quiet", pattern)
        )
        eligible[hour] = (quiet, ongoing, start)
        if len(quiet) >= 3:
            passed[hour] = (quiet, ongoing, start)
    return detected, eligible, passed


def fractions(detected, passed, arm):
    observed, forecast = defaultdict(list), defaultdict(list)
    for hour, options in passed.items():
        donor_hours = options[arm]
        week = is_week(hour)
        observed[week].append(int(hour + 1 in detected))
        forecast[week].append(Fraction(sum(d + 1 in detected for d in donor_hours), len(donor_hours)))
    if not observed:
        return None
    obs = sum(Fraction(sum(values), len(values)) for values in observed.values()) / len(observed)
    exp = sum(sum(values) / len(values) for values in forecast.values()) / len(forecast)
    return obs, exp


def cross_check(path, detected, candidates, passed):
    record = json.loads(path.read_text(encoding="utf-8"))
    rebuilt = {
        r["offset"]: (r["donors"], r["diagnostic_donors"], r["episode_start"])
        for r in record["candidate_offsets"] if "donors" in r
    }
    assert candidates == rebuilt, "Disagree on an eligible offset or donor"
    assert passed.keys() == {r["offset"] for r in record["candidate_offsets"] if r["status"] == "matched"}
    assert all(
        r["outcome"] == int(r["offset"] + 1 in detected)
        for r in record["candidate_offsets"] if "outcome" in r
    )
    print("Offset identities, outcomes and both donor lists agree case by case")


def report(label, detected, sample, arm):
    values = fractions(detected, sample, arm)
    if values is None:
        print(f"Independent {label}: no supported anchors")
        return
    observed, expected = map(float, values)
    weeks = Counter(map(is_week, sample))
    donors = {d for options in sample.values() for d in options[arm]}
    hits = sum(h + 1 in detected for h in sample)
    print(f"Independent {label}: {hits}/{len(sample)} anchors, {len(weeks)} weeks, {len(donors)} donors")
    print(
        f"Independent {label}: {observed:.4%} observed vs {expected:.4%} matched, "
        f"delta {100 * (observed - expected):+.4f} pp"
    )


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("workbook", type=Path)
    arguments.add_argument("--compare", type=Path)
    opts = arguments.parse_args()
    detected, eligible, passed = rebuild(read_hours(opts.workbook))
    both = {hour: options for hour, options in passed.items() if len(options[1]) >= 3}
    report("primary", detected, passed, 0)
    report("common support quiet", detected, both, 0)
    report("common support ongoing", detected, both, 1)
    if opts.compare:
        cross_check(opts.compare, detected, eligible, passed)


if __name__ == "__main__":
    main()

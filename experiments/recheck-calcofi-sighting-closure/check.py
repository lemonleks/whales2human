"""Audit visual sighting order within documented CalCOFI effort."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path


EVENTS = "CalCOFI_visual_survey_metadata_2005-2025.csv"
SEGMENTS = "CalCOFI_cetacean_effort_segments_2004-2025.csv"
SUMMARY = "CalCOFI_cetacean_sightings_on_effort_2004-2025.csv"
PINS = {
    EVENTS: "d87abd969fc6b2092b49c179b04a3ec1502f6d9306ebbf572b66684966add8cf",
    SEGMENTS: "9871c4f3602ecb7d6d273a369ce9150857e01453a68a85bffed3dc88646ebbb9",
    SUMMARY: "ecff58d86d80539e7ec28bfad7251a682861aa322014055cd1b27c5fe3a14811",
}
MINUTE = timedelta(minutes=1)
CELLS = ("closure_before", "closure_after", "position_before", "position_after")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def parse_time(value):
    try:
        return datetime.fromisoformat(value.strip())
    except ValueError:
        return None


def minute_floor(time):
    return time.replace(second=0, microsecond=0)


def read_effort(path, counts):
    by_date = defaultdict(list)
    for line, row in enumerate(rows(path), 2):
        start = parse_time(row["StartDateTimeLocal"])
        end = parse_time(row["EndDateTimeLocal"])
        cruise = row["Cruise"].strip()
        if start is None or end is None or end <= start or not cruise:
            counts["invalid_effort_intervals"] += 1
            continue
        interval = (line, start, end, cruise, row["SegmentID"].strip())
        day = start.date()
        while day <= end.date():
            by_date[day].append(interval)
            day += timedelta(days=1)
    return by_date


def protected(anchor):
    return anchor - 5 * MINUTE, anchor + 6 * MINUTE


def enclosing_interval(anchor, effort):
    start, end = protected(anchor)
    local_date = anchor.date()
    if start.date() != local_date or (end - datetime.resolution).date() != local_date:
        return None
    enclosing = [item for item in effort[local_date] if item[1] <= start and end <= item[2]]
    if len(enclosing) == 1:
        return enclosing[0]
    return None


def read_events(path, counts):
    marks = defaultdict(lambda: defaultdict(set))
    positions = set()
    for row in rows(path):
        code = row["Event Code"].strip().upper()
        if code not in {"SB", "SE", "SB/SE", "P"}:
            continue
        time = parse_time(row["Date/Time (local)"])
        if time is None:
            counts["invalid_event_times"] += 1
            continue
        raw = row["Cruise"].strip()
        number = row["Sighting No."].strip()
        if not raw or (code != "P" and not number):
            counts["missing_event_keys"] += 1
            continue
        if code == "P":
            if row["Effort (on/off)"].strip().upper() == "ON":
                positions.add((raw, minute_floor(time)))
        else:
            marks[(raw, time.date(), number)][code].add(time)
    return marks, positions


def match(marks, positions, effort, counts, exclusions):
    closures = defaultdict(list)
    controls = defaultdict(list)
    counts["on_effort_position_minutes"] = len(positions)
    for raw, anchor in positions:
        interval = enclosing_interval(anchor, effort)
        if interval is not None:
            controls[(raw, anchor.date(), interval[0])].append(anchor)
            counts["covered_position_minutes"] += 1
    for key, events in marks.items():
        begins = events.get("SB", set())
        ends = events.get("SE", set())
        if len(begins) == len(ends) == 1 and not events.get("SB/SE"):
            begin, = begins
            end, = ends
            if begin < end:
                closures[(minute_floor(end), key[0])].append((key, begin, end))
                counts["focal_pairs"] += 1
    used = defaultdict(list)
    matches = []
    for (anchor, raw), focal in sorted(closures.items()):
        if len(focal) != 1:
            counts["tied_closures"] += len(focal)
            exclusions.extend((key, end, "tied closure minute") for key, _, end in focal)
            continue
        key, begin, end = focal[0]
        interval = enclosing_interval(anchor, effort)
        if interval is None:
            counts["uncovered_closures"] += 1
            exclusions.append((key, end, "no single effort interval"))
            continue
        left, right = protected(anchor)
        day = anchor.date()
        cruise_day = interval[3], day
        occupied = used[cruise_day]
        if any(left < prior_right and prior_left < right for prior_left, prior_right in occupied):
            counts["overlapping_closures"] += 1
            exclusions.append((key, end, "overlaps selected block"))
            continue
        candidates = sorted(controls[(raw, day, interval[0])], key=lambda t: (abs(t - anchor), t))
        for control in candidates:
            if abs(control - anchor) < 11 * MINUTE:
                continue
            control_left, control_right = protected(control)
            if any(control_left < last and first < control_right for first, last in occupied):
                continue
            occupied.extend(((left, right), (control_left, control_right)))
            matches.append((key, begin, end, anchor, control, interval))
            break
        else:
            counts["no_control"] += 1
            exclusions.append((key, end, "no unused disjoint position control"))
    return matches


def outcomes(matches, marks, counts):
    starts = defaultdict(list)
    for key, events in marks.items():
        times = events.get("SB", set()) | events.get("SB/SE", set())
        if len(times) == 1:
            time, = times
            starts[key[:2]].append((time, key[2]))
        elif len(times) > 1:
            counts["conflicting_endpoint_keys"] += 1
    scored = []
    for key, begin, end, anchor, control, interval in matches:
        windows = ((anchor - 5 * MINUTE, anchor), (anchor + MINUTE, anchor + 6 * MINUTE),
                   (control - 5 * MINUTE, control), (control + MINUTE, control + 6 * MINUTE))
        found = [sorted((t, num) for t, num in starts[key[:2]]
                        if start <= t < stop and num != key[2])
                 for start, stop in windows]
        scored.append((key, begin, end, anchor, control, interval, found))
    return scored


def mean(values):
    return sum(values, Fraction()) / len(values)


def report(scored, counts):
    by_day = defaultdict(list)
    totals = Counter()
    for _, _, _, anchor, _, interval, found in scored:
        a, b, c, d = flags = [int(bool(hits)) for hits in found]
        by_day[(interval[3], anchor.date())].append(b - a - d + c)
        for cell, flag in zip(CELLS, flags):
            totals[cell] += flag
    by_cruise = defaultdict(list)
    for (cruise, _), effects in by_day.items():
        by_cruise[cruise].append(mean(effects))
    cruises = [mean(effects) for effects in by_cruise.values()]
    n = len(scored)
    date_count = len({day for _, day in by_day})
    print(f"Matched {n} pairs across {date_count} local dates and {len(cruises)} cruises.")
    print(" | ".join(f"{cell} {totals[cell]}/{n}" for cell in CELLS))
    for name in ("invalid_effort_intervals", "invalid_event_times", "missing_event_keys",
                 "on_effort_position_minutes", "covered_position_minutes", "focal_pairs",
                 "tied_closures", "uncovered_closures", "overlapping_closures", "no_control",
                 "conflicting_endpoint_keys"):
        print(f"{name}: {counts[name]}")
    if not cruises:
        print("VERDICT: INCONCLUSIVE")
        return by_day, by_cruise
    effect = mean(cruises)
    omissions = [(sum(cruises) - value) / (len(cruises) - 1)
                 for value in cruises] if len(cruises) > 1 else []
    positive = sum(value > 0 for value in cruises)
    negative = sum(value < 0 for value in cruises)
    nonzero = positive + negative
    denominator = 2 ** nonzero
    p = Fraction(min(denominator, 2 * sum(comb(nonzero, k)
                 for k in range(min(positive, negative) + 1))), denominator)
    print(f"Weighted closure-minus-position asymmetry: {float(effect) * 100:+.3f} pp")
    print(f"Cruise signs +/-/tie: {positive}/{negative}/{len(cruises) - nonzero}; sign reference {float(p):.5f}")
    if omissions:
        print(f"Leave-one-cruise-out: {float(min(omissions)) * 100:+.3f} to {float(max(omissions)) * 100:+.3f} pp")
    verdict = "INCONCLUSIVE"
    if date_count >= 20 and len(cruises) >= 10 and nonzero >= 8:
        verdict = "UNSUPPORTED"
        if effect >= Fraction(5, 100) and p <= Fraction(5, 100) and min(omissions) > 0:
            verdict = "POSITIVE EXPLORATORY SIGNAL"
    print(f"VERDICT: {verdict}")
    return by_day, by_cruise


def write_cases(path, scored, exclusions, by_day, by_cruise):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("raw_cruise", "date", "focal_sighting", "focal_start", "focal_end",
                         "closure_minute", "control_minute", "effort_csv_line", "release_cruise",
                         "segment_id", *CELLS, *(cell + "_locators" for cell in CELLS),
                         "difference", "weight"))
        for key, begin, end, anchor, control, interval, found in scored:
            cruise = interval[3]
            line = interval[0]
            flags = [int(bool(hits)) for hits in found]
            locators = [";".join(f"{t.isoformat()}#{num}" for t, num in hits) for hits in found]
            a, b, c, d = flags
            weight = Fraction(1, len(by_cruise) * len(by_cruise[cruise]) * len(by_day[(cruise, key[1])]))
            writer.writerow((*key, begin, end, anchor, control, line, cruise, interval[4],
                             *flags, *locators, b - a - d + c, weight))
    with path.with_suffix(".exclusions.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("raw_cruise", "local_date", "focal_sighting", "focal_end", "reason"))
        for key, end, reason in exclusions:
            writer.writerow((*key, end, reason))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    for name, digest in PINS.items():
        if sha256((args.inputs / name).read_bytes()).hexdigest() != digest:
            parser.exit(1, f"Input digest mismatch: {name}\n")
    counts = Counter()
    exclusions = []
    effort = read_effort(args.inputs / SEGMENTS, counts)
    marks, positions = read_events(args.inputs / EVENTS, counts)
    matches = match(marks, positions, effort, counts, exclusions)
    scored = outcomes(matches, marks, counts)
    by_day, by_cruise = report(scored, counts)
    if args.private_cases is not None:
        write_cases(args.private_cases, scored, exclusions, by_day, by_cruise)


if __name__ == "__main__":
    main()

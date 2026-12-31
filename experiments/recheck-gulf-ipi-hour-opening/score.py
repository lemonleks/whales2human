"""Score the frozen T-5152 matched recorder-hour comparison."""

import argparse
import csv
import gzip
import itertools
import math
import random
import subprocess
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median


PIN = "6c6ff7689021c54df0a56fc9f8f7b45845eff8bd"
RECORDER_IDS = ("2022", "2023", "2024")
MAIN_IDS = RECORDER_IDS[1:]
ALL_PATTERNS = tuple("".join(bits) for bits in itertools.product("01", repeat=3))
LOSSES = ("other day", "fit", "no eligible track", "no qualifying peak", "readable")


def rows(relative_path):
    data = subprocess.check_output(
        ["git", "show", f"{PIN}:experiments/whale-minutes/{relative_path}"]
    )
    if relative_path.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(data.decode("utf-8").splitlines())


def key_rows(records, keys):
    indexed = {}
    for row in records:
        key = tuple(row[column] for column in keys)
        if key in indexed:
            raise ValueError(f"duplicate key {key}")
        indexed[key] = row
    return indexed


def number(value):
    return float(value) if value else math.nan


def passes(value, minimum):
    return math.isfinite(value) and value >= minimum


def period(day):
    return "Aug-Oct" if 8 <= day.month <= 10 else "Nov-Jul"


def read_peak(row, reading):
    if reading == "strict":
        value = number(row["by_2310"])
        return value if 4.3 < value < 9 else None
    for peak in row["peaks"].split():
        value, prominence, hydrophones, halves = map(float, peak.split("/"))
        if 4.3 < value < 9 and prominence >= 6 and hydrophones >= 3 and halves == 2:
            return value
    return None


def opportunities():
    track_keys = ("recorder", "recording", "whale")
    beats = key_rows(rows("beats.csv.gz"), track_keys)
    peaks = key_rows(rows("peaks.csv.gz"), track_keys)
    days = key_rows(rows("days.csv"), ("recorder", "day"))
    deployments = key_rows(rows("lays.csv"), ("recorder",))
    skips = Counter()

    for recorder in RECORDER_IDS:
        lay = deployments[(recorder,)]
        recordings = defaultdict(list)
        for (stamp,), row in key_rows(
            rows(f"recordings/{recorder}.csv.gz"), ("recording",)
        ).items():
            recordings[stamp[:11]].append((stamp, row))

        tracks = defaultdict(list)
        for (stamp, whale), track in key_rows(
            rows(f"whales/{recorder}.csv.gz"), ("recording", "whale")
        ).items():
            tracks[stamp].append((whale, track))

        for (hour,), row in sorted(key_rows(
            rows(f"hours/{recorder}.csv.gz"), ("hour",)
        ).items()):
            day = date(int(hour[:4]), int(hour[4:6]), int(hour[6:8]))
            group = period(day)
            week = day - timedelta(days=day.weekday())
            skip_key = (recorder, group)
            if int(row["recordings"]) != 3 or int(row["listened"]) != 3:
                skips[(*skip_key, "recorded or listened count")] += 1
                continue
            files = sorted(recordings[hour])
            if len(files) != 3:
                skips[(*skip_key, "missing recording row")] += 1
                continue
            if any(
                not lay["water_from"] <= stamp <= lay["water_until"]
                or not passes(number(record["seconds"]), 270)
                or not passes(-number(record["noise"]), 40)
                for stamp, record in files
            ):
                skips[(*skip_key, "water, length or noise")] += 1
                continue
            if period(week) != period(week + timedelta(days=6)):
                skips[(*skip_key, "week crosses period")] += 1
                continue
            yield recorder, group, day, week, hour, [
                (stamp, file_readings(recorder, stamp, record, tracks[stamp], beats, peaks, days))
                for stamp, record in files
            ]
    for (recorder, group, reason), count in sorted(skips.items()):
        print(f"hour exclusion {recorder} {group} {reason}: {count}")


def file_readings(recorder, stamp, recording, tracks, beats, peaks, days):
    day_key = recorder, stamp[:8]
    if tracks and day_key not in days:
        raise ValueError(f"missing day metadata for {recorder}/{stamp}")
    eligible = []
    for whale, track in tracks:
        key = recorder, stamp, whale
        power = number(beats[key]["power"])
        if not math.isfinite(power):
            raise ValueError(f"missing beat power for {key}")
        if not (number(track["uneven"]) >= 8 and power >= 6):
            eligible.append((key, peaks.get(key)))

    reason = None
    if days.get(day_key, {}).get("kind") == "other":
        reason = "other day"
    elif not passes(number(recording["fit"]), 70):
        reason = "fit"
    elif not eligible:
        reason = "no eligible track"
    if reason:
        return {reading: (None, reason) for reading in ("tallest", "strict")}

    result = {}
    for reading in ("tallest", "strict"):
        values = [
            value for _, peak in eligible
            if peak is not None and (value := read_peak(peak, reading)) is not None
        ]
        result[reading] = (
            (median(values), "readable") if values else (None, "no qualifying peak")
        )
    return result


def matched(positions, all_three=False):
    opening, *later = positions
    observed = [value for value in later if value is not None]
    if opening is None or not observed or (all_three and len(observed) != 2):
        return None
    return opening, mean(observed)


def by_week(cases, reading, all_three=False):
    date_rows = defaultdict(list)
    counts = Counter()
    for recorder, group, day, week, _, files in cases:
        pair = matched([result[reading][0] for _, result in files], all_three)
        if pair is not None:
            opening, later = pair
            date_rows[(recorder, group, week, day)].append((opening, later, opening - later))
            counts[(recorder, group)] += 1
    weeks = defaultdict(list)
    for (recorder, group, week, _), values in date_rows.items():
        weeks[(recorder, group, week)].append(tuple(map(mean, zip(*values))))
    result = defaultdict(dict)
    for (recorder, group, week), dates in sorted(weeks.items()):
        result[(recorder, group)][week] = tuple(map(mean, zip(*dates)))
    return result, counts


def contrasts(weeks, recorders):
    result = {}
    for recorder in recorders:
        target = list(weeks[(recorder, "Aug-Oct")].values())
        comparison = list(weeks[(recorder, "Nov-Jul")].values())
        if target and comparison:
            result[recorder] = tuple(
                mean(first) - mean(second)
                for first, second in zip(zip(*target), zip(*comparison))
            )
    return result


def interval(weeks):
    rng = random.Random(5152)
    strata = [
        [row[2] for row in weeks[(recorder, group)].values()]
        for recorder in MAIN_IDS for group in ("Aug-Oct", "Nov-Jul")
    ]
    draws = []
    for _ in range(20_000):
        values = [mean(rng.choices(stratum, k=len(stratum))) for stratum in strata]
        draws.append(mean([values[0] - values[1], values[2] - values[3]]))
    draws.sort()
    return draws[499], draws[19499]


def leave_one_week(weeks):
    results = []
    for key, values in weeks.items():
        if key[0] not in MAIN_IDS or len(values) < 2:
            continue
        for week in values:
            reduced = dict(weeks)
            reduced[key] = {other: row for other, row in values.items() if other != week}
            estimates = contrasts(reduced, MAIN_IDS)
            results.append(mean(estimates[recorder][2] for recorder in MAIN_IDS))
    return min(results), max(results)


def summary(cases, reading, all_three=False):
    label = f"{reading} all-three" if all_three else reading
    weeks, counts = by_week(cases, reading, all_three)
    estimates = contrasts(weeks, RECORDER_IDS)
    enough = True
    for recorder in RECORDER_IDS:
        for group in ("Aug-Oct", "Nov-Jul"):
            n_weeks = len(weeks[(recorder, group)])
            print(f"{label} {recorder} {group}: {counts[(recorder, group)]} matched hours, {n_weeks} weeks")
            if recorder in MAIN_IDS and n_weeks < 6:
                enough = False
        if recorder in estimates:
            opening, later, delta = estimates[recorder]
            print(f"{label} {recorder}: opening {opening:+.4f}, later {later:+.4f}, delta {delta:+.4f} ms")
    if not all(recorder in estimates for recorder in MAIN_IDS):
        return enough, None, None
    opening, later, delta = tuple(map(mean, zip(*(estimates[recorder] for recorder in MAIN_IDS))))
    print(f"{label} main: opening {opening:+.4f}, later {later:+.4f}, delta {delta:+.4f} ms")
    if label != "tallest" or not enough:
        return enough, delta, None
    lo, hi = interval(weeks)
    leave_lo, leave_hi = leave_one_week(weeks)
    print(f"tallest delta 95% interval [{lo:+.4f}, {hi:+.4f}] ms")
    print(f"tallest leave-one-week delta [{leave_lo:+.4f}, {leave_hi:+.4f}] ms")
    if delta <= -0.25 and hi < 0 and all(estimates[recorder][2] < 0 for recorder in MAIN_IDS):
        decision = "material opening enhancement"
    elif lo > 0:
        decision = "reversal, with material opening enhancement excluded"
    elif lo > -0.25:
        decision = "material opening enhancement excluded on matched hours"
    else:
        decision = "unresolved"
    return enough, delta, decision


def coverage(cases):
    for reading in ("tallest", "strict"):
        patterns = defaultdict(Counter)
        losses = defaultdict(Counter)
        for recorder, group, _, _, _, files in cases:
            values = [result[reading] for _, result in files]
            patterns[(recorder, group)]["".join(str(int(value is not None)) for value, _ in values)] += 1
            for position, (_, reason) in enumerate(values, 1):
                losses[(recorder, group, position)][reason] += 1
        for key, counts in sorted(patterns.items()):
            recorder, group = key
            parts = " ".join(f"{pattern}={counts[pattern]}" for pattern in ALL_PATTERNS)
            print(f"{reading} {recorder} {group}: {counts.total()} opportunities, {parts}")
            for position in range(1, 4):
                items = losses[(recorder, group, position)]
                fields = " ".join(f"{reason}={items[reason]}" for reason in LOSSES)
                used = sum(
                    n for pattern, n in counts.items()
                    if pattern[0] == "1" and pattern[position - 1] == "1" and pattern[1:] != "00"
                )
                print(f"  position {position}: {fields}, contributes to {used} matches")


def write_cases(path, cases):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["recorder", "period", "date", "week", "hour", "position",
                         "file", "tallest_ms", "tallest_status", "strict_ms", "strict_status"])
        for recorder, group, day, week, hour, files in cases:
            for position, (stamp, values) in enumerate(files, 1):
                writer.writerow([recorder, group, day, week, hour, position, stamp,
                                 *values["tallest"], *values["strict"]])


def examples():
    monday = date(2024, 8, 5)
    january = date(2024, 1, 8)
    for target in ((5, 5, 5), (5, 6, 6)):
        setup = [
            ("2024", period(day), day, day, "", [
                ("", {"tallest": (value, "readable")}) for value in positions
            ])
            for day, positions in ((monday, target), (january, (6, 6, 6)))
        ]
        weeks, _ = by_week(setup, "tallest")
        print(f"synthetic delta {contrasts(weeks, ['2024'])['2024'][2]:+.1f} ms")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    if args.examples:
        examples()
        return

    cases = list(opportunities())
    coverage(cases)
    enough, _, decision = summary(cases, "tallest")
    guard_enough, guard_delta, _ = summary(cases, "tallest", all_three=True)
    summary(cases, "strict")
    print("Verdict:", decision if enough else "insufficient matched weeks")
    if decision == "material opening enhancement" and (not guard_enough or guard_delta is None or guard_delta >= 0):
        print("All-three guard does not establish the same direction with sufficient coverage.")
    if args.cases:
        write_cases(args.cases, cases)


if __name__ == "__main__":
    main()

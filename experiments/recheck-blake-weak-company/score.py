"""Audit weak companion assignments at the Blake company switches in #4840."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PARENT = "experiments/recheck-crowd-pace-switches"
REPOSITORY = Path(__file__).resolve().parents[2]
DIRECTIONS = ("gain", "loss")
CATEGORIES = ("weak positive", "explicit zero", "missing")


def parent_module(filename):
    path = f"{PARENT}/{filename}"
    pinned = subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=REPOSITORY)
    local = REPOSITORY / path
    if pinned.splitlines() != local.read_bytes().splitlines():
        raise ValueError(f"Parent method differs from {BASE}: {path}")
    return run_path(str(local))


@dataclass(frozen=True)
class Case:
    track: tuple
    centre: int
    direction: str
    partner: str
    clicks: int | None
    bracket: str
    angle: str
    hum_window: bool
    previous: float
    acceleration: float
    controls: int
    baseline: float | None
    effect: float | None

    @property
    def day(self):
        return self.track[1][:8]

    @property
    def category(self):
        if self.clicks is None:
            return "missing"
        return "weak positive" if self.clicks else "explicit zero"


def minute_index(source):
    raw, lengths = {}, {}
    for recorder, _, files, _, minutes in source:
        for row in files:
            lengths[recorder, row["recording"]] = float(row["seconds"])
        for row in minutes:
            key = recorder, row["recording"], row["whale"], int(row["minute"])
            if key in raw:
                raise ValueError(f"Duplicate minute key: {key}")
            raw[key] = row
    return raw, lengths


def read_count(row):
    if row is None:
        return None
    count = int(row["clicks"])
    if count < 0:
        raise ValueError("Negative assigned click count")
    return count


def adjacent_bracket(raw, prefix, minute, length):
    neighbors = (minute - 1, minute + 1)
    if any(not 0 <= m < length for m in neighbors):
        return "outside coverage"
    counts = [read_count(raw.get((*prefix, m))) for m in neighbors]
    if None in counts:
        return "missing row"
    return "bracketed" if min(counts) > 0 else "explicit zero"


def overlap_hum(recorder, recording, centre):
    if recorder != "BLE2018-384":
        return False
    start = datetime.strptime(recording, "%Y%m%dT%H%M%SZ") + timedelta(minutes=centre - 1)
    hour = start.replace(minute=0, second=0)
    return any(
        start < hour + timedelta(minutes=end)
        and start + timedelta(minutes=3) > hour + timedelta(minutes=end - 2)
        for end in (54, 114)
    )


def collect(method, source):
    tracks = method["table"](source)
    original = method["comparisons"](tracks)
    blocks, parent = method["reduce_cases"](original)
    anchor = (len(original), sum(c[-1] is not None for c in original), len(blocks), len(parent))
    if anchor != (95, 72, 28, 21):
        raise ValueError(f"#4840 eligibility did not reproduce: {anchor}")
    expected_pooled = "+2.9765"
    actual = tuple(method["fmt"](value) for value in method["combine"](list(parent.values())))
    if actual[2] != expected_pooled:
        raise ValueError(f"#4840 pooled effect did not reproduce: {actual}")

    raw, lengths = minute_index(source)
    cases = []
    for track, centre, direction, previous, acceleration, n, baseline, effect in original:
        recorder, recording, _ = track
        companion_minute = centre + 1 if direction == "gain" else centre
        solo_minute = centre if direction == "gain" else centre + 1
        partner = tracks[track][companion_minute][0]
        prefix = recorder, recording, partner
        other = raw.get((*prefix, solo_minute))
        clicks = read_count(other)
        if clicks is not None and clicks >= 15:
            raise ValueError(f"Companion already qualified at {prefix} minute {solo_minute}")
        bracket, angle = "-", "-"
        if clicks:
            length = method["file_minutes"](recording, lengths[recorder, recording])
            bracket = adjacent_bracket(raw, prefix, solo_minute, length)
            focal = raw[(*track, solo_minute)]
            if all(row["bearing"] and row["height"] for row in (focal, other)):
                angle = ">=15" if method["separation"](focal, other) >= 15 else "<15"
            else:
                angle = "missing"
        cases.append(Case(track, centre, direction, partner, clicks, bracket, angle,
                          overlap_hum(recorder, recording, centre), previous, acceleration,
                          n, baseline, effect))
    return cases, blocks


def group(cases, blocks):
    daily = defaultdict(list)
    for case in cases:
        if case.effect is not None:
            daily[case.day, case.direction].append(case)

    full, common, kept = defaultdict(list), defaultdict(list), defaultdict(list)
    lost = Counter()
    for (day, direction), rows in sorted(daily.items()):
        key = blocks[day], direction
        original = mean(case.effect for case in rows)
        full[key].append(original)
        retained = [case.effect for case in rows if case.category != "weak positive"]
        if retained:
            common[key].append(original)
            kept[key].append(mean(retained))
        else:
            lost[direction] += 1

    return tuple({key: mean(values) for key, values in tab.items()}
                 for tab in (full, common, kept)), lost


def combine(table, block_labels):
    by_direction = []
    for direction in DIRECTIONS:
        values = [table[block, direction] for block in block_labels if (block, direction) in table]
        by_direction.append(mean(values) if values else None)
    return (*by_direction, mean(by_direction) if None not in by_direction else None)


def bootstrap(shifts, labels):
    # Use the same percentile interpolation as #4840 on paired block shifts.
    rng = Random(602564)
    values = []
    for _ in range(10000):
        value = combine(shifts, rng.choices(labels, k=len(labels)))[2]
        if value is not None:
            values.append(value)
    values.sort()
    endpoints = []
    for q in (0.025, 0.975):
        if not values:
            endpoints.append(None)
            continue
        index = q * (len(values) - 1)
        lower = int(index)
        upper = min(lower + 1, len(values) - 1)
        endpoints.append(values[lower] + (index - lower) * (values[upper] - values[lower]))
    return *endpoints, 10000 - len(values)


def fmt(value):
    return "NA" if value is None else f"{100 * value:+.4f}"


def report(method, cases, blocks, label, uncertainty=True):
    for direction in DIRECTIONS:
        arm = [case for case in cases if case.direction == direction]
        eligible = Counter(case.category for case in arm)
        matched = Counter(case.category for case in arm if case.effect is not None)
        formatted = "; ".join(f"{kind} {matched[kind]}/{eligible[kind]}" for kind in CATEGORIES)
        print(f"{label} {direction}: {sum(matched.values())}/{len(arm)} matched; {formatted}")
    weak = [case for case in cases if case.category == "weak positive"]
    print(f"{label} weak positive bracketing: {dict(sorted(Counter(c.bracket for c in weak).items()))}")
    print(f"{label} weak positive direction: {dict(sorted(Counter(c.angle for c in weak).items()))}")

    labels = sorted(set(blocks.values()))
    (full, common, kept), lost = group(cases, blocks)
    shifts = {key: kept[key] - original for key, original in common.items()}
    for row_name, table in (("original", full), ("original on common dates", common),
                            ("after exclusion", kept), ("paired shifts", shifts)):
        gain, loss, pooled = combine(table, labels)
        print(f"{label} {row_name}: gain {fmt(gain)}, loss {fmt(loss)}, pooled {fmt(pooled)}")
    print(f"{label} lost date-direction cells: gain {lost['gain']}; loss {lost['loss']}")
    print(f"{label} common blocks: gain {sum(d == 'gain' for _, d in shifts)}; "
          f"loss {sum(d == 'loss' for _, d in shifts)}")
    if not uncertainty:
        return
    lower, upper, skipped = bootstrap(shifts, labels)
    print(f"{label} pooled shift 95% interval [{fmt(lower)}, {fmt(upper)}]; skipped draws {skipped}")
    omitted = [combine(shifts, labels[:i] + labels[i + 1:])[2] for i in range(len(labels))]
    available = [value for value in omitted if value is not None]
    print(f"{label} leave-one-block-out [{fmt(min(available, default=None))}, "
          f"{fmt(max(available, default=None))}]; unavailable {len(omitted) - len(available)}")
    pooled = combine(shifts, labels)[2]
    material = (pooled is not None and lower is not None and abs(pooled) >= method["MARGIN"]
                and lower * upper > 0 and all(value is not None and value * pooled > 0 for value in omitted))
    bounded = lower is not None and -method["MARGIN"] < lower <= upper < method["MARGIN"]
    print(f"{label} material sensitivity: {material}; pooled shift bounded within margin: {bounded}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true", help="print every eligible case, including unmatched")
    args = parser.parse_args()
    method = parent_module("score.py")
    cases, blocks = collect(method, list(method["inputs"]()))
    print("Verified 13 pinned exports and reproduced #4840: 72/95 matched, 28 dates, 21 blocks.")
    report(method, cases, blocks, "Main")
    report(method, [case for case in cases if not case.hum_window], blocks, "Excluding hum window", False)
    if args.cases:
        print("recorder", "recording", "focal", "centre", "direction", "companion", "weak-side clicks",
              "category", "bracket", "direction check", "hum window", "prior change", "acceleration",
              "control count", "baseline", "signed effect", sep="\t")
        for c in cases:
            print(*c.track, c.centre, c.direction, c.partner, c.clicks, c.category, c.bracket, c.angle,
                  c.hum_window, fmt(c.previous), fmt(c.acceleration), c.controls, fmt(c.baseline),
                  fmt(c.effect), sep="\t")


if __name__ == "__main__":
    main()

"""Independently recount #4840 switch sides and paired date-block contrasts."""

from collections import defaultdict
from datetime import datetime, timedelta
from math import acos, cos, degrees, isclose, radians, sin
from pathlib import Path
from runpy import run_path
from statistics import mean

AUDIT = run_path(str(Path(__file__).with_name("score.py")))


def records(source, eligible):
    by_partner = defaultdict(list)
    duration = {}
    for recorder, _, recordings, _, minutes in source:
        for row in recordings:
            duration[recorder, row["recording"]] = float(row["seconds"])
        for row in minutes:
            key = recorder, row["recording"], row["whale"]
            if key in eligible:
                by_partner[key].append(row)
    return by_partner, duration


def row_at(rows, minute):
    hits = [row for row in rows if int(row["minute"]) == minute]
    assert len(hits) <= 1
    return hits[0] if hits else None


def signed_date_changes(data, keys, cases):
    grouped = {}
    for day, direction in keys:
        before, after = [], []
        for key, effect in data.items():
            if key[0][1][:8] == day and key[2] == direction:
                before.append(effect)
                if cases[key].clicks in (0, None):
                    after.append(effect)
        grouped[day, direction] = (mean(before), mean(after) if after else None)
    return grouped


def close(first, second):
    if first is None or second is None:
        assert first is second
    else:
        assert isclose(first, second, abs_tol=1e-12), (first, second)


def compare_angles(focal, companion):
    if "" in (focal["bearing"], focal["height"], companion["bearing"], companion["height"]):
        return "missing"
    a, b = radians(float(focal["height"])), radians(float(companion["height"]))
    gap = radians(float(focal["bearing"]) - float(companion["bearing"]))
    product = sin(a) * sin(b) + cos(a) * cos(b) * cos(gap)
    angle = round(degrees(acos(max(-1, min(1, product)))), 1)
    return ">=15" if angle >= 15 else "<15"


def main():
    method = AUDIT["parent_module"]("score.py")
    alternate = AUDIT["parent_module"]("check.py")
    source = list(method["inputs"]())
    original, blocks = AUDIT["collect"](method, source)
    cases = {(c.track, c.centre, c.direction): c for c in original}
    tracks = alternate["check_minutes"](source)
    counts, effects = alternate["check_cases"](tracks)
    assert set(counts) == set(cases)
    assert set(effects) == {key for key, case in cases.items() if case.effect is not None}

    relevant = {c.track for c in original} | {(*c.track[:2], c.partner) for c in original}
    rows, length = records(source, relevant)
    for key, case in cases.items():
        track, m, direction = key
        hours = datetime.strptime(track[1], "%Y%m%dT%H%M%SZ")
        maximum = min(hours.replace(hour=0, minute=0, second=0) + timedelta(days=1),
                      hours + timedelta(seconds=length[track[:2]]))
        assert counts[key] == case.controls
        close(effects.get(key), case.effect)
        solo = m + (direction == "loss")
        partner = tracks[track][m + (direction == "gain")][0]
        assert partner == case.partner
        sequence = rows[(*track[:2], partner)]
        entry = row_at(sequence, solo)
        clicks = None if entry is None else int(entry["clicks"])
        assert clicks == case.clicks
        windows = [hours + timedelta(minutes=j) for j in (m - 1, m, m + 1)]
        hum = track[0] == "BLE2018-384" and any(
            start.minute in (52, 53) or (start.minute == 51 and start.second > 0)
            for start in windows
        )
        assert hum == case.hum_window
        if not clicks:
            continue
        left, right = row_at(sequence, solo - 1), row_at(sequence, solo + 1)
        if solo == 0 or hours + timedelta(minutes=solo + 2) > maximum:
            witness = "outside coverage"
        elif left is None or right is None:
            witness = "missing row"
        elif int(left["clicks"]) and int(right["clicks"]):
            witness = "bracketed"
        else:
            witness = "explicit zero"
        assert witness == case.bracket
        assert compare_angles(row_at(rows[track], solo), entry) == case.angle

    directions = ("gain", "loss")
    dates = sorted({key[0][1][:8] for key in effects})
    calendar = {}
    previous = None
    for day in dates:
        current = datetime.strptime(day, "%Y%m%d")
        if previous is None or (current - previous).days != 1:
            block = day
        calendar[day] = block
        previous = current
    assert calendar == blocks

    def verify_group(retain_hum):
        selected = {key: v for key, v in effects.items() if retain_hum or not cases[key].hum_window}
        keys = {(key[0][1][:8], key[2]) for key in selected}
        date_means = signed_date_changes(selected, keys, cases)
        expected_full, expected_original, expected_after = [defaultdict(list) for _ in range(3)]
        no_support = defaultdict(int)
        for (day, direction), (before, after) in date_means.items():
            block = (calendar[day], direction)
            expected_full[block].append(before)
            if after is not None:
                expected_original[block].append(before)
                expected_after[block].append(after)
            else:
                no_support[direction] += 1
        reportable = [case for case in original if retain_hum or not case.hum_window]
        values, lost = AUDIT["group"](reportable, blocks)
        for table, expected in zip(values, (expected_full, expected_original, expected_after)):
            assert table.keys() == expected.keys()
            for key, readings in expected.items():
                close(table[key], mean(readings))
        assert all(lost[d] == no_support[d] for d in directions)
        return [mean(mean(expected_after[key]) - mean(expected_original[key])
                     for key in expected_after if key[1] == d) for d in directions]

    main_shifts = verify_group(True)
    verify_group(False)
    print(f"Independent recount agrees: {len(counts)} eligible, {len(effects)} matched, "
          f"{sum(bool(c.clicks) for c in original)} weak positives.")
    print("Independent paired shifts: " + ", ".join(
        f"{d} {100 * shift:+.4f}" for d, shift in zip(directions, main_shifts)
    ))


if __name__ == "__main__":
    main()

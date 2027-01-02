"""Rebuild the GPS panel and recount every saved rank from source locators."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from hashlib import file_digest
from itertools import combinations
import json
import math
from pathlib import Path
import sys

EXPECTED = "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"
WINDOWS = [
    ("2007-03-27", "2007-04-02"), ("2007-04-02", "2007-04-07 20:00"),
    ("2007-04-07 20:00", "2007-05-20"), ("2008-04-20", "2008-04-29 16:00"),
    ("2008-04-29 16:00", "2008-05-20"), ("2008-06-28", "2008-08-01"),
]
STEP = timedelta(hours=1)
ORIGIN = datetime(1970, 1, 1, tzinfo=timezone.utc)


def utc(value):
    converted = datetime.fromisoformat(value)
    return converted if converted.tzinfo else converted.replace(tzinfo=timezone.utc)


def bound(value, lower, upper):
    return max(lower, min(upper, value))


def average(values):
    return sum(values, Fraction(0)) / len(values)


def load_gps(path):
    with path.open("rb") as data:
        assert file_digest(data, "sha256").hexdigest() == EXPECTED
    survivors = {}
    conflicts = defaultdict(lambda: [defaultdict(set), defaultdict(set)])
    with path.open(encoding="utf-8-sig", newline="") as data:
        reader = csv.reader(data)
        columns = {column: i for i, column in enumerate(next(reader))}
        for line, row in enumerate(reader, 2):
            entry = {column: row[i].strip() for column, i in columns.items()}
            if entry["visible"].lower() == "false" or entry["manually-marked-outlier"].lower() == "true":
                continue
            person = entry["individual-local-identifier"]
            device = entry["tag-local-identifier"]
            if not person or not device:
                continue
            try:
                longitude = float(entry["location-long"])
                latitude = float(entry["location-lat"])
                satellites = float(entry["gps:satellite-count"])
            except ValueError:
                continue
            if not (-180 <= longitude <= 180 and -90 <= latitude <= 90 and 5 <= satellites < math.inf):
                continue
            moment = utc(entry["timestamp"])
            conflicts[moment][0][person].add(device)
            conflicts[moment][1][device].add(person)
            xy = complex((longitude + 111.5)*111.195*math.cos(math.pi*27.5/180),
                         (latitude - 27.5)*111.195)
            survivors[moment, person, device] = (xy, line)
    return [(stamp, person, device, *values) for (stamp, person, device), values in sorted(survivors.items())
            if len(conflicts[stamp][0][person]) == len(conflicts[stamp][1][device]) == 1]


def samples_for_window(fixes, start, end, limit):
    candidates = defaultdict(dict)
    last = {}
    for moment, person, device, xy, line in fixes:
        if not start <= moment < end:
            continue
        key = (person, device)
        rounded = moment.replace(minute=0, second=0, microsecond=0)
        if rounded == moment:
            candidates[rounded][key] = (xy, [line])
        if key in last:
            previous, old, old_line = last[key]
            delta = moment - previous
            if delta <= limit:
                h = previous.replace(minute=0, second=0, microsecond=0) + STEP
                while h < moment:
                    weight = (h - previous) / delta
                    candidates[h][key] = ((1-weight)*old + weight*xy, [old_line, line])
                    h += STEP
        last[key] = (moment, xy, line)
    for hour, appearances in candidates.items():
        people, tags = (Counter(key[i] for key in appearances) for i in (0, 1))
        candidates[hour] = {key: data for key, data in appearances.items()
                            if people[key[0]] == tags[key[1]] == 1}
    return candidates


def construct(fixes, minutes):
    cases = {}
    membership = defaultdict(set)
    for number, dates in enumerate(WINDOWS):
        start, end = map(utc, dates)
        frame = samples_for_window(fixes, start, end, timedelta(minutes=minutes))
        for moment, observations in frame.items():
            next_positions = frame.get(moment + STEP, {})
            seconds = int((moment - ORIGIN).total_seconds())
            for a, b in combinations(sorted(observations), 2):
                initial = observations[b][0] - observations[a][0]
                if abs(initial) > 5:
                    continue
                whales = (a[0], b[0])
                membership[number].update(whales)
                sources = [observations[a][1], observations[b][1]]
                final = None
                if a in next_positions and b in next_positions:
                    final = next_positions[b][0] - next_positions[a][0]
                    sources.extend((next_positions[a][1], next_positions[b][1]))
                cases[number, seconds, whales] = ([a[1], b[1]], sources, initial, final)
    return cases, membership


def populations(membership):
    group = {}
    for i in range(len(WINDOWS)):
        view = {i}
        while True:
            whales = set.union(set(), *(membership[k] for k in view))
            widened = view | {index for index, animals in membership.items() if whales & animals}
            if widened == view:
                break
            view = widened
        group[str(i)] = min(view)
    return group


def quantities(start, end, disk, floor):
    r, s = abs(start), abs(end)
    if min(r, s) <= floor:
        return None
    heading = math.atan2(end.imag, end.real) - math.atan2(start.imag, start.real)
    angle = abs(math.remainder(heading, 2*math.pi))
    radial = abs(s-r)
    distance = abs(end-start)
    cosine = r*r + s*s - 2*r*s*math.cos(angle)
    assert math.isclose(distance**2, cosine, abs_tol=1e-10)
    transverse = math.sqrt(max(0, 2*r*s*(1-math.cos(angle)))) if angle >= 1e-5 else (
        math.sqrt(r*s) * abs(complex(math.cos(angle)-1, math.sin(angle))))
    error = math.asin(disk/r) + math.asin(disk/s)
    low = bound(angle - error, 0, math.pi)
    high = bound(angle + error, 0, math.pi)
    lower_t = math.sqrt((r-disk)*(s-disk)) * math.hypot(math.cos(low)-1, math.sin(low))
    upper_t = math.sqrt((r+disk)*(s+disk)) * math.hypot(math.cos(high)-1, math.sin(high))
    return ((angle, low, high), (transverse, lower_t, upper_t), (radial,),
            (distance, max(0, distance-2*disk), distance+2*disk))


def sign(a, b, intervals):
    if intervals:
        return int(a[1] > b[2]) - int(b[1] > a[2])
    return int(a[0]-b[0] > 1e-10) - int(b[0]-a[0] > 1e-10)


def verify(panel, raw, membership, disk, floor):
    data = {}
    counts = Counter()
    kept = defaultdict(list)
    assert len(raw) == len(panel["hours"])
    for hour in panel["hours"]:
        dyad = tuple(hour["whales"])
        key = (hour["window"], hour["hour"], dyad)
        tags, sources, start, end = raw[key]
        assert tags == hour["tags"] and sources == hour["fixes"]
        assert hour["group"] == membership[str(hour["window"])]
        for new, stored in ((start, hour["v0"]), (end, hour["v1"])):
            if new is None:
                assert stored is None
            else:
                assert abs(new-complex(*stored)) < 1e-10
        values = quantities(start, end, disk, floor) if end is not None else None
        fate = "missing endpoint" if end is None else "uncertain range" if values is None else "covered"
        assert fate == hour["fate"]
        counts[fate] += 1
        if values is None:
            assert hour["metrics"] is None
            continue
        for label, values_for_metric in zip("ATRD", values):
            assert math.isclose(values_for_metric[0], hour["metrics"][label], abs_tol=1e-10)
            if len(values_for_metric) == 3:
                for i in (0, 1):
                    assert math.isclose(values_for_metric[i+1], hour["metrics"][label+"_bounds"][i],
                                        abs_tol=1e-10)
        data[hour["id"]] = (set(sum(sources, [])), values)
        kept[key[0], dyad].append(hour["id"])
    compare_by_id = {tuple(row["ids"]): row for row in panel["ranks"]}
    assert len(compare_by_id) == sum(len(ids)*(len(ids)-1)//2 for ids in kept.values())
    raw_counts = Counter()
    strict_inversions = Counter()
    cells, robust = defaultdict(lambda: [[], []]), defaultdict(lambda: [[], []])
    for (window, dyad), ids in kept.items():
        group = membership[str(window)]
        for a, b in combinations(ids, 2):
            fix_a, va = data[a]
            fix_b, vb = data[b]
            saved = compare_by_id[a, b]
            assert saved["group"] == group
            if fix_a & fix_b:
                assert saved["fate"] == "shared fix" and saved["labels"] is None
                raw_counts["shared fix"] += 1
                continue
            order = sign(va[3], vb[3], True)
            if not order:
                assert saved["fate"] == "reference indeterminate" and saved["labels"] is None
                raw_counts["reference indeterminate"] += 1
                continue
            labels = [order] + [order*sign(va[metric], vb[metric], use_bounds)
                                for use_bounds in (False, True) for metric in (0, 1)]
            assert labels == saved["labels"] and saved["fate"] == "resolved"
            raw_counts["resolved"] += 1
            for method, label, cell in zip(("angular", "scaled"), labels[1:3], cells[group, dyad]):
                raw_counts[f"{method} {label}"] += 1
                cell.append(Fraction(1-label, 2))
            if labels[4] == -1:
                strict_inversions[str(group)] += 1
            if labels[3] and labels[4]:
                for label, cell in zip(labels[3:], robust[group, dyad]):
                    cell.append(Fraction(1-label, 2))
    summary = panel["summary"]
    assert dict(raw_counts) == summary["comparisons"]
    assert dict(strict_inversions) == summary["strict_inversions"]
    for method, cell_table in (("nominal", cells), ("robust", robust)):
        grouped = defaultdict(list)
        for (group, _), pair in cell_table.items():
            grouped[str(group)].append((len(pair[0]), average(pair[0]), average(pair[1])))
        aggregates = []
        stats = summary[method]
        assert set(stats["groups"]) == set(grouped)
        for group, dyads in grouped.items():
            observed = stats["groups"][group]
            assert observed["dyads"] == len(dyads)
            assert observed["comparisons"] == sum(r[0] for r in dyads)
            result = [average([row[i] for row in dyads]) for i in (1, 2)]
            aggregates.append(result)
            assert all(math.isclose(float(a), b, abs_tol=1e-12) for a, b in zip(result, observed["errors"]))
        if aggregates:
            actual = [float(average(list(column))) for column in zip(*aggregates)]
            assert all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip(actual, stats["errors"]))
        else:
            assert stats["errors"] is None
    for name, count in counts.items():
        assert summary["coverage"][name] == count
    return raw_counts["resolved"]


def main(gps, cases):
    result = json.loads(Path(cases).read_text(encoding="utf-8"))
    fixes = load_gps(Path(gps))
    first, participants = construct(fixes, 90)
    membership = populations(participants)
    assert membership == result["links"]
    settings = [("primary", first, 0.10, 0.20), ("exact", first, 0.0, 0.20),
                ("wider disk", first, 0.20, 0.40),
                ("60-minute brackets", construct(fixes, 60)[0], 0.10, 0.20)]
    for name, hours, error, floor in settings:
        total = verify(result["settings"][name], hours, membership, error, floor)
        print(f"Independent {name}: {len(hours)} hour dispositions, {total} resolved orders agree")


if __name__ == "__main__":
    main(*sys.argv[1:])

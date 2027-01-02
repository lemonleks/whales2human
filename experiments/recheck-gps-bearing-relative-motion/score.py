"""Compare two bearing-based rankings with relative GPS displacement."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import file_digest
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import mean

DIGEST = "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"
BOUNDARIES = (
    ("2007-03-27", "2007-04-02"), ("2007-04-02", "2007-04-07 20:00"),
    ("2007-04-07 20:00", "2007-05-20"), ("2008-04-20", "2008-04-29 16:00"),
    ("2008-04-29 16:00", "2008-05-20"), ("2008-06-28", "2008-08-01"),
)
SETTINGS = {
    "primary": (0.10, 0.20, 90), "exact": (0.0, 0.20, 90),
    "wider disk": (0.20, 0.40, 90), "60-minute brackets": (0.10, 0.20, 60),
}


def epoch(value):
    stamp = datetime.fromisoformat(value)
    return (stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)).timestamp()


def read_fixes(path):
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected GPS checksum")
    counts = Counter()
    devices, individuals = defaultdict(set), defaultdict(set)
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            counts["source rows"] += 1
            whale, tag = (row[key].strip() for key in
                          ("individual-local-identifier", "tag-local-identifier"))
            try:
                longitude, latitude, satellites = (float(row[key]) for key in
                    ("location-long", "location-lat", "gps:satellite-count"))
            except ValueError:
                counts["quality excluded"] += 1
                continue
            passing = (whale and tag and -180 <= longitude <= 180 and -90 <= latitude <= 90
                       and math.isfinite(satellites) and satellites >= 5
                       and row["visible"].strip().lower() != "false"
                       and row["manually-marked-outlier"].strip().lower() != "true")
            if not passing:
                counts["quality excluded"] += 1
                continue
            timestamp = epoch(row["timestamp"])
            key = (whale, tag, timestamp)
            counts["duplicate replaced"] += key in rows
            x = (longitude + 111.5) * 111.195 * math.cos(math.radians(27.5))
            y = (latitude - 27.5) * 111.195
            rows[key] = (x, y, line)
            devices[whale, timestamp].add(tag)
            individuals[tag, timestamp].add(whale)
    tracks = defaultdict(list)
    for (whale, tag, timestamp), fix in rows.items():
        if len(devices[whale, timestamp]) == len(individuals[tag, timestamp]) == 1:
            tracks[whale, tag].append((timestamp, *fix))
        else:
            counts["conflicting fixes excluded"] += 1
    return {key: sorted(fixes) for key, fixes in tracks.items()}, dict(counts)


def at_hour(fixes, times, hour, max_gap):
    index = bisect_left(times, hour)
    if index < len(fixes) and times[index] == hour:
        _, x, y, line = fixes[index]
        return x, y, (line,)
    if index == 0 or index == len(fixes) or times[index] - times[index-1] > max_gap:
        return None
    a, b = fixes[index-1:index+1]
    weight = (hour - a[0]) / (b[0] - a[0])
    return (a[1] + weight*(b[1] - a[1]), a[2] + weight*(b[2] - a[2]), (a[3], b[3]))


def build_hours(tracks, max_minutes):
    positions, participants, intervals = {}, defaultdict(set), []
    for window, (start, end) in enumerate(BOUNDARIES):
        start, end = int(epoch(start)), int(epoch(end))
        for (whale, tag), entire_track in tracks.items():
            fixes = [fix for fix in entire_track if start <= fix[0] < end]
            if not fixes:
                continue
            times = [fix[0] for fix in fixes]
            first = math.ceil(times[0] / 3600) * 3600
            last = math.floor(times[-1] / 3600) * 3600
            for hour in range(first, last + 1, 3600):
                result = at_hour(fixes, times, hour, 60 * max_minutes)
                if result is not None:
                    positions.setdefault(hour, {})[whale, tag] = result
        for hour in range(start, end, 3600):
            candidates = positions.get(hour, {})
            whales = Counter(whale for whale, _ in candidates)
            tags = Counter(tag for _, tag in candidates)
            positions[hour] = {key: value for key, value in candidates.items()
                               if whales[key[0]] == tags[key[1]] == 1}
        for hour in range(start, end, 3600):
            following = positions.get(hour + 3600, {}) if hour + 3600 < end else {}
            for (key_a, a0), (key_b, b0) in combinations(sorted(positions[hour].items()), 2):
                v0 = (b0[0] - a0[0], b0[1] - a0[1])
                if math.hypot(*v0) > 5:
                    continue
                participants[window].update((key_a[0], key_b[0]))
                case = {"window": window, "hour": hour, "whales": [key_a[0], key_b[0]],
                        "tags": [key_a[1], key_b[1]], "v0": list(v0), "v1": None,
                        "fixes": [list(a0[2]), list(b0[2])]}
                if key_a in following and key_b in following:
                    a1, b1 = following[key_a], following[key_b]
                    case["v1"] = [b1[0] - a1[0], b1[1] - a1[1]]
                    case["fixes"].extend((list(a1[2]), list(b1[2])))
                intervals.append(case)
    return intervals, participants


def linked_windows(participants):
    links = {index: index for index in range(len(BOUNDARIES))}
    for i, j in combinations(links, 2):
        if participants[i] & participants[j]:
            earlier, later = sorted((links[i], links[j]))
            links = {k: earlier if v == later else v for k, v in links.items()}
    return links


def measure(v0, v1, disk, floor):
    r0, r1 = math.hypot(*v0), math.hypot(*v1)
    if min(r0, r1) <= floor:
        return None
    x0, y0 = v0
    x1, y1 = v1
    a = math.atan2(abs(x0*y1 - y0*x1), x0*x1 + y0*y1)
    t = 2 * math.sqrt(r0*r1) * math.sin(a/2)
    d = math.hypot(x1-x0, y1-y0)
    r = abs(r1-r0)
    if not math.isclose(d*d, t*t + r*r, abs_tol=1e-10):
        raise ArithmeticError("Decomposition failed")
    angle_error = math.asin(disk/r0) + math.asin(disk/r1)
    alo, ahi = max(0, a-angle_error), min(math.pi, a+angle_error)
    tlo = 2 * math.sqrt((r0-disk)*(r1-disk)) * math.sin(alo/2)
    thi = 2 * math.sqrt((r0+disk)*(r1+disk)) * math.sin(ahi/2)
    return {"A": a, "T": t, "R": r, "D": d,
            "A_bounds": [alo, ahi], "T_bounds": [tlo, thi],
            "D_bounds": [max(0, d-2*disk), d+2*disk]}


def interval_order(x, y):
    if x[0] > y[1]:
        return 1
    if x[1] < y[0]:
        return -1
    return 0


def nominal_order(x, y):
    difference = x-y
    return 1 if difference > 1e-10 else -1 if difference < -1e-10 else 0


def compare(first, second):
    reference = interval_order(first["D_bounds"], second["D_bounds"])
    if reference == 0:
        return None
    return [reference,
            *(reference * nominal_order(first[name], second[name]) for name in ("A", "T")),
            *(reference * interval_order(first[name+"_bounds"], second[name+"_bounds"])
              for name in ("A", "T"))]


def probes():
    def arc(radius0, radius1, degrees):
        angle = math.radians(degrees)
        return measure((radius0, 0), (radius1*math.cos(angle), radius1*math.sin(angle)),
                       0.1, 0.2)

    results = [
        compare(arc(2, 2, 15), arc(2, 2, 35)),
        compare(arc(0.8, 0.8, 60), arc(4, 4, 30)),
        compare(arc(1, 3, 0), arc(2, 2, 25)),
    ]
    if results != [[-1, 1, 1, 1, 1], [-1, -1, 1, -1, 1], [1, -1, -1, -1, -1]]:
        raise ValueError(f"Synthetic order checks failed: {results}")


def evaluate(intervals, links, disk, floor):
    counts, pair_counts = Counter(), Counter()
    by_dyad_window, rows = defaultdict(list), []
    groups, robust_groups = defaultdict(list), defaultdict(list)
    robust_inversions = Counter()
    covered_whales, covered_windows, covered_dyads = set(), set(), set()
    for index, raw in enumerate(intervals):
        row = {**raw, "group": links[raw["window"]]}
        v0, v1 = row["v0"], row["v1"]
        metrics = measure(v0, v1, disk, floor) if v1 is not None else None
        fate = "missing endpoint" if v1 is None else "uncertain range" if metrics is None else "covered"
        row.update({"id": index, "fate": fate, "metrics": metrics})
        counts[fate] += 1
        rows.append(row)
        if metrics is not None:
            dyad = tuple(row["whales"])
            counts["zero reference"] += metrics["D"] == 0
            counts["zero swing"] += metrics["A"] == 0
            covered_whales.update(dyad)
            covered_windows.add(row["window"])
            covered_dyads.add(dyad)
            by_dyad_window[row["window"], dyad].append(row)
    comparisons = []
    for (window, dyad), cases in by_dyad_window.items():
        for a, b in combinations(cases, 2):
            ref_a = {line for endpoint in a["fixes"] for line in endpoint}
            ref_b = {line for endpoint in b["fixes"] for line in endpoint}
            comparison = {"ids": [a["id"], b["id"]], "group": links[window], "labels": None}
            comparisons.append(comparison)
            if ref_a & ref_b:
                comparison["fate"] = "shared fix"
            else:
                labels = compare(a["metrics"], b["metrics"])
                comparison["fate"] = "reference indeterminate" if labels is None else "resolved"
                comparison["labels"] = labels
                if labels is not None:
                    groups[links[window], dyad].append(labels[1:3])
                    pair_counts["angular "+str(labels[1])] += 1
                    pair_counts["scaled "+str(labels[2])] += 1
                    if labels[4] == -1:
                        robust_inversions[links[window]] += 1
                    if labels[3] and labels[4]:
                        robust_groups[links[window], dyad].append(labels[3:5])
            pair_counts[comparison["fate"]] += 1
    reuse = Counter(line for row in rows if row["fate"] == "covered"
                    for line in {line for ids in row["fixes"] for line in ids})
    compared_hours = {i for case in comparisons if case["labels"] is not None for i in case["ids"]}
    summary = {
        "coverage": dict(counts), "comparisons": dict(pair_counts),
        "covered_windows": len(covered_windows), "covered_dyads": len(covered_dyads),
        "covered_individuals": len(covered_whales), "covered_fixes": len(reuse),
        "reused_fixes": sum(n > 1 for n in reuse.values()),
        "resolved_hours": len(compared_hours),
        "nominal": rates(groups), "robust": rates(robust_groups),
        "strict_inversions": dict(robust_inversions),
    }
    return {"summary": summary, "hours": rows, "ranks": comparisons}


def rates(by_dyad):
    grouped = defaultdict(list)
    for (group, _), labels in by_dyad.items():
        averages = [mean((1-result)/2 for result in col) for col in zip(*labels)]
        grouped[group].append((len(labels), *averages))
    groups = {group: {"comparisons": sum(row[0] for row in rows), "dyads": len(rows),
                      "errors": [mean(row[column] for row in rows) for column in (1, 2)]}
              for group, rows in sorted(grouped.items())}
    values = [group["errors"] for group in groups.values()]
    overall = [mean(column) for column in zip(*values)] if values else None
    deletions = {group: mean(val["errors"][0]-val["errors"][1] for key, val in groups.items()
                             if key != group) for group in groups} if len(groups) > 1 else {}
    return {"groups": groups, "errors": overall, "delete_group_gain": deletions}


def report(name, summary):
    counts = summary["comparisons"]
    errors = summary["nominal"]["errors"]
    robust = summary["robust"]
    print(f"{name}: {summary['coverage'].get('covered', 0)} hours, "
          f"{counts.get('resolved', 0)} resolved orders, "
          f"{sum(summary['strict_inversions'].values())} strict transverse inversions")
    if errors is not None:
        print(f"{name} weighted error: angular {errors[0]:.6f}, scaled {errors[1]:.6f}, "
              f"reduction {errors[0]-errors[1]:+.6f}")
    if robust["errors"] is not None:
        print(f"{name} robust common subset: "
              f"{sum(g['comparisons'] for g in robust['groups'].values())} orders, "
              f"errors {robust['errors'][0]:.6f} vs {robust['errors'][1]:.6f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gps", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    probes()
    tracks, input_counts = read_fixes(args.gps)
    intervals, participants = build_hours(tracks, 90)
    groups = linked_windows(participants)
    bundle = {"input": input_counts, "links": groups, "settings": {}}
    for name, (disk, floor, minutes) in SETTINGS.items():
        evaluated_hours = intervals if minutes == 90 else build_hours(tracks, minutes)[0]
        evaluation = evaluate(evaluated_hours, groups, disk, floor)
        bundle["settings"][name] = evaluation
        report(name, evaluation["summary"])
    primary = bundle["settings"]["primary"]["summary"]["nominal"]
    support = sum(row["comparisons"] >= 10 for row in primary["groups"].values()) >= 2
    if not support:
        verdict = "insufficient coverage"
    elif primary["errors"][0] - primary["errors"][1] >= 0.05 and min(primary["delete_group_gain"].values()) > 0:
        verdict = "range-scaled ranking better in this panel"
    else:
        verdict = "planned improvement not demonstrated"
    bundle["verdict"] = verdict
    print(f"Verdict: {verdict}")
    args.cases.write_text(json.dumps(bundle, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

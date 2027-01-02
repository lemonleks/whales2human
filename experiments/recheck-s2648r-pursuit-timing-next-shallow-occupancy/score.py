"""Score the frozen T-553 pursuit timing forecast on the pinned public extracts."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import random
import statistics
import subprocess

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
EXTRACT = "experiments/dc-blackfish-audit/extract/"
FILES = {
    "minute": (EXTRACT + "s2648r_mtabs_c2b.csv.gz", "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"),
    "audit": (EXTRACT + "s2648r_audit_rc_buzz.csv.gz", "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
    "flags": ("experiments/tagged-course/norway/headings.csv.gz", "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"),
}
ROSTER = {
    "2009-05-21": "sw09_141a", "2009-05-22": "sw09_142a",
    "2009-06-09": "sw09_160a", "2010-05-27": "sw10_147a",
    "2010-05-29": "sw10_149a sw10_150a", "2016-05-05": "sw16_126a",
    "2016-05-10": "sw16_131a", "2016-05-13": "sw16_134b sw16_136a",
    "2017-06-28": "sw17_179a", "2017-06-29": "sw17_180a",
    "2017-07-01": "sw17_182a", "2017-07-03": "sw17_184a",
    "2017-07-05": "sw17_186a sw17_186b", "2017-07-07": "sw17_188a",
    "2017-07-10": "sw17_191a", "2019-08-29": "sw19_241a",
    "2019-09-01": "sw19_244a sw19_245a", "2019-09-11": "sw19_254a sw19_255c",
    "2019-09-16": "sw19_259a sw19_259b",
}
MINUTE = 60_000
TOLERANCE = 50
EPOCH = datetime(1970, 1, 1)
FEATURES = (
    "arrival_m", "arrival_minus_offset_minus_3_m", "dive_min", "max_m", "mean_m",
    "deep_min", "deep_span_min", "terminal_ascent_min", "prior_shallow_min",
    "deployment_age_min", "deep_buzz_count", "deep_buzz_union_s", "deep_rc_union_s",
    "mean_deep_buzz_position",
)


def number(value):
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        return None
    return parsed if parsed.is_finite() else None


def millis(value):
    parsed = number(value)
    return round(parsed * 1000) if parsed is not None else None


def read_source(name, key):
    path, digest = FILES[name]
    data = subprocess.check_output(["git", "show", f"{PIN}:{path}"])
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong digest for {path}")
    tags = defaultdict(list)
    rows = csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8")))
    for line, row in enumerate(rows, 2):
        tags[row[key]].append((line, row))
    return tags


def load_inputs():
    minutes = {}
    metadata = {}
    audit = {}
    for tag, rows in read_source("minute", "ind").items():
        minutes[tag] = [
            (millis(r["sfromtot"]), number(r["depth_mean"]), number(r["nBUZZ"]), r["Session"])
            for _, r in rows
        ]
    for tag, rows in read_source("flags", "tag").items():
        metadata[tag] = []
        for _, row in rows:
            timestamp = datetime.fromisoformat(row["start_utc"]) - EPOCH
            elapsed = round(timestamp / timedelta(milliseconds=1))
            metadata[tag].append((elapsed, row["session"], row["sonar"]))
    for tag, rows in read_source("audit", "ind").items():
        audit[tag] = [
            (line, r["label"], millis(r["sfromtot"]), millis(r["duration"]), millis(r["GMTtime"]))
            for line, r in rows if r["label"] in {"RC", "BUZZ"}
        ]
    return minutes, metadata, audit


def load_tag(mrows, headings, events):
    if any(start is None or start < 0 for _, _, start, _, _ in events):
        return "invalid audit start"
    offsets = [utc - start for _, _, start, _, utc in events if utc is not None]
    if not offsets:
        return "unknown UTC origin"
    origin = round(statistics.median(offsets))
    if any(abs(offset - origin) > 1000 for offset in offsets):
        return "inconsistent UTC origin"
    if any(row[0] is None for row in mrows):
        return "invalid elapsed minute"
    by_timestamp = {time: (sess, flag) for time, sess, flag in headings}
    if len(by_timestamp) != len(headings) or len(set(row[0] for row in mrows)) != len(mrows):
        return "duplicate minute clock"
    stop_seen = [time for time, session, flag in headings if (session, flag) != ("Baseline", "no")]
    stop = min(stop_seen, default=max(by_timestamp) + MINUTE)
    stop_reason = "exposure/label cutoff" if stop_seen else "end of coverage"
    first = min(r[0] for r in mrows)
    present = set()
    seen = set()
    grid = {}
    for elapsed, depth, count, session in mrows:
        slot = round(Fraction(elapsed - first, MINUTE))
        if abs(first + slot * MINUTE - elapsed) > TOLERANCE:
            continue
        if slot in present:
            return "duplicate minute slot"
        present.add(slot)
        predicted = elapsed + origin
        matches = [key for key in range(predicted - TOLERANCE, predicted + TOLERANCE + 1)
                   if key in by_timestamp]
        if len(matches) != 1:
            continue
        clock = matches[0]
        if clock in seen:
            return "duplicate heading match"
        seen.add(clock)
        conditions = by_timestamp[clock]
        if (conditions != (session, "no") or clock >= stop
                or clock + MINUTE > stop + TOLERANCE or depth is None):
            continue
        grid[slot] = (depth, count)
    unique = {}
    for line, label, start, length, _ in events:
        unique.setdefault((label, start, length), line)
    rc = [(start, length) for label, start, length in unique if label == "RC"]
    buzz = [(start, length, line) for (label, start, length), line in unique.items()
            if label == "BUZZ"]
    return grid, first, origin, stop, stop_reason, rc, buzz


def union_length(intervals, bins):
    union = 0
    for left, right in bins:
        edge = left
        for start, end in intervals:
            start, end = max(left, edge, start), min(right, end)
            if start < end:
                union += end - start
                edge = end
    return union


def position_feature(starts, left, right):
    return sum(start - left for start in starts) / (len(starts) * (right - left))


def remaining_bounds(known, observed):
    return known, known + 12 - observed


def construct(inputs):
    minute, metadata, audit = inputs
    cases = []
    excluded = []
    for group, tags in ROSTER.items():
        for tag in tags.split():
            parsed = load_tag(minute[tag], metadata[tag], audit[tag])
            if isinstance(parsed, str):
                excluded.append({"group": group, "tag": tag, "reason": parsed})
                continue
            grid, first, origin, stop, stop_reason, rc, buzz = parsed
            for at, (arrival, _) in sorted(grid.items()):
                if arrival > 10 or at - 1 not in grid or grid[at - 1][0] <= 10:
                    continue
                beginning = at - 1
                while beginning - 1 in grid and grid[beginning - 1][0] > 10:
                    beginning -= 1
                dive = list(range(beginning, at))
                deep = [slot for slot in dive if grid[slot][0] >= 100]
                before = range(beginning - 12, beginning)
                case = {"case": f"{tag}:{first + at * MINUTE}", "group": group, "tag": tag,
                        "return_ms": first + at * MINUTE, "dive_start_ms": first + beginning * MINUTE}
                cases.append(case)
                if beginning - 1 not in grid:
                    case["reason"] = "run continuity"
                    continue
                if len(dive) < 10 or not deep:
                    case["reason"] = "excursion length/depth"
                    continue
                if any(slot not in grid for slot in before):
                    case["reason"] = "pre-dive history"
                    continue
                deep_set = set(deep)
                marks = sorted((start, length, line) for start, length, line in buzz
                               if (start - first) // MINUTE in deep_set)
                starts = [start for start, _, _ in marks]
                observed_end = first + (at + 1) * MINUTE
                if (len(marks) < 2 or len(starts) != len(set(starts))
                    or any(length is None or length <= 0 or start + length > observed_end
                           for start, length, _ in marks)
                    or any((length is None or length <= 0) and start < first + at * MINUTE
                           for start, length in rc)):
                    case["reason"] = "audit support"
                    continue
                bins = [(first + j * MINUTE, first + (j + 1) * MINUTE) for j in deep]
                rc_duration = union_length(sorted((start, min(start + length, observed_end))
                                                for start, length in rc
                                                if start < observed_end and length and length > 0), bins)
                buzz_duration = union_length([(start, start + length) for start, length, _ in marks], bins)
                counted = Counter((start - first) // MINUTE for start in starts)
                seen_counts = all(grid[j][1] == counted[j] for j in deep)
                depths = [grid[j][0] for j in dive]
                shallow = 0
                observed = 0
                censor = None
                for offset in range(1, 13):
                    slot = at + offset
                    if slot not in grid:
                        time = first + slot * MINUTE + origin
                        censor = stop_reason if time + MINUTE > stop + TOLERANCE or time >= stop else "gap"
                        break
                    shallow += grid[slot][0] <= 10
                    observed += 1
                features = [
                    float(arrival), float(arrival - grid[at - 3][0]), len(dive), float(max(depths)),
                    float(statistics.mean(depths)), len(deep), deep[-1] + 1 - deep[0],
                    at - deep[-1] - 1, sum(grid[j][0] <= 10 for j in before), at,
                    len(marks), buzz_duration / 1000, rc_duration / 1000,
                    position_feature(starts, bins[0][0], bins[-1][1]),
                ]
                lower, upper = remaining_bounds(shallow, observed)
                case.update(reason="issued", features=features, buzz_rows=[i for _, _, i in marks],
                            count_agreement=seen_counts, observed=observed, known_shallow=shallow,
                            lower=lower, upper=upper, censor=censor)
    return cases, excluded


def solve(matrix, values):
    augmented = [row[:] + [value] for row, value in zip(matrix, values)]
    for column in range(len(values)):
        pivot = max(range(column, len(values)), key=lambda j: abs(augmented[j][column]))
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        row = augmented[column]
        divisor = row[column]
        augmented[column] = [value / divisor for value in row]
        for index, other in enumerate(augmented):
            if index != column:
                scale = other[column]
                augmented[index] = [x - scale * y for x, y in zip(other, augmented[column])]
    return [row[-1] for row in augmented]


def median_reference(training, counts):
    mass = Fraction(0)
    for row in sorted(training, key=lambda r: r["lower"]):
        mass += Fraction(1, len(counts) * counts[row["group"]])
        if mass >= Fraction(1, 2):
            return row["lower"]
    raise ValueError("Empty training data")


def fit(training, cases, n_features, counts):
    weights = [1 / (len(counts) * counts[row["group"]]) for row in training]
    examples = [row["features"][:n_features] for row in training]
    mean = [math.fsum(w * x for w, x in zip(weights, col)) for col in zip(*examples)]
    deviations = [math.sqrt(math.fsum(w * (x - mu) ** 2 for w, x in zip(weights, col)))
                  if min(col) < max(col) else 0.0 for mu, col in zip(mean, zip(*examples))]
    train_y = math.fsum(w * row["lower"] for w, row in zip(weights, training))

    def standardize(values):
        return [(x - mu) / sd if sd else 0.0 for x, mu, sd in zip(values, mean, deviations)]

    columns = list(zip(*(standardize(row) for row in examples)))
    matrix = [[math.fsum(w * x * y for w, x, y in zip(weights, a, b)) + 0.05 * (i == j)
               for j, b in enumerate(columns)] for i, a in enumerate(columns)]
    rhs = [math.fsum(w * x * (row["lower"] - train_y) for w, x, row in zip(weights, col, training))
           for col in columns]
    slopes = solve(matrix, rhs)
    predictions = [
        min(12, max(0, train_y + math.fsum(b * x for b, x in zip(slopes, standardize(row["features"])))))
        for row in cases
    ]
    return predictions, slopes[-1]


def evaluate(issued, year=False):
    by_split = defaultdict(list)
    for row in issued:
        by_split[row["group"][:4] if year else row["group"]].append(row)
    complete = [row for row in issued if row["censor"] is None]
    if len({row["group"][:4] if year else row["group"] for row in complete}) < 2:
        return None
    predictions = []
    slopes = {}
    for group, held in sorted(by_split.items()):
        training = [row for row in complete if (row["group"][:4] if year else row["group"]) != group]
        counts = Counter(row["group"] for row in training)
        rival, _ = fit(training, held, len(FEATURES) - 1, counts)
        expanded, slopes[group] = fit(training, held, len(FEATURES), counts)
        median = median_reference(training, counts)
        for row, b, a in zip(held, rival, expanded):
            errors = [abs(y - b) - abs(y - a) for y in range(row["lower"], row["upper"] + 1)]
            obs = row["lower"]
            predictions.append(dict(row, rival=b, expanded=a, median=median,
                                    gain_low=min(errors), gain_high=max(errors),
                                    rival_error=abs(obs - b) if row["censor"] is None else None,
                                    expanded_error=abs(obs - a) if row["censor"] is None else None,
                                    median_error=abs(obs - median) if row["censor"] is None else None))
    return predictions, slopes


def means(rows, keys):
    return {key: statistics.mean(row[key] for row in rows) for key in keys}


def summarize(predictions):
    groups = defaultdict(list)
    for row in predictions:
        groups[row["group"]].append(row)
    stats = {}
    for group, rows in sorted(groups.items()):
        complete = [row for row in rows if row["censor"] is None]
        measures = {"issued": len(rows), "complete": len(complete), **means(rows, ("gain_low", "gain_high"))}
        if complete:
            measures.update(means(complete, ("rival_error", "expanded_error", "median_error")))
            measures["gain"] = measures["rival_error"] - measures["expanded_error"]
            measures["varied"] = len({row["features"][-1] for row in complete}) >= 2
        stats[group] = measures
    complete_groups = [row for row in stats.values() if row["complete"]]
    return (stats, means(complete_groups, ("rival_error", "expanded_error", "median_error", "gain")),
            means(list(stats.values()), ("gain_low", "gain_high")))


def bootstrap(stats):
    ordered = [row for row in stats.values() if row["complete"]]
    keys = ("rival_error", "expanded_error", "median_error", "gain")
    samples = {key: [] for key in keys}
    rng = random.Random(931231)
    for _ in range(10000):
        sample = [rng.choice(ordered) for _ in ordered]
        for key in keys:
            samples[key].append(sum(row[key] for row in sample) / len(sample))
    return {key: [sorted(seq)[i] for i in (249, 9749)] for key, seq in samples.items()}


def diagnostics(cases, tag_exclusions):
    issued = [r for r in cases if r["reason"] == "issued"]
    report = {"cases": cases, "tag_exclusions": tag_exclusions, "n_issued": len(issued),
              "n_complete": sum(row["censor"] is None for row in issued)}
    result = evaluate(issued)
    if result is None:
        report.update(verdict="inconclusive", groups={}, complete={})
        return report
    predictions, slopes = result
    groups, complete, bounds = summarize(predictions)
    below = sum(row["lower"] < 6 and row["censor"] is None for row in predictions)
    above = sum(row["lower"] > 6 and row["censor"] is None for row in predictions)
    supported = [group for group, value in groups.items() if value["complete"]]
    adequate = (report["n_complete"] >= 40 and len(supported) >= 6 and min(below, above) >= 10
                and sum(row.get("varied", False) for row in groups.values()) >= 5)
    omissions = {}
    for group in groups:
        fitted = evaluate([row for row in issued if row["group"] != group])
        omissions[group] = summarize(fitted[0])[1]["gain"] if fitted else None
    sensitivity = {}
    for name, rows, year in (
        ("year", issued, True), ("count_agreement", [row for row in issued if row["count_agreement"]], False)
    ):
        fitted = evaluate(rows, year)
        sensitivity[name] = ({"n": len(rows), "complete": sum(r["censor"] is None for r in rows),
                              "groups": len({r["group"] for r in rows if r["censor"] is None}),
                              "metrics": summarize(fitted[0])[1] if fitted else None})
    positive = sum(slopes[group] > 0 for group in supported)
    passed = (complete["gain"] >= 0.25 and complete["expanded_error"] < complete["median_error"]
              and 2 * positive > len(supported)
              and all(value is not None and value > 0 for value in omissions.values())
              and bounds["gain_low"] > 0)
    report.update(predictions=predictions, groups=groups, complete=complete, bounds=bounds,
                  below=below, above=above, positive=positive, slopes=slopes,
                  omissions=omissions, sensitivity=sensitivity, intervals=bootstrap(groups),
                  verdict="pass" if adequate and passed else "failed" if adequate else "inconclusive")
    return report


def self_test():
    assert position_feature([10, 30], 0, 100) < position_feature([70, 90], 0, 100)
    assert position_feature([10, 90], 0, 100) == position_feature([30, 70], 0, 100)
    assert position_feature([20, 40], 10, 110) == position_feature([10, 30], 0, 100)
    assert remaining_bounds(3, 4) == (3, 11)
    assert union_length([(0, 8), (3, 10), (15, 18)], [(2, 5), (8, 16)]) == 6


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    self_test()
    report = diagnostics(*construct(load_inputs()))
    print(f'{report["n_issued"]} issued; {report["n_complete"]} complete')
    if report["complete"]:
        errors = report["complete"]
        print(f'MAE rival {errors["rival_error"]:.6f}; expanded {errors["expanded_error"]:.6f}; '
              f'median {errors["median_error"]:.6f}; gain {errors["gain"]:+.6f}')
        print(f'All-issued gain bounds {report["bounds"]["gain_low"]:+.6f} to '
              f'{report["bounds"]["gain_high"]:+.6f}')
    print(f'Verdict {report["verdict"]}')
    if args.details:
        args.details.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

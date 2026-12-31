"""Recount chronological T-1982 with raw centroid distances and grouped weights."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
from random import Random
from statistics import mean, pvariance


PIN = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
LAYOUTS = ((0,), (0, *range(3, 23)), tuple(range(3, 23)), (0, 1, 2), tuple(range(23)))
NAMES = ("D", "D+A", "A", "M", "M+A", "R")


def disjoint_dates(days):
    result = {}
    for day in sorted(set(days)):
        if not result or (day - last).days > 3:
            first = day
        result[day] = first
        last = day
    return result


def extract(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong source digest")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        by_date = defaultdict(list)
        used = set()
        for row in csv.DictReader(handle):
            numeric = int(row["codaNUM2018"])
            if numeric in used:
                raise ValueError("Nonunique codaNUM2018")
            used.add(numeric)
            stamp = datetime.strptime(row["Date"].strip().replace("/", "-"), "%d-%m-%Y").date()
            by_date[stamp].append((numeric, row))
    blocks = disjoint_dates(by_date)
    marks = defaultdict(list)
    candidates = {}
    for day, entries in by_date.items():
        for ordinal, (key, row) in enumerate(entries):
            count = int(row["nClicks"])
            if count not in range(5, 11):
                continue
            try:
                intervals = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, count))
            except InvalidOperation:
                continue
            if any(not gap.is_finite() or gap < Decimal("0.001") for gap in intervals):
                continue
            # Round exact decimal microseconds to tenths, without binary conversion.
            fingerprint = count, tuple(round(gap * 10000000) for gap in intervals)
            block = blocks[day]
            marks[fingerprint].append(block)
            unit = row["Unit"].strip()
            if unit in {"", "ZZZ"} or row["CodaType"].strip().endswith("-NOISE") or key in {5734, 6574, 6754}:
                continue
            try:
                duration = float(row["Duration"])
            except ValueError:
                continue
            if not isfinite(duration) or duration <= 0:
                continue
            gaps = tuple(log(float(intervals[i])) if i < count - 1 else 0.0 for i in range(9))
            flags = tuple(int(i < count - 1) for i in range(9))
            values = (day.toordinal(), key, ordinal / max(1, len(entries) - 1),
                      count, log(duration), *gaps, *flags)
            candidates[key] = (day, block, unit, values, fingerprint)
    clean = {}
    for key, row in candidates.items():
        observations = marks[row[4]]
        if min(observations) == row[1] and observations.count(row[1]) == 1:
            clean[key] = row
    return clean


def classifier(training):
    center_rows = defaultdict(list)
    for day, _, unit, values, _ in training:
        center_rows[unit].append(values)
    means = {unit: tuple(map(mean, zip(*inputs))) for unit, inputs in center_rows.items()}
    variances = tuple(pvariance(i) or 1 for i in zip(*(row[3] for row in training)))
    last = max(row[0] for row in training)
    counts = Counter(row[2] for row in training if row[0] == last)
    return means, variances, min(counts, key=lambda unit: (-counts[unit], unit))


def choices(values, fit):
    centers, variances, recent = fit
    residuals = {unit: [(value - mu) ** 2 / var for value, mu, var in zip(values, centroid, variances)]
                 for unit, centroid in centers.items()}
    return tuple(min(centers, key=lambda unit: (sum(residuals[unit][i] for i in cols), unit))
                 for cols in LAYOUTS) + (recent,)


def check_calls(clean):
    predictions = {}
    by_block = defaultdict(dict)
    for key, row in clean.items():
        by_block[row[1]][key] = row
    for block, test in sorted(by_block.items()):
        available = [row for row in clean.values() if row[1] < block]
        histories = defaultdict(set)
        for _, prior, unit, _, _ in available:
            histories[unit].add(prior)
        roster = {unit for unit, sources in histories.items() if len(sources) >= 2}
        if len(roster) < 2:
            continue
        good_dates = {row[0] for row in test.values()} - {
            row[0] for row in test.values() if row[2] not in roster
        }
        if good_dates:
            fit = classifier([row for row in available if row[2] in roster])
            for key, row in test.items():
                if row[0] in good_dates:
                    predictions[key] = choices(row[3], fit)
    return predictions


def tally(clean, predictions):
    chains = defaultdict(set)
    units = defaultdict(set)
    counts = Counter()
    for key in predictions:
        day, block, unit, _, _ = clean[key]
        chains[block].add(day)
        units[day].add(unit)
        counts[day, unit] += 1
    result = {chain: [0.0] * len(NAMES) for chain in sorted(chains)}
    for key, guessed in predictions.items():
        day, block, unit, _, _ = clean[key]
        weight = 1 / (len(chains[block]) * len(units[day]) * counts[day, unit])
        for index, label in enumerate(guessed):
            if label == unit:
                result[block][index] += weight
    return result


def synthetic():
    # Both labels' date centroids are Jan 14; all four dates start their own chain.
    offsets = (1, 9, 19, 27)
    days = [date(2020, 1, day) for day in offsets]
    clusters = disjoint_dates(days + [date(2020, 1, 28)])
    training = []
    for day, unit in zip(days, ("A", "B", "B", "A")):
        gap = .1 if unit == "A" else .3
        features = (day.toordinal(), 1, 0, 5, log(4 * gap), *([log(gap)] * 4),
                    *([0] * 5), *([1] * 4), *([0] * 5))
        training.append((day, clusters[day], unit, features, ()))
    probe_day = date(2020, 2, 10)
    assert clusters[days[-1]] == clusters[date(2020, 1, 28)]
    prior = [row for row in training if row[1] < probe_day]
    model = classifier(prior)
    fast = (probe_day.toordinal(), *training[0][3][1:])
    slow = (probe_day.toordinal(), *training[1][3][1:])
    assert choices(fast, model)[:2] == ("A", "A")
    assert choices(slow, model)[:2] == ("A", "B")
    changed_archive = (slow[0], 100000, 1, *slow[3:])
    assert choices(changed_archive, model)[:2] == ("A", "B")
    assert training[-1] not in [row for row in training if row[1] < clusters[date(2020, 1, 28)]]
    print("CHECK_SYNTHETIC pass")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="Optional private score.py CSV for direct comparison")
    args = parser.parse_args()
    synthetic()
    clean = extract(args.input)
    predictions = check_calls(clean)
    result = tally(clean, predictions)
    print(f"CHECK_SUPPORT calls={len(predictions)} dates={len({clean[key][0] for key in predictions})} "
          f"chains={len(result)} units={len({clean[key][2] for key in predictions})}")
    if len(result) < 15 or len({clean[key][2] for key in predictions}) < 3 or len(predictions) < 200:
        print("CHECK_INSUFFICIENT_SUPPORT")
        return
    print("CHECK_SCORES", " ".join(f"{name}={mean(s):.12f}"
                                  for name, s in zip(NAMES, zip(*result.values()))))
    text = "".join(f"{key},{','.join(predictions[key])}\n" for key in sorted(predictions))
    print("CHECK_CASE_DIGEST", sha256(text.encode("utf-8")).hexdigest())
    if args.cases:
        with args.cases.open(encoding="utf-8", newline="") as handle:
            scored = {int(row["key"]): tuple(row[name] for name in NAMES)
                      for row in csv.DictReader(handle) if not row["exclusion"]}
        differing = [key for key in scored.keys() | predictions.keys() if scored.get(key) != predictions.get(key)]
        if differing:
            raise AssertionError(f"{len(differing)} prediction disagreements; first {sorted(differing)[:10]}")
        print("CHECK_CASES_MATCH", len(scored))
    for i, j in ((1, 0), (1, 5), (3, 0), (4, 1)):
        differences = tuple(values[i] - values[j] for values in result.values())
        n = len(differences)
        rng = Random(198255)
        samples = sorted(sum(differences[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
        print(f"CHECK_GAIN {NAMES[i]} vs {NAMES[j]}={mean(differences):.12f} "
              f"interval=[{samples[250]:.12f},{samples[9750]:.12f}]")


if __name__ == "__main__":
    main()

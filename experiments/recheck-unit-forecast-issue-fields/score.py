"""Replay T-1982 and score the frozen chronological comparison."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from hashlib import sha256
from math import isfinite, log, sqrt
from pathlib import Path
from random import Random
import re
import subprocess


BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MODELS = ("D", "D+A", "A", "M", "M+A", "R")
ADDITIONS = (("D+A", "D"), ("D+A", "R"), ("M", "D"), ("M+A", "D+A"))
FEATURES = {
    "D": (0,),
    "D+A": (0, *range(3, 23)),
    "A": tuple(range(3, 23)),
    "M": (0, 1, 2),
    "M+A": tuple(range(23)),
}
CODES = re.compile(r"(?<![0-9])[0-9]{4}(?![0-9])")


@dataclass(frozen=True)
class Call:
    key: int
    day: date
    chain: date
    unit: str
    features: tuple
    fingerprint: tuple


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S01 input digest")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        raw = list(csv.DictReader(handle))
    dates = [datetime.strptime(row["Date"].strip().replace("/", "-"), "%d-%m-%Y").date()
             for row in raw]
    totals = Counter(dates)
    groups = {}
    prior = date.min
    for day in sorted(totals):
        if (day - prior).days > 3:
            start = day
        groups[day] = start
        prior = day
    keys = set()
    prior_rows = Counter()
    fingerprints = defaultdict(Counter)
    rows = []
    rejected = {}
    codes = defaultdict(set)
    unknown = Counter()
    chain_rows = Counter()
    for entry, day in zip(raw, dates):
        key = int(entry["codaNUM2018"].strip())
        if key in keys:
            raise ValueError(f"Repeated source identifier {key}")
        keys.add(key)
        chain = groups[day]
        unit = entry["Unit"].strip()
        observed_codes = set(CODES.findall(entry["IDN"])) - {"0000"}
        codes[chain].update(observed_codes)
        chain_rows[chain] += 1
        unknown[chain] += not observed_codes
        rank = prior_rows[day] / max(totals[day] - 1, 1)
        prior_rows[day] += 1
        count = int(entry["nClicks"])
        reason = ""
        if not 5 <= count <= 10:
            reason = "click_count"
        else:
            try:
                gaps = [Decimal(entry[f"ICI{index}"]) for index in range(1, count)]
            except InvalidOperation:
                gaps = []
            if len(gaps) != count - 1 or any(not gap.is_finite() or gap < Decimal(".001") for gap in gaps):
                reason = "active_gap"
        if not reason:
            fingerprint = (count, *(gap.quantize(Decimal(".0000001"), rounding=ROUND_HALF_EVEN)
                                     for gap in gaps))
            fingerprints[fingerprint][chain] += 1
            if key in {5734, 6574, 6754}:
                reason = "count_mismatch"
            elif not unit or unit == "ZZZ":
                reason = "unknown_unit"
            elif entry["CodaType"].strip().endswith("-NOISE"):
                reason = "noise_reference"
            else:
                try:
                    duration = float(entry["Duration"])
                except ValueError:
                    duration = float("nan")
                if not isfinite(duration) or duration <= 0:
                    reason = "duration"
        if reason:
            rejected[key] = (day, chain, unit, reason)
        else:
            features = (
                day.toordinal(), key, rank, count, log(duration),
                *(log(float(gap)) for gap in gaps), *([0.0] * (10 - count)),
                *([1] * (count - 1)), *([0] * (10 - count)),
            )
            rows.append(Call(key, day, chain, unit, features, fingerprint))
    screened = []
    duplicates = 0
    for row in rows:
        seen = fingerprints[row.fingerprint]
        if row.chain == min(seen) and seen[row.chain] == 1:
            screened.append(row)
        else:
            duplicates += 1
            rejected[row.key] = (row.day, row.chain, row.unit, "duplicate_fingerprint")
    print("source_structure", len(raw), len(totals), len(chain_rows))
    print("repeated_fingerprints", sum(sum(hits.values()) > 1 for hits in fingerprints.values()),
          "across_chains", sum(len(hits) > 1 for hits in fingerprints.values()),
          "eligible_rows_removed", duplicates)
    print("reference_exclusions", dict(sorted(Counter(row[3] for row in rejected.values()).items())))
    prior_codes = set()
    for chain in sorted(chain_rows):
        print(f"roster_audit {chain} shared_codes={len(codes[chain] & prior_codes)} "
              f"no_code={unknown[chain]}/{chain_rows[chain]}")
        prior_codes.update(codes[chain])
    return screened, rows, rejected


def fit(rows, labels):
    coordinates = list(zip(*(row.features for row in rows)))
    means = [sum(column) / len(column) for column in coordinates]
    scales = [sqrt(sum((value - mean) ** 2 for value in column) / len(column)) or 1
              for column, mean in zip(coordinates, means)]
    standardized = defaultdict(list)
    for row in rows:
        standardized[row.unit].append(tuple((value - mean) / scale for value, mean, scale
                                           in zip(row.features, means, scales)))
    centers = {unit: tuple(sum(values) / len(values) for values in zip(*standardized[unit]))
               for unit in labels}
    recent_day = max(row.day for row in rows)
    counts = Counter(row.unit for row in rows if row.day == recent_day)
    recent = min(counts, key=lambda unit: (-counts[unit], unit))
    return means, scales, centers, recent


def predict(row, model):
    means, scales, centers, recent = model
    z = tuple((value - mean) / scale for value, mean, scale in zip(row.features, means, scales))
    distances = {unit: tuple((value - center) ** 2 for value, center in zip(z, centroid))
                 for unit, centroid in centers.items()}
    return tuple(min(distances, key=lambda unit: (sum(distances[unit][i] for i in dims), unit))
                 for dims in FEATURES.values()) + (recent,)


def forecast(screened, no_veto, rejected):
    rows_by_chain = defaultdict(list)
    unfiltered_by_chain = defaultdict(list)
    for row in screened:
        rows_by_chain[row.chain].append(row)
    for row in no_veto:
        unfiltered_by_chain[row.chain].append(row)
    prior = []
    prior_no_veto = []
    unit_chains = Counter()
    cases = []
    sensitivity = []
    rosters = set()
    unsupported_days = 0
    for chain in sorted(unfiltered_by_chain):
        test_by_day = defaultdict(list)
        for row in rows_by_chain[chain]:
            test_by_day[row.day].append(row)
        labels = sorted(unit for unit, count in unit_chains.items() if count >= 2)
        supported = set()
        for day, calls in sorted(test_by_day.items()):
            missing = sorted({row.unit for row in calls if row.unit not in labels})
            if len(labels) < 2 or missing:
                unsupported_days += 1
                reason = "small_roster" if len(labels) < 2 else "unenrolled_label"
                print(f"unsupported {day} reason={reason} calls={len(calls)} "
                      f"labels={','.join(f'{unit}:{unit_chains[unit]}' for unit in missing)}")
                for row in calls:
                    rejected[row.key] = (row.day, row.chain, row.unit, reason)
                continue
            supported.add(day)
        if supported:
            train = [row for row in prior if row.unit in labels]
            assert all(row.chain < chain for row in train)
            model = fit(train, labels)
            rosters.update(labels)
            for day in sorted(supported):
                cases.extend((row, predict(row, model)) for row in test_by_day[day])
            train_no_veto = [row for row in prior_no_veto if row.unit in labels]
            model_no_veto = fit(train_no_veto, labels)
            for row in unfiltered_by_chain[chain]:
                if row.day in supported and row.unit in labels:
                    sensitivity.append((row, predict(row, model_no_veto)))
                elif row.day in supported:
                    print(f"repeat_sensitivity_exclusion {row.day} unenrolled_label")
        prior.extend(rows_by_chain[chain])
        prior_no_veto.extend(unfiltered_by_chain[chain])
        unit_chains.update({row.unit for row in rows_by_chain[chain]})
    print("unsupported_days", unsupported_days, "roster_labels", len(rosters))
    return cases, sensitivity


def scores(cases):
    by_day_label = defaultdict(Counter)
    day_chain = {}
    opp = Counter()
    for row, predictions in cases:
        day_chain[row.day] = row.chain
        counts = by_day_label[row.day, row.unit]
        counts["calls"] += 1
        opp[row.chain] += 1
        for name, prediction in zip(MODELS, predictions):
            counts[name] += prediction == row.unit
    day_values = defaultdict(list)
    for (day, _), counts in by_day_label.items():
        day_values[day].append([counts[name] / counts["calls"] for name in MODELS])
    chain_values = defaultdict(list)
    for day in sorted(day_values):
        chain_values[day_chain[day]].append(average(day_values[day]))
    return {chain: average(values) for chain, values in sorted(chain_values.items())}, opp


def average(vectors):
    return [sum(column) / len(column) for column in zip(*vectors)]


def intervals(values):
    generator = Random(198255)
    n = len(values)
    draws = sorted(sum(values[generator.randrange(n)] for _ in range(n)) / n
                   for _ in range(10000))
    return draws[250], draws[9750]


def case_signature(cases):
    text = "".join(
        f"{row.key},{','.join(predictions)}\n" for row, predictions in sorted(cases, key=lambda item: item[0].key)
    )
    return sha256(text.encode("utf-8")).hexdigest()


def summary(cases, sensitivity):
    vectors, counts = scores(cases)
    days = len({row.day for row, _ in cases})
    units = len({row.unit for row, _ in cases})
    print(f"support calls={len(cases)} dates={days} chains={len(vectors)} units={units}")
    if len(vectors) < 15 or units < 3 or len(cases) < 200:
        print("VERDICT=INSUFFICIENT_SUPPORT")
        return
    values = list(vectors.values())
    print("scores", " ".join(f"{name}={value:.12f}" for name, value in zip(MODELS, average(values))))
    print("case_digest", case_signature(cases))
    largest = min(counts, key=lambda chain: (-counts[chain], chain))
    contrasts = []
    for model, rival in ADDITIONS:
        i, j = MODELS.index(model), MODELS.index(rival)
        gains = [vector[i] - vector[j] for vector in values]
        mean = sum(gains) / len(gains)
        lo, hi = intervals(gains)
        omissions = {chain: (sum(gains) - gain) / (len(gains) - 1)
                     for chain, gain in zip(vectors, gains)}
        print(f"gain {model} vs {rival}={mean:.12f} interval=[{lo:.12f},{hi:.12f}] "
              f"omit_range=[{min(omissions.values()):.12f},{max(omissions.values()):.12f}] "
              f"without_largest={omissions[largest]:.12f}")
        contrasts.append((mean, lo, hi, min(omissions.values())))
    for guarded, archived in (("D", "M"), ("D+A", "M+A")):
        i, j = MODELS.index(guarded), MODELS.index(archived)
        changed = sum(predictions[i] != predictions[j] for _, predictions in cases)
        print(f"restoration {guarded}->{archived} same={len(cases)-changed} changed={changed}")
    print(f"largest_chain {largest} calls={counts[largest]}")
    repeat_scores, _ = scores(sensitivity)
    print(f"no_veto calls={len(sensitivity)} added={len(sensitivity)-len(cases)} "
          f"dates={len({row.day for row, _ in sensitivity})} chains={len(repeat_scores)}",
          " ".join(f"{name}={value:.12f}" for name, value in zip(MODELS, average(list(repeat_scores.values())))))
    for chain, vector in vectors.items():
        print(f"chain {chain} calls={counts[chain]}",
              " ".join(f"{name}={value:.12f}" for name, value in zip(MODELS, vector)))
    if all(mean >= .05 and lo > 0 and omission > 0 for mean, lo, _, omission in contrasts[:2]):
        verdict = "USEFUL_SOUND_GAIN"
    elif any(hi < .05 for _, _, hi, _ in contrasts[:2]):
        verdict = "PRACTICAL_GAIN_FAILED"
    else:
        verdict = "INCONCLUSIVE"
    print(f"VERDICT={verdict}")


def write_cases(path, cases, rejected):
    day_units = defaultdict(set)
    chain_days = defaultdict(set)
    counts = Counter((row.day, row.unit) for row, _ in cases)
    for row, _ in cases:
        day_units[row.day].add(row.unit)
        chain_days[row.chain].add(row.day)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["key", "date", "chain_start", "recorded_unit", "exclusion", "weight", *MODELS])
        for row, predictions in cases:
            denominator = len(chain_days) * len(chain_days[row.chain]) * len(day_units[row.day])
            weight = 1 / (denominator * counts[row.day, row.unit])
            writer.writerow([row.key, row.day, row.chain, row.unit, "", weight, *predictions])
        for key, (day, chain, unit, reason) in sorted(rejected.items()):
            writer.writerow([key, day, chain, unit, reason, 0, *([""] * len(MODELS))])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--cases", type=Path)
    args = cli.parse_args()
    if sha256(args.input.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S01 input digest")
    source = subprocess.check_output(["git", "show", f"{BASE}:experiments/dominica-unit-metadata-acoustic.py"])
    prior = {"__name__": "original_t1982"}
    exec(compile(source, "original T-1982 at " + BASE, "exec"), prior)
    print("ORIGINAL_T1982_REPLAY")
    prior["main"](str(args.input), "source")
    print("CHRONOLOGICAL_COMPARISON")
    screened, no_veto, rejected = load(args.input)
    cases, sensitivity = forecast(screened, no_veto, rejected)
    summary(cases, sensitivity)
    if args.cases:
        write_cases(args.cases, cases, rejected)


if __name__ == "__main__":
    main()

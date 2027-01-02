"""Compare an archived acoustic score with station and calendar predictors."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import io
import json
from math import exp, isfinite, log1p, sqrt
import random
import subprocess

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/seen-but-silent/references.csv"
SHA256 = "059f928c079a4a429e91573babbff03e9ccc5193deeab9598d977d969d36c7a7"
FIELDS = "group,station,day,start_utc,score,live_rule,reader_E,reader_F".split(",")
STATIONS = ("CI02", "MB01", "MB02")
LABELS = {"pinniped": 0, "humpback": 1}
RIDGE = 0.01


@dataclass(frozen=True)
class Clip:
    source_line: int
    station: str
    day: date
    start: datetime
    label: int
    score: float

    @property
    def week(self):
        return self.day.isocalendar()[:2]

    @property
    def station_day(self):
        return self.station, self.day

    @property
    def indicators(self):
        site = STATIONS.index(self.station)
        month = self.day.month - 1
        return 0, 1 + site, 4 + month, 16 + 12 * site + month


def read_input():
    input_bytes = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(input_bytes).hexdigest() != SHA256:
        raise ValueError("reference CSV hash mismatch")
    reader = csv.DictReader(io.StringIO(input_bytes.decode("utf-8"), newline=""))
    if reader.fieldnames != FIELDS:
        raise ValueError(f"wrong header: {reader.fieldnames}")
    clips, exclusions, seen = [], [], {}
    for row in reader:
        line = reader.line_num
        if row["group"] not in (*LABELS, "quiet"):
            raise ValueError(f"unexpected group on line {line}")
        label = LABELS.get(row["group"])
        reason = ""
        start = None
        station = row["station"]
        if label is None:
            reason = "quiet"
        else:
            if station not in STATIONS:
                raise ValueError(f"unknown station on line {line}")
            try:
                day = date.fromisoformat(row["day"])
                start = datetime.fromisoformat(row["start_utc"])
                if start.tzinfo is None:
                    start = start.replace(tzinfo=timezone.utc)
                start = start.astimezone(timezone.utc)
                if day != start.date():
                    raise ValueError("different UTC day")
            except (ValueError, TypeError):
                reason = "invalid_date"
            if not reason:
                try:
                    score = float(row["score"])
                    if not isfinite(score):
                        raise ValueError("nonfinite score")
                except (ValueError, TypeError):
                    reason = "invalid_score"
            if not reason:
                key = station, start
                value = label, score
                if key in seen and seen[key] != value:
                    raise ValueError(f"conflicting duplicate on line {line}")
                if key in seen:
                    reason = "duplicate"
                else:
                    seen[key] = value
                    clip = Clip(line, station, day, start, label, score)
                    last = start + timedelta(seconds=30, microseconds=-1)
                    if last.isocalendar()[:2] != clip.week:
                        reason = "week_boundary"
                    else:
                        clips.append(clip)
        if reason:
            exclusions.append({
                "line": line, "station": station, "utc_start": start.isoformat() if start else row["start_utc"],
                "label": row["group"], "reason": reason,
            })
    return clips, exclusions


def class_weights(clips):
    within_day = Counter((clip.label, clip.station_day) for clip in clips)
    days = Counter(label for label, _ in within_day)
    if set(days) != {0, 1}:
        raise ValueError("both reference classes are required")
    return [0.5 / days[clip.label] / within_day[clip.label, clip.station_day] for clip in clips]


def sigmoid(value):
    if value < 0:
        power = exp(value)
        return power / (1.0 + power)
    return 1.0 / (1.0 + exp(-value))


def design(clips, augmented, weights):
    active_columns = sorted({column for clip in clips for column in clip.indicators})
    lookup = {column: i for i, column in enumerate(active_columns)}
    mean = scale = 0.0
    if augmented:
        mean = sum(weight * clip.score for weight, clip in zip(weights, clips))
        scale = sqrt(sum(weight * (clip.score - mean) ** 2 for weight, clip in zip(weights, clips)))

    def encode(clip):
        values = [(lookup[index], 1.0) for index in clip.indicators if index in lookup]
        if augmented and scale:
            values.append((len(lookup), (clip.score - mean) / scale))
        return values

    return encode, len(lookup) + int(augmented)


def cholesky_solve(matrix, rhs):
    size = len(rhs)
    for i, row in enumerate(matrix):
        for j in range(i + 1):
            remainder = row[j] - sum(row[k] * matrix[j][k] for k in range(j))
            row[j] = sqrt(remainder) if i == j else remainder / matrix[j][j]
    forward = []
    for i, row in enumerate(matrix):
        forward.append((rhs[i] - sum(row[j] * forward[j] for j in range(i))) / row[i])
    result = [0.0] * size
    for i in range(size - 1, -1, -1):
        result[i] = (forward[i] - sum(matrix[j][i] * result[j] for j in range(i + 1, size))) / matrix[i][i]
    return result


def fit(clips, augmented):
    weights = class_weights(clips)
    encode, dimensions = design(clips, augmented, weights)
    rows = [(encode(clip), clip.label, weight) for clip, weight in zip(clips, weights)]

    def objective(coefficients):
        loss = RIDGE / 2 * sum(coefficient ** 2 for coefficient in coefficients[1:])
        for entries, label, weight in rows:
            linear = sum(coefficients[i] * value for i, value in entries)
            loss += weight * (max(0.0, linear) - label * linear + log1p(exp(-abs(linear))))
        return loss

    coefficients = [0.0] * dimensions
    for _ in range(60):
        gradient = [0.0] + [RIDGE * coefficient for coefficient in coefficients[1:]]
        curvature = [[0.0] * dimensions for _ in range(dimensions)]
        for i in range(1, dimensions):
            curvature[i][i] = RIDGE
        for entries, label, weight in rows:
            probability = sigmoid(sum(coefficients[i] * value for i, value in entries))
            error = weight * (probability - label)
            variance = weight * probability * (1.0 - probability)
            for i, value in entries:
                gradient[i] += error * value
                for j, second in entries:
                    if j <= i:
                        curvature[i][j] += variance * value * second
        largest_gradient = max(map(abs, gradient))
        if largest_gradient <= 1e-8:
            break
        update = cholesky_solve(curvature, gradient)
        loss = objective(coefficients)
        step = 1.0
        while step >= 2 ** -20:
            candidate = [old - step * change for old, change in zip(coefficients, update)]
            if objective(candidate) <= loss + 1e-15:
                coefficients = candidate
                break
            step /= 2
        else:
            raise ArithmeticError("Newton line search did not lower the objective")
    else:
        raise ArithmeticError("ridge logistic fit did not converge")

    def predict(clip):
        return sigmoid(sum(coefficients[i] * value for i, value in encode(clip)))

    return predict


def cross_validate(clips):
    by_week = defaultdict(list)
    for clip in clips:
        by_week[clip.week].append(clip)
    predictions = {}
    for week, testing in sorted(by_week.items()):
        training = [clip for clip in clips if clip.week != week]
        baseline = fit(training, False)
        augmented = fit(training, True)
        for clip in testing:
            predictions[clip.source_line] = (baseline(clip), augmented(clip))
    return [predictions[clip.source_line] for clip in clips]


def summarize(clips, predictions):
    weights = class_weights(clips)
    brier, accuracies, recalls, misses = [], [], [], []
    for model in (0, 1):
        brier.append(sum(weight * (pair[model] - clip.label) ** 2
                         for clip, pair, weight in zip(clips, predictions, weights)))
        correct = [int(pair[model] >= 0.5) == clip.label for clip, pair in zip(clips, predictions)]
        accuracies.append(sum(weight for weight, right in zip(weights, correct) if right))
        recalls.append([2 * sum(weight for clip, weight, right in zip(clips, weights, correct)
                                if clip.label == label and right) for label in (0, 1)])
        misses.append([sum(clip.label == label and not right for clip, right in zip(clips, correct))
                       for label in (0, 1)])
    return {"brier": brier, "accuracy": accuracies, "recall": recalls, "misses": misses,
            "gain": brier[0] - brier[1]}


def percentile(sorted_values, fraction):
    index = fraction * (len(sorted_values) - 1)
    left = int(index)
    return sorted_values[left] + (index - left) * (sorted_values[left + 1] - sorted_values[left])


def bootstrap(clips, predictions):
    days = defaultdict(list)
    for clip, pair in zip(clips, predictions):
        days[clip.week, clip.label, clip.station_day].append(
            [(prediction - clip.label) ** 2 for prediction in pair] +
            [float(int(prediction >= 0.5) == clip.label) for prediction in pair])
    weeks = sorted({clip.week for clip in clips})
    week_index = {week: i for i, week in enumerate(weeks)}
    # Each row holds per-class day counts and sums of day means.
    weekly = [[[0.0] * 5 for _ in (0, 1)] for _ in weeks]
    for (week, label, _), rows in days.items():
        totals = weekly[week_index[week]][label]
        totals[0] += 1
        for i, values in enumerate(zip(*rows), 1):
            totals[i] += sum(values) / len(rows)
    rng = random.Random(4329)
    samples = [[] for _ in range(5)]
    omitted = 0
    for _ in range(9999):
        picked = [weekly[rng.randrange(len(weekly))] for _ in weekly]
        totals = [[sum(week[label][i] for week in picked) for i in range(5)] for label in (0, 1)]
        if any(totals[label][0] == 0.0 for label in (0, 1)):
            omitted += 1
            continue
        metrics = [sum(totals[label][i] / totals[label][0] for label in (0, 1)) / 2
                   for i in range(1, 5)]
        for sample, value in zip(samples, metrics + [metrics[0] - metrics[1]]):
            sample.append(value)
    intervals = {}
    for name, sample in zip(("brier_0", "brier_1", "accuracy_0", "accuracy_1", "gain"), samples):
        ordered = sorted(sample)
        intervals[name] = [percentile(ordered, p) for p in (0.025, 0.975)]
    return intervals, omitted


def counts(clips):
    return [[sum(clip.label == label for clip in clips),
             len({clip.station_day for clip in clips if clip.label == label}),
             len({clip.week for clip in clips if clip.label == label})] for label in (0, 1)]


def coverage(clips):
    by_cal_month, by_year_month = defaultdict(list), defaultdict(list)
    for clip in clips:
        by_cal_month[f"{clip.station}/{clip.day.month:02d}"].append(clip)
        by_year_month[f"{clip.station}/{clip.day.isoformat()[:7]}"].append(clip)
    return {
        "calendar": {key: counts(rows) for key, rows in sorted(by_cal_month.items())},
        "exact": {key: counts(rows) for key, rows in sorted(by_year_month.items())},
        "ci02": {season: counts([clip for clip in clips if clip.station == "CI02" and clip.day.month in months])
                 for season, months in (("Nov-Feb", (11, 12, 1, 2)), ("May-Aug", (5, 6, 7, 8)))},
    }


def report(clips, exclusions):
    predictions = cross_validate(clips)
    metrics = summarize(clips, predictions)
    intervals, omitted = bootstrap(clips, predictions)
    weights = class_weights(clips)
    day_keys = {(clip.week, clip.label, clip.station_day) for clip in clips}
    class_days = Counter(label for _, label, _ in day_keys)
    weeks = defaultdict(Fraction)
    for week, label, _ in day_keys:
        weeks[week] += Fraction(1, 2 * class_days[label])
    dominant = min(weeks, key=lambda week: (-weeks[week], week))
    reduced = [clip for clip in clips if clip.week != dominant]
    reduced_predictions = cross_validate(reduced)
    results = {
        "opportunities": counts(clips), "week_count": len(weeks), "coverage": coverage(clips),
        "exclusions": dict(Counter(row["reason"] for row in exclusions)),
        "metrics": metrics, "intervals": intervals, "bootstrap_omitted": omitted,
        "dominant": dominant, "dominant_weight": float(weeks[dominant]),
        "without_dominant": summarize(reduced, reduced_predictions),
    }
    cases = []
    for clip, pair, weight in zip(clips, predictions, weights):
        cases.append({
            "line": clip.source_line, "station": clip.station, "utc_start": clip.start.isoformat(),
            "label": "humpback" if clip.label else "pinniped", "reason": "",
            "iso_week": f"{clip.week[0]}-W{clip.week[1]:02d}",
            "metadata_probability": pair[0], "score_probability": pair[1], "weight": weight,
            "metadata_weighted_brier": weight * (pair[0] - clip.label) ** 2,
            "score_weighted_brier": weight * (pair[1] - clip.label) ** 2,
            "metadata_miss": int(int(pair[0] >= 0.5) != clip.label),
            "score_miss": int(int(pair[1] >= 0.5) != clip.label),
        })
    return results, sorted(cases + exclusions, key=lambda row: row["line"])


def show(result):
    metric = result["metrics"]
    gain = result["intervals"]["gain"]
    accuracy = result["intervals"]["accuracy_0"]
    print(f"{sum(row[0] for row in result['opportunities'])} clips in {result['week_count']} UTC ISO weeks")
    print(f"clips/station-days/weeks (0 pinniped, 1 humpback): {result['opportunities']}")
    print(f"excluded: {result['exclusions']}")
    print(f"balanced Brier: {metric['brier'][0]:.6f} -> {metric['brier'][1]:.6f}; "
          f"gain {metric['gain']:+.6f} [{gain[0]:+.6f}, {gain[1]:+.6f}]")
    print(f"balanced accuracy: {metric['accuracy'][0]:.6%} -> {metric['accuracy'][1]:.6%}; "
          f"metadata 95% interval [{accuracy[0]:.6%}, {accuracy[1]:.6%}]")
    for name in ("brier_0", "brier_1", "accuracy_1"):
        lower, upper = result["intervals"][name]
        print(f"{name} 95% interval [{lower:.6f}, {upper:.6f}]")
    print("class recall:", [[round(value, 6) for value in model] for model in metric["recall"]],
          "; clip misses:", metric["misses"])
    print(f"bootstrap omitted {result['bootstrap_omitted']} of 9999")
    year, week = result["dominant"]
    reduced = result["without_dominant"]
    print(f"drop {year}-W{week:02d} (weight {result['dominant_weight']:.6f}): "
          f"Brier {reduced['brier'][0]:.6f} -> {reduced['brier'][1]:.6f}; gain {reduced['gain']:+.6f}")
    for family in ("calendar", "exact"):
        mixed = {key: val for key, val in result["coverage"][family].items() if all(row[0] for row in val)}
        print(f"mixed {family} support (clips/days/weeks): {mixed}")
    print("CI02 season support:", result["coverage"]["ci02"])
    strict_upper_bound = sum(all(row[2] >= 2 for row in counts)
                             for counts in result["coverage"]["exact"].values())
    print(f"matched contrast unavailable: no deployment ID; eligible exact-month cells at most {strict_upper_bound}")
    verdict = "adds discrimination" if gain[0] > 0 else "worsens discrimination" if gain[1] < 0 else "unresolved"
    print(f"incremental reference discrimination: {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", help="optional private per-clip TSV")
    parser.add_argument("--json", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    result, cases = report(*read_input())
    if args.cases:
        fields = list(next(row for row in cases if not row["reason"]))
        with open(args.cases, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(cases)
    if args.json:
        print(json.dumps({"result": result, "cases": cases}))
    else:
        show(result)


if __name__ == "__main__":
    main()

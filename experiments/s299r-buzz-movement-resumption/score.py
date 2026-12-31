"""Forecast annotated search resumption from the pinned S299R supplement."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from math import log, log1p
import os
from pathlib import Path
from random import Random

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np


DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = """
sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a
sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a
""".split()
EXPOSURES = {"CAS", "HPS", "MPS"}
EPS = Decimal("1e-9")
MAX_GAP = 60
INFINITY = Decimal("Infinity")
MODELS = ("context", "odba", "stroke")
FIELDS = ("sfromtot", "duration", "ClickN", "depth_last", "vspeed_mean", "odba_rms", "fluken")


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


@dataclass(frozen=True)
class Mark:
    start: Decimal | None
    length: Decimal | None
    clicks: Decimal | None
    depth: Decimal | None
    speed: Decimal | None
    odba: Decimal | None
    strokes: Decimal | None
    label: str
    exposure: str
    focal: bool

    @property
    def end(self):
        return self.start + self.length

    @property
    def regular(self):
        return self.label == "RC" and self.clicks is not None and 5 <= self.clicks <= 5 * self.length


@dataclass(frozen=True)
class Case:
    tag: str
    start: Decimal
    gap: Decimal
    features: tuple

    @property
    def date(self):
        return self.tag[:-1]


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S299R SHA-256 mismatch")
    tags = {tag: [] for tag in TAGS}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tag = row["ind"].strip()
            if tag not in tags:
                continue
            tags[tag].append(Mark(
                *(number(row[field]) for field in FIELDS),
                row["label"].strip().upper(), row["ExposureType"].strip().upper(),
                row["Focal"].strip().upper() == "TRUE",
            ))
    return tags


def windows(marks):
    ordered = sorted(set(marks), key=lambda mark: mark.start)
    components = []
    far_end = -INFINITY
    for mark in ordered:
        # The caller removes unknown durations and all starts at or after the first censor.
        if components and (mark.start == components[-1][-1].start or mark.start < far_end - EPS):
            components[-1].append(mark)
            far_end = max(far_end, mark.end)
        else:
            components.append([mark])
            far_end = mark.end
    return components


def eligible(component, bound):
    if len(component) != 1:
        return False
    mark = component[0]
    return mark.exposure == "BP" and mark.focal and mark.label in {"BUZZ", "RC"} and mark.end <= bound


def features(prior, buzz, gap):
    needed = (buzz.depth, buzz.speed, buzz.clicks, buzz.odba, buzz.strokes, prior.odba, prior.strokes)
    if any(value is None for value in needed) or buzz.clicks <= 0:
        return None
    if min(buzz.odba, buzz.strokes, prior.odba, prior.strokes) < 0:
        return None
    return (
        float(buzz.depth), float(buzz.speed), log(buzz.length), log(buzz.clicks / buzz.length),
        log1p(buzz.end), log1p(gap), log(prior.length), log(prior.clicks / prior.length),
        log1p(prior.odba), log1p(prior.strokes / prior.length),
        log1p(buzz.odba), log1p(buzz.strokes / buzz.length),
    )


def collect(tags):
    cases, flow = [], defaultdict(Counter)
    for tag, raw in tags.items():
        counts = flow[tag[:-1]]
        counts["source_rows"] += len(raw)
        marks = [
            mark for mark in raw
            if not (mark.length is not None and 0 <= mark.length <= EPS and mark.clicks == 0)
        ]
        counts["empty"] += len(raw) - len(marks)
        active = [mark.start for mark in raw if mark.exposure in EXPOSURES]
        if any(mark.start is None or mark.start < 0 for mark in marks) or any(
            start is None or start < 0 for start in active
        ):
            counts["unplaceable_tag"] += 1
            continue
        cutoff = min(active, default=INFINITY)
        censor = min(
            (mark.start for mark in marks if mark.length is None or mark.length <= 0),
            default=INFINITY,
        )
        bound = min(cutoff, censor)
        counts["duplicate"] += len(marks) - len(set(marks))
        counts["censored_buzz_starts"] += len({
            mark.start for mark in marks
            if mark.label == "BUZZ" and mark.focal and mark.exposure == "BP"
            and censor <= mark.start < cutoff
        })
        # Keep valid post-cutoff marks as overlap evidence. Do not cross an unknown duration.
        components = windows([mark for mark in marks if mark.start < censor])
        for index, component in enumerate(components):
            anchors = {
                mark.start for mark in component
                if mark.label == "BUZZ" and mark.focal and mark.exposure == "BP" and mark.start < bound
            }
            if not anchors:
                continue
            counts["buzz_starts"] += len(anchors)
            if not eligible(component, bound):
                counts["anchor_barrier"] += len(anchors)
                continue
            buzz = component[0]
            if index == 0 or not eligible(components[index - 1], bound):
                counts["prior_missing_or_barrier"] += 1
                continue
            prior = components[index - 1][0]
            prior_gap = buzz.start - prior.end
            if not prior.regular or not -EPS <= prior_gap <= MAX_GAP:
                counts["prior_mode_quality_or_gap"] += 1
                continue
            cue = features(prior, buzz, max(prior_gap, 0))
            if cue is None:
                counts["features_missing"] += 1
                continue
            counts["anchors_with_context"] += 1
            if index + 1 == len(components):
                counts["followup_missing"] += 1
                continue
            following = components[index + 1]
            if not eligible(following, bound):
                counts["followup_barrier"] += 1
                continue
            successor = following[0]
            if successor.label != "RC":
                counts["followup_other_mode"] += 1
                continue
            gap = successor.start - buzz.end
            if gap > MAX_GAP:
                counts["followup_late"] += 1
                continue
            if gap < -EPS or not successor.regular:
                counts["followup_quality"] += 1
                continue
            gap = max(gap, Decimal(0))
            counts["touch" if gap == 0 else "short" if gap < 1 else "positive"] += 1
            cases.append(Case(tag, buzz.start, gap, cue))
    return sorted(cases, key=lambda case: (case.tag, case.start)), dict(flow)


def least_squares(train, y, test):
    mean = train.mean(0)
    centered = train - mean
    scale = np.sqrt((centered ** 2).mean(0))
    keep = np.any(train != train[0], axis=0)
    scaled = centered[:, keep] / scale[keep]
    target = y.mean()
    design = np.vstack((scaled, np.eye(scaled.shape[1])))
    slopes = np.linalg.lstsq(design, np.r_[y - target, np.zeros(scaled.shape[1])], rcond=None)[0]
    prediction = target + ((test[:, keep] - mean[keep]) / scale[keep]) @ slopes
    return prediction, float(slopes[-1]) if keep[-1] else 0.0


def forecast(cases, fit=least_squares):
    dates = np.array([case.date for case in cases])
    all_x = np.array([case.features for case in cases])
    y = np.array([log1p(case.gap) for case in cases])
    predictions = np.empty((len(cases), 3))
    slopes, losses = {}, {}
    for date in sorted(set(dates)):
        mask = dates == date
        coefficients = []
        for model, extra in enumerate(([], [10], [11])):
            x = all_x[:, list(range(10)) + extra]
            predictions[mask, model], slope = fit(x[~mask], y[~mask], x[mask])
            coefficients.append(slope)
        slopes[date] = coefficients
        losses[date] = np.mean((y[mask, None] - predictions[mask]) ** 2, axis=0)
    return y, predictions, slopes, losses


def summarize(cases):
    sizes = Counter(case.date for case in cases)
    if len(sizes) < 6 or len(cases) < 100:
        return {"n": len(cases), "dates": len(sizes)}, None
    y, predictions, slopes, losses = forecast(cases)
    by_date = np.array(list(losses.values()))
    rng = Random(26122957)
    indexes = [rng.choices(range(len(sizes)), k=len(sizes)) for _ in range(10000)]
    differences = by_date[:, [0, 2]] - by_date[:, [1, 1]]
    intervals = np.quantile(differences[indexes].mean(axis=1), [0.025, 0.975], axis=0)
    return {
        "n": len(cases), "dates": len(sizes), "mse": by_date.mean(0).tolist(),
        "odba_gain_ci_vs_context_and_stroke": intervals.T.tolist(),
        "odba_mean_slope": float(np.mean([value[1] for value in slopes.values()])),
        "date_counts": dict(sizes),
        "date_mse": {date: loss.tolist() for date, loss in losses.items()},
    }, (y, predictions)


def analyze(cases, flow, case_path):
    main, prediction = summarize(cases)
    positive_cases = [case for case in cases if case.gap >= 1]
    positive, _ = summarize(positive_cases)
    largest = min(main.get("date_counts", {}), key=lambda date: (-main["date_counts"][date], date), default=None)
    remaining, _ = summarize([case for case in cases if case.date != largest])
    support = sum(row["anchors_with_context"] for row in flow.values())
    rapid = sum(row["touch"] + row["short"] for row in flow.values())
    bounds = [rapid / support, (rapid + support - len(cases)) / support] if support else None

    def positive_gains(report):
        baseline, odba, stroke = report["mse"]
        return baseline > odba and stroke > odba

    if any("mse" not in cohort for cohort in (main, positive, remaining)):
        verdict = "INCONCLUSIVE"
    else:
        baseline, odba, _ = main["mse"]
        win = (
            baseline > 0 and (baseline - odba) / baseline >= 0.01
            and all(interval[0] > 0 for interval in main["odba_gain_ci_vs_context_and_stroke"])
            and main["odba_mean_slope"] > 0
            and positive_gains(remaining) and positive_gains(positive)
        )
        verdict = "ODBA_WINS" if win else "FORECAST_UNSUPPORTED"
    if case_path is not None and prediction is not None:
        y, predictions = prediction
        with case_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("tag", "buzz_start", "gap_seconds", "observed_log_gap",
                             *MODELS, *(name + "_absolute_error" for name in MODELS)))
            for case, observed, estimates in zip(cases, y, predictions):
                writer.writerow((case.tag, case.start, case.gap, observed, *estimates, *abs(estimates - observed)))
    return {
        "verdict": verdict, "models": MODELS, "primary": main, "positive_gap": positive,
        "largest": largest, "without_largest": remaining, "flow": flow, "rapid": rapid,
        "rapid_denominator": support, "rapid_bounds": bounds,
    }


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-cases", type=Path)
    return parser.parse_args()


def main():
    args = arguments()
    cases, flow = collect(read(args.source))
    print(json.dumps(analyze(cases, flow, args.private_cases), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

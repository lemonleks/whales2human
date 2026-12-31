"""Check case membership from individual marks and refit by ridge normal equations."""

from bisect import bisect_left
from collections import defaultdict
from dataclasses import replace
from decimal import Decimal
import json
from math import log, log1p
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import numpy as np


def reconstruct(tags):
    rows = []
    for tag, raw in tags.items():
        active = [row.start for row in raw if row.exposure in score.EXPOSURES]
        kept = {
            row for row in raw
            if not (row.clicks == 0 and row.length is not None and 0 <= row.length <= score.EPS)
        }
        if any(start is None or start < 0 for start in active) or any(
            row.start is None or row.start < 0 for row in kept
        ):
            continue
        censor = min((row.start for row in kept if row.length is None or row.length <= 0), default=score.INFINITY)
        stop = min([censor, *active])
        by_start = defaultdict(list)
        for row in kept:
            if row.start < censor:
                by_start[row.start].append(row)
        starts = sorted(by_start)
        previous_end = -score.INFINITY
        clean = []
        for index, start in enumerate(starts):
            marks = by_start[start]
            next_start = starts[index + 1] if index + 1 < len(starts) else score.INFINITY
            end = max(mark.end for mark in marks)
            mark = marks[0]
            if (
                len(marks) == 1 and start >= previous_end - score.EPS and end <= next_start + score.EPS
                and end <= stop and mark.focal and mark.exposure == "BP" and mark.label in {"RC", "BUZZ"}
            ):
                clean.append(mark)
            else:
                clean.append(None)
            previous_end = max(previous_end, end)
        for before, buzz, after in zip(clean, clean[1:], clean[2:]):
            if before is None or buzz is None or after is None or buzz.label != "BUZZ":
                continue
            if any(
                row.label != "RC" or row.clicks is None or row.clicks < 5 or row.clicks / row.length > 5
                for row in (before, after)
            ):
                continue
            lead = buzz.start - before.end
            gap = after.start - buzz.end
            if any(not -score.EPS <= value <= score.MAX_GAP for value in (lead, gap)):
                continue
            activity = (before.odba, before.strokes, buzz.odba, buzz.strokes)
            if any(value is None or value < 0 for value in activity):
                continue
            if buzz.depth is None or buzz.speed is None or buzz.clicks is None or buzz.clicks <= 0:
                continue
            features = (
                float(buzz.depth), float(buzz.speed), log(buzz.length), log(buzz.clicks / buzz.length),
                log1p(buzz.end), log1p(max(lead, 0)), log(before.length), log(before.clicks / before.length),
                log1p(before.odba), log1p(before.strokes / before.length),
                log1p(buzz.odba), log1p(buzz.strokes / buzz.length),
            )
            rows.append(score.Case(tag, buzz.start, max(gap, Decimal(0)), features))
    return sorted(rows, key=lambda row: (row.tag, row.start))


def refit(cases):
    records = np.array([row.features for row in cases])
    responses = np.log1p(np.array([float(row.gap) for row in cases]))
    labels = np.array([row.date for row in cases])
    predictions = np.empty((len(cases), 3))
    for date in sorted(set(labels)):
        hold = labels == date
        for index, cols in enumerate((list(range(10)), list(range(11)), [*range(10), 11])):
            covariates = records[:, cols]
            train = covariates[~hold]
            nonconstant = np.ptp(train, axis=0) > 0
            covariates = covariates[:, nonconstant]
            train = train[:, nonconstant]
            standard = (covariates - np.mean(train, axis=0)) / np.std(train, axis=0)
            design = np.c_[np.ones(len(cases)), standard]
            fitting = design[~hold]
            penalty = np.eye(design.shape[1])
            penalty[0, 0] = 0.0
            weights = np.linalg.solve(fitting.T @ fitting + penalty, fitting.T @ responses[~hold])
            predictions[hold, index] = design[hold] @ weights
    return predictions


def timing_sensitivity(cases):
    """Post hoc replay of the reviewer's diagnostic, separate from the frozen fits."""
    threshold = log1p(1e-9)
    adjusted = []
    changed = 0
    for case in cases:
        # Feature 5 is log1p of the preceding gap. Keep the return gap as scored.
        if 0 < case.features[5] < threshold:
            case = replace(case, features=case.features[:5] + (0.0,) + case.features[6:])
            changed += 1
        adjusted.append(case)
    _, predictions, _, losses = score.forecast(adjusted)
    np.testing.assert_allclose(predictions, refit(adjusted), rtol=1e-9, atol=1e-9)
    means = np.mean(list(losses.values()), axis=0)
    return {"positive_gaps_zeroed": changed, "mean_date_mse": dict(zip(score.MODELS, means.tolist()))}


def gap_extrapolation(tags, cases, worst_date):
    preceding = {}
    for tag, marks in tags.items():
        rows = sorted({
            mark for mark in marks
            if mark.start is not None
            and not (mark.clicks == 0 and mark.length is not None and 0 <= mark.length <= score.EPS)
        }, key=lambda mark: mark.start)
        preceding[tag] = ([row.start for row in rows], rows)
    training, held = [], []
    for case in cases:
        starts, rows = preceding[case.tag]
        previous = rows[bisect_left(starts, case.start) - 1]
        gap = max(Decimal(0), case.start - previous.end)
        (held if case.date == worst_date else training).append(gap)
    log_gap = np.array([log1p(value) for value in training])
    spread = float(log_gap.std())
    return {
        "date": worst_date,
        "train_n": len(training),
        "train_exact_zeros": training.count(0),
        "train_distinct": len(set(training)),
        "train_max_seconds": str(max(training)),
        "train_log_gap_sd": spread,
        "held_n": len(held),
        "held_max_seconds": str(max(held)),
        "held_max_abs_standardized": (
            max(abs(log1p(value) - log_gap.mean()) for value in held) / spread if spread else None
        ),
    }



def check():
    args = score.arguments()
    tags = score.read(args.source)
    rows, flow = score.collect(tags)
    independently = reconstruct(tags)
    if rows != independently:
        raise AssertionError("Independent opportunity reconstruction disagrees")
    counts = {key: sum(date[key] for date in flow.values()) for key in {
        field for date in flow.values() for field in date
    }}
    classified = sum(counts.get(key, 0) for key in (
        "anchor_barrier", "prior_missing_or_barrier", "prior_mode_quality_or_gap", "features_missing",
        "anchors_with_context",
    ))
    if counts.get("buzz_starts", 0) != classified:
        raise AssertionError("Anchor coverage does not reconcile")
    classified = len(rows) + sum(counts.get(key, 0) for key in (
        "followup_missing", "followup_barrier", "followup_other_mode", "followup_late", "followup_quality",
    ))
    if counts.get("anchors_with_context", 0) != classified:
        raise AssertionError("Follow-up coverage does not reconcile")

    main = score.analyze(rows, flow, args.private_cases)
    largest = main["largest"]
    panels = (rows, [row for row in rows if row.gap >= 1], [row for row in rows if row.date != largest])
    error = 0.0
    scaled_error = 0.0
    main['independent_comparison'] = {}
    for name, panel in zip(("primary", "positive_gap", "without_largest"), panels):
        if len(panel) < 100 or len({row.date for row in panel}) < 6:
            continue
        _, estimates, _, _ = score.forecast(panel)
        independent = refit(panel)
        difference = np.abs(independent - estimates)
        scale = np.maximum(1.0, np.maximum(np.abs(estimates), np.abs(independent)))
        max_diff = float(np.max(difference))
        max_scaled = float(np.max(difference / scale))
        main["independent_comparison"][name] = {"absolute": max_diff, "scaled": max_scaled}
        error = max(error, max_diff)
        if name == "primary":
            worst = max(main[name]["date_mse"], key=lambda date: main[name]["date_mse"][date][0])
            main["preceding_gap_extrapolation"] = gap_extrapolation(tags, rows, worst)
        scaled_error = max(scaled_error, max_scaled)
    if scaled_error > 1e-9:
        raise AssertionError(f"Independent forecast mismatch: {scaled_error:.3g} after scaling")
    main["post_hoc_sub_nanosecond_check"] = timing_sensitivity(rows)
    print(f"CHECK_PASS n={len(rows)} dates={len({row.date for row in rows})} "
          f"max_prediction_diff={error:.3g} scaled_diff={scaled_error:.3g}")
    print(json.dumps(main, indent=2, sort_keys=True))


if __name__ == "__main__":
    check()

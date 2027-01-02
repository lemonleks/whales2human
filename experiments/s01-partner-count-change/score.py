"""Score the registered directional forecast on a local S01 dialogue CSV."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from hashlib import file_digest
import json
import os
from pathlib import Path
from random import Random
from statistics import mean, median

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

S = 10_000_000
PENALTY = .05
DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
GROUP_OF = dict(zip(
    "sw114b sw119a sw078a sw085a sw090a sw091a sw097a sw100a sw115b sw133a sw134a".split(),
    ("2014-04-24 2014-04-29 2015-03-19 2015-03-26 2015-03-31 2015-03-31 "
     "2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13").split(),
))


@dataclass(frozen=True)
class Row:
    line: int
    role: int
    count: int
    marks: tuple

    @property
    def start(self):
        return self.marks[0]


@dataclass(frozen=True)
class Case:
    group: str
    rec: str
    line: int
    issue: int
    x: tuple
    change: int
    target: int
    category: str
    outcome_line: int | None


def ticks(field):
    try:
        seconds = Decimal(field or "")
        return round(seconds * S) if seconds.is_finite() else None
    except InvalidOperation:
        return None


def integer(field):
    try:
        value = Decimal(field)
        return int(value) if value.is_finite() and value == int(value) else 0
    except InvalidOperation:
        return 0


def read(path):
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("S01 dialogue SHA-256 mismatch")
    sections = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            rec = row["REC"]
            if rec[:6] not in GROUP_OF:
                continue
            start = ticks(row["TsTo"])
            if start is None:
                raise ValueError(f"Invalid onset at line {line}")
            count = integer(row["nClicks"])
            marks = [start]
            for index in range(1, count):
                gap = ticks(row.get(f"ICI{index}"))
                if gap is None or gap <= 0:
                    break
                marks.append(marks[-1] + gap)
            sections[rec].append(Row(line, integer(row["Whale"]), count, tuple(marks)))
    return {rec: sorted(rows, key=lambda r: (r.start, r.line)) for rec, rows in sections.items()}


def visible(rows, cutoff):
    return [replace(row, marks=row.marks[:bisect_right(row.marks, cutoff)])
            for row in rows if row.start <= cutoff]


def qualified(row, rows):
    return (row.role > 0 and row.count >= 2 and row.count == len(row.marks)
            and all(right - left >= 15 * S // 1000
                    for left, right in zip(row.marks, row.marks[1:]))
            and all(other.line == row.line or other.start > row.marks[-1]
                    or other.marks[-1] < row.start for other in rows))


def issue(rows, anchor, cutoff):
    at_issue = visible(rows, cutoff)
    current = next(row for row in at_issue if row.line == anchor.line)
    if not qualified(current, at_issue) or any(
        row.line != current.line and row.start >= current.start for row in at_issue
    ):
        return "anchor_conflict_or_incomplete", None
    before = visible(at_issue, current.start - 1)
    history = [row for row in before if row.start >= current.start - 30 * S]
    own = [row for row in history if row.role == 1]
    partner = [row for row in history if row.role == anchor.role]
    if len(own) < 2 or not partner:
        return "short_history", None
    previous, recent, earlier_a = *own[-2:], partner[-1]
    if not all(qualified(row, before) for row in (previous, recent, earlier_a)):
        return "history_conflict_or_incomplete", None
    own_clean = [row.count for row in own if qualified(row, before)]
    change = current.count - earlier_a.count
    difference = current.count - recent.count
    x = (recent.count, previous.count, mean(own_clean), own_clean.count(recent.count) / len(own_clean),
         len(history), len(own), (cutoff - recent.start) / S, (cutoff - earlier_a.start) / S,
         (current.marks[-1] - current.start) / S, current.count, difference, abs(difference),
         abs(change))
    return "issued", (x, change)


def cases(sections):
    observations, audit = [], []
    for rec, rows in sorted(sections.items()):
        for anchor in rows:
            if anchor.role <= 1:
                continue
            cutoff = anchor.marks[-1] + S // 10
            status, decision = issue(rows, anchor, cutoff)
            if decision is None:
                audit.append((rec, anchor.line, status))
                continue
            # Treat the declared sizes as fixed while withholding all later marks.
            curtailed = visible(rows, cutoff)
            if issue(curtailed, anchor, cutoff) != (status, decision):
                raise ValueError("Withholding later marks changed a forecast")
            x, change = decision
            next_row = next((row for row in rows if row.start > cutoff), None)
            target, category, outcome = 0, "no_listed_start", None
            if next_row is not None and next_row.start <= cutoff + 5 * S:
                outcome = next_row.line
                if not qualified(next_row, rows):
                    audit.append((rec, anchor.line, "censored_first_start", outcome))
                    continue
                category = "other_role"
                if next_row.role == 1:
                    target = int(next_row.count > x[0]) - int(next_row.count < x[0])
                    category = {-1: "B_down", 0: "B_equal", 1: "B_up"}[target]
            observations.append(Case(GROUP_OF[rec[:6]], rec, anchor.line, cutoff,
                                     x, change, target, category, outcome))
            audit.append((rec, anchor.line, category, outcome))
    return observations, audit


def forecast(features, actual, groups, constrained):
    predictions = np.zeros(len(actual))
    for held in sorted(set(groups)):
        tests = groups == held
        training = ~tests
        counts = Counter(groups[training])
        if not counts:
            raise ValueError("Need at least two groups for leave-group-out fitting")
        weights = np.array([1 / (len(counts) * counts[group]) for group in groups[training]])
        x = features[training]
        center = np.average(x, axis=0, weights=weights)
        scale = np.sqrt(np.average((x - center) ** 2, axis=0, weights=weights))
        varying = np.ptp(x, axis=0) > 0
        transform = lambda a: np.where(varying, (a - center) / np.where(varying, scale, 1), 0)
        x = transform(x)
        target = actual[training]
        intercept = np.average(target, weights=weights)
        rhs = x.T @ (weights * (target - intercept))
        gram = (x.T * weights) @ x + PENALTY * np.eye(x.shape[1])
        slope = np.linalg.solve(gram, rhs)
        if constrained and slope[-1] < 0:
            slope = np.append(np.linalg.solve(gram[:-1, :-1], rhs[:-1]), 0)
        predictions[tests] = np.clip(intercept + transform(features[tests]) @ slope, -1, 1)
    return predictions


def evaluate(observations, audit):
    groups = np.array([case.group for case in observations])
    dates = sorted(set(groups))
    actual = np.array([case.target for case in observations])
    baseline = np.array([case.x for case in observations], dtype=float)
    signed = np.array([case.change for case in observations])
    strata = defaultdict(list)
    for i, case in enumerate(observations):
        strata[case.group, case.rec, case.x[9], abs(case.change)].append(i)
    order = sorted(strata)
    for key in order:
        strata[key].sort(key=lambda i: (observations[i].issue, observations[i].line))
    movable = [i for key in order if len(set(signed[strata[key]])) > 1 for i in strata[key]]

    def per_group(loss):
        return {date: float(np.mean(loss[groups == date])) for date in dates}

    prior = forecast(baseline, actual, groups, False)
    update = forecast(np.column_stack((baseline, signed)), actual, groups, True)
    prior_error, update_error = (prior - actual) ** 2, (update - actual) ** 2
    gains = per_group(prior_error - update_error)
    gain = mean(gains.values())
    omissions = {key: mean(value for date, value in gains.items() if date != key) for key in dates}
    strict = {date: value for date, value in gains.items() if date not in ("2014-04-29", "2015-03-31")}
    rng = Random(261229)
    control = []
    for _ in range(199):
        shifted = signed.copy()
        for key in order:
            indices = strata[key]
            offset = rng.randrange(len(indices))
            shifted[indices] = signed[indices[offset:] + indices[:offset]]
        wrong = forecast(np.column_stack((baseline, shifted)), actual, groups, True)
        control.append(mean(per_group(prior_error - (wrong - actual) ** 2).values()))
    support = len(observations) >= 80 and len(dates) >= 5 and np.count_nonzero(actual) >= 20
    support = support and len(movable) >= 15 and len(set(groups[movable])) >= 3
    passed = gain >= .005 and min(omissions.values()) > 0 and gain > median(control)
    verdict = "unresolved" if not support else "passes" if passed else "misses"
    summary = {
        "scores": len(observations), "groups": len(dates),
        "excerpts": len({case.rec for case in observations}),
        "flow": dict(Counter(row[2] for row in audit)), "movable": len(movable),
        "movable_groups": len(set(groups[movable])), "nonzero": int(np.count_nonzero(actual)),
        "baseline": mean(per_group(prior_error).values()), "updated": mean(per_group(update_error).values()),
        "gain": gain, "rotation_median": median(control), "rotation_range": [min(control), max(control)],
        "gain_by_group": gains, "scores_by_group": dict(Counter(groups)),
        "left_out": omissions, "without_disputed_groups": mean(strict.values()) if strict else None,
        "verdict": verdict,
    }
    details = [{"case": case.line, "outcome": case.outcome_line, "category": case.category,
                "baseline": float(p), "updated": float(q), "gain": float(delta)}
               for case, p, q, delta in zip(observations, prior, update, prior_error - update_error)]
    return summary, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--private-audit", type=Path, help="Write row locators and losses to a private file")
    args = parser.parse_args()
    observations, audit = cases(read(args.dialogues))
    summary, details = evaluate(observations, audit)
    if args.private_audit:
        args.private_audit.write_text(json.dumps({"decisions": audit, "scores": details}, indent=2) + "\n",
                                      encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"S01 scores {summary['scores']}, date groups {summary['groups']}, "
          f"gain {summary['gain']:+.8f}, verdict {summary['verdict']}")


if __name__ == "__main__":
    main()

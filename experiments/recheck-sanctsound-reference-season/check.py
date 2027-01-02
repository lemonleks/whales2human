"""Independent parse, dense trust-region fit, and week-weighted verification."""
import csv
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import random
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone

import numpy as np
from scipy.optimize import root
from scipy.special import expit

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
TABLE = "experiments/seen-but-silent/references.csv"
DIGEST = "059f928c079a4a429e91573babbff03e9ccc5193deeab9598d977d969d36c7a7"
SITES = ("CI02", "MB01", "MB02")
TOLERANCE = 2e-7


def source_rows():
    payload = subprocess.run(["git", "show", BASE + ":" + TABLE], check=True, stdout=subprocess.PIPE).stdout
    assert hashlib.sha256(payload).hexdigest() == DIGEST
    header, *source = csv.reader(io.StringIO(payload.decode("utf-8")))
    assert header == ["group", "station", "day", "start_utc", "score", "live_rule", "reader_E", "reader_F"]
    valid, invalid, seen = [], {}, {}
    for line, (group, station, day, stamp, score_text, *_ignored) in enumerate(source, start=2):
        if group == "quiet":
            invalid[line] = "quiet"
            continue
        assert group in ("pinniped", "humpback") and station in SITES
        try:
            parsed = datetime.fromisoformat(stamp)
            stamp = (parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
            assert stamp.date() == date.fromisoformat(day)
        except (ValueError, AssertionError):
            invalid[line] = "invalid_date"
            continue
        try:
            acoustic = float(score_text)
            assert np.isfinite(acoustic)
        except (ValueError, AssertionError):
            invalid[line] = "invalid_score"
            continue
        label = int(group == "humpback")
        loc = (station, stamp)
        if loc in seen:
            assert seen[loc] == (label, acoustic)
            invalid[line] = "duplicate"
            continue
        seen[loc] = label, acoustic
        week = tuple(stamp.isocalendar()[:2])
        if tuple((stamp + timedelta(microseconds=29_999_999)).isocalendar()[:2]) != week:
            invalid[line] = "week_boundary"
            continue
        valid.append((line, station, stamp, week, label, acoustic))
    return valid, invalid


def weighted_days(rows):
    counter = Counter((row[4], row[1], row[2].date()) for row in rows)
    number = Counter(key[0] for key in counter)
    return np.array([1 / (2 * number[row[4]] * counter[row[4], row[1], row[2].date()])
                     for row in rows])


def feature_array(rows):
    design = np.zeros((len(rows), 52))
    design[:, 0] = 1
    for i, (_, station, stamp, _, _, _) in enumerate(rows):
        site, month = SITES.index(station), stamp.month - 1
        design[i, (1 + site, 4 + month, 16 + 12 * site + month)] = 1
    return design


def folds(rows):
    design = feature_array(rows)
    score = np.array([row[5] for row in rows])
    label = np.array([row[4] for row in rows])
    by_week = defaultdict(list)
    for i, row in enumerate(rows):
        by_week[row[3]].append(i)
    out = np.empty((len(rows), 2))
    for indexes in by_week.values():
        train = np.ones(len(rows), dtype=bool)
        train[indexes] = False
        weights = weighted_days([row for row, keep in zip(rows, train) if keep])
        values = score[train]
        mean = weights @ values
        sigma = np.sqrt(weights @ ((values - mean) ** 2))
        norm = (score - mean) / sigma if sigma else np.zeros_like(score)
        for model, full in enumerate((design, np.column_stack((design, norm)))):
            given = full[train]
            # Powell hybrid root finding on the first-order equations.
            penalty = np.full(given.shape[1], 0.01)
            penalty[0] = 0

            def derivatives(beta):
                probs = expit(given @ beta)
                gradient = given.T @ (weights * (probs - label[train])) + beta * penalty
                jacobian = given.T @ (given * (weights * probs * (1 - probs))[:, None])
                return gradient, jacobian + np.diag(penalty)

            solved = root(lambda beta: derivatives(beta)[0], np.zeros(given.shape[1]),
                          jac=lambda beta: derivatives(beta)[1], method="hybr", options={"xtol": 1e-10})
            assert max(abs(solved.fun)) < 1e-8, solved.message
            out[indexes, model] = expit(full[indexes] @ solved.x)
    return out


def independently_group(rows, predictions):
    labels = np.array([row[4] for row in rows])
    squared = (predictions - labels[:, None]) ** 2
    right = (predictions >= 0.5) == labels[:, None]
    keys = sorted({row[3] for row in rows})
    measures = np.zeros((len(keys), 2, 5))
    by_day = defaultdict(list)
    for i, row in enumerate(rows):
        by_day[row[3], row[4], row[1], row[2].date()].append(i)
    index = {key: i for i, key in enumerate(keys)}
    for (week, label, _, _), items in by_day.items():
        measures[index[week], label, :] += np.r_[1, squared[items].mean(axis=0), right[items].mean(axis=0)]
    combined = measures.sum(axis=0)
    by_label = combined[:, 1:] / combined[:, :1]
    counts_by_label = np.array([(~right[labels == label]).sum(axis=0) for label in (0, 1)])
    # The common denominator is constant, so compare exact integer numerators.
    relative_weight = measures[:, 0, 0] * combined[1, 0] + measures[:, 1, 0] * combined[0, 0]
    dominant = int(np.argmax(relative_weight))
    return by_label.mean(axis=0), by_label[:, 2:].T, counts_by_label.T, measures, keys[dominant]


def bootstrap(measures):
    rng = random.Random(4329)
    draws = np.bincount
    n = len(measures)
    multiplicities = np.stack([draws([rng.randrange(n) for _ in range(n)], minlength=n) for _ in range(9999)])
    sums = (multiplicities @ measures.reshape(n, -1)).reshape(-1, 2, 5)
    valid = (sums[:, :, 0] > 0).all(axis=1)
    averages = (sums[valid, :, 1:] / sums[valid, :, :1]).mean(axis=1)
    paired = np.c_[averages, averages[:, 0] - averages[:, 1]]
    return np.quantile(paired, [0.025, 0.975], axis=0).T, len(sums) - sum(valid)


def support(rows, mode):
    entries = defaultdict(list)
    active_sites = set(SITES)
    for _, station, stamp, week, label, _ in rows:
        assert station in active_sites
        key = (f"{station}/{stamp.month:02d}" if mode == "calendar"
               else f"{station}/{stamp.strftime('%Y-%m')}")
        entries[key].append((stamp.date(), week, label))
    return {key: [[sum(y == label for _, _, y in items),
                  len({day for day, _, y in items if y == label}),
                  len({week for _, week, y in items if y == label})] for label in (0, 1)]
            for key, items in entries.items()}


def fixtures():
    for separate_months in (True, False):
        rows = []
        for week in range(4):
            for label in (0, 1):
                month = label if separate_months else 0
                stamp = datetime(2024, 1 + month, 1, tzinfo=timezone.utc) + timedelta(days=week * 7)
                key = tuple(stamp.isocalendar()[:2])
                score = 7.0 if separate_months else float(label)
                rows.append((len(rows) + 2, "CI02", stamp, key, label, score))
        p = folds(rows)
        losses = independently_group(rows, p)[0]
        if separate_months:
            assert losses[2] == 1.0 and abs(losses[0] - losses[1]) < TOLERANCE
        else:
            assert abs(losses[0] - 0.25) < TOLERANCE and losses[1] < 0.05


def check():
    fixtures()
    rows, excluded = source_rows()
    predictions = folds(rows)
    stats, recall, misses, measures, dominant = independently_group(rows, predictions)
    confidence, omitted = bootstrap(measures)
    kept = [row for row in rows if row[3] != dominant]
    refitted = independently_group(kept, folds(kept))[0]
    score = Path(__file__).with_name("score.py")
    raw = subprocess.check_output([sys.executable, "-I", "-B", str(score), "--json"], encoding="utf-8")
    reference = json.loads(raw)
    summary = reference["result"]
    cases = {item["line"]: item for item in reference["cases"]}
    assert excluded == {key: item["reason"] for key, item in cases.items() if item["reason"]}
    expected = np.array([[cases[row[0]]["metadata_probability"], cases[row[0]]["score_probability"]]
                         for row in rows])
    gap = float(np.max(np.abs(expected - predictions)))
    assert gap < TOLERANCE
    assert np.allclose([cases[row[0]]["weight"] for row in rows], weighted_days(rows), atol=1e-14, rtol=0)
    assert np.allclose(stats, summary["metrics"]["brier"] + summary["metrics"]["accuracy"], atol=TOLERANCE, rtol=0)
    assert np.allclose(recall, summary["metrics"]["recall"], atol=TOLERANCE, rtol=0)
    assert np.array_equal(misses, summary["metrics"]["misses"])
    assert tuple(summary["dominant"]) == dominant
    assert np.allclose(refitted, summary["without_dominant"]["brier"] + summary["without_dominant"]["accuracy"],
                       atol=TOLERANCE, rtol=0)
    assert confidence.shape == (5, 2) and omitted == summary["bootstrap_omitted"]
    for estimates, metric in zip(confidence, ("brier_0", "brier_1", "accuracy_0", "accuracy_1", "gain")):
        assert np.allclose(estimates, summary["intervals"][metric], atol=TOLERANCE, rtol=0)
    for mode in ("calendar", "exact"):
        assert support(rows, mode) == summary["coverage"][mode]
    print(f"CHECK PASS: {len(rows)} clip predictions, maximum probability difference {gap:.2e}")
    print("Independent support, weekly intervals, deletion/refit, and two synthetic contrasts agree.")


if __name__ == "__main__":
    check()

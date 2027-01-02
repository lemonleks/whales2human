"""Rebuild cases independently and verify loss with augmented least squares."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
from statistics import mean, median
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

DAY = dict(zip(
    ("sw114b", "sw119a", "sw078a", "sw085a", "sw090a", "sw091a",
     "sw097a", "sw100a", "sw115b", "sw133a", "sw134a"),
    ("2014-04-24", "2014-04-29", "2015-03-19", "2015-03-26", "2015-03-31", "2015-03-31",
     "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"),
))
S = 10 ** 7


def numeric(text, units):
    try:
        return round(units * Fraction(text))
    except (ValueError, ZeroDivisionError, TypeError):
        return None


def whole(text):
    try:
        value = Fraction(text)
        return int(value) if value.denominator == 1 else 0
    except (ValueError, ZeroDivisionError):
        return 0


def reconstruct(path):
    if sha256(path.read_bytes()).hexdigest() != (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError("Wrong dialogue release")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header, *records = csv.reader(stream)
    for line, record in enumerate(records, 2):
        item = dict(zip(header, record))
        tag = item["REC"][:6]
        if tag not in DAY:
            continue
        count = whole(item["nClicks"])
        marks = [numeric(item["TsTo"], S)]
        if marks[0] is None:
            raise ValueError("Invalid onset")
        for k in range(1, count):
            step = numeric(item.get("ICI" + str(k)), S)
            if not step or step < 0:
                break
            marks.append(marks[-1] + step)
        recordings[item["REC"]].append((marks[0], line, whole(item["Whale"]), count, marks))
    return sorted(recordings.items())


def usable(rows, cutoff):
    spans = [(row[0], max(x for x in row[-1] if x <= cutoff), row[1])
             for row in rows if row[0] <= cutoff]
    by_line = {row[1]: row for row in rows}
    isolated = set()
    for index, (left, right, line) in enumerate(spans):
        row = by_line[line]
        if row[2] <= 0 or row[3] < 2 or len(row[-1]) != row[3] or row[-1][-1] > cutoff:
            continue
        if min(np.diff(row[-1])) < 150_000:
            continue
        if all(end < left for _, end, _ in spans[:index]) and (
            index == len(spans) - 1 or spans[index + 1][0] > right
        ):
            isolated.add(line)
    return isolated


def recount(recordings):
    examples, flow = [], Counter()
    for rec, unordered in recordings:
        rows = sorted(unordered)
        all_complete = usable(rows, max(row[-1][-1] for row in rows))
        for index, (start, line, a, n, marks) in enumerate(rows):
            if a <= 1:
                continue
            cutoff = marks[-1] + 1_000_000
            if (line not in usable(rows, cutoff)
                or (index + 1 < len(rows) and rows[index + 1][0] <= cutoff)):
                flow["anchor_conflict_or_incomplete"] += 1
                continue
            preceding = [row for row in rows if start - 300_000_000 <= row[0] < start]
            b = [row for row in preceding if row[2] == 1]
            a_priors = [row for row in preceding if row[2] == a]
            if len(b) < 2 or not a_priors:
                flow["short_history"] += 1
                continue
            clean = usable(rows, start - 1)
            previous_a = a_priors[-1]
            if {b[-1][1], b[-2][1], previous_a[1]} - clean:
                flow["history_conflict_or_incomplete"] += 1
                continue
            b_history = [row[3] for row in b if row[1] in clean]
            recent = b_history[-1]
            change = n - previous_a[3]
            target = 0
            category = "no_listed_start"
            if index + 1 < len(rows) and rows[index + 1][0] <= cutoff + 50_000_000:
                first = rows[index + 1]
                if first[1] not in all_complete:
                    flow["censored_first_start"] += 1
                    continue
                category = "other_role"
                if first[2] == 1:
                    target = (first[3] > recent) - (first[3] < recent)
                    category = ("B_equal", "B_up", "B_down")[target]
            flow[category] += 1
            x = [recent, b[-2][3], sum(b_history) / len(b_history),
                 sum(value == recent for value in b_history) / len(b_history),
                 len(preceding), len(b), (cutoff - b[-1][0]) / S, (cutoff - previous_a[0]) / S,
                 (marks[-1] - start) / S, n, n - recent, abs(n - recent), abs(change)]
            examples.append((DAY[rec[:6]], rec, n, abs(change), cutoff, line, x, change, target))
    return examples, flow


def fit(features, y, groups, direction=False):
    p = np.empty(len(y))
    for held in sorted(set(groups)):
        mask = groups != held
        w = np.array([1 / np.sum(groups[mask] == key) for key in groups[mask]])
        w /= w.sum()
        size = features.shape[1]
        x = features[mask]
        center = np.sum(w[:, None] * x, axis=0)
        scale = np.sqrt(np.sum(w[:, None] * (x - center) ** 2, axis=0))
        varying = np.max(x, axis=0) != np.min(x, axis=0)
        z = np.zeros_like(features)
        z[:, varying] = (features[:, varying] - center[varying]) / scale[varying]
        design = np.column_stack((np.ones(len(y)), z))
        regularizer = np.column_stack((np.zeros(size), np.eye(size))) * np.sqrt(.05)
        system = np.vstack((design[mask] * np.sqrt(w[:, None]), regularizer))
        rhs = np.r_[y[mask] * np.sqrt(w), np.zeros(size)]
        coeff = np.linalg.lstsq(system, rhs, rcond=None)[0]
        if direction and coeff[-1] < 0:
            coeff = np.r_[np.linalg.lstsq(system[:, :-1], rhs, rcond=None)[0], 0]
        p[~mask] = np.clip(design[~mask] @ coeff, -1, 1)
    return p


def compare(items):
    groups = np.asarray([row[0] for row in items])
    keys = sorted(set(groups))
    features = np.asarray([row[6] for row in items], dtype=float)
    cue = np.asarray([row[7] for row in items])
    actual = np.asarray([row[8] for row in items])
    counts = Counter(groups)
    weights = np.array([1 / (len(keys) * counts[group]) for group in groups])

    def loss(predicted):
        return float(np.dot(weights, (predicted - actual) ** 2))

    p = fit(features, actual, groups)
    q = fit(np.c_[features, cue], actual, groups, True)
    wrong_gains = []
    strata = defaultdict(list)
    for i, item in enumerate(items):
        strata[item[:4]].append(i)
    strata = [sorted(strata[key], key=lambda i: items[i][4:6]) for key in sorted(strata)]
    movable = [i for indices in strata if len(set(cue[indices])) > 1 for i in indices]
    rng = Random(261229)
    for _ in range(199):
        shuffled = cue.copy()
        for indices in strata:
            offset = rng.randrange(len(indices))
            for position, i in enumerate(indices):
                shuffled[i] = cue[indices[(position + offset) % len(indices)]]
        wrong_gains.append(loss(p) - loss(fit(np.c_[features, shuffled], actual, groups, True)))
    differences = (p - actual) ** 2 - (q - actual) ** 2
    return {
        "scores": len(items), "groups": len(keys), "excerpts": len({item[1] for item in items}),
        "nonzero": int(np.count_nonzero(actual)), "movable": len(movable),
        "movable_groups": len(set(groups[movable])), "baseline": loss(p), "updated": loss(q),
        "gain": loss(p) - loss(q), "rotation_median": median(wrong_gains),
        "gain_by_group": {key: float(np.mean(differences[groups == key])) for key in keys},
    }


if __name__ == "__main__":
    items, flow = recount(reconstruct(Path(sys.argv[1])))
    result = dict(compare(items), flow=dict(flow))
    if len(sys.argv) > 2:
        primary, _ = json.JSONDecoder().raw_decode(Path(sys.argv[2]).read_text(encoding="utf-8").lstrip())
        for key, value in result.items():
            checked = primary[key]
            if isinstance(value, float):
                assert abs(value - checked) <= 1e-12, (key, value, checked)
            elif key == "gain_by_group":
                assert set(value) == set(checked)
                assert all(abs(value[group] - checked[group]) <= 1e-12 for group in value)
            else:
                assert value == checked, (key, value, checked)
    print(json.dumps(result, indent=2))
    print(f"S01 independent: {result['scores']} scores, {result['groups']} date groups, "
          f"gain {result['gain']:+.8f}")

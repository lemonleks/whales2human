"""Reconstruct the nominal joins, admissible rotations and loss independently."""
import csv
import gzip
import io
import math
import runpy
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

S = runpy.run_path(str(Path(__file__).with_name("score.py")))


def find_cases(A, B):
    def complete(tag, edge):
        if not 5 <= edge < len(tag.t):
            return False
        for k in range(edge - 5, edge):
            if not (tag.base[k] and math.isfinite(tag.stroke[k]) and tag.mark[k] in (0, 1)):
                return False
        return all(math.isfinite(tag.z[k]) for k in range(edge - 5, edge + 1))

    slots = []
    j = -1
    for i, now in enumerate(B.t):
        if not complete(B, i) or B.z[i] < 20 or any(B.mark[i - 3:i]):
            continue
        while j + 1 < len(A.t) and A.t[j + 1] + 900 <= now:
            j += 1
        if (j >= 0 and 300 <= now - A.t[j] - 600 < 900 and complete(A, j + 1)
                and B.base[i] and B.mark[i] in (0, 1)):
            slots.append((int(j), int(i)))
    return slots


def event_features(data, edge):
    lower = edge - 180_000
    recent = {start for start, _ in data if lower <= start < edge}
    elapsed = 180_000 if not recent else edge - max(recent)
    endpoints = Counter()
    for start, duration in data:
        end = min(edge, start + duration)
        start = max(lower, start)
        if end > start:
            endpoints[start] += 1
            endpoints[end] -= 1
    total = activity = 0
    previous = lower
    for boundary, step in sorted(endpoints.items()):
        if activity:
            total += boundary - previous
        activity += step
        previous = boundary
    assert activity == 0
    before = any(start < edge < start + duration for start, duration in data)
    return (len(recent), elapsed / 1000, total / 1000), before


def admissible(slots, flags):
    gate = {j: any(flags[j - 2:j]) for j, _ in slots}
    blocks = []
    for j in [j for j in gate if gate[j]]:
        if not blocks or j != blocks[-1][-1] + 1:
            blocks.append([])
        blocks[-1].append(j)
    choices = {}
    owners = {}
    rejected = 0
    for block in blocks:
        left, right = block[0], block[-1] + 1
        observed = tuple(map(int, flags[left:right]))
        valid = []
        for k in range(len(observed)):
            clone = flags.copy()
            clone[left:right] = observed[k:] + observed[:k]
            if all(any(clone[j - 2:j]) == old for j, old in gate.items()):
                valid.append(clone[left:right].tolist())
            else:
                rejected += 1
        choices[left] = valid
        owners.update((j, left) for j in block)

    def for_case(j):
        order = range(j - 4, j + 1)
        starts = sorted({owners[k] for k in order if k in owners})
        for parts in product(*(choices[left] for left in starts)):
            amended = dict(zip(starts, parts))
            yield tuple(amended[owners[k]][k - owners[k]] if k in owners else flags[k]
                        for k in order)

    return for_case, rejected


def irls(predictors, outcomes, query):
    matrix = np.array(predictors, dtype=float)
    count = len(matrix)
    dimension = matrix.shape[1]
    mean = matrix.sum(axis=0) / count
    scale = np.sqrt(np.sum((matrix - mean) ** 2, axis=0) / count)
    scale[scale < 1e-10] = 1
    X = np.column_stack((np.ones(count), (matrix - mean) / scale))
    Q = np.column_stack((np.ones(len(query)), (np.array(query) - mean) / scale))
    prior = np.column_stack((np.zeros(dimension), np.eye(dimension) * math.sqrt(10)))
    coeff = np.zeros(dimension + 1)
    for _ in range(50):
        eta = X @ coeff
        prob = 1 / (1 + np.exp(-eta))
        variance = prob * (1 - prob)
        work = eta + (outcomes - prob) / variance
        new, *_ = np.linalg.lstsq(np.vstack((X * np.sqrt(variance[:, None]), prior)),
                                  np.r_[np.sqrt(variance) * work, np.zeros(dimension)], rcond=None)
        if max(abs(new - coeff)) < 1e-10:
            return Q @ new
        coeff = new
    raise ArithmeticError("Independent IRLS did not converge")


def independent_score(train, queries):
    design, cues, outcomes = zip(*train)
    query, flags, truth = zip(*queries)
    base = irls(design, np.array(outcomes), query)
    q = 1 / (1 + np.exp(-irls(design, np.array(cues), query)))
    updated = base + math.log(1.5) * (np.array(flags) - q)
    signs = 1 - 2 * np.array(truth)
    a = np.log1p(np.exp(signs * base))
    b = np.log1p(np.exp(signs * updated))
    return np.column_stack((a, b, a - b))


def compare(p, tags):
    raw = gzip.decompress(S["blob"](S["SOUND"])).decode("utf-8")
    events = {name: [] for name in tags}
    for row in csv.DictReader(io.StringIO(raw)):
        tag = row["ind"].removeprefix("sw19_")
        if tag in events and row["ind"] == "sw19_" + tag and row["label"] == "RC":
            start = S["number"](row["GMTtime"])
            duration = S["number"](row["duration"])
            if math.isfinite(start):
                duration = max(round(duration * 1000), 0) if math.isfinite(duration) else 0
                events[tag].append((round(start * 1000), duration))
    training, query, reference, features = {}, {}, {}, {}
    chronology, rejects = Counter(), 0
    for group, (left, right) in p["PAIRS"].items():
        training[group], query[group], reference[group] = [], [], []
        for a, b in ((left, right), (right, left)):
            A, B = tags[a], tags[b]
            slots = find_cases(A, B)
            donor_rotations, count = admissible(slots, A.mark)
            rejects += count
            rows, gates = p["screen"](a, b, tags, Counter())
            assert [(int(A.row[j]), int(B.row[i])) for j, i in slots if any(A.mark[j-2:j])] == [
                (r.ra, r.rb) for r in rows]
            reference[group].extend(p["controls"](rows, A.mark, gates, Counter(), False))
            row_by_j = {row.j: row for row in rows}
            for j, i in slots:
                if not any(A.mark[j-2:j]):
                    continue
                row = row_by_j[j]
                edge = int(A.t[j]) * 100
                vals, before = event_features(events[b], edge)
                independent_intervals = [(s, s + d) for s, d in events[b]]
                assert vals == S["history"](independent_intervals, edge)
                chronology["returns"] += row.y
                chronology["pre-search returns"] += row.y * before
                chronology["repeat returns"] += row.x * row.y
                chronology["pre-search repeat returns"] += row.x * row.y * before
                features[row.ra, row.rb] = vals
                training[group].append(((*row.both, *vals), row.x, row.y))
                variants = [((*row.both[:-6], *bits[:-1], *row.both[-2:], *vals),
                             bits[-1], int(B.mark[i])) for bits in donor_rotations(j)]
                assert variants[0] == training[group][-1]
                query[group].append(variants)
    assert rejects == 46 and chronology["returns"] == 60 and len(features) == 392
    print("independent chronology and rotation rejects", dict(chronology), rejects)
    all_results = []
    max_diff = 0
    for group, variants in query.items():
        train = [row for other, rows in training.items() if other != group for row in rows]
        primary_train = [rows[0] for other, test in reference.items() if other != group for _, rows in test]
        primary = S["summary"](primary_train, reference[group], p["P"], features)
        flat = [item for row in variants for item in row]
        results = independent_score(train, flat)
        sizes = np.array([len(row) for row in variants])
        indices = np.r_[0, sizes.cumsum()[:-1]]
        observed = results[indices]
        moved = np.add.reduceat(results[:, 2], indices) / sizes
        calculated = np.column_stack((observed, moved, observed[:, 2] - moved))
        max_diff = max(max_diff, np.max(np.abs(primary - calculated)))
        all_results.append(calculated.mean(axis=0))
        print("independent fold", group, "C+ F+ G+ moved+ D+", S["line"](all_results[-1]))
    assert max_diff < 1e-9
    print("independent equal pairs C+ F+ G+ moved+ D+", S["line"](np.mean(all_results, axis=0)))
    print(f"CHECK_PASS max_row_diff={max_diff:.3g}")


if __name__ == "__main__":
    with TemporaryDirectory() as workspace:
        parent = S["parent"](workspace)
        _, repaired, _ = parent["read"](Path(sys.argv[1]))
        compare(parent, repaired)

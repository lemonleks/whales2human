"""Score the frozen two-return comparison with pinned local copies of S01 and S19A."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal as D, InvalidOperation
import hashlib
import io
import math
from pathlib import Path
import statistics

DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAGGED = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = "e53c56648399f475e24362a5442157bb6596e90f"
DAYS = dict(zip(
    "sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw115b sw133b sw134a".split(),
    "2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 "
    "2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split(),
))
MIXED = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}
OMIT = {"sw061b00", "sw061b002_14375", "sw085a001_1109", "sw085a002_9376"}
BAD_RETAGGED = {
    106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465, 550, 552,
    555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013, 1038, 1072, 1194,
    1198, 1206, 1237, 1238,
}
BAD_DIALOGUES = {52, 129, 3514}
SHAPES = ((1, 0), (1, 1), (1, 2))
NAMES = ("history", "temporary", "phase", "rate")


@dataclass(frozen=True)
class Mark:
    row: int
    role: int
    start: D
    end: D
    opening: D | None
    blocked: bool


@dataclass(frozen=True)
class Case:
    day: str
    key: tuple
    features: tuple
    cue: float
    result: tuple


def table(path, digest, git_blob=False):
    data = Path(path).read_bytes()
    if git_blob:
        data = data.replace(b"\r\n", b"\n")
        header = f"blob {len(data)}\0".encode("ascii")
        actual = hashlib.sha1(header + data).hexdigest()
    else:
        actual = hashlib.sha256(data).hexdigest()
    if actual != digest:
        raise ValueError(f"Unexpected digest for {Path(path).name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def decimal(value):
    try:
        number = D(value)
        return number if number.is_finite() else None
    except (InvalidOperation, TypeError):
        return None


def integer(value):
    number = decimal(value)
    return int(number) if number is not None and number == int(number) else 0


def inputs(dialogues, retagged):
    raw = table(dialogues, DIALOGUES)
    pairs = table("tools/coda-pairs.csv", PAIRS, git_blob=True)
    contested = set(BAD_DIALOGUES)
    for row in pairs:
        if row["table"] == "dialogues":
            left, right = int(row["line"]), int(row["other_line"])
            if all(integer(raw[i - 2]["Whale"]) == 1 for i in (left, right)):
                contested.update((left, right))

    recs, invalid = defaultdict(list), set()
    for index, row in enumerate(raw, 2):
        rec = row["REC"]
        if rec[:6] not in DAYS or rec in OMIT:
            continue
        start = decimal(row["TsTo"])
        if start is None:
            invalid.add(rec)
            continue
        role, size = integer(row["Whale"]), integer(row["nClicks"])
        gaps = [decimal(row.get(f"ICI{i}")) for i in range(1, size)]
        valid = role > 0 and size >= 2 and all(
            gap is not None and D(".015") <= gap <= 1 for gap in gaps
        )
        end = start + sum(gaps, D(0)) if valid else start
        opening = sum(gaps[:4], D(0)) if valid and size >= 5 else None
        recs[rec].append(Mark(index, role, start, end, opening, not valid or index in contested))

    bouts = defaultdict(list)
    for index, row in enumerate(table(retagged, RETAGGED), 2):
        tag = row["Tag"].lower()
        if tag in {"sw061b", "sw100b"}:
            start = decimal(row["TsTo"])
            if start is not None:
                bouts[tag].append((start, integer(row["Bout"]), index in BAD_RETAGGED))
    return {rec: marks for rec, marks in recs.items() if rec not in invalid}, bouts


def runs(recs, bouts):
    for rec, marks in sorted(recs.items()):
        ordered = sorted(marks, key=lambda mark: (mark.start, mark.row))
        if rec not in MIXED:
            yield rec, ordered
            continue
        tagged = sorted(bouts[rec[:6]])
        times = [start for start, _, _ in tagged]
        last, group = None, []
        for mark in ordered:
            nearby = tagged[
                bisect_left(times, mark.start - D(".002")):
                bisect_right(times, mark.start + D(".002"))
            ]
            if nearby and not any(bad for _, _, bad in nearby):
                distance = min(abs(mark.start - start) for start, _, _ in nearby)
                closest = {bout for start, bout, _ in nearby if abs(mark.start - start) == distance}
                current = next(iter(closest)) if len(closest) == 1 else None
            else:
                current = None
            if current != last and group:
                yield rec, group
                group = []
            if current is not None:
                group.append(mark)
            last = current
        if group:
            yield rec, group


def issue(marks, anchor, guard):
    b0 = marks[anchor]
    cutoff = b0.start + 2
    prefix = marks[:bisect_right([mark.start for mark in marks], cutoff)]
    history = [mark for mark in prefix[:anchor] if mark.start >= b0.start - 16]
    latest = [mark for mark in history if mark.role == 1]
    if not latest or latest[-1].end >= b0.start:
        return "no wearer history"
    between = prefix[anchor + 1:]
    if len(between) != 1:
        return "no single cue"
    a = between[0]
    window = history + prefix[anchor:]
    if any(mark.blocked for mark in window) or len({mark.start for mark in window}) != len(window):
        return "blocked prefix"
    if any(mark.end > b0.start for mark in prefix[:anchor]):
        return "active at anchor"
    if (a.role == 1 or a.opening is None or a.start - b0.end <= guard
            or cutoff - a.end <= guard):
        return "cue timing or prefix"
    other = [mark for mark in history if mark.role != 1]
    complete = [mark.opening for mark in other if mark.opening is not None and mark.end <= b0.start]
    median = math.log(.5 / float(statistics.median(complete))) if complete else 0
    features = (
        float(b0.start - latest[-1].start), float(b0.end - b0.start),
        float(a.start - b0.start), len(other), median, not complete,
    )
    return (latest[-1].row, b0.row, a.row), features, math.log(.5 / float(a.opening))


def collect(recs, bouts, guard=D(".04"), alone=False):
    cases, counts = [], Counter()
    for rec, marks in runs(recs, bouts):
        starts = [mark.start for mark in marks]
        for index, b0 in enumerate(marks):
            if b0.role != 1:
                continue
            cutoff = b0.start + 2
            split = bisect_right(starts, cutoff)
            trial = issue(marks, index, guard)
            if isinstance(trial, str):
                counts[trial] += 1
                continue
            # Substituting later marks cannot change the issued tuple.
            altered_future = [replace(mark, role=91, end=mark.start, opening=None, blocked=True)
                              for mark in marks[split:]]
            if issue(marks[:split] + altered_future, index, guard) != trial:
                raise AssertionError("future marks changed a forecast")
            counts["issued"] += 1
            following = marks[split:bisect_right(starts, cutoff + 16)]
            wearer = [i for i, mark in enumerate(following) if mark.role == 1]
            if len(wearer) < 2 or following[wearer[0]].start > cutoff + 8:
                counts["missing two targets"] += 1
                continue
            b1, b2 = (following[i] for i in wearer[:2])
            window = following[:bisect_right([m.start for m in following], b2.start)]
            if any(mark.blocked for mark in window) or len({mark.start for mark in window}) != len(window):
                counts["blocked targets"] += 1
                continue
            if b1.start - cutoff <= guard or b1.end >= b2.start:
                counts["target timing"] += 1
                continue
            if alone and wearer[1] != wearer[0] + 1:
                counts["intervening role"] += 1
                continue
            key, features, cue = trial
            cases.append(Case(DAYS[rec[:6]], key + (b1.row, b2.row), features, cue,
                              (float(b1.start - cutoff), float(b2.start - cutoff))))
            counts["scored"] += 1
    return cases, counts


def solve(matrix, right):
    work = [row[:] + [y] for row, y in zip(matrix, right)]
    for i in range(len(work)):
        pivot = max(range(i, len(work)), key=lambda j: abs(work[j][i]))
        work[i], work[pivot] = work[pivot], work[i]
        scale = work[i][i]
        work[i] = [value / scale for value in work[i]]
        for j in range(len(work)):
            if j != i:
                value = work[j][i]
                work[j] = [a - value * b for a, b in zip(work[j], work[i])]
    return [row[-1] for row in work]


def dot(left, right):
    return math.fsum(a * b for a, b in zip(left, right))


def fold(train, test, solver=solve, planted=None):
    by_date = Counter(case.day for case in train)
    weight = [1 / (len(by_date) * by_date[case.day]) for case in train]
    columns = list(zip(*(case.features + (case.cue,) for case in train)))
    means = [dot(weight, col) for col in columns]
    spreads = [math.sqrt(dot(weight, [(x - m)**2 for x in col]))
               if min(col) != max(col) else 0 for col, m in zip(columns, means)]

    def standard(case):
        return [1] + [(x - m) / sd if sd else 0
                      for x, m, sd in zip(case.features + (case.cue,), means, spreads)]

    normalized = [standard(case) for case in train]
    design = list(zip(*(row[:-1] for row in normalized)))
    fixed = [[dot(weight, [a*b for a, b in zip(c, d)]) + (.01 if i == j and i else 0)
              for j, d in enumerate(design)] for i, c in enumerate(design)]
    baseline = [
        solver(fixed, [dot(weight, [x * case.result[h] for x, case in zip(col, train)])
                       for col in design])
        for h in range(2)
    ]
    residuals = [
        tuple(case.result[h] - dot(row[:-1], beta) for h, beta in enumerate(baseline))
        for case, row in zip(train, normalized)
    ]
    if planted is not None:
        residuals = [tuple(-.25 * row[-1] * value for value in planted) for row in normalized]
    z2 = dot(weight, [row[-1]**2 for row in normalized])
    coefficients = []
    for shape in SHAPES:
        numerator = dot(weight, [row[-1] * dot(shape, res) for row, res in zip(normalized, residuals)])
        coefficients.append(min(0, numerator / (z2 * dot(shape, shape))) if z2 else 0)

    losses = [[] for _ in NAMES]
    for case in test:
        row = standard(case)
        residual = tuple(case.result[h] - dot(row[:-1], beta) for h, beta in enumerate(baseline))
        if planted is not None:
            residual = tuple(-.25 * row[-1] * value for value in planted)
        losses[0].append(statistics.mean(x*x for x in residual))
        for series, shape, coefficient in zip(losses[1:], SHAPES, coefficients):
            series.append(statistics.mean((r - coefficient * row[-1] * v)**2
                                          for r, v in zip(residual, shape)))
    return tuple(statistics.mean(series) for series in losses), tuple(coefficients)


def evaluate(cases, solver=solve, planted=None):
    per_day = defaultdict(list)
    for case in cases:
        per_day[case.day].append(case)
    if len(per_day) < 2:
        return {}, ()
    losses = {}
    for day, test in sorted(per_day.items()):
        train = [case for case in cases if case.day != day]
        result, coef = fold(train, test, solver, planted)
        losses[day] = (len(test), result, coef)
    return losses, tuple(statistics.mean(row[1][i] for row in losses.values()) for i in range(4))


def winner(loss):
    if not loss or not loss[0]:
        return None
    best = min(range(1, 4), key=lambda i: loss[i])
    if (loss[0] - loss[best] >= .02 * loss[0]
            and all(loss[i] - loss[best] >= .01 * loss[0] for i in range(1, 4) if i != best)):
        return best
    return None


def support(cases, size, days):
    return len(cases) >= size and sum(n >= 5 for n in Counter(case.day for case in cases).values()) >= days


def report(cases, counts, name, retain=None):
    print(name, "exclusions:", dict(sorted(counts.items())))
    if not cases:
        return
    date_counts = Counter(case.day for case in cases)
    largest = min(date_counts, key=lambda day: (-date_counts[day], day))
    without = [case for case in cases if case.day != largest]
    losses, full = evaluate(cases)
    _, reduced = evaluate(without)
    for day, (count, loss, coef) in losses.items():
        print(day, count, *(f"{value:.8f}" for value in loss), "beta", *(f"{x:.4f}" for x in coef))
    print("N =", len(cases), "dates =", len(date_counts), "models =", ",".join(NAMES))
    print("Full MSE", *(f"{x:.8f}" for x in full))
    print("Omit", largest, "MSE", *(f"{x:.8f}" for x in reduced))
    best = winner(full)
    if support(cases, 50, 5) and support(without, 35, 4):
        print("Decision:", NAMES[best] if best is not None and best == winner(reduced) else "no separation")
    else:
        print("Decision: insufficient coverage")
    if name == "primary":
        for index, plant in enumerate(SHAPES, 1):
            _, loss = evaluate(cases, planted=plant)
            if not loss or not all(loss[index] < x for i, x in enumerate(loss) if i != index):
                raise AssertionError("Arithmetic recovery check lacks separation")
            print("Plant recovered:", NAMES[index])
        if retain:
            with Path(retain).open("w", encoding="utf-8", newline="") as output:
                writer = csv.writer(output)
                writer.writerow(("date", "P", "B0", "A", "B1", "B2", "first", "second"))
                writer.writerows((case.day, *case.key, *case.result) for case in cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues")
    parser.add_argument("retagged")
    parser.add_argument("--private-cases")
    args = parser.parse_args()
    recs, bouts = inputs(args.dialogues, args.retagged)
    for mode, margin, alone in (("primary", ".04", False), ("margin", ".10", False),
                                ("no-intervening", ".04", True)):
        cases, counts = collect(recs, bouts, D(margin), alone)
        report(cases, counts, mode, args.private_cases)


if __name__ == "__main__":
    main()

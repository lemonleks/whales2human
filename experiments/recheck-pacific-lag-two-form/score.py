"""Frozen archive forecast of a return to the form two stamps back."""

import argparse
from collections import Counter, defaultdict, deque
import csv
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import math
from pathlib import Path
import random
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
CLOCK = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
DAYS = "d750019439c6c0617c155c906fe07f11bde06934f6fae860fbdaaf7577ad6fe6"
SOURCE = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "na", "#n/a", "nan", "unk"}
COARSE = ("1992-06-01", "1993-04-30")
GAPS = [f"ICI{i}" for i in range(1, 31)]
DUPLICATE_TOLERANCE = Decimal(".001")


@dataclass(frozen=True)
class Mark:
    row: int
    label: int
    gaps: tuple

    @property
    def duration(self):
        return sum(self.gaps)


@dataclass
class Case:
    day: str
    times: tuple
    rows: tuple
    a: int
    b: int
    c: int
    history: Counter


def read_csv(raw, digest):
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"input SHA-256 differs from {digest}")
    with io.StringIO(raw.decode("utf-8-sig"), newline="") as handle:
        return [{key: value.strip() for key, value in row.items()}
                for row in csv.DictReader(handle)]


def clock_csv(name, digest):
    return read_csv(subprocess.check_output([
        "git", "show", f"{BASE}:experiments/pacific-clock/{name}"
    ]), digest)


def is_missing(value):
    return value.casefold() in MISSING


def integer(value):
    try:
        return int(value)
    except ValueError:
        return None


def same_number(a, b):
    return a == b or (a.isascii() and b.isascii() and a.isdigit()
                      and b.isdigit() and int(a) == int(b))


def year_blocks(source):
    block = {year: {year} for year in range(1985, 2001)}
    seen = {}
    for row in source:
        year = integer(row["year"])
        group = row["grpvar"]
        if year not in block or is_missing(group):
            continue
        if group in seen and block[year] != block[seen[group]]:
            linked = block[year] | block[seen[group]]
            for member in linked:
                block[member] = linked
        seen[group] = year
    return {year: tuple(sorted(linked)) for year, linked in block.items()}


def make_mark(row_id, row, clock, number_counts, labels):
    count = integer(row["nclicks"])
    number = row["coda_number"]
    if (is_missing(number) or number_counts[number] != 1
            or clock["gaps"] != "same" or integer(clock["step_s"]) != 1
            or clock["note"] or row["coda_type"] not in labels
            or count not in range(3, 11)):
        return None
    try:
        gaps = tuple(Decimal(row[key]) for key in GAPS[:count - 1])
        unused = [Decimal(row[key]) for key in GAPS[count - 1:]
                  if not is_missing(row[key])]
    except InvalidOperation:
        return None
    if (any(not gap.is_finite() or gap < Decimal(".015") for gap in gaps)
            or any(not gap.is_finite() or gap != 0 for gap in unused)):
        return None
    return Mark(row_id, labels[row["coda_type"]], gaps)


def load(input_path):
    source = read_csv(input_path.read_bytes(), SOURCE)
    clock = clock_csv("times.csv", CLOCK)
    inventory = clock_csv("days.csv", DAYS)
    if len(source) != 24237 or len(clock) != 16219:
        raise ValueError("unexpected input record count")
    day_info = {row["day"]: row for row in inventory}
    if len(day_info) != len(inventory):
        raise ValueError("duplicate inventory date")
    for day in day_info:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError("malformed inventory date")
    labels = sorted({row["coda_type"] for row in source
                     if not is_missing(row["coda_type"])})
    if len(labels) != 100:
        raise ValueError("unexpected class roster")
    label_ids = {label: index for index, label in enumerate(labels)}

    raw_by_day = defaultdict(set)
    for row_id, row in enumerate(source, 1):
        raw_by_day[row["date"]].add(row_id)
    clock_by_day = defaultdict(dict)
    seen = set()
    for row in clock:
        row_id = int(row["row"])
        if not 1 <= row_id <= len(source) or row_id in seen:
            raise ValueError(f"invalid or repeated clock locator {row_id}")
        seen.add(row_id)
        stamp = datetime.strptime(row["time"], "%Y-%m-%d %H:%M:%S")
        if stamp.isoformat(sep=" ") != row["time"]:
            raise ValueError(f"invalid clock stamp at {row_id}")
        day, time = row["time"].split()
        h, m, s = map(int, time.split(":"))
        clock_by_day[day][row_id] = (3600 * h + 60 * m + s, row)

    days = {}
    exclusions = Counter()
    for day, info in sorted(day_info.items()):
        matched = int(info["matched"])
        rows = clock_by_day[day]
        if not 1985 <= int(day[:4]) <= 2000:
            exclusions["outside_years"] += 1
        elif int(info["doubled"]) or any(row["gaps"] == "doubled" for _, row in rows.values()):
            exclusions["doubled"] += 1
        elif COARSE[0] <= day <= COARSE[1]:
            exclusions["coarse_period"] += 1
        elif not matched or any(int(info[key]) != matched for key in ("etp", "ours")):
            exclusions["incomplete_inventory"] += 1
        elif len(rows) != matched or rows.keys() != raw_by_day[day]:
            exclusions["locator_roster"] += 1
        elif any(integer(source[i - 1]["year"]) != int(day[:4])
                 or not same_number(source[i - 1]["coda_number"], row["coda_number"])
                 for i, (_, row) in rows.items()):
            exclusions["link_disagreement"] += 1
        else:
            number_counts = Counter(source[i - 1]["coda_number"] for i in rows)
            buckets = defaultdict(list)
            for i, (second, row) in rows.items():
                buckets[second].append(make_mark(
                    i, source[i - 1], row, number_counts, label_ids))
            days[day] = sorted(buckets.items())
    if clock_by_day.keys() - day_info.keys():
        raise ValueError("clock date missing from inventory")
    return days, year_blocks(source), labels, exclusions


def near_copies(buckets):
    first_conflict = {}
    recent = deque()
    for second, marks in buckets:
        while recent and recent[0][0] < second - 2:
            recent.popleft()
        for mark in marks:
            if mark is None:
                continue
            for _, earlier in recent:
                if len(mark.gaps) == len(earlier.gaps) and all(
                        abs(x - y) <= DUPLICATE_TOLERANCE
                        for x, y in zip(mark.gaps, earlier.gaps)):
                    first_conflict.setdefault(mark.row, second)
                    first_conflict.setdefault(earlier.row, second)
            recent.append((second, mark))
    return first_conflict


def sessions(buckets):
    session = []
    for item in buckets:
        if session and item[0] - session[-1][0] > 300:
            yield session
            session = []
        session.append(item)
    if session:
        yield session


def extract(days, history_secs=60, screen=True, disjoint=False):
    eligible = {}
    exclusions = Counter()
    for day, buckets in days.items():
        conflicts = near_copies(buckets) if screen else {}
        day_cases = []
        for session in sessions(buckets):
            history = deque()
            used_through = -1
            for index in range(1, len(session) - 1):
                past_second, past = session[index - 1]
                if len(past) == 1 and past[0]:
                    history.append((past_second, past[0]))
                twice, middle, following = session[index - 1:index + 2]
                a_time, b_time, c_time = twice[0], middle[0], following[0]
                while history and history[0][0] < b_time - history_secs:
                    history.popleft()
                exclusions["triples_examined"] += 1
                if not (2 <= b_time - a_time <= 10 and 2 <= c_time - b_time <= 10):
                    exclusions["stamp_spacing"] += 1
                    continue
                marks = [marks[0] if len(marks) == 1 else None
                         for _, marks in (twice, middle, following)]
                if any(mark is None for mark in marks):
                    exclusions["tied_or_unusable"] += 1
                    continue
                if any(mark.row in conflicts for mark in marks):
                    exclusions["near_copy"] += 1
                    continue
                a, b, c = marks
                if a.duration >= b_time - a_time - 1 or b.duration >= c_time - b_time - 1:
                    exclusions["possible_overlap"] += 1
                    continue
                if a.label == b.label:
                    exclusions["same_a_b"] += 1
                    continue
                counts = Counter(mark.label for _, mark in history
                                 if conflicts.get(mark.row, 86401) > b_time)
                if sum(counts.values()) < 4 or len(counts.keys() - {b.label}) < 2:
                    exclusions["history_support"] += 1
                    continue
                if disjoint and a_time <= used_through:
                    exclusions["shared_triple_bucket"] += 1
                    continue
                used_through = c_time
                day_cases.append(Case(day, (a_time, b_time, c_time),
                                      (a.row, b.row, c.row),
                                      a.label, b.label, c.label, counts))
        if len(day_cases) >= 5:
            eligible[day] = day_cases
        elif day_cases:
            exclusions["cases_below_date_floor"] += len(day_cases)
    return eligible, exclusions


def weighted(cases):
    sizes = Counter(case.day for case in cases)
    return [len(cases) / (len(sizes) * sizes[case.day]) for case in cases]


def normalize(values):
    total = math.fsum(values)
    return [value / total for value in values]


def multiply(probs, label, factor):
    if factor == 1:
        return probs.copy()
    result = probs.copy()
    result[label] *= factor
    return normalize(result)


def best_grid(probs, weights, labels, targets, grid):
    gains = [(x, math.fsum(w * (math.log1p((math.exp(x) - 1) * p[label])
                                      - x * (label == target))
                           for p, w, label, target in zip(probs, weights, labels, targets))
              / math.fsum(weights)) for x in grid]
    best = min(loss for _, loss in gains)
    return next(x for x, loss in gains if loss <= best + 1e-12)


def local(case, prior):
    return normalize([case.history[k] + 4 * value for k, value in enumerate(prior)])


def baseline(case, probs, repeat, affinity):
    repeat_probs = multiply(probs, case.b, math.exp(repeat))
    return normalize([p * v for p, v in zip(repeat_probs, affinity[case.b])])


def fit(train, size):
    weights = weighted(train)
    outcome = [case.c for case in train]
    current = [case.b for case in train]
    prior = [1.] * size
    for case, weight in zip(train, weights):
        prior[case.c] += weight
    prior = normalize(prior)
    locals_ = [local(case, prior) for case in train]
    repeat = best_grid(locals_, weights, current, outcome, [i / 10 for i in range(-10, 51)])
    observed = [[0.] * size for _ in range(size)]
    expected = [[0.] * size for _ in range(size)]
    for case, probs, weight in zip(train, locals_, weights):
        observed[case.b][case.c] += weight
        for k, p in enumerate(multiply(probs, case.b, math.exp(repeat))):
            expected[case.b][k] += weight * p
    affinity = [[1. if b == k else max(.25, min(4., (observed[b][k] + 5)
                                                      / (expected[b][k] + 5)))
                 for k in range(size)] for b in range(size)]
    ps = [baseline(case, q, repeat, affinity) for case, q in zip(train, locals_)]
    lag = best_grid(ps, weights, [case.a for case in train], outcome,
                    [i / 10 for i in range(21)])
    return prior, repeat, affinity, lag


def predictions(eligible, blocks, size):
    memberships = {day: blocks[int(day[:4])] for day in eligible}
    case_results = []
    fits = {}
    for block in sorted(set(memberships.values())):
        train = [case for day, cases in eligible.items() if memberships[day] != block
                 for case in cases]
        if not train:
            continue
        prior, repeat, affinity, lag = fit(train, size)
        fits[str(block)] = [len(train), repeat, lag]
        for day, cases in eligible.items():
            if memberships[day] != block:
                continue
            for case in cases:
                p = baseline(case, local(case, prior), repeat, affinity)
                f = multiply(p, case.a, math.exp(lag))
                case_results.append({
                    "date": day, "block": block, "rows": case.rows, "seconds": case.times,
                    "classes": (case.a, case.b, case.c), "history": sorted(case.history.items()),
                    "within_day_weight": 1 / len(cases), "p_a": p[case.a], "f_a": f[case.a],
                    "p_c": p[case.c], "f_c": f[case.c], "returned": int(case.a == case.c),
                    "baseline_loss": -math.log(p[case.c]),
                    "challenger_loss": -math.log(f[case.c]),
                    "gain": math.log(f[case.c]) - math.log(p[case.c]),
                })
    if len({row["date"] for row in case_results}) != len(eligible):
        return [], fits
    return case_results, fits


METRICS = ("baseline_loss", "challenger_loss", "gain", "returned", "p_a", "f_a")


def summary(rows):
    by_day = defaultdict(list)
    for row in rows:
        by_day[row["date"]].append(row)
    days = {day: [math.fsum(row[key] for row in subset) / len(subset) for key in METRICS]
            for day, subset in sorted(by_day.items())}
    if not days:
        return {"cases": 0, "dates": 0, "blocks": 0, "verdict": "INCONCLUSIVE"}
    block_days = defaultdict(list)
    for day in days:
        block_days[tuple(by_day[day][0]["block"])].append(day)

    def mean(selected, index):
        return math.fsum(days[day][index] for day in selected) / len(selected)

    blocks = sorted(block_days)
    rng = random.Random(20261231)
    draws = [[] for _ in METRICS]
    for _ in range(10000):
        picked = [day for block in rng.choices(blocks, k=len(blocks))
                  for day in block_days[block]]
        for index, output in enumerate(draws):
            output.append(mean(picked, index))
    intervals = {}
    for key, draw in zip(METRICS, draws):
        draw.sort()
        intervals[key] = [draw[249], draw[9749]]

    largest = min(days, key=lambda day: (-len(by_day[day]), day))
    by_block = {str(block): [len(block_days[block]),
                             sum(len(by_day[d]) for d in block_days[block]),
                             mean(block_days[block], 2)]
                for block in blocks}
    delete_block = {str(block): mean([d for d in days if d not in block_days[block]], 2)
                    for block in blocks} if len(blocks) > 1 else {}
    delete_largest = mean([d for d in days if d != largest], 2) if len(days) > 1 else None
    means = dict(zip(METRICS, [mean(days, i) for i in range(len(METRICS))]))
    coverage = len(rows) >= 100 and len(days) >= 12 and len(block_days) >= 4
    passed = (coverage and means["gain"] >= .01 and intervals["gain"][0] > 0
              and 4 * sum(values[2] > 0 for values in by_block.values()) >= 3 * len(block_days)
              and min(delete_block.values()) > 0 and delete_largest > 0)
    return {
        "cases": len(rows), "dates": len(days), "blocks": len(block_days),
        "verdict": "SUPPORTED" if passed else ("NOT_SUPPORTED" if coverage else "INCONCLUSIVE"),
        "means": means, "intervals": intervals, "by_block": by_block,
        "largest_date": largest, "largest_date_cases": len(by_day[largest]),
        "delete_largest": delete_largest, "delete_block": delete_block,
        "by_day": {day: [len(by_day[day]), *data] for day, data in days.items()},
        "returns": sum(row["returned"] for row in rows),
        "negative_gain": sum(row["gain"] < 0 for row in rows),
        "zero_gain": sum(row["gain"] == 0 for row in rows),
        "unique_rows": len({row_id for row in rows for row_id in row["rows"]}),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    days, blocks, labels, omitted = load(args.input)
    print(f"clock dates={len(days)} date exclusions={dict(omitted)}")
    results = {}
    for name, options in (("primary", {}), ("history30", {"history_secs": 30}),
                          ("no_copy_screen", {"screen": False}),
                          ("disjoint", {"disjoint": True})):
        eligible, excluded = extract(days, **options)
        rows, fits = predictions(eligible, blocks, len(labels))
        report = summary(rows)
        report["exclusions"] = dict(excluded)
        report["fits"] = fits
        results[name] = report
        print(f"{name}: {report['cases']} cases, {report['dates']} dates, "
              f"{report['blocks']} blocks, {report['verdict']}")
        if "means" in report:
            means = report["means"]
            lo, hi = report["intervals"]["gain"]
            print(f"loss baseline={means['baseline_loss']:.6f} challenger={means['challenger_loss']:.6f} "
                  f"gain={means['gain']:+.6f} interval=[{lo:+.6f}, {hi:+.6f}]")
            print(f"return observed={means['returned']:.6f} baseline={means['p_a']:.6f} "
                  f"challenger={means['f_a']:.6f}")
        if name == "primary":
            primary_rows = rows
    if args.evidence:
        args.evidence.write_text(json.dumps({
            "roster": labels, "summary": results, "primary": primary_rows
        }, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

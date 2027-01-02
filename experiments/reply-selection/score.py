"""Frozen T-1493 comparison of pre-cue effort by later marked wearer start."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.io import loadmat


S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LIMITS = (600, 25, 0.5, math.log(2), math.log(2))


@dataclass(frozen=True)
class Mark:
    line: int
    time: float
    end: float
    role: str


@dataclass(frozen=True)
class Opportunity:
    line: int
    time: float
    features: tuple


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def read_marks(path):
    tags = defaultdict(list)
    invalid = 0
    with path.open(newline="", encoding="utf-8-sig") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            try:
                time, duration = float(row["TsTo"]), float(row["Duration"])
            except ValueError:
                invalid += 1
                continue
            if not (math.isfinite(time + duration) and time >= 0 and duration > 0):
                invalid += 1
                continue
            tags[row["Tag"]].append(Mark(line, time, time + duration, row["Focal"]))
    return {tag: sorted(marks, key=lambda mark: (mark.time, mark.line))
            for tag, marks in tags.items()}, invalid


class Sensors:
    def __init__(self, path):
        sensor = loadmat(path, variable_names=["p", "Aw", "fs"])
        self.pressure = sensor["p"].ravel()
        self.accel = sensor["Aw"]
        self.rate = float(sensor["fs"].item())
        self.time = np.arange(len(self.pressure)) / self.rate
        if self.accel.shape != (len(self.time), 3):
            raise ValueError(f"Unaligned sensor dimensions in {path.name}")
        steps = int(np.ceil(len(self.time) * 5 / self.rate))
        grid = np.floor(np.arange(steps) * self.rate / 5 + 0.5).astype(int)
        self.grid = grid[grid < len(self.time)]
        self.left = self.time[self.grid[:-1]]
        self.right = self.time[self.grid[1:]]
        self.raw = np.linalg.norm(np.diff(self.accel[self.grid], axis=0), axis=1)

    def submerged(self, start, end):
        indexes = np.searchsorted(self.time, [start, end])
        values = self.pressure[slice(*indexes)]
        return len(values) > 0 and np.all(np.isfinite(values) & (values >= 2))

    def mean_depth(self, start, end):
        indexes = np.searchsorted(self.time, [start, end])
        return float(np.mean(self.pressure[slice(*indexes)]))

    def slow_effort(self):
        end = self.grid + 1
        start = np.searchsorted(self.time, self.time[self.grid] - 1, side="right")
        good = np.isfinite(self.accel).all(axis=1)
        clean = np.where(good[:, None], self.accel, 0.0)
        prefix = np.vstack([np.zeros((1, 3)), clean.cumsum(axis=0)])
        bad = np.r_[0, (~good).cumsum()]
        means = (prefix[end] - prefix[start]) / (end - start)[:, None]
        means[bad[end] != bad[start]] = np.nan
        return np.linalg.norm(np.diff(means, axis=0), axis=1)

    def log_effort(self, start, end, values=None, shift=0):
        first = np.searchsorted(self.left, start - shift)
        last = np.searchsorted(self.right, end - shift)
        data = (self.raw if values is None else values)[first:last]
        if not len(data) or not np.isfinite(data).all():
            return math.nan
        mean = data.mean()
        return math.log(mean) if mean > 0 else math.nan

    def change(self, time, values=None, shift=0, back=0):
        a = self.log_effort(time - 9 - back, time - 5 - back, values, shift)
        b = self.log_effort(time - 5 - back, time - 1 - back, values, shift)
        return b - a

    def later(self, time):
        return self.log_effort(time + 1, time + 33) - self.log_effort(time - 17, time - 1)


def issue(cue, visible, sensor):
    prior = [mark.end for mark in visible if mark.time < cue.time]
    if not prior or not 10 <= (gap := cue.time - max(prior)) <= 180:
        return None, "gap"
    if any(mark.line != cue.line and cue.time <= mark.time <= cue.time + 1 for mark in visible):
        return None, "competing"
    time = cue.time
    if time < 17 or sensor.time[-1] < time + 34 or not sensor.submerged(time - 17, time - 1):
        return None, "pressure_or_extent"
    depth = sensor.mean_depth(time - 10, time - 9)
    speed = (depth - sensor.mean_depth(time - 17, time - 16)) / 7
    earlier = sensor.log_effort(time - 17, time - 9)
    if not math.isfinite(earlier):
        return None, "earlier_effort"
    return Opportunity(cue.line, time, (time, depth, speed, earlier, math.log(gap))), "issued"


def match(yes, no, funnel):
    candidates = []
    for reply in yes:
        for silent in no:
            differences = tuple(abs(a - b) for a, b in zip(reply.features, silent.features))
            funnel["opposite_status"] += 1
            if differences[0] < 51:
                continue
            stages = ("elapsed", "depth", "speed", "earlier_effort", "gap")
            for stage, distance, limit in zip(stages, differences, LIMITS):
                if distance > limit:
                    break
                funnel[stage] += 1
            else:
                cost = sum(d / limit for d, limit in zip(differences, LIMITS))
                first, second = sorted((reply, silent), key=lambda op: (op.time, op.line))
                candidates.append(((cost, first.time, second.time, first.line, second.line),
                                   reply, silent, differences))
    used = set()
    pairs = []
    for _, reply, silent, differences in sorted(candidates, key=lambda item: item[0]):
        if used.isdisjoint((reply.line, silent.line)):
            pairs.append((reply, silent, differences))
            used.update((reply.line, silent.line))
    return pairs


def deployment_day(name):
    year = int(name[2:4]) + 2000
    day = int(name[5:8])
    return (date(year, 1, 1) + timedelta(days=day - 1)).isoformat()


def summarize(by_date, post):
    dates = {day: np.mean(values, axis=0) for day, values in sorted(by_date.items()) if values}
    if not dates:
        print("summary scored=0 dates=0 verdict=inconclusive")
        return
    main = {day: float(values[0]) for day, values in dates.items() if math.isfinite(values[0])}
    if not main:
        print("summary scored=0 dates=0 verdict=inconclusive")
        return
    effect = float(np.mean(list(main.values())))
    biggest = min(main, key=lambda day: (-len(by_date[day]), day))
    n_positive = sum(value > 0 for value in main.values())
    leave = {day: np.mean([v for d, v in main.items() if d != day])
             for day in main if len(main) > 1}
    array = np.array(list(main.values()))
    rng = np.random.Generator(np.random.PCG64(1493))
    draw = rng.integers(len(array), size=(20_000, len(array)))
    lo, hi = np.quantile(array[draw].mean(axis=1), [0.025, 0.975], method="linear")
    count = sum(len(by_date[d]) for d in main)
    support = count >= 10 and len(main) >= 6
    verdict = "inconclusive"
    if support and effect >= math.log(1.10) and lo > 0 and n_positive * 3 >= len(main) * 2 and leave[biggest] > 0:
        verdict = "material_sorting"
    elif support and hi < math.log(1.10):
        verdict = "upper_bound_below_target"
    for day, value in main.items():
        print(f"day {day} pairs={len(by_date[day])} effect={value:+.9f} leave={leave.get(day, math.nan):+.9f}")
    print(f"summary scored={count} dates={len(main)} positive={n_positive} effect={effect:+.9f} "
          f"ratio={math.exp(effect):.9f} ci={lo:+.9f},{hi:+.9f} largest={biggest} verdict={verdict}")
    for index, label in enumerate(("causal_smooth", "shift_left", "shift_right", "earlier"), 1):
        means = [np.mean(valid) for rows in by_date.values() if
                 (valid := [values[index] for values in rows if math.isfinite(values[index])])]
        valid_count = sum(math.isfinite(values[index]) for rows in by_date.values() for values in rows)
        print(f"guard {label} pairs={valid_count} dates={len(means)} effect={np.mean(means) if means else math.nan:+.9f}")
    comparison = [np.mean(rows, axis=0) for rows in post.values()]
    if comparison:
        all_views, no_reply = np.mean(comparison, axis=0)
        print(f"post complete={sum(map(len, post.values()))} dates={len(post)} "
              f"all={all_views:+.9f} no_reply={no_reply:+.9f}")


def run(table, folder):
    pins = dict(line.split()[::-1] for line in
                (Path(__file__).resolve().parent.parent / "translator" / "sensors.sha256")
                .read_text(encoding="utf-8").splitlines())
    files = [folder / name for name in sorted(pins)]
    if digest(table) != S19A or any(digest(path) != pins[path.name] for path in files):
        raise ValueError("Input digest mismatch")
    tags, invalid = read_marks(table)
    print(f"inputs tags={len(files)} invalid_marks={invalid}")
    totals, funnel = Counter(), Counter()
    by_date, post = defaultdict(list), defaultdict(list)
    for path in files:
        tag = "sw" + path.name[5:9]
        day = deployment_day(path.name)
        sensor = Sensors(path)
        marks = tags[tag]
        buckets = {True: [], False: []}
        reasons = Counter()
        for cue in marks:
            if cue.role != "0.0":
                continue
            opportunity, reason = issue(cue, marks, sensor)
            visible = [mark for mark in marks if mark.time <= cue.time + 1]
            if (opportunity, reason) != issue(cue, visible, sensor):
                raise AssertionError(f"Future marks affected line {cue.line}")
            reasons[reason] += 1
            if opportunity is None:
                continue
            reply = any(mark.role == "1.0" and cue.time + 1 < mark.time <= cue.time + 34 for mark in marks)
            buckets[reply].append(opportunity)
        pairs = match(buckets[True], buckets[False], funnel)
        reasons.update(reply=len(buckets[True]), no_reply=len(buckets[False]), matched=len(pairs))
        used = {op.line for reply, no_reply, _ in pairs for op in (reply, no_reply)}
        for reply_class, opportunities in buckets.items():
            for op in opportunities:
                if op.line not in used:
                    print(f"unmatched {tag} {op.line} reply={int(reply_class)}")
        slow = sensor.slow_effort() if pairs else None
        for reply, silent, differences in pairs:
            methods = ({}, {"values": slow}, {"shift": -0.5}, {"shift": 0.5}, {"back": 2})
            values = tuple(sensor.change(reply.time, **method) - sensor.change(silent.time, **method)
                           for method in methods)
            if math.isfinite(values[0]):
                by_date[day].append(values)
            else:
                reasons["missing_primary"] += 1
            a, b = sensor.later(reply.time), sensor.later(silent.time)
            if math.isfinite(a) and math.isfinite(b):
                post[day].append(((a + b) / 2, b))
            else:
                reasons["missing_post"] += 1
            differences_text = ",".join(f"{difference:.6g}" for difference in differences)
            print(f"pair {day} {tag} {reply.line} {silent.line} {values[0]:+.9f} "
                  f"distance={differences_text}")
        print(f"tag {day} {tag} " + " ".join(f"{key}={value}" for key, value in sorted(reasons.items())))
        totals.update(reasons)
    print("totals " + " ".join(f"{key}={value}" for key, value in sorted(totals.items())))
    print("candidate_pairs " + " ".join(f"{key}={value}" for key, value in funnel.items()))
    summarize(by_date, post)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("folder", type=Path)
    arguments = parser.parse_args()
    run(arguments.table, arguments.folder)

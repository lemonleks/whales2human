"""Pinned S2648R within-dive search clock forecast."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import fmean, median
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
EXTRACT = "experiments/dc-blackfish-audit/extract/"
EVENTS = (EXTRACT + "s2648r_audit_rc_buzz.csv.gz",
          "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d")
MINUTES = (EXTRACT + "s2648r_mtabs_c2b.csv.gz",
           "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77")
SCHEDULE = ("experiments/tagged-course/norway/headings.csv.gz",
            "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b")
COHORT = set("""sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a
sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a sw16_126a
sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a
sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a
sw17_191a""".split())
LINKS = [set(link.split()) for link in (
    "sw05_199a sw05_199b sw05_199c", "sw16_134a sw16_134b sw16_135a sw16_136a",
    "sw17_182a sw17_182b", "sw17_186a sw17_186b",
)]
MINUTE = 60_000
DAY = 86_400_000
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
FEATURES = (
    "log_dive_seconds", "log_seconds_since_buzz_end", "log_dive_rc_seconds",
    "recent_rc_duty", "prior_search_duty", "recent_buzz_duty", "dive_buzz_duty",
    "log_completed_buzz_count", "depth_m", "depth_change_m",
    "reset_rc_seconds", "stale_rc_seconds",
)


def records(pin):
    path, digest = pin
    data = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong blob SHA-256: {path}")
    return csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8")))


def num(value):
    try:
        value = Decimal(value)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def ms(value):
    converted = num(value)
    return None if converted is None else round(1000 * converted)


def utc_ms(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    delta = instant - EPOCH
    return delta.days * DAY + delta.seconds * 1000 + round(delta.microseconds / 1000)


@dataclass(frozen=True)
class Minute:
    elapsed: int
    source_row: int
    dive: int | None
    depth: Decimal | None
    buzzes: Decimal | None
    phase: str


@dataclass(frozen=True)
class Schedule:
    utc: int
    depth_min: Decimal | None
    sonar: str
    phase: str


@dataclass(frozen=True)
class Event:
    label: str
    start: int | None
    duration: int | None
    utc: int | None


def load():
    events, minutes, schedule = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in records(EVENTS):
        if row["ind"] in COHORT and row["label"] in {"RC", "BUZZ"}:
            events[row["ind"]].append(Event(row["label"], ms(row["sfromtot"]),
                                           ms(row["duration"]), ms(row["GMTtime"])))
    for line, row in enumerate(records(MINUTES), 2):
        if row["ind"] in COHORT and (stamp := ms(row["sfromtot"])) is not None:
            key = 0 if not row["dive"].strip() else num(row["dive"])
            dive = int(key) if key is not None and key >= 0 and key == int(key) else None
            minutes[row["ind"]].append(Minute(stamp, line, dive, num(row["depth_mean"]),
                                              num(row["nBUZZ"]), row["Session"]))
    for row in records(SCHEDULE):
        if row["tag"] in COHORT:
            schedule[row["tag"]].append(Schedule(utc_ms(row["start_utc"]), num(row["least_depth_m"]),
                                                  row["sonar"], row["session"]))
    return events, minutes, schedule


def clusters(schedule, cohort):
    dates = {
        tag: set(range((min(s.utc for s in schedule[tag]) - 1000) // DAY,
                       (max(s.utc for s in schedule[tag]) + 61_000) // DAY + 1))
        if schedule[tag] else set() for tag in cohort
    }
    remaining = set(cohort)
    labels = {}
    while remaining:
        component = {min(remaining)}
        while True:
            joined_dates = set.union(set(), *(dates[tag] for tag in component))
            aliases = set.union(set(), *(link for link in LINKS if link & component))
            adjacent = {tag for tag in remaining if dates[tag] & joined_dates or tag in aliases}
            if adjacent <= component:
                break
            component.update(adjacent)
        complete = set.union(set(), *(dates[tag] for tag in component))
        label = (EPOCH + timedelta(days=min(complete))).date().isoformat() if complete else min(component)
        labels.update(dict.fromkeys(component, label))
        remaining -= component
    return labels


def clock(events):
    deltas = [r.utc - r.start for r in events if r.utc is not None and r.start is not None]
    if not deltas or any(r.start is None or r.start < 0 for r in events):
        return None
    origin = round(median(deltas))
    if any(abs(origin - delta) > 1000 for delta in deltas):
        return None
    return origin


def join(schedule, minutes, origin):
    ordered = sorted(minutes, key=lambda m: m.elapsed)
    stamps = [m.elapsed + origin for m in ordered]
    counts = Counter(row.utc for row in schedule)
    candidates = {t: ordered[bisect_left(stamps, t - 1000):bisect_right(stamps, t + 1000)]
                  for t in counts}
    uses = Counter(m.source_row for rows in candidates.values() for m in rows)
    return {t: rows[0] for t, rows in candidates.items()
            if counts[t] == len(rows) == 1 and uses[rows[0].source_row] == 1}


def union(spans):
    merged = []
    for left, right in sorted(spans):
        if merged and merged[-1][1] >= left:
            merged[-1] = (merged[-1][0], max(merged[-1][1], right))
        else:
            merged.append((left, right))
    return merged


def length(spans, start, stop):
    return sum(max(0, min(stop, right) - max(start, left)) for left, right in spans) / 1000


def audit(events):
    by_label = {"RC": defaultdict(set), "BUZZ": defaultdict(set)}
    for event in events:
        by_label[event.label][event.start].add(event.duration)
    valid, malformed, conflict = {}, {}, {}
    for label, starts in by_label.items():
        conflict[label] = sorted(start for start, durations in starts.items() if len(durations) > 1)
        malformed[label] = sorted(start for start, durations in starts.items()
                                  if len(durations) == 1
                                  and (None in durations or min(durations) <= 0))
        valid[label] = sorted((start, start + next(iter(durations)))
                              for start, durations in starts.items()
                              if len(durations) == 1 and None not in durations and min(durations) > 0)
    return valid, malformed, conflict, sorted(by_label["BUZZ"])


def supported(session, minute, cutoff):
    return session.utc < cutoff and session.sonar == "no" and session.phase == minute.phase == "Baseline"


def count_matches(starts, minute):
    return minute.buzzes == bisect_left(starts, minute.elapsed + MINUTE) - bisect_left(starts, minute.elapsed)


def build_cases(tag, component, schedules, minutes, events, origin):
    joined = join(schedules, minutes, origin)
    grid = {row.utc: row for row in schedules}
    cutoff = min((row.utc for row in schedules
                  if row.sonar == "yes" or (row.phase and row.phase != "Baseline")), default=math.inf)
    valid, malformed, conflicts, starts = audit(events)
    regular, buzz = union(valid["RC"]), valid["BUZZ"]
    bad_history = sorted(sum(malformed.values(), []) + sum(conflicts.values(), []))
    history = []
    ticks = sorted(set(grid) | {stamp + MINUTE for stamp in grid})
    for stamp in ticks:
        session, minute = grid.get(stamp), joined.get(stamp)
        decision = {"tag": tag, "group": component, "schedule_utc_ms": stamp,
                    "t_ms": None}
        state = "no observed dive start or history gap"
        if history and history[-1] + MINUTE == stamp:
            past = [joined[key] for key in history[1:]]
            if past:
                decision["t_ms"] = past[-1].elapsed + MINUTE
            state = "history length or depth"
            if (len(past) >= 2
                and all(row.depth is not None and row.depth >= 0 for row in past[-2:])
                and grid[stamp - MINUTE].depth_min is not None and grid[stamp - MINUTE].depth_min >= 100):
                state = evaluate(decision, stamp, past, joined, grid, cutoff, regular,
                                 buzz, starts, bad_history, conflicts["BUZZ"])
        decision["state"] = state
        yield decision
        if not minute or not supported(session, minute, cutoff):
            history = []
        elif minute.dive == 0 and minute.depth is not None and 0 <= minute.depth <= 30:
            history = [stamp]
        elif (history and history[-1] + MINUTE == stamp
              and joined[history[-1]].elapsed + MINUTE == minute.elapsed
              and minute.dive and joined[history[-1]].dive in {0, minute.dive}):
            history.append(stamp)
        else:
            history = []


def evaluate(result, stamp, past, joined, grid, cutoff, regular, buzz, starts,
             bad_history, buzz_conflicts):
    t = past[-1].elapsed + MINUTE
    s = past[0].elapsed
    if not all(count_matches(starts, row) for row in past):
        return "history count disagreement"
    if bad_history[bisect_left(bad_history, s):bisect_left(bad_history, t)]:
        return "history malformed or conflicting mark"
    if any(left < s < right for left, right in buzz):
        return "history left-edge buzz"
    prior = [(left, right) for left, right in buzz if s <= left < t]
    if any(right > next_left for (_, right), (next_left, _) in zip(prior, prior[1:])):
        return "history overlapping buzzes"
    if not prior or prior[-1][1] > t:
        return "no completed previous buzz or active buzz"
    b, e = prior[-1]
    recent_rc = length(regular, t - MINUTE, t)
    if b - s < MINUTE or t - e < 30_000 or recent_rc < 5:
        return "history pursuit or recent RC support"
    dive = past[-1].dive
    result.update(s_ms=s, previous_buzz_start_ms=b, previous_buzz_end_ms=e, dive=dive)
    for i in (0, 1):
        key = stamp + i * MINUTE
        item = joined.get(key)
        if (not item or item.elapsed != t + i * MINUTE or item.dive != dive
            or not supported(grid[key], item, cutoff)):
            return "right-censored clock, exposure or dive end"
    if any(not count_matches(starts, joined[stamp + i * MINUTE]) for i in (0, 1)):
        return "right-censored count disagreement"
    if buzz_conflicts[bisect_left(buzz_conflicts, t):bisect_left(buzz_conflicts, t + 61_000)]:
        return "right-censored conflicting BUZZ"
    if starts[bisect_left(starts, t):bisect_left(starts, t + 1000)]:
        return "guard-period BUZZ"
    onsets = starts[bisect_left(starts, t + 1000):bisect_left(starts, t + 61_000)]
    age = (t - e) / 1000
    dive_age = (t - s) / 1000
    preduty = length(regular, s, b) / ((b - s) / 1000)
    back = max(s, b - (t - e))
    stale = age * length(regular, back, b) / ((b - back) / 1000)
    result.update(onsets_ms=onsets, y=int(bool(onsets)), features=[
        math.log1p(dive_age), math.log1p(age), math.log1p(length(regular, s, t)),
        recent_rc / 60, preduty, length(prior, t - MINUTE, t) / 60,
        length(prior, s, t) / dive_age, math.log1p(len(prior)), float(past[-1].depth),
        float(past[-1].depth - past[-2].depth), length(regular, e, t), stale,
    ])
    return "scored"


def scan(load_data=None):
    events, minutes, schedule = load_data if load_data is not None else load()
    cohort = set(events).intersection(minutes, schedule)
    components = clusters(schedule, cohort)
    rows = []
    for tag in sorted(COHORT):
        if tag not in cohort:
            rows.append({"tag": tag, "state": "missing extract"})
            continue
        origin = clock(events[tag])
        if origin is None:
            rows.append({"tag": tag, "state": "unsupported origin"})
            continue
        rows.extend(build_cases(tag, components[tag], schedule[tag], minutes[tag], events[tag], origin))
    return rows


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def cholesky(matrix, right):
    lower = [[0.0] * len(right) for _ in right]
    for i in range(len(right)):
        for j in range(i + 1):
            value = matrix[i][j] - dot(lower[i][:j], lower[j][:j])
            lower[i][j] = math.sqrt(value) if i == j else value / lower[j][j]
    forward = []
    for i, value in enumerate(right):
        forward.append((value - dot(lower[i][:i], forward)) / lower[i][i])
    back = [0.0] * len(right)
    for i in reversed(range(len(right))):
        back[i] = (forward[i] - math.fsum(lower[j][i] * back[j]
                                          for j in range(i + 1, len(right)))) / lower[i][i]
    return back


def regress(train, test, features, target=None, penalty=0.05):
    counts = Counter(row["group"] for row in train)
    weights = [1 / (len(counts) * counts[row["group"]]) for row in train]
    columns = list(zip(*(row["features"] for row in train)))
    transformed = []
    for i in features:
        column = columns[i]
        mean = dot(weights, column)
        sd = math.sqrt(dot(weights, [(x - mean) ** 2 for x in column]))
        if sd > 1e-12:
            transformed.append((i, mean, sd))
    def design(rows):
        return [[1.0] + [(row["features"][i] - mean) / sd for i, mean, sd in transformed]
                for row in rows]
    x = design(train)
    y = [row["y"] if target is None else row["features"][target] for row in train]
    cols = list(zip(*x))
    weights_x = [[value * weight for value, weight in zip(column, weights)] for column in cols]
    matrix = [[dot(weighted, column) + (penalty if i == j and i else 0.0)
               for j, column in enumerate(cols)] for i, weighted in enumerate(weights_x)]
    beta = cholesky(matrix, [dot(weighted, y) for weighted in weights_x])
    predictions = [dot(beta, features) for features in design(test)]
    slope_by_index = {i: slope for (i, _, _), slope in zip(transformed, beta[1:])}
    if target is None:
        predictions = [min(1.0, max(0.0, prediction)) for prediction in predictions]
    return predictions, slope_by_index


def predict(scored):
    groups = sorted({row["group"] for row in scored})
    slopes = {}
    if len(groups) < 2:
        return slopes
    for group in groups:
        train = [row for row in scored if row["group"] != group]
        test = [row for row in scored if row["group"] == group]
        base, _ = regress(train, test, list(range(10)))
        reset, beta = regress(train, test, list(range(11)))
        stale, _ = regress(train, test, list(range(10)) + [11])
        trend, _ = regress(train, test, list(range(10)), target=10, penalty=1e-8)
        slopes[group] = beta.get(10, 0.0)
        for row, p0, p1, p2, expected in zip(test, base, reset, stale, trend):
            row["p"] = [p0, p1, p2]
            row["cue_residual_seconds"] = row["features"][10] - expected
            row["loss"] = [(p - row["y"]) ** 2 for p in row["p"]]
            row["weight"] = 1 / (len(groups) * len(test))
    return slopes


def quantile(values, p):
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    lower = math.floor(index)
    return ordered[lower] + (ordered[math.ceil(index)] - ordered[lower]) * (index - lower)


def summarize(rows, slopes):
    states = Counter(row["state"] for row in rows)
    scored = [row for row in rows if row["state"] == "scored"]
    print("Coverage:", ", ".join(f"{state}={count}" for state, count in sorted(states.items())))
    if not slopes:
        print(f"Unresolved: {len(scored)} covered issues in fewer than two date components")
        return
    stats, contrasts, residuals, positives, both, seen = [], [], [], 0, 0, set()
    for group in sorted(slopes):
        cases = [row for row in scored if row["group"] == group]
        pos = sum(row["y"] for row in cases)
        losses = tuple(map(fmean, zip(*(row["loss"] for row in cases))))
        stats.append(losses)
        base, reset, stale = losses
        contrasts.append((base - reset, base - stale, stale - reset))
        residuals.append(sum(abs(row["cue_residual_seconds"]) >= 10 for row in cases))
        positives += pos
        both += 0 < pos < len(cases)
        seen.update((r["tag"], r["s_ms"]) for r in cases)
        print(f"{group}: {pos}/{len(cases)} BUZZ, Brier {base:.6f} {reset:.6f} {stale:.6f}, "
              f"residual >=10s {residuals[-1]}, reset slope {slopes[group]:+.6f}")
    losses = tuple(map(fmean, zip(*stats)))
    delta = tuple(map(fmean, zip(*contrasts)))
    rng = random.Random(247268)
    draws = [tuple(map(fmean, zip(*rng.choices(contrasts, k=len(contrasts))))) for _ in range(2000)]
    limits = [(quantile(draw, .025), quantile(draw, .975)) for draw in zip(*draws)]
    deletes = [fmean(row[0] for j, row in enumerate(contrasts) if i != j)
               for i in range(len(contrasts))]
    pooled = tuple(map(fmean, zip(*(r["loss"] for r in scored))))
    residual_groups = sum(n >= 3 for n in residuals)
    support = (len(scored) >= 120 and positives >= 20 and len(scored) - positives >= 20
               and both >= 4 and sum(residuals) >= 30 and residual_groups >= 4)
    positive = sum(slope > 0 for slope in slopes.values())
    passed = (delta[0] >= .005 and limits[0][0] > 0 and positive > len(slopes) / 2
              and min(deletes) > 0 and delta[0] > delta[1])
    print(f"Covered: {len(scored)} issues, {positives} BUZZ, {len(seen)} dives, {len(slopes)} date components")
    print(f"Equal-date Brier baseline/reset/stale: {losses[0]:.6f} / {losses[1]:.6f} / {losses[2]:.6f}")
    print(f"Pooled Brier baseline/reset/stale: {pooled[0]:.6f} / {pooled[1]:.6f} / {pooled[2]:.6f}")
    for name, gain, (lo, hi) in zip(("Reset gain", "Stale gain", "Reset minus stale"), delta, limits):
        print(f"{name}: {gain:+.6f} [{lo:+.6f}, {hi:+.6f}]")
    print(f"Reset gain omitting one component: {min(deletes):+.6f} to {max(deletes):+.6f}; "
          f"positive slopes {positive}/{len(slopes)}")
    print(f"Clock support: {sum(residuals)} residuals >=10s, {residual_groups} components with >=3; "
          f"{both} components with both outcomes")
    print("Verdict:", ("supported" if passed else "unsupported") if support else "unresolved by support")


def synthetic():
    # Equal total and recent union time, same elapsed clocks. Transfer an older
    # RC patch across the buzz while retaining both the preregistered gates.
    def opening(times):
        s, b, e, t = 0, 180000, 190000, 360000
        before = length(times, s, b)
        after = length(times, e, t)
        recent = length(times, t - MINUTE, t)
        back = max(s, b - (t - e))
        stale = (t - e) * length(times, back, b) / (b - back)
        assert recent >= 5 and b - s >= MINUTE and t - e >= 30_000
        return before + after, recent, after, stale
    early = opening([(40000, 70000), (310000, 330000)])
    late = opening([(230000, 260000), (310000, 330000)])
    assert early[:2] == late[:2] and early[2:] == (20, 30) and late[2:] == (50, 0)
    steady = opening([(10000, 180000), (190000, 360000)])
    assert steady[2:] == (170, 170)
    print("Synthetic checks: moved search separates clocks; steady duty agrees")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    synthetic()
    if args.self_test:
        return
    cases = scan()
    slopes = predict([row for row in cases if row["state"] == "scored"])
    summarize(cases, slopes)
    if args.cases:
        args.cases.write_text(json.dumps({"features": FEATURES, "slopes": slopes, "cases": cases},
                                         allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

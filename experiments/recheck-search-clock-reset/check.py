"""Recount the search clock with backward histories and endpoint integration."""
from collections import Counter, defaultdict
from math import fsum, log1p, sqrt
from pathlib import Path
import runpy

# Share only typed input decoding and the predictions being audited.
primary = runpy.run_path(str(Path(__file__).with_name("score.py")))
M = 60_000
D = 86_400_000


def shared_groups(tags, schedule):
    ranges = {tag: range((min(x.utc for x in schedule[tag]) - 1000) // D,
                         (max(x.utc for x in schedule[tag]) + 61_000) // D + 1)
              for tag in tags}
    parent = {tag: tag for tag in tags}

    def root(tag):
        while parent[tag] != tag:
            tag = parent[tag]
        return tag

    for tag, dates in ranges.items():
        for other, other_dates in ranges.items():
            linked = any(tag in pair and other in pair for pair in primary["LINKS"])
            overlap = max(dates.start, other_dates.start) < min(dates.stop, other_dates.stop)
            if overlap or linked:
                parent[root(tag)] = root(other)
    return {tag: min(ranges[other].start for other in tags if root(tag) == root(other))
            for tag in tags}


def time_join(clock_rows, minute_rows, events):
    if any(event.start is None or event.start < 0 for event in events):
        return None
    offsets = sorted(event.utc - event.start for event in events if event.utc is not None)
    n = len(offsets)
    if not n:
        return None
    bias = round((offsets[(n - 1) // 2] + offsets[n // 2]) / 2)
    if max(bias - offsets[0], offsets[-1] - bias) > 1000:
        return None
    stamps = Counter(row.utc for row in clock_rows)
    by_second = defaultdict(list)
    for stamp in stamps:
        by_second[stamp // 1000].append(stamp)
    minute_to_stamp = defaultdict(list)
    stamp_to_minute = defaultdict(list)
    for row in minute_rows:
        center = row.elapsed + bias
        for second in range(center // 1000 - 1, center // 1000 + 2):
            for stamp in by_second[second]:
                if abs(stamp - center) <= 1000:
                    stamp_to_minute[stamp].append(row)
                    minute_to_stamp[row.source_row].append(stamp)
    return {stamp: items[0] for stamp, items in stamp_to_minute.items()
            if len(items) == stamps[stamp] == len(minute_to_stamp[items[0].source_row]) == 1}


def area(intervals, a, b):
    edges = defaultdict(int)
    for start, end in intervals:
        if start < b and end > a:
            edges[max(a, start)] += 1
            edges[min(b, end)] -= 1
    active = total = 0
    previous = a
    for edge, change in sorted(edges.items()):
        if active:
            total += edge - previous
        active += change
        previous = edge
    assert active == 0
    return total / 1000


def recount(tag, clock_rows, minutes, events):
    mapped = time_join(clock_rows, minutes, events)
    if mapped is None:
        return {}
    grid = {row.utc: row for row in clock_rows}
    blocked = [row.utc for row in clock_rows if row.sonar == "yes"
               or row.phase not in ("", "Baseline")]
    limit = min(blocked, default=float("inf"))
    approved = {time: row for time, row in mapped.items()
                if time < limit and row.phase == "Baseline" and grid[time].phase == "Baseline"
                and grid[time].sonar == "no"}
    by_onset = defaultdict(set)
    for event in events:
        by_onset[event.label, event.start].add(event.duration)
    rc, buzz, starts, unusable, ambiguous = [], [], [], [], []
    for (label, when), lengths in sorted(by_onset.items()):
        if label == "BUZZ":
            starts.append(when)
            if len(lengths) != 1:
                ambiguous.append(when)
        if len(lengths) == 1 and all(x is not None and x > 0 for x in lengths):
            (rc if label == "RC" else buzz).append((when, when + next(iter(lengths))))
        else:
            unusable.append(when)
    buzz.sort()
    observations = {row.elapsed: sum(row.elapsed <= mark < row.elapsed + M for mark in starts)
                    for row in mapped.values()}

    audited = {}
    for stamp in sorted(set(grid) | {time + M for time in grid}):
        last = approved.get(stamp - M)
        if last is None or not last.dive:
            continue
        t = last.elapsed + M
        previous = [
            approved.get(stamp - 2 * M), last,
        ]
        if (any(row is None or row.depth is None or row.depth < 0 for row in previous)
            or previous[0].dive != last.dive
            or grid[stamp - M].depth_min is None or grid[stamp - M].depth_min < 100):
            continue
        inside = []
        step = stamp - M
        while (row := approved.get(step)) is not None and row.dive == last.dive:
            inside.append(row)
            step -= M
        surface = approved.get(step)
        if (len(inside) < 2 or surface is None or surface.dive != 0 or surface.depth is None
            or not 0 <= surface.depth <= 30):
            continue
        s = inside[-1].elapsed
        elapsed_grid = [surface.elapsed, *(row.elapsed for row in reversed(inside))]
        if any(right - left != M for left, right in zip(elapsed_grid, elapsed_grid[1:])):
            continue
        if any(row.buzzes != observations[row.elapsed] for row in inside):
            continue
        if any(s <= mark < t for mark in unusable) or any(a < s < b for a, b in buzz):
            continue
        completed = [(a, b) for a, b in buzz if s <= a < t]
        if not completed or len(completed) != sum(b <= t for _, b in completed):
            continue
        if any(completed[i][1] > completed[j][0]
               for i in range(len(completed)) for j in range(i + 1, len(completed))):
            continue
        old, end = completed[-1]
        local = area(rc, t - M, t)
        if old - s < M or t - end < 30_000 or local < 5:
            continue
        key = (tag, stamp)
        outcome = [approved.get(stamp + i * M) for i in range(2)]
        if any(row is None or row.dive != last.dive or row.elapsed != t + i * M
               for i, row in enumerate(outcome)):
            audited[key] = "right-censored clock, exposure or dive end"
            continue
        if any(row.buzzes != observations[row.elapsed] for row in outcome):
            audited[key] = "right-censored count disagreement"
            continue
        if any(t <= mark < t + 61_000 for mark in ambiguous):
            audited[key] = "right-censored conflicting BUZZ"
            continue
        if any(t <= mark < t + 1000 for mark in starts):
            audited[key] = "guard-period BUZZ"
            continue
        occurrences = sorted(mark for mark in starts if t + 1000 <= mark < t + 61_000)
        old_window = min(old - s, t - end)
        values = [
            log1p((t - s) / 1000), log1p((t - end) / 1000), log1p(area(rc, s, t)),
            local / 60, 1000 * area(rc, s, old) / (old - s),
            area(completed, t - M, t) / 60, 1000 * area(completed, s, t) / (t - s),
            log1p(len(completed)), float(last.depth),
            float(last.depth - previous[0].depth), area(rc, end, t),
            (t - end) * area(rc, old - old_window, old) / old_window,
        ]
        audited[key] = s, t, old, end, occurrences, values
    return audited


def eliminate(rows):
    n = len(rows)
    for pivot in range(n):
        swap = max(range(pivot, n), key=lambda k: abs(rows[k][pivot]))
        rows[pivot], rows[swap] = rows[swap], rows[pivot]
        value = rows[pivot][pivot]
        rows[pivot] = [entry / value for entry in rows[pivot]]
        for i in range(n):
            if i != pivot:
                value = rows[i][pivot]
                rows[i] = [left - value * right for left, right in zip(rows[i], rows[pivot])]
    return [row[-1] for row in rows]


def model(training, testing, indexes, target=None):
    by_date = Counter(row["group"] for row in training)
    weights = [1 / by_date[row["group"]] for row in training]
    mean_sd = []
    for col in indexes:
        mean = fsum(w * row["features"][col] for w, row in zip(weights, training)) / len(by_date)
        sd = sqrt(fsum(w * (row["features"][col] - mean) ** 2 for w, row in zip(weights, training))
                  / len(by_date))
        if sd > 1e-12:
            mean_sd.append((col, mean, sd))

    def design(row):
        return [1.0, *((row["features"][i] - mean) / sd for i, mean, sd in mean_sd)]

    k = 1 + len(mean_sd)
    xx = [[0.0] * (k + 1) for _ in range(k)]
    for row, w in zip(training, weights):
        x = design(row)
        y = row["y"] if target is None else row["features"][target]
        for j, a in enumerate(x):
            for i, b in enumerate([*x, y]):
                xx[j][i] += w * a * b
    for i in range(1, k):
        xx[i][i] += len(by_date) * (.05 if target is None else 1e-8)
    beta = eliminate(xx)
    predictions = [fsum(a * b for a, b in zip(beta, design(row))) for row in testing]
    if target is None:
        predictions = [max(0, min(1, prediction)) for prediction in predictions]
    slopes = {col: coefficient for (col, _, _), coefficient in zip(mean_sd, beta[1:])}
    return predictions, slopes


def verify():
    events, minutes, schedule = inputs = primary["load"]()
    tags = sorted(set(events).intersection(minutes, schedule))
    groups = shared_groups(tags, schedule)
    alternative = {}
    for tag in tags:
        alternative.update(recount(tag, schedule[tag], minutes[tag], events[tag]))
    decisions = primary["scan"](inputs)
    risk_set = {(row["tag"], row["schedule_utc_ms"]): row for row in decisions
                if row["state"] in {"scored", "guard-period BUZZ"}
                or row["state"].startswith("right-censored")}
    assert alternative.keys() == risk_set.keys()
    for key, reference in alternative.items():
        row = risk_set[key]
        date = primary["EPOCH"] + primary["timedelta"](days=groups[row["tag"]])
        assert row["group"] == date.date().isoformat()
        if isinstance(reference, str):
            assert row["state"] == reference, key
        else:
            s, t, old, end, onsets, values = reference
            assert row["state"] == "scored", key
            assert (row["s_ms"], row["t_ms"], row["previous_buzz_start_ms"], row["previous_buzz_end_ms"],
                    row["onsets_ms"], row["y"]) == (s, t, old, end, onsets, int(bool(onsets))), key
            assert max(abs(a - b) for a, b in zip(values, row["features"])) < 1e-10, key
    scored = [row for row in risk_set.values() if row["state"] == "scored"]
    print(f"Independent endpoint recount: {len(risk_set)} risk-set issues, {len(scored)} scored, "
          f"{sum(row['y'] for row in scored)} BUZZ")
    slopes = primary["predict"](scored)
    diff = 0.0
    for group, slope in slopes.items():
        testing = [row for row in scored if row["group"] == group]
        training = [row for row in scored if row["group"] != group]
        baseline, _ = model(training, testing, range(10))
        update, alt_slopes = model(training, testing, range(11))
        stale, _ = model(training, testing, [*range(10), 11])
        trend, _ = model(training, testing, range(10), target=10)
        assert abs(slope - alt_slopes[10]) < 1e-9
        for row, p, q, r, expected in zip(testing, baseline, update, stale, trend):
            assert abs(row["cue_residual_seconds"] - (row["features"][10] - expected)) < 1e-5
            diff = max(diff, *(abs(a - b) for a, b in zip(row["p"], (p, q, r))))
    assert diff < 1e-9
    print(f"Independent regression agrees across {len(slopes)} date components (max probability error {diff:.2g})")


if __name__ == "__main__":
    verify()

"""Score the frozen T-3946 ordered-history comparison with Python's standard library."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
from math import sqrt
from pathlib import Path
from random import Random
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
YEARS = (2022, 2023, 2024)
SECS_PER_WEEK = 604800
WIDTH = 500


def tables():
    text = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/slow-click-guide/plan.md"], cwd=ROOT,
        text=True, encoding="utf-8",
    )
    pins = dict(re.findall(r"(20\d\d-(?:recordings|bouts|listeners)\.csv) \| `([0-9a-f]{64})`", text))
    if len(pins) != 9:
        raise ValueError("Missing parent pins")
    for year in YEARS:
        release = []
        for kind in ("recordings", "bouts", "listeners"):
            path = f"{year}-{kind}.csv"
            raw = subprocess.check_output(
                ["git", "show", f"{BASE}:experiments/slow-listeners/{path}"], cwd=ROOT,
            )
            if sha256(raw).hexdigest() != pins[path]:
                raise ValueError(f"Unexpected input: {path}")
            release.append(list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))))
        yield year, release


def centis(value):
    whole, frac = value.split(".")
    if len(frac) != 2:
        raise ValueError(value)
    return 100 * int(whole) + int(frac)


def intersects(left, right, begin, end):
    return left < end and begin < right


def row_at(counts, anchor, offset):
    recent = counts[anchor - 4:anchor]
    trailing = next((n for n, count in enumerate(reversed(recent)) if count), 4)
    return (
        sum(recent),
        sum(counts[anchor - 8:anchor - 4]),
        sum(recent[:2]) - sum(recent[2:]),
        trailing,
        sum(counts[anchor + offset:anchor + offset + 4]),
    )


def reference_row(target, refs):
    avg = [sum(values) / len(refs) for values in zip(*refs)]
    return ([x - y for x, y in zip(target[:4], avg[:4])], target[4], avg[4])


def opportunities():
    releases = list(tables())
    starts = {}
    week_years = defaultdict(set)
    blocked = set()
    flow = Counter()
    for year, (files, _, _) in releases:
        for rec in files:
            name = rec["recording"]
            moment = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            seconds = int(rec["seconds"])
            if seconds <= 0:
                raise ValueError(f"Invalid recording length: {name}")
            start = int(moment.timestamp())
            weeks = range(start // SECS_PER_WEEK, (start + seconds - 1) // SECS_PER_WEEK + 1)
            starts[year, name] = (weeks.start, seconds * 100, moment.date().isoformat())
            for week in weeks:
                week_years[week].add(year)
            if len(weeks) > 1:
                blocked.update(weeks)
    blocked.update(week for week, years in week_years.items() if len(years) > 1)
    train, pairs, misses = [], [], []
    for year, (_, calls, listeners) in releases:
        calls_by_file, listeners_by_file = defaultdict(list), defaultdict(list)
        for i, call in enumerate(calls):
            times = tuple(centis(call[key]) for key in ("begin", "end", "gap"))
            calls_by_file[call["recording"]].append((*times, i))
        for i, track in enumerate(listeners):
            if track["who"] == "listener":
                counts = [int(c, 36) for c in track["clicks_in_5s"]]
                listeners_by_file[track["recording"]].append((i, track["bearing"], counts))
        for name, bouts in calls_by_file.items():
            week, limit, date = starts[year, name]
            if week in blocked:
                flow[year, "blocked file"] += 1
                continue
            bouts.sort(key=lambda b: (b[0], b[3]))
            previous = None
            for t, end, gap, bid in bouts:
                away = previous is None or t - previous > 9000
                previous = t
                if not (away and 6000 <= t <= limit - 6000):
                    continue
                j = t // WIDTH
                a = (t + gap + 270 + WIDTH - 1) // WIDTH
                d = a - j
                phase = t % WIDTH
                other = any(
                    b != bid and intersects((j - 8) * WIDTH, (a + 4) * WIDTH, s, e + 3000)
                    for s, e, _, b in bouts
                )
                for lid, bearing, counts in listeners_by_file[name]:
                    cid = (year, name, bid, lid)
                    length = min(limit // WIDTH, len(counts))
                    reason = None
                    if j < 8 or a + 4 > length:
                        reason = "incomplete real"
                    elif other:
                        reason = "other bout"
                    else:
                        real = row_at(counts, j, d)
                        if not real[0]:
                            reason = "inactive real"
                    if reason:
                        flow[year, reason] += 1
                        misses.append((cid, t, bearing, reason))
                        continue
                    last_control = min((limit - 6000 - phase) // WIDTH, j - 8 - d - 4)
                    controls = {}
                    for h in range(12, last_control + 1):
                        if h + d + 4 <= length and not any(
                            intersects((h - 8) * WIDTH, (h + d + 4) * WIDTH, s, e + 3000)
                            for s, e, _, _ in bouts
                        ):
                            controls[h] = row_at(counts, h, d)
                    usable = {}
                    for h, target in controls.items():
                        refs = [item for k, item in controls.items() if k + d + 4 <= h - 8]
                        if refs:
                            usable[h] = refs
                    if year == 2023:
                        examples = [
                            reference_row(controls[h], refs)
                            for h, refs in usable.items() if controls[h][0] > 0
                        ]
                        if examples:
                            train.append((cid, week, examples))
                    same_run = [h for h in usable if controls[h][0] > 0 and controls[h][3] == real[3]]
                    match = [
                        h for h in same_run
                        if abs(real[0]-controls[h][0]) <= 5 and abs(real[1]-controls[h][1]) <= 10
                    ]
                    if not match:
                        if not controls:
                            reason = "no earlier control"
                        elif not usable:
                            reason = "no common refs"
                        elif not same_run:
                            reason = "no same active run"
                        else:
                            reason = "E/L tolerance"
                        flow[year, reason] += 1
                        misses.append((cid, t, bearing, reason))
                        continue
                    h = min(match, key=lambda k: (
                        abs(real[0]-controls[k][0]) + abs(real[1]-controls[k][1]),
                        abs(real[2]-controls[k][2]), -k,
                    ))
                    refs = usable[h]
                    if year != 2023:
                        flow[year, "paired"] += 1
                        pairs.append((cid, week, date, t, bearing, h, j, d, *(
                            reference_row(target, refs) for target in (real, controls[h])
                        )))
                    else:
                        flow[year, "development match"] += 1
    return train, sorted(pairs), flow, sorted(misses), sorted(blocked)


def solve(matrix, rhs):
    work = [list(row) + [value] for row, value in zip(matrix, rhs)]
    for col in range(len(rhs)):
        pivot = max(range(col, len(rhs)), key=lambda j: abs(work[j][col]))
        work[col], work[pivot] = work[pivot], work[col]
        divisor = work[col][col]
        work[col] = [v / divisor for v in work[col]]
        for row in range(len(rhs)):
            if row != col:
                m = work[row][col]
                work[row] = [v - m * u for v, u in zip(work[row], work[col])]
    return [row[-1] for row in work]


def model(training, dimensions):
    examples = [(1 / len(rows), row) for _, _, rows in training for row in rows]
    mass = sum(w for w, _ in examples)
    rms = [
        sqrt(sum(w * x[i] ** 2 for w, (x, _, _) in examples) / mass) or 1
        for i in range(dimensions)
    ]
    gram = [[0.0] * dimensions for _ in range(dimensions)]
    rhs = [0.0] * dimensions
    for w, (x, actual, intercept) in examples:
        z = [value / scale for value, scale in zip(x, rms)]
        for i in range(dimensions):
            rhs[i] += w * z[i] * (actual - intercept) / mass
            for j in range(dimensions):
                gram[i][j] += w * z[i] * z[j] / mass
    for i in range(dimensions):
        gram[i][i] += 0.01
    return [coefficient / scale for coefficient, scale in zip(solve(gram, rhs), rms)]


def prediction(row, weights):
    features, _, center = row
    return max(0.0, center + sum(x * w for x, w in zip(features, weights)))


def loss(y, b):
    return (y - b) ** 2


def statistics(pairs):
    totals = [sum(row[i] for row in pairs) for i in range(4, 10)]
    return tuple(number / len(pairs) for number in totals)


def interval(by_week):
    weekly = [(len(rows), [sum(row[i] for row in rows) for i in (6, 8, 9)])
              for _, rows in sorted(by_week.items())]
    rng = Random(506703)
    ys = [[], [], []]
    n = len(weekly)
    for _ in range(9999):
        count, sums = 0, [0.0, 0.0, 0.0]
        for _ in range(n):
            k, values = weekly[rng.randrange(n)]
            count += k
            for i, val in enumerate(values):
                sums[i] += val
        for bucket, val in zip(ys, sums):
            bucket.append(val / count)
    def percentile(values, p):
        loc = (len(values) - 1) * p
        i = int(loc)
        return values[i] + (loc - i) * (values[i + 1] - values[i])
    return [(percentile(sorted(v), .025), percentile(sorted(v), .975)) for v in ys]


def fmt(numbers):
    return " ".join(f"{number:+.6f}" for number in numbers)


def report(ledger):
    train, pairs, flow, misses, blocked = opportunities()
    print("blocked weeks", blocked)
    for key, count in sorted(flow.items()):
        print("flow", *key, count)
    n_weeks = len({week for _, week, _ in train})
    print(f"training cases={len(train)} weeks={n_weeks} targets={sum(len(examples) for _, _, examples in train)}")
    weights = [model(train, dim) for dim in (2, 4)]
    for k, fit in enumerate(weights):
        print(f"M{k} coefficients", fmt(fit))
    by_week, by_year, results = defaultdict(list), defaultdict(list), []
    ledger_rows, signs = [], {}
    for cid, week, date, t, bearing, h, j, d, real, fake in pairs:
        outcomes = real[1], fake[1]
        b0 = tuple(prediction(row, weights[0]) for row in (real, fake))
        b1 = tuple(prediction(row, weights[1]) for row in (real, fake))
        savings = [loss(y, b) - loss(y, .9*b) for b_pair in (b0, b1) for y, b in zip(outcomes, b_pair)]
        g0 = savings[0] - savings[1]
        g1 = savings[2] - savings[3]
        baseline_gain = loss(outcomes[1], b0[1]) - loss(outcomes[1], b1[1])
        result = (cid, week, date, t, *savings, g1, baseline_gain)
        by_week[week].append(result)
        by_year[cid[0]].append(result)
        results.append(result)
        ledger_rows.append((cid, week, date, t, bearing, h, j, *outcomes, *b0, *b1, *savings, d))
        for i, saving in enumerate(savings):
            sign = "win" if saving > 1e-9 else "loss" if saving < -1e-9 else "tie"
            counter, first = signs.setdefault((i, sign), ([], (cid, t, bearing, h, saving)))
            counter.append(saving)
    for year, group in [(2022, by_year[2022]), (2024, by_year[2024]), ("pooled", results)]:
        if group:
            print(f"pairs {year} n={len(group)} weeks={len({row[1] for row in group})} "
                  f"dates={len({row[2] for row in group})} files={len({row[0][1] for row in group})} "
                  f"starts={len({row[0][:3] for row in group})}")
            print("scores", year, "M0real M0false M1real M1false M1gap falseHistoryGain", fmt(statistics(group)))
    print("repeated target windows", len(ledger_rows) * 2 - len({
        (row[0][0], row[0][1], row[0][3], anchor + row[-1])
        for row in ledger_rows for anchor in row[5:7]
    }))
    for k in range(4):
        model_id, at_false = divmod(k, 2)
        y_idx = 7 + at_false
        b_idx = 9 + 2 * model_id + at_false
        actual = sum(row[y_idx] for row in ledger_rows)
        predicted = sum(row[b_idx] for row in ledger_rows)
        mse = sum(loss(row[y_idx], row[b_idx]) for row in ledger_rows) / len(ledger_rows) if ledger_rows else float("nan")
        print(f"M{model_id} {'false' if at_false else 'real'} observed={actual} forecast={predicted:.6f} MSE={mse:.6f}")
        for sign in ("win", "tie", "loss"):
            values, first = signs.get((k, sign), ([], None))
            print("  ", sign, len(values), first)
    if results:
        m0r, m0f, m1r, m1f, gap, history = statistics(results)
        print(f"M0 gap={m0r-m0f:+.6f} M1 gap={gap:+.6f} change={gap-(m0r-m0f):+.6f}")
        for model_id in (0, 1):
            bias = sum((row[9+model_id*2]-row[7])-(row[10+model_id*2]-row[8]) for row in ledger_rows)
            print(f"M{model_id} real-minus-false forecast-minus-observed={bias/len(results):+.6f}")
        bands = interval(by_week)
        for label, band in zip(("M1 real saving", "M1 paired gap", "false history gain"), bands):
            print(label, "95% interval", fmt(band))
        peak = max(by_week, key=lambda k: (len(by_week[k]), k))
        if len(by_week) > 1:
            omitted = {week: statistics([row for row in results if row[1] != week])
                       for week in sorted(by_week)}
            bounds = [(min(values[i] for values in omitted.values()),
                       max(values[i] for values in omitted.values())) for i in (2, 4, 5)]
            print("drop week", peak, "pairs", len(by_week[peak]), "decision contrasts",
                  fmt(omitted[peak][i] for i in (2, 4, 5)))
            print("all drop-one-week ranges", *(fmt(b) for b in bounds))
        else:
            bounds = [(-float("inf"), float("inf"))] * 3
        enough = (
            len(train) >= 80 and n_weeks >= 12 and len(results) >= 80 and len(by_week) >= 12
            and all(len({r[1] for r in by_year[year]}) >= 4 for year in (2022, 2024))
        )
        if not enough:
            verdict = "UNRESOLVED_COVERAGE"
        elif history <= 0:
            verdict = "UNRESOLVED_HISTORY"
        elif m1r <= 0 or gap <= 0:
            verdict = "DIRECTION_FAILED"
        elif all(v[0] > 0 for v in bands[:2] + bounds[:2]) and all(
            all(statistics(by_year[y])[i] > 0 for i in (2, 4)) for y in (2022, 2024)
        ):
            verdict = "ONSET_SPECIFIC_SAVING"
        else:
            verdict = "UNRESOLVED"
    else:
        verdict = "UNRESOLVED_COVERAGE"
    print("verdict", verdict)
    if ledger:
        ledger.write_text(json.dumps({"rows": ledger_rows, "exclusions": misses,
                                      "weights": weights, "training": [[cid, len(rows)]
                                      for cid, _, rows in train]}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, help="Write the case ledger to a private location")
    report(parser.parse_args().ledger)

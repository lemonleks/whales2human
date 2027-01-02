"""Replay the fixed 5 s approach forecast from a pinned S2765P table."""
import argparse
import csv
import hashlib
import io
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, pstdev

SHA = "1480671419ace67d8e94d819c758f2954550a7a40cba92ad43fd9ffa392a61a5"
DEADLINE = 5.0
MISSING = {"", "NA"}


def number(value):
    if value in MISSING:
        return None
    try:
        return float(value)
    except ValueError:
        return math.nan


def latency(value):
    return value is not None and 0 <= value <= 60


def count(value):
    return value is not None and math.isfinite(value) and value >= 0 and value.is_integer()


def load(path):
    raw = path.read_bytes()
    if len(raw) != 28879 or hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("S2765P input does not match the plan")
    calls = []
    ids = set()
    for row in csv.DictReader(io.StringIO(raw.decode("latin-1"), newline="")):
        row = {key: value.strip() for key, value in row.items()}
        if row["Type"] != "call":
            continue
        if not row["expID"] or not row["Date"] or row["expID"] in ids:
            raise ValueError("Call exposure needs a unique ID and a date")
        calls.append(row)
        ids.add(row["expID"])
    return calls


def voice(row):
    onset = number(row["VocalLatency"])
    total = number(row["VocalNcalls"])
    flag = row["VocalYesNo"]
    if flag not in {"0", "1"} or (total is not None and not count(total)):
        return None
    if latency(onset) and total != 0:
        prefix = int(onset <= DEADLINE)
        return prefix, prefix * int(flag)
    if onset is None and total == 0 and flag == "0":
        return 0, 0
    return None


def head(row):
    onset = number(row["HeadsUpLatency"])
    flag = row["HeadsUpYesNo"]
    if flag == "1" and latency(onset):
        return int(onset <= DEADLINE)
    if flag == "0" and onset is None:
        return 0
    return None


def approach(row, use_latency):
    onset = number(row["ApproachLatency"])
    flag = row["ApproachYesNo"]
    if (flag not in {"0", "1"} or (onset is not None and not latency(onset))
            or (flag == "1" and onset is None)):
        return None, "approach_unknown"
    if flag == "1" or (use_latency and latency(onset)):
        if onset <= DEADLINE:
            return None, "approached_by_cutoff"
        return 1, ""
    return 0, ""


def context(row):
    call = row["CallType"]
    activity = row["Context"]
    n = number(row["Npenguins"])
    distance = number(row["Distance"])
    earlier = number(row["VocalNcallsBefore"])
    if (call not in {"flat", "mod", "tv"} or activity not in {"commuting", "searching", "after"}
            or not count(earlier)
            or any(value is None or not math.isfinite(value) or value <= 0
                   for value in (n, distance))):
        return None
    return [call == "flat", call == "mod", activity == "commuting", activity == "searching",
            math.log(n), math.log(distance), earlier > 0]


def prepare(rows, use_latency=False, omit_unflagged_voice=False):
    groups = defaultdict(list)
    audit = []
    for row in rows:
        outcome, status = approach(row, use_latency)
        baseline = context(row)
        vocal = voice(row)
        alert = head(row)
        if not status:
            if baseline is None:
                status = "context_unknown"
            elif vocal is None:
                status = "voice_unknown"
            elif omit_unflagged_voice and row["VocalYesNo"] == "0" and latency(number(row["VocalLatency"])):
                status = "unflagged_voice_omitted"
            elif alert is None:
                status = "head_unknown"
        item = {
            key: row[key] for key in (
                "expID", "Date", "PlaybackTrack", "VocalLatency", "VocalYesNo", "VocalNcalls",
                "HeadsUpLatency", "HeadsUpYesNo", "ApproachLatency", "ApproachYesNo",
            )
        }
        item.update(status=status or "eligible", outcome=outcome, early_head=alert,
                    prefix=vocal[0] if vocal else None, legacy=vocal[1] if vocal else None)
        audit.append(item)
        if not status:
            groups[row["Date"]].append((baseline + [alert] + list(vocal), outcome, item))
    return groups, audit


def solve(matrix, vector):
    """Solve the small positive definite ridge normal system by elimination."""
    work = [row + [target] for row, target in zip(matrix, vector)]
    size = len(work)
    for col in range(size):
        pivot = max(range(col, size), key=lambda i: abs(work[i][col]))
        work[col], work[pivot] = work[pivot], work[col]
        scale = work[col][col]
        work[col] = [value / scale for value in work[col]]
        for i in range(size):
            if i != col:
                amount = work[i][col]
                work[i] = [value - amount * target for value, target in zip(work[i], work[col])]
    return [row[-1] for row in work]


def predict(train, test, columns):
    train_features = list(zip(*(features for features, _, _ in train)))
    centers = {col: mean(train_features[col]) for col in columns}
    spreads = {col: pstdev(train_features[col]) for col in columns}

    def scale(features):
        return [1.0] + [(features[col] - centers[col]) / spreads[col] if spreads[col] else 0.0
                        for col in columns]

    scaled_train = [scale(features) for features, _, _ in train]
    response = [y for _, y, _ in train]
    coordinates = list(zip(*scaled_train))
    matrix = [[sum(a * b for a, b in zip(left, right)) + int(i == j and i > 0)
               for j, right in enumerate(coordinates)] for i, left in enumerate(coordinates)]
    beta = solve(matrix, [sum(a * b for a, b in zip(col, response)) for col in coordinates])
    return [min(1.0, max(0.0, sum(a * b for a, b in zip(beta, scale(features)))))
            for features, _, _ in test]


def forecast(groups, keep_cases=False):
    if len(groups) < 2:
        raise ValueError("At least two usable dates are required")
    columns = list(range(8))
    output = []
    for day in sorted(groups):
        test = groups[day]
        train = [row for date, cases in groups.items() if date != day for row in cases]
        arms = [predict(train, test, col) for col in (columns, columns + [8], columns + [9])]
        losses = tuple(mean((prob - record[1]) ** 2 for prob, record in zip(probs, test))
                       for probs in arms)
        output.append((day, len(test), sum(row[1] for row in test), losses))
        if keep_cases:
            for (_, _, record), predictions in zip(test, zip(*arms)):
                record.update(zip(("p_base", "p_prefix", "p_legacy"), predictions))
    return output


def interval(values):
    rng = random.Random(2765)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))

    def quantile(probability):
        idx = probability * (len(draws) - 1)
        lower = int(idx)
        return draws[lower] + (idx - lower) * (draws[lower + 1] - draws[lower])

    return quantile(0.025), quantile(0.975)


def summarize(label, scores):
    baseline, prefix, legacy = (mean(col) for col in zip(*(row[3] for row in scores)))
    delta = [row[3][0] - row[3][1] for row in scores]
    lower, upper = interval(delta)
    gain = mean(delta)
    verdict = "supported" if gain >= 0.005 and lower > 0 else "not shown"
    print(f"{label}: {sum(row[1] for row in scores)} groups, {sum(row[2] for row in scores)} approaches,"
          f" {len(scores)} dates | baseline {baseline:.6f}, prefix {prefix:.6f}, legacy {legacy:.6f}")
    legacy_lower, legacy_upper = interval([row[3][0] - row[3][2] for row in scores])
    diff_lower, diff_upper = interval([row[3][2] - row[3][1] for row in scores])
    print(f"{label} prefix gain {gain:+.6f} [{lower:+.6f}, {upper:+.6f}], "
          f"legacy gain {baseline - legacy:+.6f} [{legacy_lower:+.6f}, {legacy_upper:+.6f}], "
          f"prefix minus legacy gain {legacy - prefix:+.6f} [{diff_lower:+.6f}, {diff_upper:+.6f}]")
    print(f"{label} verdict: {verdict}")


def check_cutoff():
    row = {"VocalLatency": "5", "VocalNcalls": "2", "VocalYesNo": "1",
           "ApproachLatency": "7", "ApproachYesNo": "1"}
    assert voice(row) == (1, 1)
    row["VocalYesNo"] = "0"
    assert voice(row) == (1, 0)
    row["ApproachLatency"] = "5"
    assert approach(row, False) == (None, "approached_by_cutoff")
    assert voice(row) == (1, 0)
    row["VocalLatency"] = "5.1"
    assert voice(row) == (0, 0)
    row["VocalLatency"] = "NA"
    assert voice(row) is None
    row["VocalNcalls"] = "0"
    assert voice(row) == (0, 0)
    base = [False] * 8
    train = [(base + [cue, cue], cue, {}) for cue in (0, 1, 0, 1)]
    assert predict(train, train, list(range(9))) == predict(train, train, list(range(8)) + [9])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    check_cutoff()
    rows = load(args.input)
    groups, audit = prepare(rows)
    scores = forecast(groups, keep_cases=True)
    eligible = [row for row in audit if row["status"] == "eligible"]
    original = [approach(row, False)[0] for row in rows]
    reasons = Counter(row["status"] for row in audit)
    tracks = len({row["PlaybackTrack"] for row in eligible})
    switched = [row for row in eligible if row["prefix"] != row["legacy"]]
    all_voice_discrepancies = sum(row["VocalYesNo"] == "0" and latency(number(row["VocalLatency"]))
                                  for row in rows)
    all_approach_discrepancies = sum(row["ApproachYesNo"] == "0" and latency(number(row["ApproachLatency"]))
                                     for row in rows)
    print(f"Original call rows {len(rows)}, at risk {sum(y is not None for y in original)}, "
          f"later approaches {sum(y for y in original if y is not None)}")
    print("Audit", ", ".join(f"{key}={value}" for key, value in sorted(reasons.items())))
    print(f"Common tracks {tracks}, unflagged vocal latencies {all_voice_discrepancies}, "
          f"unflagged approach latencies {all_approach_discrepancies}")
    print(f"Prefix switches {len(switched)} (added {sum(row['prefix'] for row in switched)}, "
          f"approaches {sum(row['outcome'] for row in switched)})")
    summarize("Primary", scores)
    for date, n, successes, (base, prefix, legacy) in scores:
        print(f"{date}: n={n} y={successes} baseline={base:.6f} prefix={prefix:.6f} legacy={legacy:.6f}")
    largest = min(groups, key=lambda date: (-len(groups[date]), date))
    print(f"Largest date omitted: {largest}")
    summarize("Omit largest", forecast({day: cases for day, cases in groups.items() if day != largest}))
    summarize("Latency approach", forecast(prepare(rows, use_latency=True)[0]))
    summarize("Omit unflagged voice", forecast(prepare(rows, omit_unflagged_voice=True)[0]))
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=[*audit[0].keys()])
            for key in ("p_base", "p_prefix", "p_legacy"):
                if key not in writer.fieldnames:
                    writer.fieldnames.append(key)
            writer.writeheader()
            writer.writerows(audit)


if __name__ == "__main__":
    main()
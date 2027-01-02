"""Frozen forecast of a tag wearer's next marked search transition."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import UTC, datetime
import gzip
from hashlib import sha256
from itertools import product
import json
from math import exp, fsum, isfinite, log1p, sqrt
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
MINUTES = "experiments/tagged-course/norway/headings.csv.gz"
MARKS = "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
DIGESTS = {
    MINUTES: "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    MARKS: "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
}
GROUPS = tuple(tuple(tags.split()) for tags in (
    "sw05_199a sw05_199b sw05_199c", "sw17_182a sw17_182b",
    "sw17_186a sw17_186b", "sw19_244a sw19_245a",
    "sw19_255b sw19_255c", "sw19_259a sw19_259b",
))
GROUP = {tag: g for g, tags in enumerate(GROUPS) for tag in tags}
M = 60_000
NAMES = ("phase_sound", "generic_exit", "pursuit_specific", "stale_composition")
BUZZ, OTHER, CONTINUE = range(3)


def read(path):
    blob = subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=ROOT)
    if sha256(blob).hexdigest() != DIGESTS[path]:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return csv.DictReader(gzip.decompress(blob).decode("utf-8").splitlines())


def union(marks):
    merged = []
    for (start, end), row in sorted(marks.items(), key=lambda item: (item[0][0], item[1])):
        if merged and start <= merged[-1][1]:
            first, last, locator = merged[-1]
            merged[-1] = first, max(last, end), locator
        else:
            merged.append((start, end, row))
    return merged


def load():
    minutes, marks = defaultdict(dict), defaultdict(dict)
    bad_tag, cutoff = set(), defaultdict(lambda: float("inf"))
    counts = [Counter() for _ in GROUPS]
    for row in read(MINUTES):
        tag = row["tag"]
        if tag not in GROUP:
            continue
        try:
            time = round(datetime.fromisoformat(row["start_utc"]).replace(tzinfo=UTC).timestamp() * 1000)
        except (ValueError, OverflowError, OSError):
            bad_tag.add(tag)
            continue
        try:
            depth = float(row["least_depth_m"])
        except ValueError:
            depth = float("nan")
        if time in minutes[tag]:
            minutes[tag][time] = None
            counts[GROUP[tag]]["duplicate minute"] += 1
        else:
            minutes[tag][time] = depth, row["session"] == "Baseline", row["sonar"]
    for locator, row in enumerate(read(MARKS), 1):
        tag, label = row["ind"], row["label"]
        if tag not in GROUP or label not in ("RC", "BUZZ"):
            continue
        try:
            start = round(float(row["GMTtime"]) * 1000)
        except (ValueError, OverflowError):
            bad_tag.add(tag)
            continue
        try:
            duration = round(float(row["duration"]) * 1000)
        except (ValueError, OverflowError):
            duration = 0
        if duration <= 0:
            cutoff[tag] = min(cutoff[tag], start)
            counts[GROUP[tag]]["invalid duration marker"] += 1
            continue
        key = start, start + duration
        table = marks[tag, label]
        if key in table:
            counts[GROUP[tag]]["duplicate marker"] += 1
        table.setdefault(key, locator)
    return minutes, marks, bad_tag, cutoff, counts


def depth_ok(row):
    return row is not None and isfinite(row[0]) and row[0] >= 100


def make_cases():
    minutes, marks, bad_tag, cutoff, counts = load()
    cases, excluded = [], []
    for tag, group in GROUP.items():
        count = counts[group]
        if tag in bad_tag:
            count["invalid tag"] += 1
            continue
        minute = minutes[tag]
        rc, buzz = (union(marks[tag, label]) for label in ("RC", "BUZZ"))
        starts_rc = [s for s, _, _ in rc]
        starts_buzz = [s for s, _, _ in buzz]
        ends_rc = [e for _, e, _ in rc]
        used = set()
        for start in sorted(minute):
            if minute[start] is None:
                continue
            t, h = start + M, start + 2 * M
            history = [minute.get(t - i * M) for i in range(5, 0, -1)]
            if not all(map(depth_ok, history)):
                count["incomplete deep history"] += 1
                continue
            i = bisect_left(starts_rc, t) - 1
            j = bisect_left(starts_buzz, t) - 1
            if i < 0 or rc[i][0] > t - 15_000 or rc[i][1] < t:
                count["no qualifying ongoing RC"] += 1
                continue
            if j >= 0 and buzz[j][1] > t:
                count["ongoing BUZZ"] += 1
                continue
            if cutoff[tag] < t:
                count["prefix after invalid marker"] += 1
                continue
            s, e, row = rc[i]
            if row in used:
                count["repeated RC opportunity"] += 1
                continue
            used.add(row)
            count["first eligible prefix"] += 1

            z1, z2, z3, z4, z5 = (entry[0] for entry in history)
            recent, older = z5 - z4, z4 - z3
            latest = int(recent * older < 0)
            stale = int((z3 - z2) * (z2 - z1) < 0)
            depth_age = 5
            deepest = max(z1, z2, z3, z4, z5)
            while depth_ok(previous := minute.get(t - (depth_age + 1) * M)):
                depth_age += 1
                deepest = max(deepest, previous[0])
            occupancy = sum(
                min(t, end) - max(t - M, begin)
                for begin, end, _ in rc[bisect_left(ends_rc, t - M):i + 1]
            )
            buzz_recency = min(600.0, (t - buzz[j][1]) / 1000) if j >= 0 else 600.0
            x = (z5, recent, log1p(depth_age), deepest - z5,
                 log1p((t - s) / 1000), occupancy / 1000, log1p(buzz_recency),
                 j + 1 - bisect_left(starts_buzz, t - 5 * M),
                 int(history[-1][1]), int(history[-1][2] == "yes"))
            base = dict(tag=tag, group=group, t=t, rc_row=row, rc_start=s, rc_end=e,
                        latest=latest, stale=stale, step=recent, x=x,
                        quiet=all(baseline and sonar == "no" for _, baseline, sonar in history))

            b = starts_buzz[j + 1] if j + 1 < len(buzz) else float("inf")
            if minute.get(t) is None:
                reason = "missing target minute"
            elif cutoff[tag] < h:
                reason = "target crosses invalid marker"
            elif b < h and b <= e + 1000:
                label, reason = BUZZ, None
            elif e + 1000 < h:
                label, reason = OTHER, None
            elif e < h:
                reason = "incomplete end grace"
            else:
                label, reason = CONTINUE, None
            if reason is not None:
                count[reason] += 1
                excluded.append(dict(base, reason=reason))
                continue
            timing = abs(e - t) > 1000 and abs(e - h) > 1000
            for edge in (t, h):
                near = bisect_left(starts_buzz, edge - 1000)
                timing &= near == len(buzz) or starts_buzz[near] > edge + 1000
            near_end = bisect_left(starts_buzz, max(t, e - 1000))
            timing &= (near_end == len(buzz)
                       or starts_buzz[near_end] >= h or starts_buzz[near_end] > e + 1000)
            cases.append(dict(base, label=label, timing=timing,
                              buzz_start=b if b < h else None,
                              buzz_row=buzz[j + 1][2] if b < h else None))
    return cases, excluded, counts


def sigmoid(value):
    if value >= 0:
        return 1 / (1 + exp(-value))
    z = exp(value)
    return z / (1 + z)


def loss_logit(z, y):
    return max(z, 0) - z * y + log1p(exp(-abs(z)))


def solve(matrix, vector):
    """Solve a positive definite Newton system by Cholesky factorization."""
    n = len(vector)
    lower = [[0.0] * n for _ in vector]
    for j in range(n):
        for k in range(j + 1):
            cross = fsum(lower[j][i] * lower[k][i] for i in range(k))
            lower[j][k] = sqrt(matrix[j][k] - cross) if j == k else (
                (matrix[j][k] - cross) / lower[k][k]
            )
    transformed = [0.0] * n
    for j in range(n):
        transformed[j] = (vector[j] - fsum(lower[j][i] * transformed[i] for i in range(j))) / lower[j][j]
    result = [0.0] * n
    for j in range(n - 1, -1, -1):
        result[j] = (transformed[j] - fsum(lower[i][j] * result[i] for i in range(j + 1, n))) / lower[j][j]
    return result


def predict_fit(train, test, outcome, extra=None):
    group_count = Counter(c["group"] for c in train)
    weights = [len(train) / (len(group_count) * group_count[c["group"]]) for c in train]
    def values(c):
        return c["x"] + (c[extra],) if extra else c["x"]

    raw = [values(c) for c in train]
    columns = []
    for i, values_in_column in enumerate(zip(*raw)):
        if min(values_in_column) == max(values_in_column):
            continue
        mu = fsum(w * x for w, x in zip(weights, values_in_column)) / len(train)
        sd = sqrt(fsum(w * (x - mu) ** 2 for w, x in zip(weights, values_in_column)) / len(train))
        columns.append((i, mu, sd))

    def transform(row):
        return (1.0,) + tuple((row[i] - mu) / sd for i, mu, sd in columns)

    rows = [transform(x) for x in raw]
    ys = [int(outcome(c)) for c in train]
    n = len(rows[0])
    coeff = [0.0] * n

    def cost(beta):
        return fsum(w * loss_logit(fsum(a * b for a, b in zip(row, beta)), y)
                    for row, y, w in zip(rows, ys, weights)) + 0.5 * fsum(x * x for x in beta[1:])

    for _ in range(100):
        gradient = [0.0] + coeff[1:]
        hessian = [[0.0] * n for _ in range(n)]
        for j in range(1, n):
            hessian[j][j] = 1.0
        for row, y, w in zip(rows, ys, weights):
            p = sigmoid(fsum(a * b for a, b in zip(row, coeff)))
            err, var = w * (p - y), w * p * (1 - p)
            for j in range(n):
                gradient[j] += row[j] * err
                for k in range(j + 1):
                    hessian[j][k] += row[j] * row[k] * var
        if max(map(abs, gradient)) < 1e-7:
            break
        step = solve(hessian, gradient)
        alpha = 1.0
        old = cost(coeff)
        while alpha >= 2**-35:
            candidate = [b - alpha * d for b, d in zip(coeff, step)]
            if cost(candidate) <= old + 1e-12:
                coeff = candidate
                break
            alpha /= 2
        else:
            raise ArithmeticError("logistic backtracking failed")
    else:
        raise ArithmeticError("logistic gradient did not converge")

    probabilities = [sigmoid(fsum(a * b for a, b in zip(transform(values(c)), coeff)))
                     for c in test]
    slope = next((coeff[j + 1] for j, (i, _, _) in enumerate(columns)
                  if extra and i == len(train[0]["x"])), 0.0)
    return probabilities, slope


def joint(q, r):
    return q * r, q * (1 - r), 1 - q


def synthetic():
    # Both candidates retain the same exit probability from a common admissible risk set.
    baseline, specific = joint(0.75, 0.25), joint(0.75, 0.75)
    assert sum(baseline[:2]) == sum(specific[:2]) == 0.75
    assert specific[BUZZ] > baseline[BUZZ]
    assert joint(0.75, 0.25) == baseline
    print("synthetic composition and agreement checks passed")


def forecasts(cases):
    predicted, omitted, slopes = [], [], {}
    for group in range(len(GROUPS)):
        test = [c for c in cases if c["group"] == group]
        train = [c for c in cases if c["group"] != group]
        exits = [c for c in train if c["label"] != CONTINUE]
        if not test:
            continue
        if {c["label"] for c in train} != {BUZZ, OTHER, CONTINUE}:
            omitted.extend(dict(c, reason="training class absent") for c in test)
            continue
        try:
            q0, _ = predict_fit(train, test, lambda c: c["label"] != CONTINUE)
            q1, _ = predict_fit(train, test, lambda c: c["label"] != CONTINUE, "latest")
            r0, _ = predict_fit(exits, test, lambda c: c["label"] == BUZZ)
            r1, slopes[group] = predict_fit(exits, test, lambda c: c["label"] == BUZZ, "latest")
            rs, _ = predict_fit(exits, test, lambda c: c["label"] == BUZZ, "stale")
        except ArithmeticError as exc:
            omitted.extend(dict(c, reason=str(exc)) for c in test)
            continue
        for c, a, b, r, s, u in zip(test, q0, q1, r0, r1, rs):
            predicted.append(dict(c, probabilities=(joint(a, r), joint(b, r), joint(b, s), joint(b, u))))
    return predicted, omitted, slopes


def quantile(ordered, p):
    loc = (len(ordered) - 1) * p
    i = int(loc)
    return ordered[i] + (ordered[min(i + 1, len(ordered) - 1)] - ordered[i]) * (loc - i)


def interval(values):
    n = len(values)
    if n == 0:
        return None
    sample = sorted(fsum(values[i] for i in draw) / n for draw in product(range(n), repeat=n))
    return quantile(sample, 0.025), quantile(sample, 0.975)


def components(case):
    return [tuple((p - (j == case["label"])) ** 2 for j, p in enumerate(model))
            for model in case["probabilities"]]


def summarize(cases, slopes, counts):
    by_group = defaultdict(list)
    for c in cases:
        by_group[c["group"]].append(c)
    by_group = dict(sorted(by_group.items()))
    grouped = {}
    for g, rows in by_group.items():
        comp = [components(c) for c in rows]
        grouped[g] = [tuple(fsum(row[m][j] for row in comp) / len(rows) for j in range(3))
                      for m in range(len(NAMES))]
    losses = [[fsum(m) for m in scores] for scores in grouped.values()]
    overall = [fsum(m) / len(losses) for m in zip(*losses)] if losses else []
    gains = [scores[1] - scores[2] for scores in losses]
    ci = interval(gains)
    adequate = sum(len(rows) >= 30 and sum(c["latest"] for c in rows) >= 8
                   for rows in by_group.values())
    across = Counter((c["latest"], c["label"]) for c in cases)
    support = adequate >= 5 and all(across[r, label] >= 10 for r in range(2) for label in (BUZZ, OTHER))
    for g in range(len(GROUPS)):
        rows = by_group.get(g, [])
        labels = Counter(c["label"] for c in rows)
        print(f"group {GROUPS[g][0]} rows={len(rows)} reversal={sum(c['latest'] for c in rows)} "
              f"buzz={labels[BUZZ]} other={labels[OTHER]} continue={labels[CONTINUE]} "
              f"slope={slopes.get(g)} exclusions={dict(sorted(counts[g].items()))}")
    print(f"scored cases={len(cases)} groups={len(by_group)} adequate_groups={adequate}")
    print("exit by reversal", dict(sorted(across.items())))
    print("turned deeper/shallow", sum(c["latest"] and c["step"] > 0 for c in cases),
          sum(c["latest"] and c["step"] < 0 for c in cases))
    print("BUZZ at/before RC end, BUZZ after RC end",
          sum(c["label"] == BUZZ and c["buzz_start"] <= c["rc_end"] for c in cases),
          sum(c["label"] == BUZZ and c["buzz_start"] > c["rc_end"] for c in cases))
    for m, name in enumerate(NAMES):
        values = [row[m] for row in losses]
        comp = [fsum(scores[m][j] for scores in grouped.values()) / len(grouped)
                for j in range(3)] if grouped else []
        print(f"{name} loss={overall[m]:.9f} 95%={interval(values)} components={comp}" if overall else name)
    if ci:
        print(f"primary gain={overall[1]-overall[2]:+.9f} 95%=[{ci[0]:+.9f},{ci[1]:+.9f}]")
    omission = [fsum(gains[:i] + gains[i + 1:]) / (len(gains) - 1)
                for i in range(len(gains))] if len(gains) > 1 else []
    print(f"primary by group={gains}; omit one={omission}")

    def stress(key):
        subset = [[c for c in rows if c[key]] for rows in by_group.values()]
        subset = [rows for rows in subset if rows]
        represented = sum({BUZZ, OTHER} <= {c["label"] for c in rows} for rows in subset)
        changes = []
        for rows in subset:
            differences = []
            for c in rows:
                comp = components(c)
                differences.append(fsum(comp[1]) - fsum(comp[2]))
            changes.append(fsum(differences) / len(differences))
        gain = fsum(changes) / len(changes) if changes else float("nan")
        print(f"{key} rows={sum(map(len, subset))} groups_with_both_exits={represented} gain={gain:+.9f}")
        return gain, represented >= 3

    timing, timing_ok = stress("timing")
    quiet, quiet_ok = stress("quiet")
    if not support:
        verdict = "INCONCLUSIVE_SUPPORT"
    elif not timing_ok or not quiet_ok:
        verdict = "INCONCLUSIVE_GUARD_SUPPORT"
    elif (overall[1] - overall[2] >= 0.002 and ci[0] > 0
          and overall[2] < min(overall[0], overall[3])
          and sum(v > 0 for v in slopes.values()) >= 5
          and min(omission) > 0 and timing > 0 and quiet > 0):
        verdict = "PURSUIT_SPECIFIC_CANDIDATE"
    else:
        verdict = "UNSUPPORTED"
    print(f"verdict={verdict}")
    return dict(losses=overall, primary_interval=ci, group_gains=gains, omission=omission,
                adequate_groups=adequate, verdict=verdict, slopes=slopes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="write private case and exclusion JSON to this path")
    args = parser.parse_args()
    synthetic()
    cases, excluded, counts = make_cases()
    predictions, failed, slopes = forecasts(cases)
    result = summarize(predictions, slopes, counts)
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="\n") as output:
            json.dump(dict(cases=predictions, excluded=excluded + failed, counts=counts, **result),
                      output, indent=2, allow_nan=False)
            output.write("\n")


if __name__ == "__main__":
    main()

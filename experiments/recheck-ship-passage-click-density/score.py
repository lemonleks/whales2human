"""Score the frozen T-2706 passage-density comparison from the pinned Git export."""

import argparse
import csv
from datetime import datetime, date
from decimal import Decimal
import hashlib
import io
import math
import random
import subprocess
from collections import Counter, defaultdict

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FILE = "experiments/ship-passes/results/quiet.csv"
SHA = "321dd597931a8d8b8ba85d38cd73318f106a9e1c1f7c696ddb45ce31d9022fb4"
WINDOWS = ("-45 to -15", "-15 to +15", "+15 to +45", "+45 to +105")
FIELDS = ("pieces_observed", "pieces_expected", "clicks_observed", "clicks_expected")
RECORDINGS = {"N-2015", "S-2015", "W-2015", "S-2016"}
HEADER = ("recording", "closest_approach", "minutes", *FIELDS)
EPOCH = date(1970, 1, 1)
SCALE = 10_000
DRAWS = 10_000
METRICS = ("occupancy obs", "occupancy exp", "clicks obs", "clicks exp", "excess",
           "occupancy ratio", "click ratio", "density obs", "density exp", "g")


def read_input():
    body = subprocess.check_output(["git", "show", f"{PIN}:{FILE}"])
    if hashlib.sha256(body).hexdigest() != SHA:
        raise ValueError("input SHA-256 mismatch")
    reader = csv.reader(io.StringIO(body.decode("utf-8"), newline=""), strict=True)
    if tuple(next(reader)) != HEADER:
        raise ValueError("unexpected input header")
    grouped = defaultdict(dict)
    weeks = {}
    for line, row in enumerate(reader, 2):
        recording, clock, window, *fields = row
        moment = datetime.strptime(clock, "%Y-%m-%dT%H:%M")
        if (recording not in RECORDINGS or window not in WINDOWS or
                moment.strftime("%Y-%m-%dT%H:%M") != clock or moment.minute % 5 or
                len(fields) != len(FIELDS)):
            raise ValueError(f"invalid passage, time, or fields on line {line}")
        values = tuple(Decimal(field) * SCALE for field in fields)
        if (any(not value.is_finite() or value < 0 or value != int(value)
                for value in values) or max(values[:2]) > SCALE):
            raise ValueError(f"invalid outcome on line {line}")
        key = recording, clock
        if window in grouped[key]:
            raise ValueError(f"duplicate passage window on line {line}")
        grouped[key][window] = tuple(map(int, values))
        weeks[key] = (moment.date() - EPOCH).days // 7
    return grouped, weeks


def summarize(grouped, keys):
    summary = []
    for window in WINDOWS:
        rows = [grouped[key][window] for key in keys if window in grouped[key]]
        summary.append((len(rows), *(sum(row[index] for row in rows)
                                    for index in range(len(FIELDS)))))
    return summary


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def metrics(row):
    n, observed, expected, clicks, expected_clicks = row
    g = (math.log(clicks) - math.log(expected_clicks) - math.log(observed) +
         math.log(expected)) if min(row[1:]) > 0 else None
    return (*[ratio(value, n * SCALE) for value in row[1:]],
            ratio(observed - expected, n * SCALE), ratio(observed, expected),
            ratio(clicks, expected_clicks), ratio(clicks, observed),
            ratio(expected_clicks, expected), g)


def contrast(values):
    pre, center, post = (row[-1] for row in values[:3])
    return None if None in (pre, center, post) else center - (pre + post) / 2


def interval(values):
    defined = sorted(value for value in values if value is not None)
    if not defined:
        return None

    def percentile(probability):
        index = (len(defined) - 1) * probability
        lower = math.floor(index)
        return defined[lower] + (index - lower) * (defined[math.ceil(index)] - defined[lower])

    return percentile(0.025), percentile(0.975)


def bootstrap(grouped, by_week):
    blocks = [summarize(grouped, keys) for _, keys in sorted(by_week.items())]
    results = []
    rng = random.Random(270659)
    for _ in range(DRAWS):
        picked = [blocks[rng.randrange(len(blocks))] for _ in blocks]
        summed = [tuple(map(sum, zip(*rows))) for rows in zip(*picked)]
        results.append([metrics(row) for row in summed])
    return results


def rounding_bounds(grouped, keys):
    # Integer bounds in half units of the final printed decimal.
    rows = [[grouped[key][window] for key in keys] for window in WINDOWS[:3]]
    bounds = []
    for window in rows:
        lower = tuple(sum(max(0, 2 * row[i] - 1) for row in window) for i in range(4))
        upper = tuple(sum(min(2 * SCALE, 2 * row[i] + 1) if i < 2 else
                          2 * row[i] + 1 for row in window) for i in range(4))
        bounds.append((lower, upper))

    mid_lower, mid_upper = bounds[1]
    occupancy = ((mid_lower[0] - mid_upper[1]) / (2 * SCALE * len(keys)),
                 (mid_upper[0] - mid_lower[1]) / (2 * SCALE * len(keys)))

    def log_endpoint(direction):
        terms = []
        for (lower, upper), weight in zip(bounds, (-0.5, 1.0, -0.5)):
            for low, high, sign in zip(lower, upper, (-1, 1, 1, -1)):
                coefficient = weight * sign
                value = high if coefficient * direction > 0 else low
                if value == 0:
                    return None
                terms.append(coefficient * math.log(value))
        return math.fsum(terms)

    return occupancy, (log_endpoint(-1), log_endpoint(1))


def show(value):
    if value is None:
        return "undefined"
    return f"{value:+.6f}"


def show_bounds(bounds):
    return "undefined" if bounds is None else " to ".join(map(show, bounds))


def influence(grouped, by_week, keys):
    exclusions = {}
    for site in ("N", "S", "W"):
        exclusions[f"site {site}"] = {key for key in keys if key[0][0] == site}
    busiest = max(map(len, by_week.values()))
    for week, members in sorted(by_week.items()):
        if len(members) == busiest:
            exclusions[f"week {week}"] = set(members)
    for label, excluded in exclusions.items():
        retained = [key for key in keys if key not in excluded]
        values = [metrics(row) for row in summarize(grouped, retained)]
        yield label, len(retained), values[1][4], contrast(values)


def synthetic_checks():
    ordinary = metrics((1, 4000, 2000, 40000, 20000))
    diluted = metrics((1, 4000, 2000, 24000, 20000))
    assert math.isclose(contrast([ordinary] * 3), 0, abs_tol=1e-12)
    assert math.isclose(contrast([ordinary, diluted, ordinary]), math.log(0.6))
    synthetic = {"zero": {window: (0, 0, 0, 0) for window in WINDOWS},
                 "positive": {window: (4000, 2000, 40000, 20000) for window in WINDOWS}}
    pooled = [metrics(row) for row in summarize(synthetic, ["zero", "positive"])]
    assert math.isclose(contrast(pooled), 0, abs_tol=1e-12)
    assert contrast([metrics((1, 0, 0, 0, 0))] * 3) is None
    print("SYNTHETIC ordinary=0 diluted=ln(0.6) retained row zeros=0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", help="Optional private TSV with source row locators and case weights")
    args = parser.parse_args()
    synthetic_checks()
    grouped, weeks = read_input()
    keys = []
    for key, windows in sorted(grouped.items()):
        missing = [window for window in WINDOWS[:3] if window not in windows]
        if missing:
            print("PRIMARY OMISSION", *key, ";".join(missing))
            continue
        keys.append(key)
        if WINDOWS[3] not in windows:
            print("LATER OMISSION", *key)
    by_week = defaultdict(list)
    for key in keys:
        by_week[weeks[key]].append(key)
    counts = Counter(key[0] for key in keys)
    print(f"COHORT passages={len(keys)} weeks={len(by_week)} later="
          f"{sum(WINDOWS[3] in grouped[key] for key in keys)} exclusions={len(grouped) - len(keys)}")
    print("RECORDINGS", " ".join(f"{name}={n}" for name, n in sorted(counts.items())))
    print("WEEKS", " ".join(f"{week}={len(members)}" for week, members in sorted(by_week.items())))
    if not keys:
        print("VERDICT unresolved: no complete primary passages")
        return

    if args.cases:
        with open(args.cases, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow((*HEADER, "week", "primary_case_weight"))
            for key, windows in sorted(grouped.items()):
                for window in WINDOWS:
                    if window in windows:
                        values = [str(Decimal(value) / SCALE) for value in windows[window]]
                        writer.writerow((*key, window, *values, weeks[key], int(key in keys)))

    totals = summarize(grouped, keys)
    values = [metrics(row) for row in totals]
    draws = bootstrap(grouped, by_week)
    for index, (window, row, window_values) in enumerate(zip(WINDOWS, totals, values)):
        print(f"WINDOW {window} n={row[0]} sums/10000={' '.join(map(str, row[1:]))}")
        for metric_index, (name, value) in enumerate(zip(METRICS, window_values)):
            component = [draw[index][metric_index] for draw in draws]
            print(f"  {name} {show(value)} [{show_bounds(interval(component))}] "
                  f"undefined={component.count(None)}")

    density = contrast(values)
    density_draws = [contrast(draw) for draw in draws]
    density_interval = interval(density_draws)
    occupancy = values[1][4]
    occupancy_interval = interval([draw[1][4] for draw in draws])
    undefined = density_draws.count(None)
    print(f"PRIMARY center occupancy excess={show(occupancy)} [{show_bounds(occupancy_interval)}]")
    print(f"PRIMARY log density contrast={show(density)} [{show_bounds(density_interval)}] "
          f"undefined={undefined}/{DRAWS}")
    if density is not None:
        percent = math.expm1(density) * 100
        print(f"PRIMARY relative density change={percent:+.4f}%")
    occupancy_round, density_round = rounding_bounds(grouped, keys)
    print(f"ROUNDING occupancy [{show_bounds(occupancy_round)}] density [{show_bounds(density_round)}]")

    reasons = []
    if len(by_week) < 10 or undefined > 100 or density is None:
        reasons.append("insufficient defined week support")
    if occupancy_interval is None or occupancy_interval[0] <= 0:
        reasons.append("central occupancy interval not strictly positive")
    if density_interval is None or density_interval[1] >= 0:
        reasons.append("density interval not strictly negative")
    if occupancy_round[0] <= 0 or density_round[1] is None or density_round[1] >= 0:
        reasons.append("rounding guard")
    for label, n, a, g in influence(grouped, by_week, keys):
        directions_hold = a is not None and a > 0 and g is not None and g < 0
        print(f"OMIT {label} n={n} occupancy={show(a)} density={show(g)} "
              f"directions={'hold' if directions_hold else 'fail'}")
        if not directions_hold:
            reasons.append(f"omitting {label}")
    if reasons:
        print("VERDICT ordinary detected-density rival not rejected: " + "; ".join(reasons))
    else:
        print("VERDICT ordinary detected-density rival rejected on archived passages")


if __name__ == "__main__":
    main()

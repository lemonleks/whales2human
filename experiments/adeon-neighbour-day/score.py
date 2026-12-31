"""Replay the frozen or UTC day-close ADEON forecast on public Git blobs."""
import argparse
import csv
import gzip
import math
import os
import random
import statistics
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from io import StringIO

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"

import numpy as np

PIN = "4033bfba6c847cfc287581e8d2bbcbb09cbef33b"
TREE = "bcecc772f1f6881e437358c0bdd88a91baea68bf"
PAIRS = (
    (("CHB2018-507", "SAV2018-509"), date(2018, 11, 9), date(2019, 10, 25)),
    (("CHB2019-706", "SAV2019-679"), date(2019, 11, 1), date(2020, 11, 28)),
)
EPOCH = date(1970, 1, 1)


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data)


def table(folder, station):
    path = f"{PIN}:experiments/whale-minutes/{folder}/{station}.csv.gz"
    oid = git("rev-parse", path)
    packed = git("cat-file", "blob", oid.decode().strip())
    if git("hash-object", "--stdin", data=packed) != oid:
        raise ValueError(f"Blob hash mismatch: {path}")
    return csv.DictReader(StringIO(gzip.decompress(packed).decode("utf-8")))


def summaries(station, completed_only=False):
    hours = set()
    effort = Counter()
    for row in table("hours", station):
        if int(row["recordings"]) > 0:
            stamp = datetime.strptime(row["hour"], "%Y%m%dT%H")
            if stamp in hours:
                raise ValueError(f"Duplicate effort hour: {station} {stamp}")
            hours.add(stamp)
            effort[stamp.date()] += 1
    noise = defaultdict(list)
    acceptable = {}
    for row in table("recordings", station):
        stamp = datetime.strptime(row["recording"], "%Y%m%dT%H%M%SZ")
        if stamp.replace(minute=0, second=0) not in hours:
            continue
        if completed_only:
            midnight = stamp.replace(hour=0, minute=0, second=0) + timedelta(days=1)
            seconds = int(row["seconds"] or 0)
            if seconds <= 0 or stamp + timedelta(seconds=seconds) > midnight:
                continue
        if row["noise"]:
            noise[stamp.date()].append(float(row["noise"]))
            if float(row["noise"]) <= -40 and row["fit"] and float(row["fit"]) >= 70:
                acceptable[row["recording"]] = stamp.date()
    positive, pulsed = set(), set()
    for row in table("whales", station):
        day = acceptable.get(row["recording"])
        if day is None or not all(row[field] for field in ("steady", "uneven", "interval")):
            continue
        if int(row["steady"]) >= 60 and 0.5 <= float(row["uneven"]) < 10 and 0.35 <= float(row["interval"]) < 1.4:
            positive.add(day)
            if row["pulses"] and float(row["pulses"]) > 0:
                pulsed.add(day)
    return effort, {day: statistics.median(levels) for day, levels in noise.items()}, positive, pulsed


def rows(sites, strict):
    minimum = 22 if strict else 20
    signal = {key: summary[3 if strict else 2] for key, summary in sites.items()}
    panel = []
    for stations, first, last in PAIRS:
        for elapsed in range(8, (last - first).days + 1):
            target = first + timedelta(days=elapsed)
            day1, day2, day8 = (target - timedelta(days=k) for k in (1, 2, 8))
            if any(sites[site][0][day] < minimum for site in stations for day in (target, day1, day2, day8)):
                continue
            angle = 2 * math.pi * (target - EPOCH).days / 365.2425
            for side, station in enumerate(stations):
                neighbor = stations[1 - side]
                features = [1, side, math.sin(angle), math.cos(angle),
                            day1 in signal[station], day2 in signal[station]]
                for site in (station, neighbor):
                    effort, levels, _, _ = sites[site]
                    level = levels.get(day1)
                    scaled = 0 if level is None else (min(-40, max(-110, level)) + 70) / 20
                    features.extend((effort[day1] / 24, scaled, level is None))
                features.extend((day1 in signal[neighbor], day8 in signal[neighbor]))
                panel.append((target, station, target in signal[station], features))
    return panel


def logistic(x):
    return 1 / (1 + np.exp(-x))


def fit(train_x, train_y, test_x):
    coef = np.zeros(train_x.shape[1])
    transposed = np.ascontiguousarray(train_x.T / len(train_y))
    for _ in range(2000):
        gradient = transposed @ (logistic(train_x @ coef) - train_y)
        gradient[1:] += 0.01 * coef[1:]
        coef -= 0.1 * gradient
    return logistic(test_x @ coef)


def forecasts(panel):
    days, stations, outcomes, features = zip(*panel)
    x, y = np.array(features, dtype=float), np.array(outcomes, dtype=float)
    days = np.array([(day - EPOCH).days for day in days])
    groups = days // 28
    result = []
    base = list(range(x.shape[1] - 2))
    for block in np.unique(groups):
        train = days <= block * 28 - 8
        if len(np.unique(days[train])) < 56:
            continue
        test = np.flatnonzero(groups == block)
        probs = []
        for columns in (base, base + [base[-1] + 1], base + [base[-1] + 2]):
            probs.append(fit(x[train][:, columns], y[train], x[test][:, columns]))
        result.extend((block, EPOCH + timedelta(days=int(days[i])), stations[i], int(y[i]), tuple(p))
                      for i, p in zip(test, zip(*probs)))
    return result


def measure(forecast):
    blocks = defaultdict(list)
    counts = Counter()
    for block, _, station, y, probabilities in forecast:
        blocks[block].append(tuple((probability - y) ** 2 for probability in probabilities))
        counts[station[:3], y] += 1
    if not forecast:
        return dict(loss=[None] * 3, support=False, blocks=0, n=0, counts={})
    totals = np.array([np.sum(values, axis=0) for values in blocks.values()])
    sizes = np.array([len(values) for values in blocks.values()])
    losses = totals.sum(axis=0) / sizes.sum()
    contrasts = totals[:, [0, 2]] - totals[:, 1, None]
    rng = random.Random(2986)
    draws = np.array([[rng.randrange(len(sizes)) for _ in sizes] for _ in range(4000)])
    gains = 1 - losses[1] / losses[[0, 2]]
    ci = np.percentile(contrasts[draws].sum(axis=1) / sizes[draws].sum(axis=1)[:, None],
                       (2.5, 97.5), axis=0).T
    dropped = [(contrasts.sum(axis=0) - value) / (sizes.sum() - size)
               for value, size in zip(contrasts, sizes) if size < len(forecast)]
    return dict(loss=losses.tolist(), gain=gains.tolist(), ci=ci.tolist(),
                loo=[np.min(dropped, axis=0).tolist(), np.max(dropped, axis=0).tolist()] if dropped else [],
                support=len(blocks) >= 8 and all(counts[site, y] >= 20 for site in ("CHB", "SAV") for y in (0, 1)),
                blocks=len(blocks), n=len(forecast),
                counts={site: [counts[site, y] for y in (0, 1)] for site in ("CHB", "SAV")},
                years={str(year): sum(day.year == year for _, day, *_ in forecast) for year in (2018, 2019, 2020)})


def run(completed_only=False):
    if git("rev-parse", f"{PIN}:experiments/whale-minutes").decode().strip() != TREE:
        raise ValueError("Unexpected input tree")
    sites = {site: summaries(site, completed_only) for stations, _, _ in PAIRS for site in stations}
    panels = [rows(sites, strict) for strict in (False, True)]
    predictions = [forecasts(panel) if panel else [] for panel in panels]
    primary, stricter = [measure(items) for items in predictions]
    if not primary["support"] or not stricter["support"]:
        verdict = "INCONCLUSIVE"
    elif (min(primary["gain"]) >= 0.02 and min(x[0] for x in primary["ci"]) > 0
          and min(stricter["gain"]) > 0):
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    return panels, predictions, [primary, stricter], verdict


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--completed-only", action="store_true", help="use recordings complete by their UTC day close")
    _, _, results, verdict = run(parser.parse_args().completed_only)
    print(json.dumps(dict(zip(("primary", "strict"), results), verdict=verdict), indent=2))

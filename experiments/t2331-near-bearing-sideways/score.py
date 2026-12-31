"""Retrospective comparison of two companion histories on matched issues."""
import argparse
import csv
import gzip
import hashlib
import math
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from random import Random
from statistics import mean, quantiles

ROOT = Path(__file__).resolve().parents[2]
BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
SEASONS = {
    "2017-2018": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
    "2018-2019": "68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c",
    "2019-2020": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be",
}
FIT = "2018-2019"
MODELS = ("own", "older", "recent")
STRATA = ("near", "wide")


def source(season):
    path = f"experiments/forecast/{season}.csv.gz"
    file = ROOT / path
    raw = file.read_bytes() if file.is_file() else subprocess.check_output(
        ["git", "show", f"{BASE}:{path}"], cwd=ROOT
    )
    if hashlib.sha256(raw).hexdigest() != SEASONS[season]:
        raise ValueError(f"input checksum mismatch: {season}")
    return csv.DictReader(gzip.decompress(raw).decode("utf-8").splitlines())


def stamp(recording):
    parts = re.findall(r"\.(\d{8}T\d{6})Z?(?=\.|$)", recording)
    if len(parts) != 1:
        raise ValueError(f"cannot identify UTC date: {recording}")
    return datetime.strptime(parts[0], "%Y%m%dT%H%M%S")


def number(text):
    return float(text) if text else math.nan


def tables(season):
    tracks = defaultdict(lambda: defaultdict(dict))
    for row in source(season):
        rec, whale, minute = row["recording"], int(row["whale"]), int(row["minute"])
        track = tracks[rec][whale]
        if minute in track:
            raise ValueError(f"duplicate input key: {rec}/{whale}/{minute}")
        track[minute] = tuple(number(row[k]) for k in ("side", "bearing", "range"))
    return tracks


def pair(track, minute, column):
    return tuple(track.get(k, (math.nan,) * 3)[column] for k in (minute, minute + 1))


def turn(angle, half_circle):
    return (angle + half_circle) % (2 * half_circle) - half_circle


def bearing(track, minute):
    # Twice-centidegree units allow exact selection at the boundaries.
    a, b = pair(track, minute, 1)
    if not all(map(math.isfinite, (a, b))):
        return None
    first, second = round(a * 100), round(b * 100)
    gap = turn(second - first, 18000)
    return None if abs(gap) == 18000 else 2 * first + gap


def near_enough(track, m):
    ranges = pair(track, m - 2, 2)
    return all(map(math.isfinite, ranges)) and mean(ranges) <= 3500


def selections(tables, excluded):
    rows = {band: {} for band in STRATA}
    skip = Counter()
    for rec, tracks in sorted(tables.items()):
        start = stamp(rec)
        date = start.date().isoformat()
        if start.hour == 23 and start.minute >= 30 or date in excluded:
            skip["recording_start_excluded"] += 1
            continue
        for m in range(5, 28):
            directions = {k: bearing(t, m - 2) for k, t in tracks.items()}
            usable = {k for k, t in tracks.items() if directions[k] is not None and near_enough(t, m)}
            for i, target in tracks.items():
                before, after = pair(target, m - 3, 0), pair(target, m + 1, 0)
                if not all(map(math.isfinite, before + after)):
                    skip["missing_target_speed"] += 1
                    continue
                if i not in usable:
                    skip["missing_target_bearing_or_range"] += 1
                    continue
                options = defaultdict(list)
                for j in usable - {i}:
                    recent = pair(tracks[j], m - 3, 0)
                    older = pair(tracks[j], m - 5, 0)
                    old_bearing = bearing(tracks[j], m - 5)
                    if old_bearing is None or not all(map(math.isfinite, recent + older)):
                        skip["missing_candidate_history"] += 1
                        continue
                    gap = turn(directions[j] - directions[i], 36000)
                    distance = abs(gap)
                    if distance < 1000:
                        skip["candidate_under_5_degrees"] += 1
                        continue
                    band = "near" if distance < 3000 else "wide"
                    old_gap = turn(old_bearing - directions[i], 36000)
                    old_x = mean(older) * math.cos(math.radians(old_gap / 200))
                    now_x = mean(recent) * math.cos(math.radians(gap / 200))
                    options[band].append((distance, j, old_x, now_x))
                for band in STRATA:
                    if not options[band]:
                        skip[f"no_{band}_candidate"] += 1
                        continue
                    _, j, old_x, now_x = min(options[band])
                    rows[band][rec, i, m] = (date, j, *before, old_x, now_x, mean(after))
    return rows, skip


def load():
    tables_by_season = {season: tables(season) for season in SEASONS}
    fit_dates = {stamp(rec).date().isoformat() for rec in tables_by_season[FIT]}
    merged = {name: {band: {} for band in STRATA} for name in ("fit", "evaluation")}
    for season, table in tables_by_season.items():
        fit = season == FIT
        partition = merged["fit" if fit else "evaluation"]
        rows, skip = selections(table, set() if fit else fit_dates)
        print(season, "eligible", *(len(rows[b]) for b in STRATA), "exclusions", dict(sorted(skip.items())))
        for band in STRATA:
            if partition[band].keys() & rows[band].keys():
                raise ValueError("duplicate eligible recording/track/minute across seasons")
            partition[band].update(rows[band])
    return merged


def design(row, model):
    _, _, own_a, own_b, older, recent, _ = row
    history = (own_a, own_b)
    return history + {"own": (), "older": (older,), "recent": (recent,)}[model]


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def fit(rows, model):
    if not rows:
        return None
    cells = list(rows.values())
    count = Counter(row[0] for row in cells)
    weights = [1 / math.sqrt(count[row[0]]) for row in cells]
    outputs = [row[-1] * w for row, w in zip(cells, weights)]
    columns = list(zip(*(design(row, model) for row in cells)))
    # Modified Gram-Schmidt, followed by back substitution.
    q = []
    r = []
    for col in columns:
        vector = [x * w for x, w in zip(col, weights)]
        norm = math.sqrt(dot(vector, vector))
        coeffs = []
        for axis in q:
            coefficient = dot(vector, axis)
            coeffs.append(coefficient)
            vector = [v - coefficient * u for v, u in zip(vector, axis)]
        length = math.sqrt(dot(vector, vector))
        if length <= 1e-12 * max(1.0, norm):
            return None
        q.append([x / length for x in vector])
        r.append([*coeffs, length])
    beta = [0.0] * len(q)
    for i in reversed(range(len(q))):
        beta[i] = (dot(q[i], outputs) - sum(r[j][i] * beta[j] for j in range(i + 1, len(q)))) / r[i][i]
    return beta


def losses(rows, betas):
    return {key: tuple((row[-1] - dot(design(row, m), b)) ** 2 for m, b in zip(MODELS, betas))
            for key, row in rows.items()}


def by_date(rows, errors):
    grouped = defaultdict(list)
    for key, values in errors.items():
        grouped[rows[key][0]].append(values)
    return {date: (len(group), tuple(map(mean, zip(*group)))) for date, group in sorted(grouped.items())}


def reduction(errors):
    own, older, recent = map(mean, zip(*errors))
    return tuple(100 * (1 - recent / x) if x else math.nan for x in (own, older))


def summarize(fitting, evaluation, band, cases=None):
    dates = {partition: len({row[0] for row in rows.values()})
             for partition, rows in (("fit", fitting), ("evaluation", evaluation))}
    print(f"{band}: fit={len(fitting)}/{dates['fit']} dates evaluation={len(evaluation)}/{dates['evaluation']} dates")
    betas = [fit(fitting, model) for model in MODELS]
    if not evaluation or any(b is None for b in betas):
        print("unscored: no evaluation rows or incomplete fit")
        return None
    errors = losses(evaluation, betas)
    grouped = by_date(evaluation, errors)
    per_date = [values for _, values in grouped.values()]
    overall = tuple(map(mean, zip(*per_date)))
    gain = reduction(per_date)
    rng = Random(46)
    bootstrap = [reduction(rng.choices(per_date, k=len(per_date))) for _ in range(4000)]
    bounds = [tuple(quantiles(v, n=40, method="inclusive")[i] for i in (0, 38)) for v in zip(*bootstrap)]
    omissions = [reduction(per_date[:i] + per_date[i+1:]) for i in range(len(per_date))] if len(per_date) > 1 else []
    supported = min(len(fitting), len(evaluation)) >= 100 and min(dates.values()) >= 10
    passes = supported and all(g >= 1 and ci[0] > 0 for g, ci in zip(gain, bounds)) and all(min(x) > 0 for x in omissions)
    verdict = "advantage" if passes else "failed comparison" if supported else "insufficient coverage"
    print("MSE own/older/recent", *(f"{x:.6f}" for x in overall))
    print("gain vs own/older", *(f"{g:+.3f}% [{a:+.3f}, {b:+.3f}]" for g, (a, b) in zip(gain, bounds)))
    if omissions:
        print("omission ranges", *(f"[{min(x):+.3f}, {max(x):+.3f}]" for x in zip(*omissions)))
    largest = min(grouped, key=lambda d: (-grouped[d][0], d))
    print("largest", largest, grouped[largest][0])
    print("recent loses vs own/older", *(sum(e[2] > e[i] for e in errors.values()) for i in (0, 1)), "of", len(errors))
    for date, (n, values) in grouped.items():
        print(date, n, *(f"{x:.6f}" for x in values))
    print(f"{band}: {verdict}")
    if cases is not None:
        for key, values in sorted(errors.items()):
            cases.writerow((band, *key, evaluation[key][1], *values))
    return betas, grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="optional private loss table")
    args = parser.parse_args()
    rows = load()
    if args.cases:
        with args.cases.open("w", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp)
            writer.writerow(("band", "recording", "target", "minute", "candidate", "own_loss", "older_loss", "recent_loss"))
            for band in STRATA:
                summarize(rows["fit"][band], rows["evaluation"][band], band, writer)
    else:
        for band in STRATA:
            summarize(rows["fit"][band], rows["evaluation"][band], band)


if __name__ == "__main__":
    main()

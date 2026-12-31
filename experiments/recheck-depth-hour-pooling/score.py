"""Compare single-donor and pooled depth forecasts on the frozen T-4486 cohort."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
import io
import json
from math import fsum, isclose
from pathlib import Path
from random import Random
from statistics import mean, median
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
HASHES = {
    "2017-2018": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
    "2018-2019": "68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c",
    "2019-2020": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be",
}
FIT = "2018-2019"
MINUTE = timedelta(minutes=1)


def load(season):
    relative = f"experiments/forecast/{season}.csv.gz"
    path = ROOT / relative
    data = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "show", f"{PIN}:{relative}"], cwd=ROOT
    )
    if sha256(data).hexdigest() != HASHES[season]:
        raise ValueError(f"Input hash mismatch: {relative}")
    return list(csv.DictReader(io.StringIO(gzip.decompress(data).decode())))


def solve(matrix, rhs):
    rows = [list(row) + [value] for row, value in zip(matrix, rhs)]
    for column in range(len(rows)):
        pivot = max(range(column, len(rows)), key=lambda i: abs(rows[i][column]))
        rows[column], rows[pivot] = rows[pivot], rows[column]
        factor = rows[column][column]
        rows[column] = [value / factor for value in rows[column]]
        for i in range(len(rows)):
            if i != column:
                factor = rows[i][column]
                rows[i] = [a - factor * b for a, b in zip(rows[i], rows[column])]
    return tuple(row[-1] for row in rows)


def curves(rows):
    out = {}
    for site in ("ble", "sav", "wil"):
        pairs = [(float(r["range"]) / 1000, float(r["depth"]))
                 for r in rows if r["site"] == site and r["depth"]]
        powers = [fsum(x ** n for x, _ in pairs) for n in range(5)]
        out[site] = solve([powers[i:i + 3] for i in range(3)],
                          [fsum(x ** i * y for x, y in pairs) for i in range(3)])
    return out


def bearing(values):
    ordered = sorted(values)
    if ordered[-1] - ordered[0] > 180:
        gaps = [b - a for a, b in zip(ordered, ordered[1:])]
        gaps.append(ordered[0] + 360 - ordered[-1])
        cut = gaps.index(max(gaps))
        if cut < len(ordered) - 1:
            ordered = ordered[cut + 1:] + [x + 360 for x in ordered[:cut + 1]]
    return median(ordered)


def separated(a, b):
    return abs((a - b + 180) % 360 - 180) >= 15


@dataclass
class Track:
    recording: str
    whale: str
    site: str
    start: datetime
    depth: dict = field(default_factory=dict)
    angles: dict = field(default_factory=dict)
    usual: float = 0
    baseline_end: datetime = None

    @property
    def end(self):
        return self.start + (max(self.depth) + 1) * MINUTE

    @property
    def key(self):
        return f"{self.recording}/{self.whale}"

    def value(self, start, stop):
        values = [self.depth[m] for m in range(start, stop) if m in self.depth]
        return mean(values) - self.usual if values else None

    def direction(self, start, stop):
        values = [self.angles[m] for m in range(start, stop) if m in self.angles]
        return bearing(values) if values else None


@dataclass
class Case:
    key: tuple
    recording: tuple
    day: str
    group_days: set
    y: float
    values: tuple
    donors: tuple
    cutoff: tuple


def read_tracks(rows, correction):
    places = defaultdict(dict)
    for row in rows:
        minute = int(row["minute"])
        if not 0 <= minute < 30 or not row["depth"]:
            continue
        recording, whale, site = (row[k] for k in ("recording", "whale", "site"))
        recorder, stamp = recording.split(".")[:2]
        tracks = places[site, recorder]
        key = recording, whale
        if key not in tracks:
            tracks[key] = Track(recording, whale, site, datetime.strptime(stamp[:15], "%Y%m%dT%H%M%S"))
        track = tracks[key]
        depth = float(row["depth"])
        if site in correction:
            x = float(row["range"]) / 1000
            a, b, c = correction[site]
            depth -= a + b * x + c * x * x
        track.depth[minute] = depth
        track.angles[minute] = float(row["bearing"])
    return places


def cases(season, rows, correction):
    output, misses = [], []
    counts = Counter()
    for place, by_key in read_tracks(rows, correction).items():
        tracks = list(by_key.values())
        absolute = [mean(track.depth.values()) for track in tracks]
        usable = []
        for track in tracks:
            previous = [i for i, other in enumerate(tracks)
                        if timedelta(0) < track.start - other.start <= timedelta(hours=720)]
            if len(previous) < 5:
                counts["tracks without baseline"] += 1
                continue
            track.usual = mean(absolute[i] for i in previous)
            track.baseline_end = max(tracks[i].end for i in previous)
            usable.append(track)
        angles = {track.key: bearing(track.angles.values()) for track in usable}
        for focal in usable:
            others = [track for track in usable
                      if track.key != focal.key and separated(angles[track.key], angles[focal.key])]
            all_here = [track for track in usable
                        if track.recording == focal.recording and track.key != focal.key]
            same = [track for track in others if track.recording == focal.recording]
            hour = [track for track in others
                    if 1200 <= (focal.start - track.start).total_seconds() <= 5400]
            for minute in range(30):
                if focal.value(minute - 2, minute) is None:
                    continue
                key = season, focal.recording, focal.whale, minute
                donors = [(track, track.value(minute - 2, minute)) for track in same]
                donors = [(track, value) for track, value in donors if value is not None]
                if not donors or not hour:
                    reason = "without either source" if not donors and not hour else (
                        "without companion" if not donors else "without hour"
                    )
                    counts[reason] += 1
                    misses.append((key, reason))
                    continue
                target = focal.value(minute + 1, minute + 3)
                if target is None:
                    counts["missing outcome"] += 1
                    misses.append((key, "missing outcome"))
                    continue
                issue = focal.start + minute * MINUTE
                local_angle = focal.direction(minute - 2, minute)
                local = set()
                for track in all_here:
                    angle = track.direction(minute - 2, minute)
                    if angle is not None and separated(angle, local_angle):
                        local.add(track.key)
                companion_ids = tuple(sorted(track.key for track, _ in donors))
                hour_ids = tuple(sorted(track.key for track in hour))
                dates = {focal.start.date()}
                for index in range(minute + 1, minute + 3):
                    if index in focal.depth:
                        dates.update((focal.start + m * MINUTE).date() for m in (index, index + 1))
                for track in hour:
                    dates.add(track.start.date())
                    dates.update((track.start + m * MINUTE).date()
                                 for index in track.depth for m in (index, index + 1))
                cutoff = (any(track.end > issue for track in hour),
                          focal.baseline_end > issue, local != set(companion_ids))
                output.append(Case(key, (season, place, focal.recording),
                                   focal.start.date().isoformat(),
                                   {d.isoformat() for d in dates}, target,
                                   (tuple(value for _, value in donors),
                                    tuple(track.value(0, 30) for track in hour)),
                                   (companion_ids, hour_ids), cutoff))
    return output, misses, counts


def weights(rows):
    counts = Counter(case.recording for case in rows)
    return [1 / counts[case.recording] for case in rows]


def coefficients(rows):
    weights_ = weights(rows)
    results = []
    for pooled in (False, True):
        slopes = []
        for arm in range(2):
            top = fsum(w * row.y * mean(row.values[arm]) for w, row in zip(weights_, rows))
            denominator = fsum(
                w * (mean(x) ** 2 if pooled else mean([value ** 2 for value in x]))
                for w, row in zip(weights_, rows) for x in (row.values[arm],)
            )
            slopes.append(top / denominator)
        results.append(slopes)
    return results


def block_keys(rows):
    parents = {day: day for row in rows for day in row.group_days}

    def root(day):
        while day != parents[day]:
            day = parents[day]
        return day

    for row in rows:
        for day in sorted(row.group_days):
            low, high = sorted((root(day), root(row.day)))
            parents[high] = low
    return [root(row.day) for row in rows]


def percentile(draws, p):
    index = p * (len(draws) - 1)
    low = int(index)
    return draws[low] + (index - low) * (draws[low + 1] - draws[low])


def interval(by_block):
    blocks = sorted(by_block.values(), key=lambda row: row[0])
    rng = Random(4486)
    result = []
    for _ in range(4000):
        draw = [blocks[rng.randrange(len(blocks))] for _ in blocks]
        total = [fsum(row[i] for row in draw) for i in (1, 6, 7)]
        result.append(100 * (total[2] - total[1]) / total[0])
    result.sort()
    return percentile(result, 0.025), percentile(result, 0.975)


def evaluate(label, fit, evaluation, details):
    print(f"\n{label}")
    cohorts = []
    for group, (rows, misses, counts) in zip(("fit", "evaluation"), (fit, evaluation)):
        file_count = len({row.recording for row in rows})
        day_count = len({(row.recording[1], row.day) for row in rows})
        print(f"{group}: {len(rows)} forecasts, {file_count} recordings, {day_count} recorder dates")
        if (len(rows), file_count, day_count) != (
            (698, 96, 18) if group == "fit" else (1551, 138, 26)
        ):
            raise ValueError(f"Published cohort differs in {group}")
        print("  Exclusions:", dict(sorted(counts.items())))
        for i, description in enumerate(("hour donor ends after issue",
                                         "usual-depth source ends after issue",
                                         "past-bearing companion membership differs")):
            print(f"  {description}: {sum(row.cutoff[i] for row in rows)}")
        fingerprint = sha256(repr(sorted((row.key, row.donors) for row in rows)).encode()).hexdigest()
        print(f"  Cohort fingerprint {fingerprint}")
        cohorts.append({day for row in rows for day in row.group_days})
        if details is not None:
            for key, reason in misses:
                print(json.dumps([label, group, key, reason]), file=details)
    if cohorts[0] & cohorts[1]:
        raise ValueError("Fit and evaluation date blocks overlap")
    rows = evaluation[0]
    single, pooled = coefficients(fit[0])
    print(f"Slopes companion/hour single {single[0]:.6f}/{single[1]:.6f}, "
          f"pooled {pooled[0]:.6f}/{pooled[1]:.6f}")
    days, wins = defaultdict(Counter), Counter()
    by_block = {}
    donor_counts = [Counter(), Counter()]
    variance = [0.0, 0.0]
    for row, w, block in zip(rows, weights(rows), block_keys(rows)):
        individual, fixed, refit = [], [], []
        for arm, values in enumerate(row.values):
            average = mean(values)
            donor_counts[arm][len(values)] += 1
            individual.append(mean([(row.y - single[arm] * x) ** 2 for x in values]))
            fixed.append((row.y - single[arm] * average) ** 2)
            refit.append((row.y - pooled[arm] * average) ** 2)
            penalty = single[arm] ** 2 * (mean([x * x for x in values]) - average ** 2)
            if not isclose(individual[arm] - fixed[arm], penalty, rel_tol=1e-8, abs_tol=1e-8):
                raise ValueError(f"Variance identity failed for {row.key}")
            variance[arm] += w * penalty
        delta = refit[1] - refit[0]
        wins["tie" if abs(delta) < 1e-9 else ("companion" if delta > 0 else "hour")] += 1
        if details is not None:
            print(json.dumps([label, "evaluation", row.key, row.donors, individual, fixed, refit]), file=details)
        item = by_block.setdefault(block, [block] + [0.0] * 8)
        for index, value in enumerate([row.y ** 2, *individual, *fixed, *refit, 1], start=1):
            item[index] += value if index == 8 else w * value
        days[row.day].update(count=1, companion=w * refit[0], hour=w * refit[1])
    total = [fsum(row[i] for row in by_block.values()) for i in range(1, 9)]
    base, ic, ih, fc, fh, pc, ph, _ = total
    gaps = []
    for name, left, right in (("Single donor", ic, ih), ("Pooled fixed slopes", fc, fh),
                              ("Pooled refitted", pc, ph)):
        gap = 100 * (right - left) / base
        gaps.append(gap)
        print(f"{name}: gap {gap:+.3f} pp; companion {100 * (1 - left / base):+.3f}%, "
              f"hour {100 * (1 - right / base):+.3f}%; weighted loss {left:.2f}/{right:.2f}")
    if not all(isclose(a, b, abs_tol=1e-7) for a, b in zip(variance, (ic - fc, ih - fh))):
        raise ValueError("Aggregate variance identity failed")
    print(f"Change from single donor: variance {gaps[1] - gaps[0]:+.3f} pp, "
          f"refit {gaps[2] - gaps[1]:+.3f} pp")
    lower, upper = interval(by_block)
    print(f"Pooled 95% interval: {lower:+.3f} to {upper:+.3f} pp "
          f"({len(by_block)} UTC blocks)")
    biggest = min(by_block.values(), key=lambda values: (-values[-1], values[0]))
    without = 100 * ((ph - biggest[7]) - (pc - biggest[6])) / (base - biggest[1])
    print(f"Without largest block {biggest[0]} ({int(biggest[-1])} forecasts): {without:+.3f} pp")
    print("Pooled forecast winners:", dict(sorted(wins.items())))
    print("Donor-count frequencies:", [dict(sorted(c.items())) for c in donor_counts])
    if label == "Distance adjusted":
        for day, values in sorted(days.items()):
            print(f"{day}: {values['count']} {values['companion']:.2f} {values['hour']:.2f}")


def main(details=None):
    tables = {season: load(season) for season in HASHES}
    for label, correction in (("Raw depth", {}), ("Distance adjusted", curves(tables[FIT]))):
        dev = cases(FIT, tables[FIT], correction)
        test = ([], [], Counter())
        for season, table in tables.items():
            if season == FIT:
                continue
            rows, misses, stats = cases(season, table, correction)
            test[0].extend(rows)
            test[1].extend(misses)
            test[2].update(stats)
        evaluate(label, dev, test, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", type=Path, help="Write private case losses and exclusions as JSON Lines")
    args = parser.parse_args()
    if args.details:
        with args.details.open("w", encoding="utf-8") as stream:
            main(stream)
    else:
        main()

"""Independent source checks, ridge fits and loss recount for the frozen plan."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
import json
import math
from pathlib import Path
from statistics import fmean, median
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
ORIGIN = "a988e5531d6d50de1ded128dbaa5c44622612b51"
MANIFEST = "experiments/pacific-pace-follow/inputs.sha256"
PAIR_BLOB = "37f888308c1a8e478a6a9c94b46f4a2de16edc4a"
SITES = ("BACNH", "CBCH", "CQSH", "KEMFH")


def get(obj):
    return subprocess.check_output(["git", "show", obj])


def source_angles(scored):
    """Read the compressed click rows anew and check every scored feature and target."""
    relevant = {(site, stamp, track) for row in scored
                for site, stamp, a, b in [row["key"][:4]] for track in (a, b)}
    paths = [line.split()[1] for line in get(f"{ORIGIN}:{MANIFEST}").decode().splitlines()
             if line and not line.startswith("#")]
    marks = defaultdict(list)
    for path in paths:
        site = Path(path).name.split("-")[1]
        with gzip.GzipFile(fileobj=io.BytesIO(get(f"{BASE}:{path}"))) as stream:
            for stamp, track, status, time, bearing, misfit in list(csv.reader(
                    io.TextIOWrapper(stream, encoding="utf-8")))[1:]:
                key = site, stamp, int(track)
                if key in relevant and status == "kept":
                    t, angle, fit = float(time), float(bearing), float(misfit)
                    if 0 <= t < 600 and math.isfinite(angle) and abs(fit) <= 80:
                        marks[key + (int(t / 60),)].append((t, angle))
    angles = {}
    for key, source in marks.items():
        source.sort(key=lambda mark: mark[0])
        kept = [source[0], *(b for a, b in zip(source, source[1:]) if b[0] - a[0] > .12)]
        half = [t % 60 < 30 for t, _ in kept]
        if len(kept) >= 12 and min(sum(half), len(kept) - sum(half)) >= 4:
            anchor = kept[0][1]
            values = [short_difference(angle, anchor) for _, angle in kept]
            angles[key] = short_difference(anchor + median(values), 0)
    return angles


def short_difference(a, b):
    step = a - b
    return step - 360 * math.floor((step + 180) / 360)


def check_sources(result):
    scored = result["scored"]
    angles = source_angles(scored)
    roster = set()
    for row in csv.DictReader(io.StringIO(get(PAIR_BLOB).decode())):
        site, stamp = row["recording"].split(".")
        pair = tuple(sorted((int(row["whale"]), int(row["other"]))))
        roster.add((site, stamp[:-1], *pair))
    statuses = {tuple(key): phase for key, phase in result["audit"]}
    roster_statuses = {tuple(key[:4]) for key in statuses}
    assert roster == roster_statuses
    assert len(statuses) == 4 * len(roster)
    assert dict(Counter(statuses.values())) == result["attrition"]
    assert {k for k, v in statuses.items() if v == "scored"} == {tuple(r["key"]) for r in scored}
    for r in scored:
        site, stamp, _, _, cut, donor, target = r["key"]
        index = cut // 60
        a = [angles[site, stamp, donor, i] for i in range(index - 4, index)]
        b = [angles[site, stamp, target, i] for i in range(index - 4, index + 1)]
        for x, y in zip(a, b):
            assert abs(short_difference(x, y)) >= 15
        angle = abs(short_difference(a[-1], b[-2]))
        geo = math.cos(angle / 180 * math.pi)
        da = [short_difference(y, x) for x, y in zip(a, a[1:])]
        db = [short_difference(y, x) for x, y in zip(b, b[1:])]
        recent = short_difference(da[2], da[1])
        old = short_difference(da[1], da[0])
        features = [db[2], db[1], db[0], da[1], da[0], geo, *(site == s for s in SITES)]
        same(features, r["features"], 1e-10)
        same([recent * geo, recent, old * geo], r["added"], 1e-10)
        assert math.isclose(db[-1], r["y"], abs_tol=1e-10)
        assert r["panel"] == ("near" if angle <= 75 else "opposite" if angle >= 105 else "intermediate")
    return len(scored)


def eliminate(matrix):
    """Solve an augmented square system using Gauss-Jordan elimination."""
    size = len(matrix)
    for i in range(size):
        pivot = max(range(i, size), key=lambda r: abs(matrix[r][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        scale = matrix[i][i]
        matrix[i] = [v / scale for v in matrix[i]]
        for k in range(size):
            if k != i:
                factor = matrix[k][i]
                matrix[k] = [v - factor * w for v, w in zip(matrix[k], matrix[i])]
    return [row[-1] for row in matrix]


def coefficients(training, augmented):
    counts = Counter(r["run"] for r in training)
    weights = [1 / counts[r["run"]] for r in training]
    x = [vector(row, augmented) for row in training]
    stats = []
    for column in zip(*x):
        average = math.fsum(v*w for v, w in zip(column, weights)) / len(counts)
        scale = math.sqrt(math.fsum(w * (v - average)**2 for v, w in zip(column, weights)) / len(counts))
        stats.append((average, scale if max(column) != min(column) else 0))
    matrix = [[0.0] * (len(stats) + 2) for _ in range(len(stats) + 1)]
    for row, w, case in zip(x, weights, training):
        scaled = standardize(row, stats)
        for i, value in enumerate(scaled):
            for j, another in enumerate(scaled):
                matrix[i][j] += w * value * another
            matrix[i][-1] += w * value * case["y"]
    for i in range(1, len(matrix)):
        matrix[i][i] += 1
    solution = eliminate(matrix)
    if augmented is not None and solution[-1] < 0:
        base_stats, base_solution = coefficients(training, None)
        return [*base_stats, stats[-1]], [*base_solution, 0.0]
    return stats, solution


def standardize(row, stats):
    return [1.0] + [(value - m) / s if s else 0 for value, (m, s) in zip(row, stats)]


def vector(case, augmented):
    base = case["features"]
    return base if augmented is None else [*base, case["added"][augmented]]


def same(left, right, tolerance=2e-9):
    assert len(left) == len(right)
    for a, b in zip(left, right):
        if a is None or b is None:
            assert a is None and b is None
        else:
            assert abs(a - b) <= tolerance, (a, b)


def verify_fits(rows, compare_stored):
    groups = sorted({r["run"] for r in rows})
    recounted = []
    for group in groups:
        train = [r for r in rows if r["run"] != group]
        if not train:
            continue
        fitters = [(component, *coefficients(train, component)) for component in (None, 0, 1, 2)]
        for r in rows:
            if r["run"] != group:
                continue
            predicted = [short_difference(math.fsum(
                p * x for p, x in zip(params, standardize(vector(r, feature), stats))), 0)
                for feature, stats, params in fitters]
            losses = [abs(short_difference(value, r["y"])) for value in predicted]
            if compare_stored:
                same(predicted, r["predictions"])
                same(losses, r["losses"])
            recounted.append((r["panel"], group, tuple(r["key"][:5]), losses))
    return recounted


def verify_aggregation(receipts, stored):
    for panel, expected in stored.items():
        bins = defaultdict(list)
        for geometry, run, key, losses in receipts:
            if panel == "all" or panel == geometry:
                bins[run, key].append(losses)
        group_losses = defaultdict(list)
        for (run, _), views in bins.items():
            group_losses[run].append([fmean(view[i] for view in views) for i in range(4)])
        recounted = {run: [fmean(issue[i] for issue in issues) for i in range(4)]
                     for run, issues in group_losses.items()}
        assert set(recounted) == set(expected["run_errors"])
        assert len(recounted) == expected["groups"]
        for run, scores in recounted.items():
            same(scores, expected["run_errors"][run])
        if recounted:
            means = [fmean(loss[i] for loss in recounted.values()) for i in range(4)]
            same(means, expected["losses"])
        for label, i in (("own", 0), ("rotation", 2), ("older", 3)):
            if recounted:
                diffs = [loss[i] - loss[1] for loss in recounted.values()]
                assert math.isclose(fmean(diffs), expected["gains"][label]["gain"], abs_tol=2e-9)
                assert sum(d > 0 for d in diffs if abs(d) > 2e-9) <= expected["gains"][label]["positive_groups"]
                assert sum(d >= -2e-9 for d in diffs) >= expected["gains"][label]["positive_groups"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("../private/pacific-bearing-bend.json"))
    args = parser.parse_args()
    result = json.loads(args.input.read_text(encoding="utf-8"))
    bearing_cases = check_sources(result)
    rows = result["scored"]
    full = verify_fits(rows, True)
    reduced = verify_fits([r for r in rows if r["run"] != result["busiest"]], False)
    verify_aggregation(full, result["full"])
    verify_aggregation(reduced, result["removed"])
    misses = [r["key"] for r in rows if any(r["losses"][1] >= r["losses"][k] for k in (0, 2, 3))]
    assert misses == [r["key"] for r in result["misses"]]
    print(f"Independent replay: {bearing_cases} bearing-feature rows, {len(full)} forecast rows, "
          f"{len(reduced)} refitted rows without the busiest group")
    print("Independent bearing, forecast and run loss checks: pass")


if __name__ == "__main__":
    main()

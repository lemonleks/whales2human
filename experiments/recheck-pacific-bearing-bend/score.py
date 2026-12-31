"""Frozen T-4259 bearing forecast. Run from the repository root."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean, median
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
MANIFEST = "a988e5531d6d50de1ded128dbaa5c44622612b51"
GATE = "experiments/pacific-boxes/gate/"
PAIRS = "37f888308c1a8e478a6a9c94b46f4a2de16edc4a"
SITES = ("BACNH", "CBCH", "CQSH", "KEMFH")
MODELS = ("own", "geometry", "rotation", "older")
PANELS = ("all", "near", "opposite", "intermediate")
CUTS = (240, 540)


def git_show(object_name):
    return subprocess.check_output(["git", "show", object_name])


def table(data):
    return csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))


def inputs():
    manifest = git_show(f"{MANIFEST}:experiments/pacific-pace-follow/inputs.sha256")
    names = [line.split() for line in manifest.decode("utf-8").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if len(names) != 31 or len({path for _, path in names}) != 31:
        raise ValueError("Unexpected manifest size or duplicate file")
    paired = git_show(PAIRS)
    clicks = defaultdict(list)
    for digest, path in names:
        if not path.startswith(GATE + "clicks-") or not path.endswith(".csv.gz"):
            raise ValueError(path)
        site = Path(path).name.split("-")[1]
        data = git_show(f"{BASE}:{path}")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Input digest mismatch: {path}")
        for row in table(gzip.decompress(data)):
            if row["what"] != "kept":
                continue
            second, bearing, misfit = (float(row[k]) for k in ("second", "bearing", "misfit"))
            if not all(map(math.isfinite, (second, bearing, misfit))):
                continue
            if 0 <= second < 600 and abs(misfit) <= 80:
                clicks[site, row["stretch"], int(row["track"])].append((second, bearing))
    pairs = set()
    for row in table(paired):
        site, stamp = row["recording"].split(".")
        a, b = sorted((int(row["whale"]), int(row["other"])))
        if site not in SITES or not stamp.endswith("Z") or a == b:
            raise ValueError(f"Invalid recording or pair: {row['recording']}")
        pairs.add((site, stamp[:-1], a, b))
    return sorted(pairs), clicks


def group_dates(pairs):
    days = set()
    for _, stamp, _, _ in pairs:
        beginning = datetime.strptime(stamp, "%Y%m%dT%H%M%S")
        days.add(beginning.date())
        days.add((beginning + timedelta(seconds=599, microseconds=999999)).date())
    groups = {}
    previous = date.min
    for day in sorted(days):
        if (day - previous).days > 1:
            start = day.isoformat()
        groups[day.strftime("%Y%m%d")] = start
        previous = day
    return groups


def wrap(degrees):
    return (degrees + 180.0) % 360.0 - 180.0


def minutes(clicks):
    bins = [[] for _ in range(10)]
    previous = [-math.inf] * len(bins)
    for second, bearing in sorted(clicks, key=lambda row: row[0]):
        i = int(second // 60)
        if second - previous[i] > 0.12:
            bins[i].append((second, bearing))
        previous[i] = second
    result = []
    for i, marks in enumerate(bins):
        first_half = sum(second < 60 * i + 30 for second, _ in marks)
        if len(marks) < 12 or min(first_half, len(marks) - first_half) < 4:
            result.append(None)
            continue
        anchor = marks[0][1]
        angle = wrap(anchor + median(wrap(bearing - anchor) for _, bearing in marks))
        result.append((angle, tuple(second for second, _ in marks)))
    return result


def history(site, aw, bw, end_minute):
    start = end_minute - 4
    a, b = aw[start:end_minute], bw[start:end_minute]
    if any(x is None for x in (*a, *b)):
        return "history", None
    distances = [abs(wrap(x[0] - y[0])) for x, y in zip(a, b)]
    if min(distances) < 15:
        return "separation", None
    for swap in (False, True):
        matches = 0
        for i, (x, y) in enumerate(zip(a, b), start):
            p, q = (y[1], x[1]) if swap else (x[1], y[1])
            matches += directional_repeat(p, q, i * 60)
        if matches >= 2:
            return "echo", None
    ab = [x[0] for x in a]
    bb = [x[0] for x in b]
    da, db = ([wrap(values[k] - values[k - 1]) for k in range(1, 4)]
              for values in (ab, bb))
    sep = distances[-1]
    projection = math.cos(math.radians(sep))
    recent = wrap(da[2] - da[1])
    stale = wrap(da[1] - da[0])
    panel = "near" if sep <= 75 else "opposite" if sep >= 105 else "intermediate"
    return "issued", {
        "panel": panel, "bearing_b": bb[-1], "separation": sep,
        "features": [db[2], db[1], db[0], da[1], da[0], projection,
                     *(int(site == candidate) for candidate in SITES)],
        "added": [recent * projection, recent, stale * projection],
    }


def directional_repeat(p, q, start):
    threshold = math.ceil(0.4 * min(len(p), len(q)))
    offsets = [(y - x, x - start) for x in p for y in q if abs(y - x) < 8]
    for j in range(-5, 6):
        slope = j * 0.0003
        corrected = sorted(delta - slope * t for delta, t in offsets)
        for i in range(len(corrected) - threshold + 1):
            if corrected[i + threshold - 1] < corrected[i] + 0.020:
                return True
    return False


def reconstruct(pairs, clicks):
    by_track = {k: minutes(v) for k, v in clicks.items()}
    groups = group_dates(pairs)
    attrition = Counter()
    cases, audit = [], []
    for site, stamp, a, b in pairs:
        aw, bw = (by_track.get((site, stamp, track), [None] * 10) for track in (a, b))
        for cut in CUTS:
            end = cut // 60
            for donor, target, aa, bb in ((a, b, aw, bw), (b, a, bw, aw)):
                key = (site, stamp, a, b, cut, donor, target)
                phase, features = history(site, aa, bb, end)
                # Rebuild from pre-cutoff marks, including rejected histories.
                def prefix(track):
                    marks = clicks.get((site, stamp, track), ())
                    return minutes([row for row in marks if row[0] < cut])

                if (phase, features) != history(site, prefix(donor), prefix(target), end):
                    raise ValueError(f"Post-cutoff marks changed issue state: {key}")
                if features is not None:
                    if bb[end] is None:
                        phase = "target"
                    else:
                        phase = "scored"
                        cases.append(dict(key=key, run=groups[stamp[:8]],
                                          y=wrap(bb[end][0] - features["bearing_b"]), **features))
                attrition[phase] += 1
                audit.append((key, phase))
    return cases, dict(attrition), audit


def cholesky_solve(matrix, rhs):
    size = len(rhs)
    lower = [[0.0] * size for _ in rhs]
    for i in range(size):
        for j in range(i + 1):
            value = matrix[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = math.sqrt(value) if i == j else value / lower[j][j]
    partial = []
    for i in range(size):
        partial.append((rhs[i] - sum(lower[i][k] * partial[k] for k in range(i))) / lower[i][i])
    answer = [0.0] * size
    for i in reversed(range(size)):
        answer[i] = (partial[i] - sum(lower[k][i] * answer[k] for k in range(i + 1, size))) / lower[i][i]
    return answer


def variables(row, model):
    if model == 0:
        return row["features"]
    return row["features"] + [row["added"][model - 1]]


def fit(rows, model):
    counts = Counter(r["run"] for r in rows)
    weights = [1 / counts[r["run"]] for r in rows]
    x, y = [variables(r, model) for r in rows], [r["y"] for r in rows]
    weight = sum(weights)
    means, scales = [], []
    for column in zip(*x):
        const = min(column) == max(column)
        average = column[0] if const else sum(w * v for w, v in zip(weights, column)) / weight
        means.append(average)
        scales.append(0.0 if const else math.sqrt(sum(
            w * (v - average) ** 2 for w, v in zip(weights, column)) / weight))
    intercept = sum(w * v for w, v in zip(weights, y)) / weight

    def center(raw):
        return [(v - m) / s if s else 0.0 for v, m, s in zip(raw, means, scales)]

    columns = list(zip(*(center(row) for row in x)))
    matrix = [[sum(w * a * b for w, a, b in zip(weights, left, right)) + (i == j)
               for j, right in enumerate(columns)] for i, left in enumerate(columns)]
    rhs = [sum(w * a * (response - intercept) for w, a, response in zip(weights, col, y))
           for col in columns]
    slopes = cholesky_solve(matrix, rhs)
    if model and slopes[-1] < 0:
        slopes = cholesky_solve([r[:-1] for r in matrix[:-1]], rhs[:-1]) + [0.0]
    return lambda row: wrap(intercept + sum(c * x for c, x in zip(slopes, center(variables(row, model)))))


def cross_validate(cases):
    grouped = defaultdict(list)
    for case in cases:
        grouped[case["run"]].append(case)
    out = []
    for label, test in sorted(grouped.items()):
        training = [r for r in cases if r["run"] != label]
        if not training:
            continue
        fitters = [fit(training, i) for i in range(4)]
        for case in test:
            predictions = [f(case) for f in fitters]
            losses = [abs(wrap(p - case["y"])) for p in predictions]
            out.append(dict(case, predictions=predictions, losses=losses))
    return out


def intervals(values):
    if not values:
        return None
    rng = random.Random(4259)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    return [draws[249], draws[9749]]


def panels(scored, bootstrap=True):
    result = {}
    for panel in PANELS:
        groups = defaultdict(lambda: defaultdict(list))
        for row in scored:
            if panel == "all" or row["panel"] == panel:
                groups[row["run"]][tuple(row["key"][:5])].append(row["losses"])
        run_errors = {}
        for run, pair_issues in sorted(groups.items()):
            issue_errors = [tuple(map(mean, zip(*views))) for views in pair_issues.values()]
            run_errors[run] = tuple(map(mean, zip(*issue_errors)))
        group_scores = list(run_errors.values())
        average = list(map(mean, zip(*group_scores))) if group_scores else [None] * 4
        gains = {}
        for comparator in (0, 2, 3):
            values = [scores[comparator] - scores[1] for scores in group_scores]
            if values:
                gains[MODELS[comparator]] = {
                    "gain": mean(values), "positive_groups": sum(x > 0 for x in values),
                    "interval": intervals(values) if bootstrap else None,
                }
        result[panel] = dict(groups=len(groups), losses=average, gains=gains, run_errors=run_errors)
    return result


def signs(result):
    return [result[panel]["gains"].get(comparator, {}).get("gain", 0.0)
            for panel, comparator in (("all", "own"), ("all", "rotation"), ("all", "older"),
                                      ("near", "own"), ("opposite", "rotation"))]


def decide(full, removed):
    supported = all(full[k]["groups"] >= n for k, n in (("all", 12), ("near", 8), ("opposite", 6)))
    if not supported:
        return "INSUFFICIENT_SUPPORT"
    gains = signs(full)
    if (gains[0] >= 0.025 and gains[1] > 0 and gains[2] > 0 and gains[3] > 0 and gains[4] >= 0.025
            and full["all"]["gains"]["own"]["interval"][0] > 0
            and full["opposite"]["gains"]["rotation"]["interval"][0] > 0
            and removed["opposite"]["groups"] >= 5 and min(signs(removed)) > 0):
        return "SUPPORTED"
    return "BENCHMARK_NOT_MET"


def fixtures():
    def fixture(opposite):
        rows = []
        for group in range(6):
            for side in ((1, -1) if opposite else (1,)):
                cos = math.cos(math.radians(30 if side == 1 else 150))
                for bend in (-1.0, 1.0):
                    rows.append(dict(run=str(group), features=[0, cos],
                                     added=[bend * cos, bend, 0], y=bend * cos))
        return rows
    both, near = fixture(True), fixture(False)
    model_geo, model_yaw = fit(both, 1), fit(both, 2)
    assert all(abs(wrap(model_geo(r) - r["y"])) < abs(wrap(model_yaw(r) - r["y"])) for r in both)
    assert all(abs(fit(near, 1)(r) - fit(near, 2)(r)) < 1e-12 for r in near)
    print("Synthetic geometry disagreement and fixed-angle agreement: pass")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("../private/pacific-bearing-bend.json"))
    parser.add_argument("--synthetic-only", action="store_true")
    args = parser.parse_args()
    fixtures()
    if args.synthetic_only:
        return
    pair_roster, click_tables = inputs()
    cases, attrition, audit = reconstruct(pair_roster, click_tables)
    scored = cross_validate(cases)
    run_pairs = {(r["run"], tuple(r["key"][:5])) for r in scored}
    pair_counts = Counter(run for run, _ in run_pairs)
    busiest = min(pair_counts, key=lambda r: (-pair_counts[r], r)) if pair_counts else None
    full = panels(scored)
    removed = panels(cross_validate([r for r in cases if r["run"] != busiest]), bootstrap=False)
    verdict = decide(full, removed)
    print(f"Roster pairs: {len(pair_roster)}; directed attrition: {json.dumps(attrition, sort_keys=True)}")
    print(f"Scored: {len(scored)} directed cases, {len(run_pairs)} pair-issues, "
          f"{len({tuple(r['key'][:2]) for r in scored})} stretches, "
          f"{len({r['key'][1][:8] for r in scored})} days")
    for panel in PANELS:
        summary = full[panel]
        shown = " ".join(f"{m}={x:.6f}" for m, x in zip(MODELS, summary["losses"]) if x is not None)
        print(f"{panel}: {summary['groups']} groups; MAE {shown}")
        for m, g in summary["gains"].items():
            lo, hi = g["interval"]
            print(f"  vs {m}: {g['gain']:+.6f} [{lo:+.6f}, {hi:+.6f}], "
                  f"positive in {g['positive_groups']}/{summary['groups']}")
    print(f"Without busiest group {busiest}: opposite groups={removed['opposite']['groups']}; "
          f"gains {' '.join(f'{g:+.6f}' for g in signs(removed))}")
    misses = [r for r in scored if any(r["losses"][1] >= r["losses"][i] for i in (0, 2, 3))]
    print(f"Geometry misses or ties at least one rival: {len(misses)}/{len(scored)}")
    print(f"VERDICT: {verdict}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(dict(scored=scored, audit=audit, attrition=attrition, full=full,
                                        removed=removed, busiest=busiest, verdict=verdict, misses=misses),
                                   indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

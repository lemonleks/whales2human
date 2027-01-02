"""Replay the fixed T-4259 measurement forecast from archived Git blobs."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean, median
import subprocess

import numpy as np

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
MANIFEST = "a988e5531d6d50de1ded128dbaa5c44622612b:experiments/pacific-pace-follow/inputs.sha256"
SITES = ("BACNH", "CBCH", "CQSH", "KEMFH")
CUTS = (120_000, 240_000, 360_000, 480_000)
WINDOW = 60_000


def git_blob(spec):
    return subprocess.check_output(("git", "show", spec))


def read():
    """Each kept row belongs to an offline, stretch-local track."""
    manifest = git_blob(MANIFEST).decode("utf-8")
    paths = [line.split() for line in manifest.splitlines() if line and not line.startswith("#")]
    assert len(paths) == len({path for _, path in paths}) == 31
    tracks = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    states = defaultdict(set)
    counts = Counter()
    for digest, path in paths:
        site = Path(path).name.split("-")[1]
        assert site in SITES
        payload = git_blob(f"{BASE}:{path}")
        assert hashlib.sha256(payload).hexdigest() == digest, path
        rows = csv.DictReader(io.StringIO(gzip.decompress(payload).decode("utf-8")))
        for row in rows:
            counts["archive_rows"] += 1
            key = site, row["stretch"], int(row["track"])
            states[key].add(row["what"])
            ms = round(float(row["second"]) * 1000)
            if row["what"] == "kept" and 0 <= ms < 600_000:
                value = float(row["bearing"]), int(row["misfit"])
                assert math.isfinite(value[0])
                if value in tracks[key[:2]][key[2]][ms]:
                    counts["duplicates"] += 1
                tracks[key[:2]][key[2]][ms].add(value)
    assert all(len(value) == 1 for value in states.values())
    for block in tracks.values():
        for track, entries in block.items():
            counts["conflicting_times"] += sum(len(values) > 1 for values in entries.values())
            block[track] = [(ms, *next(iter(values))) for ms, values in sorted(entries.items())
                            if len(values) == 1]
    return tracks, counts


def wrap(deg):
    return (deg + 180) % 360 - 180


def thin(rows):
    out = []
    for row in rows:
        if not out or row[0] - out[-1][0] >= 120:
            out.append(row)
    return out


def direction(rows):
    cosine = mean(math.cos(math.radians(row[1])) for row in rows)
    sine = mean(math.sin(math.radians(row[1])) for row in rows)
    if math.hypot(cosine, sine) <= 1e-12:
        return None
    center = math.degrees(math.atan2(sine, cosine))
    unwrapped = [wrap(row[1] - center) for row in rows]
    return wrap(center + median(unwrapped)), unwrapped


def minute(rows, angular=None):
    angular = direction(rows) if angular is None else angular
    if angular is None:
        return None
    center, angles = angular
    t_mid = mean(row[0] for row in rows)
    offsets = [(row[0] - t_mid) / WINDOW for row in rows]
    angle_mean = mean(angles)
    slope = sum(t * (a - angle_mean) for t, a in zip(offsets, angles)) / sum(t*t for t in offsets)
    residuals = [a - slope * t for a, t in zip(angles, offsets)]
    disagreement = abs(median(residuals[::2]) - median(residuals[1::2]))
    return center, disagreement, abs(slope), median(abs(row[2]) for row in rows), math.log(len(rows))


def delayed(target, donor):
    """Peak count in three adjacent 20-ms bins for delays up to eight seconds."""
    donor_times = [r[0] for r in donor]
    bins = Counter()
    for t, _, _ in target:
        j = bisect_left(donor_times, t - 8000)
        k = bisect_right(donor_times, t + 8000)
        bins.update((d - t + 10) // 20 for d in donor_times[j:k])
    centers = {b + delta for b in bins for delta in (-1, 0, 1)}
    return max((bins[c-1] + bins[c] + bins[c+1] for c in centers), default=0)


def gap_to(ms, marks):
    j = bisect_left(marks, ms)
    return min(abs(ms - marks[k]) for k in (j-1, j) if 0 <= k < len(marks))


def trig(angle):
    angle = math.radians(angle)
    return math.sin(angle), math.cos(angle)


@dataclass
class Issue:
    key: tuple
    donor: int
    x: tuple
    cues: tuple
    n_target: tuple
    n_donor: tuple
    separation: tuple
    gaps: tuple
    peaks: tuple
    future_n: int = 0
    y: float | None = None
    run: str = ""


def split_marks(rows):
    windows = [[] for _ in range(10)]
    for row in rows:
        windows[row[0] // WINDOW].append(row)
    return windows


def issue_at(site, stretch, target, cut, raw, thinned, available, counts):
    i = cut // WINDOW
    earlier = (i-2, i-1)
    counts["target_cutoffs"] += 1
    target_rows = [thinned[target][j] for j in earlier]
    if min(map(len, target_rows)) < 12:
        counts["target_support"] += 1
        return None
    a = [minute(rows) for rows in target_rows]
    if any(fit is None for fit in a):
        counts["target_direction"] += 1
        return None
    reference_times = [r[0] for j in earlier for r in raw[target][j]]
    accepted = []
    for donor in available:
        if donor == target:
            continue
        donor_rows = [thinned[donor][j] for j in earlier]
        if min(map(len, donor_rows)) < 12:
            counts["donor_prefix_support"] += 1
            continue
        kept = [[r for r in rows if gap_to(r[0], reference_times) > 20] for rows in donor_rows]
        n = tuple(map(len, kept))
        if min(n) < 12:
            counts["donor_overlap_support"] += 1
            continue
        b = [direction(rows) for rows in kept]
        if any(fit is None for fit in b):
            counts["donor_direction"] += 1
            continue
        sep = tuple(abs(wrap(afit[0] - bfit[0])) for afit, bfit in zip(a, b))
        if min(sep) < 15:
            counts["donor_angular_separation"] += 1
            continue
        peaks = tuple(delayed(t, d) for t, d in zip(target_rows, donor_rows))
        if any(5 * p >= 2 * min(len(t), len(d))
               for p, t, d in zip(peaks, target_rows, donor_rows)):
            counts["donor_delay_overlap"] += 1
            continue
        accepted.append((-min(n), donor, kept, n, b, sep, peaks))
    if not accepted:
        counts["no_donor"] += 1
        return None
    _, donor, kept, n, b, sep, peaks = min(accepted)
    x = tuple(v for fit in a for v in fit[1:])
    x += tuple(v for afit, bfit in zip(a, b) for angle in (afit[0], bfit[0]) for v in trig(angle))
    x += tuple(math.log(k) for k in n) + tuple(int(site == sensor) for sensor in SITES)
    cues = tuple(median(abs(r[2]) for r in rows) for rows in kept)
    gaps = tuple(min(gap_to(r[0], reference_times) for r in rows) for rows in kept)
    return Issue((site, stretch, target, cut // 1000), donor, x, cues,
                 tuple(map(len, target_rows)), n, sep, gaps, peaks)


def collect(tracks, counts):
    issues = []
    for (site, stretch), block in sorted(tracks.items()):
        raw = {track: split_marks(rows) for track, rows in block.items()}
        thinned = {track: [thin(rows) for rows in windows] for track, windows in raw.items()}
        for cut in CUTS:
            for target in sorted(block):
                item = issue_at(site, stretch, target, cut, raw, thinned, sorted(block), counts)
                if item is None:
                    continue
                future = thinned[target][cut // WINDOW]
                item.future_n = len(future)
                if len(future) >= 12:
                    fit = minute(future)
                    item.y = fit[1] if fit is not None else None
                issues.append(item)
    runs = {}
    previous = None
    for stamp in sorted({r.key[1][:8] for r in issues}):
        today = date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:]))
        if previous is None or (today - previous).days > 1:
            first = stamp
        runs[stamp] = first
        previous = today
    for issue in issues:
        issue.run = runs[issue.key[1][:8]]
    return issues


def train_predict(train, test, how):
    x = np.array([r.x + (() if how is None else (r.cues[how],)) for r in train])
    z = np.array([r.x + (() if how is None else (r.cues[how],)) for r in test])
    y = np.array([r.y for r in train])
    groups = Counter(r.run for r in train)
    weight = np.array([1 / groups[r.run] for r in train])
    offset = np.average(x, weights=weight, axis=0)
    xc = x - offset
    scale = np.sqrt(np.average(xc**2, weights=weight, axis=0))
    usable = (x != x[0]).any(axis=0) & (scale > 0)
    scale[~usable] = 1
    x = xc / scale
    z = (z - offset) / scale
    x[:, ~usable] = 0
    z[:, ~usable] = 0
    intercept = np.average(y, weights=weight)
    weighted = x.T * weight
    matrix = weighted @ x + np.eye(x.shape[1])
    rhs = weighted @ (y - intercept)
    slopes = np.linalg.solve(matrix, rhs)
    if how is not None and slopes[-1] < 0:
        slopes = np.r_[np.linalg.solve(matrix[:-1, :-1], rhs[:-1]), 0.0]
    return np.maximum(0, intercept + z @ slopes)


def losses(rows):
    by_run = defaultdict(list)
    for row in rows:
        by_run[row.run].append(row)
    out = {}
    if len(by_run) < 2:
        return out
    for omitted, test in sorted(by_run.items()):
        train = [r for r in rows if r.run != omitted]
        predictions = zip(*(train_predict(train, test, how) for how in (None, 1, 0)))
        for item, pred in zip(test, predictions):
            values = tuple(float(p) for p in pred)
            out[item.key] = values, tuple(abs(item.y-p) for p in values)
    return out


def run_means(rows, result):
    grouped = defaultdict(list)
    for item in rows:
        if item.key in result:
            grouped[item.run].append(result[item.key][1])
    return {run: tuple(map(mean, zip(*values))) for run, values in sorted(grouped.items())}


def interval(values):
    engine = random.Random(4259)
    out = sorted(mean(engine.choices(values, k=len(values))) for _ in range(10_000))
    return out[249], out[9749]


def summarize(label, rows, result, *, intervals=False):
    means = run_means(rows, result)
    if not means:
        print(f"{label}: {len(rows)} cases, 0 scored runs")
        return None
    a, b, c = map(mean, zip(*means.values()))
    gains = tuple([u[j]-u[1] for u in means.values()] for j in (0, 2))
    print(f"{label}: {len(rows)} cases, {len(means)} runs; MAE {a:.6f} / {b:.6f} / {c:.6f}; "
          f"gains {a-b:+.6f} / {c-b:+.6f}")
    if not intervals:
        return (a-b, c-b)
    bounds = tuple(interval(x) for x in gains)
    for rival, diffs, (low, high) in zip(("baseline", "older"), gains, bounds):
        print(f"  vs {rival}: 95% [{low:+.6f}, {high:+.6f}], "
              f"run wins/ties/losses {sum(x>0 for x in diffs)}/{sum(x==0 for x in diffs)}/{sum(x<0 for x in diffs)}")
    return (a-b, c-b), bounds


def audit_fixtures():
    """Contrasts and cutoff checks run before loading any measured observations."""
    def fixture(track, second, index):
        rows = []
        for minute_no in (0, 1):
            for k in range(18):
                t = minute_no*WINDOW + 2000 + k*2500 + ((k*127)%701)*track
                rows.append((t, 35.0*track, second if minute_no else 0))
        return rows

    block = {j: split_marks(fixture(j, 30*j, j)) for j in (0, 1)}
    # Replace exact matches with a train that has nonrepeating spacings.
    block[1] = split_marks([(m*WINDOW + 1800 + k*3150, 35.0, 30 if m else 0)
                            for m in (0, 1) for k in range(18)])
    thinned = {j: [thin(rows) for rows in parts] for j, parts in block.items()}
    first = issue_at(SITES[0], "20240101T000000", 0, CUTS[0], block, thinned, (0, 1), Counter())
    assert first is not None
    block[0][2] = [(120_000, 178.0, 9000)]
    thinned[0][2] = block[0][2]
    second = issue_at(SITES[0], "20240101T000000", 0, CUTS[0], block, thinned, (0, 1), Counter())
    assert first == second
    echoed = [(t + 1500, a + 40, m) for t, a, m in thinned[0][0]]
    assert delayed(thinned[0][0], echoed) == len(echoed)
    for agree in (False, True):
        train = [Issue(("x", "x", j, 0), 2, (1.0,), (float(j) if agree else 0., float(j)),
                       (20, 20), (20, 20), (40., 40.), (30, 30), (0, 0),
                       y=float(j), run=str(j//3)) for j in range(10)]
        recent = train_predict(train, train, 1)
        older = train_predict(train, train, 0)
        y = np.arange(10)
        if agree:
            assert np.array_equal(recent, older)
        else:
            assert abs(recent-y).mean() < abs(older-y).mean()
    print("fixture checks: cue contrasts, delay replay and cutoff passed")


def run(output):
    audit_fixtures()
    tracks, counts = read()
    issues = collect(tracks, counts)
    complete = [r for r in issues if r.y is not None]
    print("attrition:", json.dumps(dict(sorted(counts.items())), sort_keys=True))
    print(f"coverage: {len(issues)} issues, {len(complete)} scored, {len(issues)-len(complete)} missing; "
          f"{len({r.key[1][:8] for r in complete})} scored dates; "
          f"{len({r.key[:3] for r in complete})} target-track keys; "
          f"{len({(*r.key[:2], r.donor) for r in complete})} donor-track keys")
    sorted_cues = sorted(r.cues[1] for r in issues)
    if sorted_cues:
        thresholds = [sorted_cues[(len(sorted_cues)*q + 3)//4 - 1] for q in (1, 2, 3)]
        for i in range(4):
            bucket = [r for r in issues if bisect_left(thresholds, r.cues[1]) == i]
            print(f"coverage quartile {i+1}: {sum(r.y is None for r in bucket)}/{len(bucket)} missing")
    result = losses(complete)
    summary = summarize("primary", complete, result, intervals=True)
    for site in SITES:
        panel = [r for r in complete if r.key[0] == site]
        summarize(site, panel, result)
    sensitivity = [r for r in complete if min(r.separation) >= 30]
    summarize("30-degree sensitivity", sensitivity, losses(sensitivity))
    once = Counter(r.run for r in complete)
    deletion = None
    if once:
        heavy = min(once, key=lambda key: (-once[key], key))
        remaining = [r for r in complete if r.run != heavy]
        deletion = summarize(f"omit {heavy} ({once[heavy]})", remaining, losses(remaining))
    if once and len(once) >= 12 and len(complete) >= 120 and summary is not None:
        gains, bounds = summary
        passed = min(gains) >= 0.010 and all(b[0] > 0 for b in bounds) and deletion and min(deletion) > 0
        verdict = "SUPPORTED" if passed else "MISSED"
    else:
        verdict = "INSUFFICIENT SUPPORT"
    print(f"verdict: {verdict}")
    if output:
        save_cases(output, issues, result)


def save_cases(output, issues, result):
    complete = Counter(r.run for r in issues if r.y is not None)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(("site", "stretch", "target", "issue_s", "donor", "run", "target_prefix_n",
                         "donor_prefix_n", "separations_deg", "nearest_target_ms", "delay_peak_counts",
                         "base_features", "older_misfit", "recent_misfit", "future_n", "y_deg",
                         "pred_base", "pred_recent", "pred_old", "loss_base", "loss_recent", "loss_old",
                         "run_case_weight", "recent_vs_base", "recent_vs_old"))
        for row in issues:
            pred, err = result.get(row.key, (("", "", ""), ("", "", "")))
            signs = tuple("win" if err[1] < err[j] else "tie" if err[1] == err[j] else "loss"
                          for j in (0, 2)) if pred[0] != "" else ("missing", "missing")
            packed = (json.dumps(v, separators=(",", ":")) for v in
                      (row.n_target, row.n_donor, row.separation, row.gaps, row.peaks, row.x))
            writer.writerow((*row.key, row.donor, row.run, *packed, *row.cues, row.future_n, row.y,
                             *pred, *err, 1/complete[row.run] if row.y is not None else "", *signs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    run(parser.parse_args().cases)

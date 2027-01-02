"""Independent eligibility and prediction replay, using augmented least squares."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal
import gzip
import hashlib
from io import BytesIO, TextIOWrapper
import json
from pathlib import Path
from random import Random
from subprocess import check_output

import numpy as np

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
LIST = "a988e5531d6d50de1ded128dbaa5c44622612b:experiments/pacific-pace-follow/inputs.sha256"
SITES = ("BACNH", "CBCH", "CQSH", "KEMFH")


def records():
    grouped = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    manifest = check_output(["git", "show", LIST]).decode("utf-8").splitlines()
    for entry in manifest:
        if entry.startswith("#") or not entry:
            continue
        digest, name = entry.split()
        site = name.split("/")[-1].split("-")[1]
        buf = check_output(["git", "show", BASE + ":" + name])
        assert hashlib.sha256(buf).hexdigest() == digest
        with TextIOWrapper(gzip.GzipFile(fileobj=BytesIO(buf)), encoding="utf-8") as handle:
            rows = csv.reader(handle)
            assert next(rows) == ["stretch", "track", "what", "second", "bearing", "misfit"]
            for stretch, track, state, seconds, bearing, error in rows:
                millisecond = int(Decimal(seconds) * 1000)
                if state == "kept" and 0 <= millisecond < 600_000:
                    grouped[site, stretch][int(track)][millisecond].append((float(bearing), int(error)))
    for key, tracks in sorted(grouped.items()):
        yield key, {k: np.array([(t, *v[0]) for t, v in sorted(d.items()) if len(set(v)) == 1],
                                dtype=float).reshape(-1, 3) for k, d in tracks.items()}


def retain(a):
    indices = []
    for i, time in enumerate(a[:, 0]):
        if not indices or time >= a[indices[-1], 0] + 120:
            indices.append(i)
    return a[indices]


def angle(x):
    return (x + 180) % 360 - 180


def bearing(a):
    centroid = np.exp(1j * np.deg2rad(a[:, 1])).mean()
    if abs(centroid) <= 1e-12:
        return None
    origin = np.angle(centroid, deg=True)
    centered = angle(a[:, 1] - origin)
    return float(angle(origin + np.median(centered))), centered


def shape(a, b):
    x = a[:, 0] / 60_000
    design = np.column_stack((np.ones(len(x)), x - x.mean()))
    coef = np.linalg.lstsq(design, b[1], rcond=None)[0]
    residual = b[1] - design @ coef
    disparity = abs(np.median(residual[::2]) - np.median(residual[1::2]))
    return disparity, abs(coef[1]), np.median(np.abs(a[:, 2])), np.log(len(a))


def echoes(a, b):
    differences = (b[None, :, 0] - a[:, None, 0]).astype(int).ravel()
    bins = (differences[np.abs(differences) <= 8000] + 10) // 20 + 400
    counts = np.bincount(bins, minlength=801)
    sums = np.convolve(counts, np.ones(3, dtype=int), mode="full")
    return int(sums.max())


def nearest(a, b):
    return np.abs(a[:, None, 0] - b[None, :, 0]).min(axis=1)


def rebuild():
    output = {}
    for (site, stretch), tracks in records():
        raw = {k: [v[(v[:, 0] // 60_000) == i] for i in range(10)] for k, v in tracks.items()}
        thinned = {k: [retain(w) for w in windows] for k, windows in raw.items()}
        for i in (2, 4, 6, 8):
            eligible = {k: windows[i-2:i] for k, windows in thinned.items()
                        if min(len(w) for w in windows[i-2:i]) >= 12}
            for target, windows in eligible.items():
                b = [bearing(w) for w in windows]
                if None in b:
                    continue
                ref = np.vstack(raw[target][i-2:i])
                donors = []
                for donor, source in eligible.items():
                    if donor == target:
                        continue
                    gaps = [nearest(w, ref) for w in source]
                    clean = [w[g > 20] for w, g in zip(source, gaps)]
                    n = tuple(len(w) for w in clean)
                    if min(n) < 12:
                        continue
                    directions = [bearing(w) for w in clean]
                    if None in directions:
                        continue
                    separation = tuple(abs(angle(s[0] - t[0])) for s, t in zip(directions, b))
                    if min(separation) < 15:
                        continue
                    peaks = tuple(echoes(t, d) for t, d in zip(windows, source))
                    if any(p / min(len(t), len(d)) >= .4 for p, t, d in zip(peaks, windows, source)):
                        continue
                    donors.append((-min(n), donor, clean, directions, separation, n, gaps, peaks))
                if not donors:
                    continue
                _, donor, clean, directions, separation, n, gaps, peaks = min(donors)
                features = [value for w, values in zip(windows, b) for value in shape(w, values)]
                for t, s in zip(b, directions):
                    features.extend(value for vector in (t, s)
                                    for value in (np.sin(np.deg2rad(vector[0])), np.cos(np.deg2rad(vector[0]))))
                features.extend(np.log(n))
                features.extend(int(s == site) for s in SITES)
                y = None
                future = thinned[target][i]
                if len(future) >= 12:
                    future_bearing = bearing(future)
                    if future_bearing is not None:
                        y = shape(future, future_bearing)[0]
                key = site, stretch, target, i*60
                output[key] = {
                    "donor": donor, "separations_deg": separation, "future_n": len(future),
                    "y_deg": y, "base_features": features, "target_prefix_n": [len(w) for w in windows],
                    "donor_prefix_n": n, "delay_peak_counts": peaks,
                    "nearest_target_ms": [g[g > 20].min() for g in gaps],
                    "older_misfit": np.median(np.abs(clean[0][:, 2])),
                    "recent_misfit": np.median(np.abs(clean[1][:, 2])),
                }
    mapping = {}
    previous = datetime.min
    for stamp in sorted({key[1][:8] for key in output}):
        current = datetime.strptime(stamp, "%Y%m%d")
        if previous + timedelta(days=1) < current:
            group = stamp
        mapping[stamp] = group
        previous = current
    for key, row in output.items():
        row["run"] = mapping[key[1][:8]]
    return output


def predict(train, test, cue):
    """Use a weighted augmented design and solve by SVD, with an explicit intercept."""
    columns = [list(r["base_features"]) + ([r[cue]] if cue else []) for r in train]
    query = [list(r["base_features"]) + ([r[cue]] if cue else []) for r in test]
    x, z = np.array(columns), np.array(query)
    groups = Counter(r["run"] for r in train)
    w = np.array([1 / groups[r["run"]] for r in train])
    yy = np.array([r["y_deg"] for r in train])
    center = w @ x / w.sum()
    scale = np.sqrt(w @ ((x-center)**2) / w.sum())
    use = np.ptp(x, axis=0) > 0
    x[:, ~use], z[:, ~use], center[~use], scale[~use] = 0, 0, 0, 1
    fitted = np.column_stack((np.ones(len(x)), (x - center) / scale))
    test_design = np.column_stack((np.ones(len(z)), (z - center) / scale))
    root = np.sqrt(w)
    penalty = np.diag(np.r_[0, np.ones(x.shape[1])])
    design = np.vstack((fitted * root[:, None], penalty))
    outcome = np.r_[root * yy, np.zeros(penalty.shape[0])]
    coeff = np.linalg.lstsq(design, outcome, rcond=None)[0]
    if cue and coeff[-1] < 0:
        coeff = np.r_[np.linalg.lstsq(design[:, :-1], outcome, rcond=None)[0], 0]
    return (test_design @ coeff).clip(min=0)


def estimates(output):
    by_run = defaultdict(dict)
    for key, r in sorted(output.items()):
        if r["y_deg"] is not None:
            by_run[r["run"]][key] = r
    result = {}
    for name, held in sorted(by_run.items()):
        train = [r for run, cases in by_run.items() if run != name for r in cases.values()]
        for key, values in zip(held, zip(*(predict(train, list(held.values()), cue)
                                          for cue in (None, "recent_misfit", "older_misfit")))):
            result[key] = values
    return result, by_run


def means(rows, values):
    runs = defaultdict(list)
    for key, pred in values.items():
        runs[rows[key]["run"]].append(np.abs(pred - rows[key]["y_deg"]))
    return np.mean([np.mean(r, axis=0) for r in runs.values()], axis=0)


def check_cases(path, expected, predictions):
    primary = {}
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            key = row["site"], row["stretch"], int(row["target"]), int(row["issue_s"])
            assert key not in primary
            primary[key] = row
    assert primary.keys() == expected.keys(), (len(primary), len(expected),
                                              len(primary.keys() ^ expected.keys()))
    error = 0.0
    for key, row in expected.items():
        observed = primary[key]
        assert observed["run"] == row["run"]
        for name in ("donor", "future_n", "older_misfit", "recent_misfit"):
            assert float(observed[name]) == row[name], (key, name)
        for name in ("separations_deg", "base_features", "target_prefix_n", "donor_prefix_n",
                     "delay_peak_counts", "nearest_target_ms"):
            assert np.allclose(json.loads(observed[name]), row[name], rtol=0, atol=2e-12), (key, name)
        if row["y_deg"] is None:
            assert not observed["y_deg"]
            continue
        assert abs(float(observed["y_deg"])-row["y_deg"]) < 2e-12
        pred = predictions[key]
        fields = ("base", "recent", "old")
        error = max(error, *(abs(float(observed[f"pred_{f}"]) - v) for f, v in zip(fields, pred)))
        assert np.allclose([float(observed[f"loss_{f}"]) for f in fields],
                           np.abs(pred - row["y_deg"]), rtol=0, atol=2e-12), key
    assert error < 2e-12
    print(f"case-file agreement: {len(primary)} issues; max prediction delta {error:.2e}")


def main(case_file):
    rows = rebuild()
    predictions, grouped = estimates(rows)
    first = means(rows, predictions)
    assert (len(rows), len(predictions), len(grouped)) == (953, 835, 30)
    assert np.allclose(first, [0.100838, 0.100838, 0.101427], rtol=0, atol=5e-7)
    print(f"independent: {len(rows)} issues, {len(predictions)} scored, {len(grouped)} runs")
    print("independent MAE:", " / ".join(f"{x:.6f}" for x in first))
    run_losses = np.array([np.mean([np.abs(predictions[k] - r["y_deg"]) for k, r in group.items()], axis=0)
                           for _, group in sorted(grouped.items())])
    for rival, column, target in (("baseline", 0, (0.0, 0.0)), ("older", 2, (0.000044, 0.001419))):
        differences = run_losses[:, column] - run_losses[:, 1]
        generator = Random(4259)
        indices = np.array([generator.choices(range(len(differences)), k=len(differences))
                            for _ in range(10_000)])
        low, high = np.sort(differences[indices].mean(axis=1))[[249, 9749]]
        assert np.allclose([low, high], target, rtol=0, atol=5e-7)
        print(f"independent {rival} 95%: [{low:+.6f}, {high:+.6f}]")
    heavy = min(grouped, key=lambda key: (-len(grouped[key]), key))
    for label, sub in (("30-degree", {k: r for k, r in rows.items() if min(r["separations_deg"]) >= 30}),
                       ("omit largest", {k: r for k, r in rows.items() if r["run"] != heavy})):
        p, _ = estimates(sub)
        x = means(sub, p)
        print(f"independent {label}: {len(p)} scored; MAE " + " / ".join(f"{v:.6f}" for v in x))
    if case_file:
        check_cases(case_file, rows, predictions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    main(parser.parse_args().cases)

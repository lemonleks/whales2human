"""Frozen S06 pressure / S429C terminal search comparison. See plan.md."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from math import floor
import os
from pathlib import Path
import random
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

TAGS = ("sw14_106a", "sw14_114b", "sw15_061b", "sw15_078a", "sw15_085a",
        "sw15_090b", "sw15_097a", "sw15_100b", "sw16_103a", "sw16_134a")
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
CLICK_PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
ALIAS = {"sw16_134a": "sw16_134ad"}
MODES = ("primary", "quarantine", "no_long_gap")


@dataclass
class Pressure:
    native: np.ndarray
    fs: float
    on: int
    off: int
    seconds: np.ndarray


@dataclass
class Case:
    tag: str
    start: int
    stop: int
    t: int
    endpoint: float | None
    reason: str
    target: int | None = None
    features: tuple = ()
    cue: float | None = None
    earlier: float | None = None


def block_map():
    result = {}
    previous = None
    for tag in TAGS:
        year, day = int(tag[2:4]), int(tag[5:8])
        if previous is None or year != previous[0] or day - previous[1] > 3:
            block = tag[:8]
        result[tag] = block
        previous = year, day
    return result


BLOCK = block_map()


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def catalogue(path):
    prefixes = {tag[:8].encode() for tag in TAGS}
    marks = defaultdict(list)
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for line in handle:
            hasher.update(line)
            fields = line.split(None, 4)
            if len(fields) < 4:
                continue
            tag = fields[2].strip(b'"')
            if tag[:8] not in prefixes or len(tag) < 9 or tag == b"sw16_134a":
                continue
            try:
                t, depth = float(fields[1]), float(fields[3])
            except ValueError:
                continue
            if np.isfinite(t) and np.isfinite(depth):
                marks[tag.decode("ascii")].append((t, depth))
    if hasher.hexdigest() != CLICK_PIN:
        raise ValueError("unexpected click catalogue SHA-256")
    tracks = {}
    for tag, rows in marks.items():
        entries = np.array(sorted(rows))
        times, indices, counts = np.unique(entries[:, 0], return_index=True, return_counts=True)
        depth = entries[indices, 1].copy()
        for i in np.flatnonzero(counts > 1):
            depth[i] = np.median(entries[indices[i]:indices[i] + counts[i], 1])
        tracks[tag] = times, depth
    return tracks


def regular_gap(gaps):
    return (gaps >= 0.2) & (gaps <= 2)


def run_bounds(mask):
    changes = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return zip(changes[::2], changes[1::2])


def regular_marks(times):
    answer = np.zeros(len(times), dtype=bool)
    for low, high in run_bounds(regular_gap(np.diff(times))):
        if high - low >= 5:
            answer[low:high + 1] = True
    return answer


def quarantine(tracks):
    clean = {}
    suspect = {}
    for prefix in sorted({tag[:8] for tag in tracks}):
        day = {tag: times for tag, (times, _) in tracks.items() if tag.startswith(prefix)}
        hits = defaultdict(list)
        dropped = {tag: np.zeros(len(times), dtype=bool) for tag, times in day.items()}
        if len(day) >= 2:
            for tag, times in day.items():
                gaps = np.diff(times)
                ticks = np.rint(gaps / 0.005).astype(np.int64)
                for low, high in run_bounds(regular_gap(gaps)):
                    for i in range(low, high - 5):
                        key = tuple(ticks[i:i + 6])
                        hits[key].append((tag, i))
            for copies in hits.values():
                if len({tag for tag, _ in copies}) > 1:
                    for tag, i in copies:
                        dropped[tag][i:i + 7] = True
        for tag, times in day.items():
            clean[tag] = times[~dropped[tag]]
            suspect[tag] = int(dropped[tag].sum())
    return clean, suspect


def pressures(folder, sampler):
    def pinned_lines(name):
        revision = f"{BASE}:experiments/behaviour-labels/{name}"
        return subprocess.run(["git", "show", revision], cwd=ROOT, check=True,
                              capture_output=True, encoding="utf-8").stdout.splitlines()
    pins = {}
    for line in pinned_lines("inputs.sha256"):
        fields = line.split()
        if len(fields) == 2:
            sha, filename = fields
            pins[filename] = sha
    attachment = {row["tag"]: row for row in csv.DictReader(pinned_lines("deployments.csv"))}
    result = {}
    for tag in TAGS:
        name = tag + ("prh13.mat" if tag == "sw16_134a" else "prh10.mat")
        path = folder / name
        if digest(path) != pins[name]:
            raise ValueError(f"unexpected pressure SHA-256 for {name}")
        mat = s06.loadmat(path, repair=("faults", "end"), variable_names=["p", "fs"])
        native = mat["p"].astype(float).ravel()
        fs = float(mat["fs"].item())
        on = int(attachment[tag]["on_whale_s"])
        off = min(int(attachment[tag]["off_whale_s"]), s06.END.get(tag, float("inf")))
        result[tag] = sampler(tag, native, fs, on, off)
    return result


def pressure_seconds(tag, native, fs, on, off):
    s = np.arange(1, int((len(native) - 1) / fs) + 1)
    start = np.floor((s - 1) * fs).astype(int) + 1
    stop = np.floor(s * fs).astype(int) + 1
    valid = (s - 1 >= on) & (s < off)
    for low, high in s06.FAULTS.get(tag, ()):
        valid &= ~((s - 1 <= high + 1) & (s >= low - 1))
    z = np.full(len(s) + 1, np.nan)
    for width in sorted(set(stop - start)):
        use = valid & (stop - start == width)
        values = native[start[use, None] + np.arange(width)]
        medians = np.median(values, axis=1)
        medians[~np.isfinite(values).all(axis=1)] = np.nan
        z[s[use]] = medians
    return Pressure(native, fs, on, off, z)


def alignment(pressure, acoustic_tag, tracks):
    t, measured = tracks.get(acoustic_tag, (np.array([]), np.array([])))
    good = (t >= pressure.on) & (t < pressure.off)
    good &= (t >= 0) & (t * pressure.fs < len(pressure.native))
    for tag in TAGS:
        if ALIAS.get(tag, tag) == acoustic_tag:
            for low, high in s06.FAULTS.get(tag, ()):
                good &= ~((t >= low - 1) & (t <= high + 1))
            break
    match = pressure.native[np.floor(t[good] * pressure.fs).astype(int)]
    good_match = np.isfinite(match)
    residuals = np.abs(match[good_match] - measured[good][good_match])
    count = len(residuals)
    discrepancy = float(np.median(residuals)) if count else None
    return count, discrepancy


def motion_change(z, t):
    return float((2 * z[t - 10] - z[t] - z[t - 20]) / 10)


def slices_for_tag(tag, pressure, marks, extent, mode):
    z = pressure.seconds
    valid = np.isfinite(z)
    summary = Counter()
    cases = []
    earlier_durations = []
    for start, stop in run_bounds(valid & (z >= 20)):
        if np.max(z[start:stop]) < 250:
            continue
        summary["deep_dives"] += 1
        bracket = (start >= 15 and stop + 15 <= len(z)
                   and (z[start - 15:start] < 20).all() and (z[stop:stop + 15] < 20).all())
        if not bracket:
            summary["no_shallow_bracket"] += 1
        left, right = np.searchsorted(marks, [start, stop])
        clicks = marks[left:right]
        regular = clicks[regular_marks(clicks)]
        endpoint = float(regular[-1]) if len(regular) else None
        covered = len(extent) > 0 and extent[0] <= start and extent[-1] >= stop
        if not covered:
            summary["no_catalogue_bracket"] += 1
        if endpoint is None:
            summary["no_regular_endpoint"] += 1
        long_gap = False
        if endpoint is not None:
            a, b = np.searchsorted(clicks, [regular[0], regular[-1]])
            long_gap = bool((np.diff(clicks[a:b + 1]) >= 120).any())
        if long_gap:
            summary["dives_with_long_gap"] += 1
        deepest = np.maximum.accumulate(z[start:stop])
        for t in range(((start + 80 + 59) // 60) * 60, stop, 60):
            depth = z[t]
            maximum = deepest[t - start]
            speed = (z[t - 20] - depth) / 20
            earlier_speed = (z[t - 60] - z[t - 20]) / 40
            if depth < 100 or maximum < 250 or speed < 0.35 or earlier_speed < 0.20:
                continue
            summary["movement_candidates"] += 1
            end = np.searchsorted(clicks, t, side="right")
            past = clicks[:end]
            if len(past) < 6 or past[-1] < t - 2:
                summary["no_causal_train"] += 1
                continue
            past_regular = past[regular_marks(past)]
            if len(past_regular) == 0 or past_regular[-1] < t - 2:
                summary["no_causal_train"] += 1
                continue
            recent = past[np.searchsorted(past, t - 60, side="right"):]
            gaps = np.diff(recent)
            qualifying = gaps[regular_gap(gaps)]
            if len(qualifying) < 5:
                summary["not_enough_recent_gaps"] += 1
                continue
            row = Case(tag, int(start), int(stop), t, endpoint, "eligible")
            cases.append(row)
            if not bracket:
                row.reason = "no_shallow_bracket"
            elif not covered:
                row.reason = "no_catalogue_bracket"
            elif endpoint is None:
                row.reason = "no_regular_endpoint"
            elif t + 60 >= pressure.off or t + 60 >= len(z):
                row.reason = "right_censored"
            elif endpoint < t:
                row.reason = "endpoint_already_passed"
            elif mode == "no_long_gap" and long_gap:
                row.reason = "long_gap_sensitivity"
            if row.reason != "eligible":
                summary["issue_" + row.reason] += 1
                continue
            age = t - past_regular[0]
            previous = float(np.median(earlier_durations)) if earlier_durations else 0.0
            row.features = (depth, depth**2, maximum, age, age**2, (t - start) / 60,
                            (t - pressure.on) / 60, speed, earlier_speed, len(recent),
                            int((recent > t - 10).sum()), float(np.median(qualifying)),
                            t - past[-1], previous, int(not earlier_durations))
            row.target = int(t <= endpoint < t + 60)
            row.cue, row.earlier = motion_change(z, t), motion_change(z, t - 60)
        if bracket and covered and endpoint is not None:
            earlier_durations.append(endpoint - regular[0])
    return cases, summary


def weights(rows):
    dives = Counter((row.tag, row.start) for row in rows)
    by_block = Counter(BLOCK[tag] for tag, _ in dives)
    return np.array([1 / (len(by_block) * by_block[BLOCK[row.tag]] * dives[row.tag, row.start])
                     for row in rows])


def model(train, test, variant, optimizer):
    def matrix(rows):
        return np.array([r.features + ((getattr(r, variant),) if variant else ()) for r in rows])

    a, b = matrix(train), matrix(test)
    weight = weights(train)
    constant = (a == a[0]).all(axis=0)
    mean = np.average(a, axis=0, weights=weight)
    scale = np.sqrt(np.average((a - mean)**2, axis=0, weights=weight))
    scale[constant] = 1
    a, b = (a - mean) / scale, (b - mean) / scale
    a[:, constant] = b[:, constant] = 0
    a = np.column_stack((np.ones(len(train)), a))
    b = np.column_stack((np.ones(len(test)), b))
    y = np.array([row.target for row in train])
    coef = optimizer(a, y, weight)
    return expit(b @ coef), float(coef[-1]) if variant else None


def fit(a, y, weight):
    def value(beta):
        linear = a @ beta
        ridge = beta.copy()
        ridge[0] = 0
        return (np.sum(weight * (np.logaddexp(0, linear) - y * linear)) + 0.005 * (ridge @ ridge),
                a.T @ (weight * (expit(linear) - y)) + 0.01 * ridge)

    fitted = minimize(value, np.zeros(a.shape[1]), jac=True, method="BFGS",
                      options={"gtol": 1e-9, "maxiter": 500})
    if np.max(np.abs(value(fitted.x)[1])) > 1e-6:
        raise RuntimeError(f"gradient too large: {fitted.message}")
    return fitted.x


def prediction_summary(rows, optimizer):
    predictions, coefficients = [], {}
    groups = list(dict.fromkeys(BLOCK.values()))
    for index, group in enumerate(groups):
        if index < 3:
            continue
        train = [r for r in rows if BLOCK[r.tag] in groups[:index] and r.target is not None]
        test = [r for r in rows if BLOCK[r.tag] == group and r.target is not None]
        if not test or len({r.target for r in train}) < 2:
            continue
        base, _ = model(train, test, None, optimizer)
        cue, cue_beta = model(train, test, "cue", optimizer)
        early, _ = model(train, test, "earlier", optimizer)
        coefficients[group] = cue_beta
        for row, weight, p0, p1, p2 in zip(test, weights(test), base, cue, early):
            predictions.append((row, float(weight), (float(p0), float(p1), float(p2))))
    by_groups = {}
    for group in coefficients:
        these = [(row, weight, ps) for row, weight, ps in predictions if BLOCK[row.tag] == group]
        y = np.array([row.target for row, _, _ in these])
        p = np.array([ps for _, _, ps in these])
        w = np.array([weight for _, weight, _ in these])
        loss = np.average((p - y[:, None])**2, axis=0, weights=w)
        by_groups[group] = {"n": len(these), "positives": int(y.sum()),
                            "dives": len({(row.tag, row.start) for row, _, _ in these}),
                            "losses": loss.tolist(), "gain": float(loss[0] - loss[1]),
                            "coefficient": coefficients[group],
                            "misses": ((p >= .5) != y[:, None]).sum(axis=0).tolist()}
    if by_groups:
        losses = np.mean([g["losses"] for g in by_groups.values()], axis=0).tolist()
        gains = [g["gain"] for g in by_groups.values()]
        rng = random.Random(43)
        sampled = sorted(sum(rng.choices(gains, k=len(gains))) / len(gains) for _ in range(4999))
        ci = [sampled[floor(4998 * p)] for p in (0.025, 0.975)]
        omitted = {group: float(np.mean([x["gain"] for k, x in by_groups.items() if k != group]))
                   for group in by_groups} if len(by_groups) > 1 else {}
    else:
        losses, ci, omitted = [None, None, None], None, {}
    dive_classes = [len({(row.tag, row.start) for row, _, _ in predictions if row.target == y})
                    for y in (0, 1)]
    dives = len({(row.tag, row.start) for row, _, _ in predictions})
    support = len(by_groups) >= 5 and dives >= 30 and min(dive_classes) >= 15
    summary = {"n": len(predictions), "losses": losses, "interval": ci,
               "gain": losses[0] - losses[1] if by_groups else None,
               "dives": dives, "dive_classes": dive_classes,
               "groups": by_groups, "omissions": omitted, "support": support}
    return summary, predictions


def evaluate(tracks, movement, extractor, optimizer):
    clean, removed = quarantine(tracks)
    alignment_by_tag = {}
    cases = {mode: [] for mode in MODES}
    coverage = {mode: {} for mode in MODES}
    for tag, p in movement.items():
        a = ALIAS.get(tag, tag)
        n, delta = alignment(p, a, tracks)
        alignment_by_tag[tag] = {"count": n, "median_m": delta}
        if n < 100 or delta is None or delta > 2:
            continue
        extent = tracks[a][0]
        for mode in MODES:
            rows, counts = extractor(tag, p, clean[a] if mode == "quarantine" else extent, extent, mode)
            cases[mode].extend(rows)
            coverage[mode][tag] = dict(counts)
    scored = {m: prediction_summary(cases[m], optimizer) for m in MODES}
    result = {m: s for m, (s, _) in scored.items()}
    p = result["primary"]
    if not p["support"]:
        verdict = "UNRESOLVED_COVERAGE"
    elif not (p["gain"] >= .005 and p["interval"][0] > 0 and
              sum(g["coefficient"] > 0 for g in p["groups"].values()) > len(p["groups"]) / 2 and
              p["losses"][1] < p["losses"][2] and min(p["omissions"].values()) > 0):
        verdict = "UNSUPPORTED"
    elif not all(result[m]["support"] and result[m]["gain"] > 0 for m in MODES[1:]):
        verdict = "UNRESOLVED_ROBUSTNESS"
    else:
        verdict = "CANDIDATE_PRECURSOR"
    pkey = {(r.tag, r.t): r.endpoint for r in cases["primary"] if r.target is not None}
    qkey = {(r.tag, r.t): r.endpoint for r in cases["quarantine"] if r.target is not None}
    result.update(verdict=verdict, alignment=alignment_by_tag, coverage=coverage,
                  removed=removed, quarantine_changes={"absent": len(pkey.keys() - qkey.keys()),
                  "added": len(qkey.keys() - pkey.keys()),
                  "endpoint_changed": sum(pkey[k] != qkey[k] for k in pkey.keys() & qkey.keys())})
    return result, cases, scored


def save_cases(path, cases, scored):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("mode", "tag", "block", "start", "stop", "issue", "endpoint", "reason",
                         "target", "features_in_plan_order", "cue", "earlier", "group_weight",
                         "pooled_weight", "rival", "recent", "earlier_forecast"))
        for mode, rows in cases.items():
            group_count = len(scored[mode][0]["groups"])
            estimates = {(r.tag, r.t): (w, w / group_count, *ps) for r, w, ps in scored[mode][1]}
            for r in rows:
                writer.writerow((mode, r.tag, BLOCK[r.tag], r.start, r.stop, r.t, r.endpoint, r.reason,
                                 r.target, json.dumps(r.features), r.cue, r.earlier,
                                 *estimates.get((r.tag, r.t), ("", "", "", "", ""))))


def brief(result):
    for mode in MODES:
        summary = result[mode]
        numbers = summary["losses"]
        loss = " / ".join(f"{x:.6f}" for x in numbers) if numbers[0] is not None else "NA"
        print(f"{mode}: {summary['n']} forecasts, {summary['dives']} dives, "
              f"{len(summary['groups'])} groups; Brier {loss}")
    print(result["verdict"])


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clicks", type=Path, required=True)
    parser.add_argument("--sensors", type=Path, required=True)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--cases", type=Path)
    return parser.parse_args()


def main():
    args = arguments()
    result, cases, scored = evaluate(catalogue(args.clicks), pressures(args.sensors, pressure_seconds),
                                     slices_for_tag, fit)
    brief(result)
    if args.json:
        args.json.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if args.cases:
        save_cases(args.cases, cases, scored)


if __name__ == "__main__":
    main()

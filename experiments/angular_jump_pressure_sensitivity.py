"""Recalculate T-2042 with repaired pressure and estimated release bounds."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import json
import math
import os
from pathlib import Path
import re
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import angular_jump_pressure as original
import angular_jump_pressure_check as independent

RELEASES = Path(__file__).resolve().parent / "behaviour-labels" / "deployments.csv"
RELEASES_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
VERSIONS = ("original", "mended", "release end", "both")


def pressure_faults(pressure, fs, check=False):
    finite = np.isfinite(pressure)
    p = np.where(finite, pressure, 0)
    one_second = round(fs)
    width = int(5 * fs) | 1
    bad = ~finite | (p < -5) | (p > 2000)
    if check:
        half = width // 2
        padded = np.pad(p, half, mode="symmetric")
        frames = np.lib.stride_tricks.sliding_window_view(padded, width)
        for start in range(0, len(p), 20000):
            block = slice(start, start + 20000)
            bad[block] |= abs(p[block] - np.median(frames[block], axis=1)) > 5
        for start in np.flatnonzero(abs(p[one_second:] - p[:-one_second]) > 10):
            bad[start:start + one_second + 1] = True
    else:
        bad |= abs(p - median_filter(p, size=width, mode="reflect")) > 5
        starts = np.flatnonzero(abs(p[one_second:] - p[:-one_second]) > 10)
        delta = np.zeros(len(p) + 1, dtype=int)
        delta[starts] += 1
        delta[starts + one_second + 1] -= 1
        bad |= np.cumsum(delta[:-1]) > 0
    hits = np.flatnonzero(bad)
    return [(int(block[0]), int(block[-1])) for block in
            np.split(hits, np.flatnonzero(np.diff(hits) >= 10 * fs) + 1) if len(block)]


def repair(p, faults, fs, check=False):
    good = np.ones(len(p), dtype=bool)
    for first, last in faults:
        good[max(0, first - round(fs)):last + round(fs) + 1] = False
    i = np.arange(len(p))
    kept = i[good]
    if not len(kept):
        raise ValueError("No unchanged pressure samples for interpolation")
    changed = i[~good]
    result = p.copy()
    if check:
        j = np.searchsorted(kept, changed)
        left = kept[np.maximum(j - 1, 0)]
        right = kept[np.minimum(j, len(kept) - 1)]
        weight = (changed - left) / np.maximum(1, right - left)
        result[changed] = p[left] + (p[right] - p[left]) * weight
        # Clamp endpoint intervals with a single unchanged neighbor.
        result[changed[left == right]] = p[left[left == right]]
    else:
        result[changed] = np.interp(changed, kept, p[good])
    return result, good


def rotation_steps(angles, check):
    clean = np.where(np.isfinite(angles), angles, 0)
    if check:
        from scipy.spatial.transform import Rotation
        yaw, pitch, roll = clean.T
        rs = (Rotation.from_rotvec(yaw[:, None] * [0, 0, 1]) *
              Rotation.from_rotvec(-pitch[:, None] * [0, 1, 0]) *
              Rotation.from_rotvec(roll[:, None] * [1, 0, 0]))
        quaternion = rs.as_quat()
        dots = np.einsum("ij,ij->i", quaternion[:-1], quaternion[1:])
    else:
        quaternion = original.angles_q(clean)
        dots = np.sum(quaternion[:-1] * quaternion[1:], axis=1)
    return 2 * np.degrees(np.arccos(np.clip(abs(dots), 0, 1)))


def profile(p, angles, angular):
    finite = np.isfinite(p) & np.isfinite(angles).all(axis=1)
    paired = finite[:-1] & finite[1:]
    angular = np.where(paired, angular, np.nan)
    pressure = np.where(paired, abs(np.diff(p)), np.nan)
    out_angle = angular > original.robust_cut(angular[600:-600])
    out_pressure = pressure > original.robust_cut(pressure[600:-600])
    joint = out_angle & (np.r_[False, out_pressure[:-1]] | out_pressure | np.r_[out_pressure[1:], False])
    return {"p": p, "a": angles, "n": len(p), "finite": finite, "ang": angular,
            "ok": finite, "ad": angular, "ao": out_angle, "po": out_pressure, "joint": joint}


def pair_events(x, rows, check, origin=0):
    starts = sorted({math.floor(r["time"] * 10) - origin for r in rows})
    records = []
    for row in rows:
        i = math.floor(row["time"] * 10) - origin
        if i < 600 or i + 10 >= x["n"] - 600:
            continue
        outcome = independent.outcome if check else original.window_y
        event = outcome(x, i)
        if event is None:
            continue
        if check:
            matches = independent.controls(x, i, starts)
            indexes = [r[2] for r in matches or []]
        else:
            matches = original.select_controls(x, i, starts)
            indexes = [r[2] for r in matches or []]
        if indexes:
            controls = [outcome(x, j) for j in indexes]
            records.append({"tag": row["tag"], "date": row["date"], "line": row["line"],
                            "i": i + origin, "ctrl": [j + origin for j in indexes],
                            "outcomes": {"0.0": (event, controls)}})
    return records


def edges(x):
    i = np.arange(x["n"] - 1)
    dist = np.minimum(i, len(i) - 1 - i)
    counts = {}
    for label, region in (("0–5", dist <= 50), ("5–60", (dist > 50) & (dist <= 600)),
                          (">60", dist > 600)):
        valid = region & np.isfinite(x["ang"])
        counts[label] = np.array([valid.sum(), (valid & x["ao"]).sum(), (valid & x["joint"]).sum()])
    return counts


def summarize(records, edge_rates, check):
    if check:
        average, dates = independent.summarize(records)
    else:
        average, dates, _, _ = original.aggregate(records)
    tally = Counter(r["tag"] for r in records)
    call = np.array([r["outcomes"]["0.0"][0] for r in records]).sum(axis=0).tolist()
    control = np.array([r["outcomes"]["0.0"][1] for r in records]).sum(axis=(0, 1)).tolist()
    return {"events": len(records), "calls_joint_angle_pressure": call,
            "controls_joint_angle_pressure": control, "date_contrast": average, "dates": dates,
            "leave_one_date_out": {date: float(np.mean([v for other, v in dates.items() if other != date]))
                                   for date in dates},
            "event_count_by_tag": dict(sorted(tally.items())),
            "edges_total_angle_joint": {name: value.tolist() for name, value in edge_rates.items()}}


def run(data, check=False, wear_start=False):
    s19a = data / "S19A" / "retagged.csv"
    if original.digest(s19a) != original.S19A_HASH or original.digest(RELEASES) != RELEASES_HASH:
        raise ValueError("S19A or release table hash mismatch")
    with RELEASES.open(encoding="utf-8", newline="") as stream:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(stream)}
    versions = (*VERSIONS, "both wear bounds") if wear_start else VERSIONS
    by_tag = defaultdict(list)
    for row in original.load_annotations(s19a):
        by_tag[row["tag"]].append(row)
    records = {key: [] for key in versions}
    edge = {key: defaultdict(lambda: np.zeros(3, dtype=int)) for key in versions}
    fault = None
    for name, pin in sorted(original.S06_HASHES.items()):
        path = data / "S06" / name
        if original.digest(path) != pin:
            raise ValueError(f"S06 hash mismatch: {name}")
        tag = "sw" + re.match(r"sw\d+_(\w+)prh\d+\.mat$", name)[1]
        if tag in original.RELEASE_UNKNOWN_CLOCK or tag not in by_tag or not name.endswith("prh10.mat"):
            continue
        d = loadmat(path, squeeze_me=True, variable_names=["p", "head", "pitch", "roll", "fs"])
        p = np.asarray(d["p"], dtype=float)
        fs = float(d["fs"])
        if fs != 10:
            raise ValueError(f"Unexpected sample rate in {name}")
        angles = np.column_stack([d[key] for key in ("head", "pitch", "roll")])
        p, angles = p[:len(angles)], angles[:len(p)]
        steps = rotation_steps(angles, check)
        faults = pressure_faults(p, fs, check)
        mended, kept = repair(p, faults, fs, check)
        on, off = wear[name[:9]]
        end = min(len(p), int(off * fs))
        variants = [("original", p, 0, len(p)), ("mended", mended, 0, len(p)),
                    ("release end", p, 0, end), ("both", mended, 0, end)]
        if wear_start:
            variants.append(("both wear bounds", mended, int(on * fs), end))
        for key, values, origin, limit in variants:
            x = profile(values[origin:limit], angles[origin:limit], steps[origin:limit - 1])
            records[key].extend(pair_events(x, by_tag[tag], check, origin))
            for interval, counts in edges(x).items():
                edge[key][interval] += counts
        if tag == "sw119b":
            fault = {"raw_fault_seconds": [[a / fs, b / fs] for a, b in faults if a <= 10212 <= b],
                     "replaced_sample_10212": not bool(kept[10212])}

    report = {key: summarize(records[key], edge[key], check) for key in versions}
    baseline = {row["line"]: row for row in records["original"]}
    for key in versions[1:]:
        changed = {r["line"]: r for r in records[key]}
        report[key]["removed_by_tag"] = dict(Counter(baseline[n]["tag"] for n in baseline.keys() - changed.keys()))
        report[key]["added_by_tag"] = dict(Counter(changed[n]["tag"] for n in changed.keys() - baseline.keys()))
        report[key]["changed_matches"] = sum(r["ctrl"] != baseline[n]["ctrl"]
                                             for n, r in changed.items() if n in baseline)
        report[key]["lost_joint_calls"] = [
            {"tag": r["tag"], "start_sample": r["i"]} for n, r in baseline.items()
            if r["outcomes"]["0.0"][0][0] and n in changed and not changed[n]["outcomes"]["0.0"][0][0]
        ]
    report["sw119b_fault"] = fault
    return report


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, metavar="DATA")
    parser.add_argument("--check", action="store_true", help="Independent fault, interpolation, rotation and match arithmetic")
    parser.add_argument("--wear-start", action="store_true",
                        help="Also test repaired pressure with both estimated wear bounds")
    args = parser.parse_args()
    print(json.dumps(run(args.data, args.check, args.wear_start), ensure_ascii=False, indent=2, allow_nan=False))

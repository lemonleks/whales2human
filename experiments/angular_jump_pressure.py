#!/usr/bin/env python3
"""Exploratory S06 short-bin angular/pressure coincidence audit (T-2042)."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation


S06_HASHES = {
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}
S19A_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SUSPECT = {"sw106b", "sw114b", "sw119b"}
RELEASE_UNKNOWN_CLOCK = {"sw133a"}
LAGS = tuple(range(12, 121, 6))
MONTHS = {"מרץ": 3, "מאי": 5}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def date_key(raw: str) -> str:
    bits = raw.strip().split("-")
    if len(bits) != 3:
        raise ValueError(f"unrecognized date: {raw!r}")
    d, month, year = bits
    m = int(month) if month.isdigit() else MONTHS.get(month)
    if m is None:
        raise ValueError(f"unrecognized Hebrew month: {raw!r}")
    return datetime(int(year), m, int(d)).date().isoformat()


def finite_float(s: str) -> float:
    try:
        x = float(s)
        return x if math.isfinite(x) else math.nan
    except (TypeError, ValueError):
        return math.nan


def load_annotations(path: Path):
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row.get("Tag", "").strip().lower()
            t = finite_float(row.get("TsTo", ""))
            n = finite_float(row.get("nClicks", ""))
            if not tag or not math.isfinite(t) or not math.isfinite(n) or n < 2:
                continue
            rows.append({"line": line, "tag": tag, "time": t,
                         "date": date_key(row["Date"]), "rec": row.get("REC", ""),
                         "key": (tag, row.get("REC", ""), row.get("TsTo", ""))})
    unique = {}
    for r in rows:
        unique.setdefault(r["key"], r)
    return list(unique.values())


def angles_q(angles: np.ndarray) -> np.ndarray:
    a = angles.copy()
    a[:, 1] *= -1.0
    return Rotation.from_euler("ZYX", a).as_quat()


def robust_cut(x: np.ndarray) -> float:
    z = x[np.isfinite(x)]
    if not len(z):
        return math.inf
    med = float(np.median(z))
    mad = float(np.median(np.abs(z - med)))
    return med + 6.0 * 1.4826 * mad


def profile(path: Path):
    mat = loadmat(path, squeeze_me=True, variable_names=["p", "head", "pitch", "roll", "fs"])
    fs = float(mat["fs"])
    if fs != 10.0:
        return fs, None
    p = np.asarray(mat["p"], dtype=float).reshape(-1)
    a = np.column_stack([np.asarray(mat[k], dtype=float).reshape(-1)
                         for k in ("head", "pitch", "roll")])
    n = min(len(p), len(a))
    p, a = p[:n], a[:n]
    finite = np.isfinite(p) & np.isfinite(a).all(axis=1)
    a[~np.isfinite(a)] = 0.0
    q = angles_q(a)
    dot = np.sum(q[1:] * q[:-1], axis=1)
    ang = 2.0 * np.degrees(np.arccos(np.clip(np.abs(dot), 0.0, 1.0)))
    pstep = np.abs(np.diff(p))
    stepok = finite[:-1] & finite[1:]
    ang[~stepok] = np.nan
    pstep[~stepok] = np.nan
    interior = (np.arange(n - 1) >= 600) & (np.arange(n - 1) < n - 601)
    ath = robust_cut(ang[interior])
    pth = robust_cut(pstep[interior])
    ao = np.isfinite(ang) & (ang > ath)
    po = np.isfinite(pstep) & (pstep > pth)
    joint = ao & (np.r_[False, po[:-1]] | po | np.r_[po[1:], False])
    return fs, {"p": p, "a": a, "finite": finite, "ang": ang,
                "pstep": pstep, "ao": ao, "po": po, "joint": joint,
                "ath": ath, "pth": pth, "n": n}


def window_y(x, i: int):
    if i < 20 or i + 10 >= len(x["finite"]):
        return None
    if not x["finite"][i - 20:i + 11].all():
        return None
    return bool(x["joint"][i:i + 10].any()), bool(x["ao"][i:i + 10].any()), bool(x["po"][i:i + 10].any())


def pitch_diff(a: float, b: float) -> float:
    return abs((a - b + np.pi) % (2 * np.pi) - np.pi)


def features(x, i: int):
    return (x["p"][i], float(x["a"][i, 1]),
            float(np.nansum(x["ang"][i - 20:i])),
            float((x["p"][i] - x["p"][i - 20]) / 2.0))


def select_controls(x, i, starts):
    cands = []
    fs = 10.0
    for lag in LAGS:
        j = i - lag * int(fs)
        if j < 600 or j + 10 >= x["n"] - 600:
            continue
        if any(abs(j - k) <= 4 * fs for k in starts):
            continue
        y = window_y(x, j)
        if y is None:
            continue
        a, b = features(x, i), features(x, j)
        dist = abs(a[0] - b[0]) / 10.0 + pitch_diff(a[1], b[1]) / math.radians(15) + abs(a[2] - b[2]) / 5.0 + abs(a[3] - b[3])
        cands.append((round(dist, 8), lag, j, y))
    cands.sort(key=lambda z: (z[0], z[1], z[2]))
    return cands[:4] if len(cands) >= 4 else None


def aggregate(events, excluded_tags=frozenset(), shift=0.0):
    by_tag = defaultdict(list)
    for e in events:
        if e["tag"] in excluded_tags:
            continue
        ey, cy = e["outcomes"][str(shift)]
        if ey is None or cy is None:
            continue
        by_tag[(e["date"], e["tag"])].append((ey[0], float(np.mean([y[0] for y in cy])), ey[1], float(np.mean([y[1] for y in cy])), ey[2], float(np.mean([y[2] for y in cy]))))
    by_date = defaultdict(list)
    for (date, tag), rows in by_tag.items():
        by_date[date].append(float(np.mean([r[0] - r[1] for r in rows])))
    scores = {d: float(np.mean(v)) for d, v in sorted(by_date.items())}
    primary = float(np.mean(list(scores.values()))) if scores else math.nan
    omit = {d: float(np.mean([v for k, v in scores.items() if k != d])) for d in scores if len(scores) > 1}
    return primary, scores, omit, by_tag


def run(root: Path):
    s06 = root / "S06"
    s19a = root / "S19A" / "retagged.csv"
    for name, expected in S06_HASHES.items():
        path = s06 / name
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"S06 hash mismatch or missing: {name}")
    if digest(s19a) != S19A_HASH:
        raise ValueError("S19A hash mismatch")
    ann = load_annotations(s19a)
    by_tag = defaultdict(list)
    for r in ann:
        by_tag[r["tag"]].append(r)
    events, prof_meta, edge = [], {}, {}
    # Post-review diagnostic. Keep all original event/control matches.
    probe_offsets = tuple(range(-3, 5))
    angular_by_tag = defaultdict(list)
    joint_bins = set()
    positive_windows = defaultdict(list)
    for name in sorted(S06_HASHES):
        m = re.match(r"sw\d+_(\w+)prh\d+\.mat$", name)
        tag = "sw" + m.group(1)
        fs, x = profile(s06 / name)
        if x is None:
            prof_meta[tag] = {"file": name, "fs": fs, "use": "descriptive only; unmatched sample rate"}
            continue
        if tag in RELEASE_UNKNOWN_CLOCK:
            prof_meta[tag] = {"file": name, "fs": fs, "use": "excluded; known clock issue"}
            continue
        rows = by_tag.get(tag, [])
        if not rows:
            prof_meta[tag] = {"file": name, "fs": fs, "use": "no S19A tag rows"}
            continue
        starts = sorted(set(int(math.floor(r["time"] * fs)) for r in rows))
        prof_meta[tag] = {"file": name, "fs": fs, "use": "primary", "rows": len(rows),
                          "dates": sorted({r["date"] for r in rows}), "n": x["n"],
                          "angle_cut_deg": x["ath"], "pressure_cut_m": x["pth"],
                          "edge_excluded": 0, "nonfinite_excluded": 0,
                          "insufficient_controls": 0, "scored": 0}
        bins = {"0-5": [], ">5-60": [], ">60": []}
        nstep = x["n"] - 1
        for j in range(nstep):
            if not math.isfinite(x["ang"][j]):
                continue
            dist = min(j / fs, (nstep - 1 - j) / fs)
            key = "0-5" if dist <= 5 else (">5-60" if dist <= 60 else ">60")
            bins[key].append((bool(x["ao"][j]), bool(x["joint"][j])))
        edge[tag] = {k: {"n": len(v), "angular": sum(a for a, _ in v), "joint": sum(j for _, j in v)} for k, v in bins.items()}
        for r in rows:
            i = int(math.floor(r["time"] * fs))
            if i < 600 or i + 10 >= x["n"] - 600:
                prof_meta[tag]["edge_excluded"] += 1
                continue
            if window_y(x, i) is None:
                prof_meta[tag]["nonfinite_excluded"] += 1
                continue
            controls = select_controls(x, i, starts)
            if controls is None:
                prof_meta[tag]["insufficient_controls"] += 1
                continue
            control_i = [c[2] for c in controls]
            starts_by_shift = [i + int(fs * sec) for sec in probe_offsets]
            angular_by_tag[r["date"], tag].append(
                [bool(x["ao"][a:a + 10].any()) for a in starts_by_shift])
            hits = np.flatnonzero(x["joint"][i:i + 10]) + i
            if len(hits):
                positive_windows[tag].append((int(hits[0]), int(hits[-1])))
                joint_bins.update((tag, int(j)) for j in hits)
            offsets = (0.0, -0.5, -0.1, 0.1, 0.5)
            outcomes = {}
            for shift in offsets:
                di = int(round(shift * fs))
                ey = window_y(x, i + di)
                cy = [window_y(x, j + di) for j in control_i]
                if ey is None or any(y is None for y in cy):
                    outcomes[str(shift)] = (None, None)
                else:
                    outcomes[str(shift)] = (ey, cy)
            if outcomes["0.0"] == (None, None):
                continue
            events.append({"tag": tag, "date": r["date"], "line": r["line"], "time": r["time"], "i": i,
                           "fs": fs, "outcomes": outcomes,
                           "control_lags": [c[1] for c in controls],
                           "control_distances": [c[0] for c in controls]})
            prof_meta[tag]["scored"] += 1
    primary, dates, omit, by_tag_score = aggregate(events)
    shifts = {}
    for s in (-0.5, -0.1, 0.1, 0.5):
        shifts[str(s)] = aggregate(events, shift=s)[0]
    clean = aggregate(events, excluded_tags=SUSPECT)[0]
    # Paired outcome rates at real starts and in selected controls.
    event_y, control_y = [], []
    rows_detail = []
    for e in events:
        ey, cy = e["outcomes"]["0.0"]
        event_y.append(ey)
        control_y.extend(cy)
        rows_detail.append({"date": e["date"], "tag": e["tag"], "s19a_line": e["line"],
                            "sample": e["i"], "event": ey, "control_lags": e["control_lags"],
                            "control_distances": e["control_distances"], "controls": cy})
    # A hit can fall in two call windows. Count linked windows once,
    # using the first and last joint hit in each window on a given tag.
    clusters = 0
    for spans in positive_windows.values():
        last = -1
        for first, end in sorted(spans):
            clusters += int(first > last)
            last = max(end, last)

    # Average within tag, within date, then equally across dates.
    date_angular = {}
    for date in dates:
        tag_rates = [np.mean(rows, axis=0) for (d, _), rows in angular_by_tag.items() if d == date]
        date_angular[date] = np.mean(tag_rates, axis=0)
    angular_diff = {}
    for date in dates:
        by_tag = [np.mean([r[2] - r[3] for r in rows])
                  for (d, _), rows in by_tag_score.items() if d == date]
        angular_diff[date] = float(np.mean(by_tag))
    angular_rates = np.mean(list(date_angular.values()), axis=0)
    local_positive = sum(int(v[3] > np.mean(v[[0, 1, 5, 6]])) for v in date_angular.values())
    output = {
        "post_review": {
            "angular_rates_by_window_start_s": dict(zip(map(str, probe_offsets), angular_rates.tolist())),
            "angular_call_minus_control_by_date": angular_diff,
            "dates_above_mean_of_minus3_minus2_plus2_plus3": local_positive,
            "unique_joint_tag_bins_in_call_windows": len(joint_bins),
            "unique_first_joint_tag_bins": sum(
                len({first for first, _ in spans}) for spans in positive_windows.values()),
            "call_window_groups_sharing_joint_hits": clusters,
        },
        "plan_commit": "b323c7929d1d991a3ebfe3ffbb79dc84ac2e021c",
        "date_normalization_commit": "17b6260585a2ec6d0b1aa2d3025366aeae88007b",
        "profile_inventory": prof_meta,
        "event_count": len(events),
        "tag_count": len(by_tag_score),
        "date_count": len(dates),
        "date_balanced_joint_difference": primary,
        "date_differences": dates,
        "leave_one_date_out": omit,
        "timing_perturbations": shifts,
        "without_known_bad_axis_sign_tags": clean,
        "event_joint_rate": float(np.mean([x[0] for x in event_y])) if event_y else math.nan,
        "control_joint_rate": float(np.mean([x[0] for x in control_y])) if control_y else math.nan,
        "event_angle_rate": float(np.mean([x[1] for x in event_y])) if event_y else math.nan,
        "control_angle_rate": float(np.mean([x[1] for x in control_y])) if control_y else math.nan,
        "event_pressure_rate": float(np.mean([x[2] for x in event_y])) if event_y else math.nan,
        "control_pressure_rate": float(np.mean([x[2] for x in control_y])) if control_y else math.nan,
        "edge_bins": edge,
        "matches": rows_detail,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I experiments/angular_jump_pressure.py DATA")
    run(Path(sys.argv[1]))

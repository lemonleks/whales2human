"""Score the frozen matched dive-leg plan. External inputs and audit output only."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
import os
from pathlib import Path
from runpy import run_path
from statistics import mean, stdev

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linear_sum_assignment
from scipy.stats import t


HERE = Path(__file__).resolve().parent
PANEL = {
    "106a": "2014-04-16", "114b": "2014-04-24", "119b": "2014-04-29",
    "061b": "2015-03-02", "078a": "2015-03-19", "085a": "2015-03-26",
    "090b": "2015-03-31", "097a": "2015-04-07", "100b": "2015-04-10",
    "103a": "2016-04-12", "115b": "2016-04-24", "134a": "2016-05-13",
}
# W02 suspected release times, in file seconds, for the panel.
RELEASE = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
           "078a": 35600, "085a": 34260, "090b": 32485}
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Input SHA-256 mismatch: {path.name}")


def sources(table, folder):
    manifest = run_path(str(HERE.parent / "check_inputs.py"))["manifest"]("dive-depth.sha256")
    pressure_credit = run_path(str(HERE.parent / "pressure-tempo" / "score.py"))
    verify(table, manifest[S19A])
    with table.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    disputed = pressure_credit["disputed"](rows)
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        tag = row["Tag"][2:]
        if tag not in PANEL:
            continue
        day, month, year = row["Date"].split("-")
        month = pressure_credit["MONTH"].get(month, month)
        if f"{year}-{int(month):02}-{int(day):02}" != PANEL[tag]:
            raise ValueError(f"Unexpected source date for {tag}")
        if row["Focal"] and float(row["Focal"]) == 1 and row["guy_coda_type"] == "1+1+3":
            groups[tag].append((index + 2, index in disputed, row))
    for tag, date in PANEL.items():
        name = f"sw{date[2:4]}_{tag}prh{'13' if tag == '134a' else '10'}.mat"
        path = folder / name
        verify(path, manifest[f"S06/{name}"])
        data = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        pressure = data["p"]
        fs = float(data["fs"])
        if pressure.ndim != 1 or fs != (12.5 if tag == "134a" else 10):
            raise ValueError(f"Unexpected depth data: {name}")
        if tag in RELEASE:
            pressure = pressure[:math.floor((RELEASE[tag] - 30) * fs)]
        if not np.isfinite(pressure).all():
            raise ValueError(f"Nonfinite depth samples: {name}")
        yield tag, date, fs, pressure, groups[tag]


def dives(depth, fs):
    surface = depth <= 5
    edges = np.flatnonzero(np.diff(surface, prepend=False, append=False))
    runs = [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a >= 30 * fs]
    return [(end, start) for (_, end), (start, _) in zip(runs, runs[1:])
            if depth[end:start].max() >= 30]


def parse_mark(row):
    try:
        values = float(row["TsTo"]), float(row["Duration"])
        return values if int(row["nClicks"]) == 5 and all(map(math.isfinite, values)) else None
    except (TypeError, ValueError):
        return None


def select(fs, pressure, rows):
    depth = np.concatenate((np.full(4, np.nan), np.median(
        np.lib.stride_tricks.sliding_window_view(pressure, 5), axis=1
    )))
    spells = dives(depth, fs)
    starts = [left for left, _ in spells]
    audit = {}
    for loc, disputed, row in rows:
        entry = {}
        audit[loc] = entry
        mark = parse_mark(row)
        if disputed:
            entry["status"] = "disputed"
        elif mark is None or mark[0] < 0 or mark[1] <= 0:
            entry["status"] = "malformed"
        else:
            onset, duration = mark
            now = math.floor(fs * onset)
            earlier10 = math.floor(fs * (onset - 10))
            earlier30 = math.floor(fs * (onset - 30))
            last = math.floor(fs * (onset + duration))
            if earlier30 < 4 or last >= len(depth):
                entry["status"] = "coverage"
                continue
            entry["depth"] = float(depth[now])
            if not 5 <= depth[now] <= 100:
                entry["status"] = "depth"
                continue
            dive = int(np.searchsorted(starts, now, side="right")) - 1
            if dive < 0 or last >= spells[dive][1]:
                entry["status"] = "dive"
                continue
            rate10 = (depth[now] - depth[earlier10]) / 10
            rate30 = (depth[now] - depth[earlier30]) / 30
            if min(rate10, rate30) >= 0.10:
                leg = "descent"
            elif max(rate10, rate30) <= -0.10:
                leg = "ascent"
            else:
                entry["status"] = "phase"
                continue
            entry.update(status=leg, dive=dive, speed=float(abs(rate10)), duration=duration)
    return len(spells), audit


def match(down, up, audit, with_speed):
    if not down or not up:
        return []
    depths = np.array([audit[k]["depth"] for k in down])[:, None]
    depth_gaps = abs(depths - [audit[k]["depth"] for k in up])
    costs = depth_gaps / 2
    allowed = depth_gaps <= 2
    if with_speed:
        speeds = np.array([audit[k]["speed"] for k in down])[:, None]
        speed_gaps = abs(speeds - [audit[k]["speed"] for k in up])
        allowed &= speed_gaps <= 0.25
        costs += speed_gaps / 0.25
    # Private dummy columns allow unmatched rows. One extra genuine match
    # is worth more than the greatest possible change in summed gap cost.
    penalty = 2 * min(len(down), len(up)) + 1
    matrix = np.full((len(down), len(up) + len(down)), float(penalty))
    matrix[:, :len(up)] = np.where(allowed, costs, np.inf)
    i, j = linear_sum_assignment(matrix)
    return [(down[a], up[b]) for a, b in zip(i, j) if b < len(up)]


def group_legs(audit):
    groups = defaultdict(lambda: {"ascent": [], "descent": []})
    for loc, entry in audit.items():
        if entry["status"] in {"ascent", "descent"}:
            groups[entry["dive"]][entry["status"]].append(loc)
    return groups


def evaluate(table, folder):
    all_audits, summary = {}, []
    for tag, date, fs, pressure, rows in sources(table, folder):
        n_dives, audit = select(fs, pressure, rows)
        info = {"tag": tag, "date": date, "candidates": len(rows), "complete_dives": n_dives}
        stages = Counter(item["status"] for item in audit.values())
        for stage in ("disputed", "malformed", "coverage", "depth", "dive", "phase", "descent", "ascent"):
            info[stage] = stages[stage]
        capacities = Counter()
        pairs, effects = [], []
        for legs in group_legs(audit).values():
            down, up = legs["descent"], legs["ascent"]
            capacities["leg_dives"] += 1
            capacities["both_leg_dives"] += bool(down and up)
            capacities["opposite"] += min(len(down), len(up))
            depth_pairs = match(down, up, audit, False)
            capacities["matched_depth"] += len(depth_pairs)
            capacities["matched_depth_dives"] += bool(depth_pairs)
            dive_pairs = match(down, up, audit, True)
            capacities["matched_both"] += len(dive_pairs)
            capacities["matched_both_dives"] += bool(dive_pairs)
            pairs.extend(dive_pairs)
            if dive_pairs:
                effects.append(mean(math.log(audit[u]["duration"]) - math.log(audit[d]["duration"])
                                    for d, u in dive_pairs))
        for key in ("leg_dives", "both_leg_dives", "opposite", "matched_depth", "matched_depth_dives",
                    "matched_both", "matched_both_dives"):
            info[key] = capacities[key]
        info["effect"] = mean(effects) if effects else None
        summary.append(info)
        all_audits[tag] = {"rows": audit, "pairs": pairs}
    return all_audits, summary


def verdict(summary):
    effects = [x for x in summary if x["effect"] is not None]
    count = sum(x["matched_both"] for x in effects)
    values = [x["effect"] for x in effects]
    estimate = mean(values) if values else None
    interval = None
    without = None
    if len(effects) > 1:
        omitted = max(effects, key=lambda x: x["matched_both"])
        without = mean(x["effect"] for x in effects if x is not omitted)
        delta = t.ppf(.975, len(values) - 1) * stdev(values) / math.sqrt(len(values))
        interval = [estimate - delta, estimate + delta]
    if count < 20 or len(effects) < 4:
        conclusion = "support gap"
    else:
        bound = math.log(1.05)
        low, high = interval
        if (low > bound and without > 0) or (high < -bound and without < 0):
            conclusion = "material contrast"
        elif low > -bound and high < bound:
            conclusion = "within material bounds"
        else:
            conclusion = "inconclusive"
    return {"conclusion": conclusion, "pairs": count, "dates": len(effects),
            "mean": estimate, "interval": interval, "without_largest": without}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("s19a", "s06", "out"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    audits, summary = evaluate(args.s19a, args.s06)
    result = {"tags": summary, **verdict(summary)}
    args.out.mkdir(parents=True, exist_ok=True)
    for fname, payload in (("audit.json", audits), ("summary.json", result)):
        (args.out / fname).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

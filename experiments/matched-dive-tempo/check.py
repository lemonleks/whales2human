"""Reconstruct eligibility and matching capacity without the scorer's selection or matcher."""

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from runpy import run_path
from statistics import mean, median
import sys

# Reuse only the byte verification, raw loader and established T-1339 credit screen.
sources = run_path(str(Path(__file__).with_name("score.py")))["sources"]

import numpy as np
from scipy.ndimage import median_filter


def eligible(pressure, fs, rows):
    smooth = median_filter(pressure, size=5)[:-2]
    shallow = np.flatnonzero(smooth[2:] <= 5) + 4
    breaks = np.flatnonzero(np.diff(shallow) != 1) + 1
    surface = [(part[0], part[-1] + 1) for part in np.split(shallow, breaks)
               if len(part) >= 30 * fs]
    intervals = [(a[1], b[0]) for a, b in zip(surface, surface[1:])
                 if max(smooth[a[1] - 2:b[0] - 2]) >= 30]
    cases, states = {}, {}
    for loc, disputed, row in rows:
        if disputed:
            states[loc] = "disputed"
            continue
        try:
            first, length = float(row["TsTo"]), float(row["Duration"])
            if not (math.isfinite(first) and math.isfinite(length) and first >= 0 and
                    length > 0 and int(row["nClicks"]) == 5):
                raise ValueError("invalid mark")
        except (TypeError, ValueError):
            states[loc] = "malformed"
            continue
        i, j, h = [math.floor((first - delta) * fs) for delta in (0, 10, 30)]
        end = math.floor((first + length) * fs)
        if h < 4 or end >= len(pressure):
            states[loc] = "coverage"
            continue
        at, before, earlier = (median(pressure[k - 4:k + 1]) for k in (i, j, h))
        if not 5 <= at <= 100:
            states[loc] = "depth"
            continue
        dive = next((n for n, (a, b) in enumerate(intervals) if a <= i and end < b), None)
        if dive is None:
            states[loc] = "dive"
            continue
        r10, r30 = (at - before) / 10, (at - earlier) / 30
        direction = "phase"
        for sign, label in ((1, "descent"), (-1, "ascent")):
            if sign * r10 >= 0.10 and sign * r30 >= 0.10:
                direction = label
                cases[loc] = (dive, label, at, abs(r10), length)
        states[loc] = direction
    return len(intervals), states, cases


def has_edge(a, b, speed):
    return abs(a[2] - b[2]) <= 2 and (not speed or abs(a[3] - b[3]) <= .25)


def capacity(down, up, cases, speed):
    # Augmenting paths give maximum cardinality independently of score.py's
    # weighted rectangular assignment.
    owner = {}
    graph = {d: [u for u in up if has_edge(cases[d], cases[u], speed)] for d in down}

    def join(d, seen):
        for u in graph[d]:
            if u not in seen:
                seen.add(u)
                if u not in owner or join(owner[u], seen):
                    owner[u] = d
                    return True
        return False

    return sum(join(d, set()) for d in down)


def check(table, folder, out):
    reference = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    audits = json.loads((out / "audit.json").read_text(encoding="utf-8"))
    expected = {item["tag"]: item for item in reference["tags"]}
    paired_dates = []
    for tag, date, fs, pressure, rows in sources(table, folder):
        n_dives, states, cases = eligible(pressure, fs, rows)
        stored = audits[tag]
        actual = {"complete_dives": n_dives, "candidates": len(rows), **Counter(states.values())}
        if states != {int(r): a["status"] for r, a in stored["rows"].items()}:
            raise ValueError(f"Eligibility differs by row for {tag}")
        for loc, values in cases.items():
            a = stored["rows"][str(loc)]
            if values != (a["dive"], a["status"], a["depth"], a["speed"], a["duration"]):
                raise ValueError(f"Motion or duration differs for {tag} row {loc}")

        by_dive = defaultdict(lambda: defaultdict(list))
        for loc, (dive, leg, *_) in cases.items():
            by_dive[dive][leg].append(loc)
        used = set()
        selected = defaultdict(list)
        raw = {loc: row for loc, _, row in rows}
        for d, u in stored["pairs"]:
            a, b = cases[d], cases[u]
            if (d in used or u in used or a[0] != b[0] or a[1] != "descent" or
                    b[1] != "ascent" or not has_edge(a, b, True)):
                raise ValueError(f"Invalid pair for {tag}")
            used.update((d, u))
            down_span, up_span = (sum(float(raw[loc][f"ICI{k}"]) for k in range(1, 5))
                                  for loc in (d, u))
            if not (math.isclose(down_span, a[4], abs_tol=1e-12) and
                    math.isclose(up_span, b[4], abs_tol=1e-12)):
                raise ValueError(f"Click intervals do not sum to duration for {tag}")
            selected[a[0]].append(math.log(up_span / down_span))
        counts = Counter()
        counts["leg_dives"] = len(by_dive)
        for dive, group in by_dive.items():
            down, up = group["descent"], group["ascent"]
            loose = min(len(down), len(up))
            depth = capacity(down, up, cases, False)
            tight = capacity(down, up, cases, True)
            if tight != len(selected.get(dive, ())):
                raise ValueError(f"Pair count below capacity for {tag} dive {dive}")
            for key, value in (("opposite", loose), ("matched_depth", depth), ("matched_both", tight)):
                counts[key] += value
                flag = "both_leg_dives" if key == "opposite" else f"{key}_dives"
                counts[flag] += bool(value)
        actual.update(counts)
        for name, value in expected[tag].items():
            if name not in {"tag", "date", "effect"} and value != actual.get(name, 0):
                raise ValueError(f"{tag}: {name} is {actual.get(name, 0)}, expected {value}")
        if selected:
            effect = mean(map(mean, selected.values()))
            paired_dates.append(effect)
            if not math.isclose(effect, expected[tag]["effect"], abs_tol=1e-12):
                raise ValueError(f"Duration difference for {tag}")
        print(f"{date} {tag}: {actual.get('descent', 0)}/{actual.get('ascent', 0)} down/up; "
              f"capacity {counts['opposite']}/{counts['matched_depth']}/{counts['matched_both']}")
    if len(paired_dates) != reference["dates"]:
        raise ValueError("Paired date count differs")
    if paired_dates and not math.isclose(mean(paired_dates), reference["mean"], abs_tol=1e-12):
        raise ValueError("Equal-date score differs")
    print("Independent eligibility, support capacities and selected-pair estimates agree.")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))

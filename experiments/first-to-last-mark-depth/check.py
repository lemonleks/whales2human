"""Rebuild the observations by time-keyed lookup and verify all three panels."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

GROUPS = ("241a", "244a 245a", "255c", "259a 259b")
TAG_GROUP = {"sw19_" + label: g for g, tags in enumerate(GROUPS) for label in tags.split()}


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def load():
    object_name = (
        "6f11254c38c61fefe76c474b21d72c472bc13606:"
        "experiments/dc-blackfish-audit/extract/s2648r_mtabs_c2b.csv.gz"
    )
    data = subprocess.check_output(["git", "cat-file", "blob", object_name])
    if hashlib.sha256(data).hexdigest() != "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77":
        raise ValueError("Wrong published minutes")
    grids = defaultdict(dict)
    starts = {}
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
        for row in csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8")):
            tag = row["ind"]
            if tag not in TAG_GROUP:
                continue
            t, z, buzz = (number(row[k]) for k in ("sfromtot", "depth_mean", "nBUZZ"))
            if t is None or t in grids[tag]:
                raise ValueError("Invalid minute clock")
            dive = row["dive"]
            key = tag, dive
            if dive not in ("", "NA", "NaN") and z is not None and z >= 100:
                starts[key] = min(starts.get(key, t), t)
            ok = row["Session"] == "Baseline" and z is not None and buzz is not None
            grids[tag][t] = (z, buzz, dive) if ok and buzz >= 0 and buzz % 1 == 0 else None
    if grids.keys() != TAG_GROUP.keys():
        raise ValueError("Missing named tag")
    return grids, starts


def replay(grid, start, dive, lag):
    previous, current = grid.get(start - 60), grid.get(start)
    if previous is None or previous[0] >= 100 or current is None:
        return "no_covered_start", None
    t = start
    first = None
    while (row := grid.get(t)) and row[0] >= 100 and row[2] == dive:
        if row[1]:
            first = t
            break
        t += 60
    if first is None or first == start:
        return "unsupported_history", None
    latest = first + 60 * lag
    for t in range(1, lag + 1):
        row = grid.get(first + t * 60)
        if row is None or row[0] < 100 or row[2] != dive:
            return "unsupported_history", None

    # The issue state above depends only on grid entries strictly before issue.
    issue = latest + 60
    followup = issue
    target = None
    while (row := grid.get(followup)) and row[0] >= 100 and row[2] == dive:
        if row[1]:
            target = row[0]
        followup += 60
    exit_row = grid.get(followup)
    if exit_row is None or exit_row[0] >= 100:
        return "censored", None
    if followup - issue > 1800:
        return "too_long", None
    if target is None:
        return "no_later_mark", None
    depth = grid[latest][0]
    prefix = [grid[latest - j * 60] for j in range(3)]
    return "scored", (issue, (
        depth, depth - prefix[2][0], (issue - start) / 60,
        sum(row[1] > 0 for row in prefix), grid[first - 60][0], grid[first][0]
    ), target)


def losses(cases):
    scored = {}
    for key, (_, x, y) in cases.items():
        own_group = TAG_GROUP[key[0]]
        ranked = [[], [], []]
        for (tag, _), (issue, features, target) in cases.items():
            group = TAG_GROUP[tag]
            if group == own_group:
                continue
            costs = [abs(a - b) / Decimal(unit)
                     for a, b, unit in zip(x, features, (100, 50, 5, 1, 100, 100))]
            distance = sum(costs[:4])
            for idx, last_cost in enumerate((0, costs[4], costs[5])):
                distance += last_cost
                ranked[idx].append((distance, group, tag, issue, target))
        scored[key] = [abs(statistics.median(row[-1] for row in sorted(ranking)[:9]) - y)
                       for ranking in ranked]
    return scored


def verify_panel(actual, rows, keys):
    sample = [rows[key] for key in sorted(keys)]
    counts, means = [], []
    for g in range(4):
        subset = [rows[key] for key in sorted(keys) if TAG_GROUP[key[0]] == g]
        counts.append(len(subset))
        means.append([statistics.mean(column) for column in zip(*subset)])
    overall = [statistics.mean(column) for column in zip(*(m for m in means if m))]
    gains = [m[1] - m[2] for m in means if m]
    drops = [(sum(gains) - g) / (len(gains) - 1) for g in gains] if len(gains) > 1 else []
    comparisons = Counter((loss[1] > loss[2]) - (loss[1] < loss[2]) for loss in sample)
    assert counts == actual["n"]
    assert [comparisons[i] for i in (1, 0, -1)] == actual["wins_ties_losses"]
    paired = list(zip(means, actual["group_mae"])) + [(overall, actual["mae"]), (drops, actual["deletions"])]
    for expected, observed in paired:
        assert len(expected) == len(observed)
        assert all(math.isclose(a, b, abs_tol=1e-9) for a, b in zip(expected, observed))
    if overall:
        assert math.isclose(overall[1] - overall[2], actual["gain"], abs_tol=1e-9)
    else:
        assert actual["gain"] is None


def main():
    grids, starts = load()
    report = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py"))]
    ))
    panels = report["panels"]
    by_lag = {}
    for lag in (1, 3, 5):
        flow = [Counter() for _ in GROUPS]
        cases = {}
        for (tag, dive), time in starts.items():
            counter = flow[TAG_GROUP[tag]]
            counter["candidate"] += 1
            state, case = replay(grids[tag], time, dive, lag)
            counter[state] += 1
            if state not in ("no_covered_start", "unsupported_history"):
                counter["issued"] += 1
            if case is not None:
                cases[tag, dive] = case
        panel = panels[str(lag)]
        assert flow == panel["flow"]
        by_lag[lag] = losses(cases)
        verify_panel(panel["full"], by_lag[lag], set(cases))
    common = set(by_lag[1]) & set(by_lag[3]) & set(by_lag[5])
    for lag, rows in by_lag.items():
        verify_panel(panels[str(lag)]["common"], rows, common)
    primary = panels["3"]["full"]
    stress = [panels[str(lag)]["common"] for lag in (1, 5)]
    if min(primary["n"]) < 5:
        verdict = "INCONCLUSIVE"
    elif primary["gain"] < 5 or min(primary["deletions"]) <= 0:
        verdict = "NOT_SUPPORTED"
    elif any(min(test["n"]) == 0 for test in stress):
        verdict = "INCONCLUSIVE"
    else:
        verdict = "CANDIDATE" if all(test["gain"] > 0 for test in stress) else "NOT_SUPPORTED"
    assert verdict == report["verdict"]
    print(f"CHECK PASS · {len(by_lag[3])} primary dives · {len(common)} common dives · {verdict}")


if __name__ == "__main__":
    main()

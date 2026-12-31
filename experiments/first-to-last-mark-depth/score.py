"""Score the frozen, conditional terminal marked-depth forecast."""
import argparse
import csv
import gzip
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from statistics import mean, median
import subprocess

PIN = "6f11254c38c61fefe76c474b21d72c472bc13606"
TABLE = "experiments/dc-blackfish-audit/extract/s2648r_mtabs_c2b.csv.gz"
DIGEST = "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"
GROUPS = (("241a",), ("244a", "245a"), ("255c",), ("259a", "259b"))
GROUP = {"sw19_" + tag: index for index, tags in enumerate(GROUPS) for tag in tags}
SCALES = (100, 50, 5, 1, 100, 100)


def numeric(text):
    number = Decimal(text) if text not in ("", "NA") else Decimal("NaN")
    return number if number.is_finite() else None


def read_table():
    blob = subprocess.check_output(["git", "show", f"{PIN}:{TABLE}"])
    if sha256(blob).hexdigest() != DIGEST:
        raise ValueError("Unexpected S2648R extract digest")
    tags = defaultdict(list)
    for row in csv.DictReader(StringIO(gzip.decompress(blob).decode())):
        tag = row["ind"]
        if tag not in GROUP:
            continue
        time = numeric(row["sfromtot"])
        if time is None:
            raise ValueError("Missing clock")
        depth, count = numeric(row["depth_mean"]), numeric(row["nBUZZ"])
        valid = row["Session"] == "Baseline" and depth is not None and count is not None
        valid = valid and count >= 0 and count == int(count)
        tags[tag].append((time, row["dive"], depth, count, valid))
    if tags.keys() != GROUP.keys():
        raise ValueError("Missing named tag")
    for rows in tags.values():
        rows.sort(key=lambda row: row[0])
        if len({row[0] for row in rows}) != len(rows):
            raise ValueError("Duplicate tag clock")
    return tags


def panel(tags, lag):
    flow = [Counter() for _ in GROUPS]
    cases = []
    for tag, rows in tags.items():
        group = GROUP[tag]
        counts = flow[group]
        begun = set()
        for start, (time, dive, depth, _, valid) in enumerate(rows):
            if dive in begun or dive in ("", "NA", "NaN") or depth is None or depth < 100:
                continue
            begun.add(dive)
            counts["candidate"] += 1
            if not (valid and start and rows[start - 1][4]
                    and rows[start - 1][2] < 100 and time - rows[start - 1][0] == 60):
                counts["no_covered_start"] += 1
                continue
            end = start + 1
            while end < len(rows):
                later, key, depth, _, valid = rows[end]
                if not valid or later - rows[end - 1][0] != 60 or depth < 100 or key != dive:
                    break
                end += 1
            first = next((i for i in range(start, end) if rows[i][3] > 0), None)
            if first is None or first == start or first + lag >= end:
                counts["unsupported_history"] += 1
                continue
            last_history = first + lag
            issue = rows[last_history][0] + 60
            features = (
                rows[last_history][2], rows[last_history][2] - rows[last_history - 2][2],
                (issue - time) / 60,
                sum(rows[i][3] > 0 for i in range(last_history - 2, last_history + 1)),
                rows[first - 1][2], rows[first][2],
            )
            counts["issued"] += 1
            if not (end < len(rows) and rows[end][4] and rows[end][2] < 100
                    and rows[end][0] - rows[end - 1][0] == 60):
                counts["censored"] += 1
                continue
            if rows[end][0] - issue > 1800:
                counts["too_long"] += 1
                continue
            terminal = next((i for i in range(end - 1, last_history, -1) if rows[i][3] > 0), None)
            if terminal is None:
                counts["no_later_mark"] += 1
                continue
            counts["scored"] += 1
            cases.append((group, tag, dive, issue, features, rows[terminal][2]))
    return flow, cases


def score(cases):
    errors = {}
    for group, tag, dive, issue, features, target in cases:
        training = [row for row in cases if row[0] != group]
        losses = []
        for width in (4, 5, 6):
            def rank(row):
                gap = sum(abs(features[i] - row[4][i]) / Decimal(SCALES[i]) for i in range(width))
                return gap, row[0], row[1], row[3]

            nearest = sorted(training, key=rank)[:9]
            if not nearest:
                raise ValueError("No cross-encounter training cases")
            losses.append(abs(median(row[5] for row in nearest) - target))
        errors[group, tag, dive] = losses
    return errors


def summarize(errors):
    groups = [[losses for key, losses in errors.items() if key[0] == g] for g in range(4)]
    by_group = [[mean(column) for column in zip(*rows)] for rows in groups]
    mae = [mean(column) for column in zip(*(row for row in by_group if row))]
    gains = [row[1] - row[2] for row in by_group if row]
    drops = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))] if len(gains) > 1 else []
    return {
        "n": [len(rows) for rows in groups],
        "group_mae": [[float(x) for x in row] for row in by_group],
        "mae": [float(x) for x in mae],
        "gain": float(mae[1] - mae[2]) if mae else None,
        "deletions": [float(x) for x in drops],
        "wins_ties_losses": [
            sum((losses[1] > losses[2], losses[1] == losses[2], losses[1] < losses[2])[i]
                for losses in errors.values()) for i in range(3)
        ],
    }


def verdict(primary, common):
    if min(primary["n"]) < 5:
        return "INCONCLUSIVE"
    if primary["gain"] < 5 or min(primary["deletions"]) <= 0:
        return "NOT_SUPPORTED"
    if min(common[1]["n"]) == 0 or min(common[5]["n"]) == 0:
        return "INCONCLUSIVE"
    if min(common[1]["gain"], common[5]["gain"]) <= 0:
        return "NOT_SUPPORTED"
    return "CANDIDATE"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--misses", type=Path, help="optional private per-dive loss table")
    args = parser.parse_args()
    tags = read_table()
    error_panels = {}
    report = {}
    for lag in (1, 3, 5):
        flow, cases = panel(tags, lag)
        errors = error_panels[lag] = score(cases)
        report[lag] = {"flow": flow, "full": summarize(errors)}
    keys = set.intersection(*(set(errors) for errors in error_panels.values()))
    common = {}
    for lag, errors in error_panels.items():
        common[lag] = report[lag]["common"] = summarize(
            {key: loss for key, loss in errors.items() if key in keys}
        )
    outcome = verdict(report[3]["full"], common)
    if args.misses:
        with args.misses.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("lag", "group", "tag", "dive", "history_abs", "pre_abs", "mark_abs"))
            for lag, errors in error_panels.items():
                for key, losses in sorted(errors.items()):
                    writer.writerow((lag, *key, *losses))
    print(json.dumps({"panels": report, "verdict": outcome}, indent=2))


if __name__ == "__main__":
    main()

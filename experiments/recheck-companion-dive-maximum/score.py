"""Score the frozen completed-dive forecast on the pinned S-GOC roster."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
import hashlib
import io
from itertools import product
import json
import math
from pathlib import Path
import statistics
import subprocess


ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/up-together/dives.csv"
SHA256 = "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
HOUR = 3600
BLOCK = 6 * HOUR
HORIZON = 5400


def seconds(value):
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


MARCH = (
    seconds("2007-03-27T21:50:00Z"),
    seconds("2007-03-30T00:00:00Z"),
    (4400837, 4405841, 4405843, 4405963),
)
APRIL = (
    seconds("2007-04-03T01:41:00Z"),
    seconds("2007-04-10T06:00:00Z"),
    (4400829, 4405883, 4405910, 4405922),
)
SUSPECT = frozenset((4405841, 4405963))


@dataclass(frozen=True)
class Dive:
    whale: int
    index: int
    leaves: int
    turns: int
    back: int
    depth: float


@dataclass(frozen=True)
class Forecast:
    whale: int
    index: int
    time: int
    block: int
    donor: int
    donor_indices: tuple
    own_indices: tuple
    actual: float
    predicted: tuple
    signed_error: tuple


def read_roster():
    blob = subprocess.check_output(["git", "show", PIN], cwd=ROOT)
    if hashlib.sha256(blob).hexdigest() != SHA256:
        raise ValueError("unexpected S-GOC digest")
    reader = csv.DictReader(io.StringIO(blob.decode("utf-8", errors="strict")))
    if reader.fieldnames != ["whale", "leaves", "turns", "back", "deepest_m"]:
        raise ValueError("unexpected S-GOC header")
    grouped = defaultdict(list)
    for row in reader:
        whale = int(row["whale"])
        times = [seconds(row[key]) for key in ("leaves", "turns", "back")]
        depth = float(row["deepest_m"])
        if not times[0] <= times[1] < times[2] or not math.isfinite(depth) or depth < 200:
            raise ValueError("invalid S-GOC excursion")
        grouped[whale].append(Dive(whale, 0, *times, depth))
    if sum(map(len, grouped.values())) != 2106:
        raise ValueError("unexpected S-GOC row count")
    for whale, dives in grouped.items():
        dives.sort(key=lambda dive: dive.leaves)
        if any(a.leaves >= b.leaves or a.back > b.leaves for a, b in zip(dives, dives[1:])):
            raise ValueError(f"overlapping S-GOC excursions on {whale}")
        grouped[whale] = [replace(dive, index=i) for i, dive in enumerate(dives, 1)]
    return grouped


def recent_history(dives, time, guard, count):
    """Use returns only. The guard and history limit are relative to issue."""
    selected = []
    for dive in reversed(dives):
        if dive.back >= time - guard:
            continue
        if time - dive.back > BLOCK:
            break
        selected.append(dive)
        if len(selected) == count:
            return selected
    return ()


def build(roster, panel, shifts=None, barred_pair=False):
    start, end, tags = panel
    shifts = shifts or {}
    local = {}
    for tag in tags:
        shift = shifts.get(tag, 0)
        local[tag] = [
            replace(dive, leaves=dive.leaves + shift, turns=dive.turns + shift, back=dive.back + shift)
            for dive in roster[tag]
        ]
    score_rows = []
    rejections = []
    for tag in tags:
        for target in local[tag]:
            time = target.leaves
            if not start <= time <= end - HORIZON:
                continue
            own = recent_history(local[tag], time, 0, 4)
            if not own:
                rejections.append((tag, target.index, "own_history"))
                continue
            peers = {}
            for peer in tags:
                if peer == tag or (barred_pair and {tag, peer} == SUSPECT):
                    continue
                history = recent_history(local[peer], time, 180, 5)
                if history and time - history[0].back <= HOUR:
                    peers[peer] = history
            if not peers:
                rejections.append((tag, target.index, "donor_history"))
                continue
            peer = min(peers, key=lambda candidate: (-peers[candidate][0].back, candidate))
            donor = peers[peer]
            if target.back > time + HORIZON:
                rejections.append((tag, target.index, "outcome_horizon"))
                continue
            b = [dive.depth for dive in own]
            a = [dive.depth for dive in donor]
            baseline = (b[0] + statistics.median(b[1:])) / 2
            recent = baseline + (a[0] - statistics.median(a[1:4])) / 2
            stale = baseline + (a[1] - statistics.median(a[2:5])) / 2
            predictions = tuple(max(200, value) for value in (baseline, recent, stale))
            score_rows.append(Forecast(
                tag, target.index, time, (time - start) // BLOCK, peer,
                tuple(dive.index for dive in donor), tuple(dive.index for dive in own),
                target.depth, predictions, tuple(value - target.depth for value in predictions),
            ))
    score_rows.sort(key=lambda row: (row.time, row.whale, row.index))
    rejections.sort(key=lambda row: (local[row[0]][row[1] - 1].leaves, row[0], row[1]))
    return score_rows, rejections


def losses(rows):
    return [statistics.mean(abs(row.signed_error[i]) for row in rows) for i in range(3)]


def aggregate(rows):
    group = defaultdict(list)
    for row in rows:
        group[row.whale].append(row)
    by_target = {str(tag): {"n": len(group[tag]), "mae": losses(group[tag])} for tag in sorted(group)}
    mae = [statistics.mean(item["mae"][i] for item in by_target.values()) for i in range(3)] if group else None
    return {
        "n": len(rows),
        "targets": len(group),
        "blocks": len({row.block for row in rows}),
        "mae": mae,
        "gains": [mae[0] - mae[1], mae[2] - mae[1]] if mae is not None else None,
        "by_target": by_target,
    }


def roster_summary(rows, rejected):
    summary = aggregate(rows)
    exclusions = Counter(row[2] for row in rejected)
    summary.update(
        candidates=len(rows) + len(rejected),
        issue_eligible=len(rows) + exclusions["outcome_horizon"],
        exclusions={key: exclusions[key] for key in ("own_history", "donor_history", "outcome_horizon")},
        by_utc_date=dict(sorted(Counter(
            datetime.fromtimestamp(row.time, tz=timezone.utc).date().isoformat() for row in rows
        ).items())),
        donor_counts=dict(sorted((str(tag), count) for tag, count in Counter(row.donor for row in rows).items())),
        donor_dive_reuse=dict(sorted((str(uses), count) for uses, count in Counter(
            Counter((row.donor, row.donor_indices[0]) for row in rows).values()
        ).items())),
    )
    return summary


def supported(summary):
    return summary["n"] >= 10 and summary["targets"] >= 2


def gain_ranges(summaries):
    gains = [item["gains"] for item in summaries if item["gains"] is not None]
    return [[min(axis), max(axis)] for axis in zip(*gains)]


def key(row):
    return row.whale, row.index


def evaluate(roster):
    march, march_rejected = build(roster, MARCH)
    april, april_rejected = build(roster, APRIL)
    barred, barred_rejected = build(roster, MARCH, barred_pair=True)
    primary = roster_summary(march, march_rejected)
    tag_drop = {
        str(tag): aggregate([row for row in march if tag not in (row.whale, row.donor)])
        for tag in MARCH[2]
    }
    block_drop = {
        str(block): aggregate([row for row in march if row.block != block])
        for block in sorted({row.block for row in march})
    }
    after_first = aggregate([row for row in march if row.block != 0])
    barred_summary = roster_summary(barred, barred_rejected)

    tables = []
    assignment = defaultdict(set)
    for shift in product((-60, 0, 60), repeat=len(MARCH[2])):
        rows, _ = build(roster, MARCH, shifts=dict(zip(MARCH[2], shift)))
        keyed = {key(row): row for row in rows}
        tables.append(keyed)
        for item, row in keyed.items():
            assignment[item].add((row.donor, row.donor_indices, row.own_indices))
    common = set.intersection(*(set(table) for table in tables))
    clock = [aggregate(list(table.values())) for table in tables]
    common_clock = [aggregate([table[item] for item in sorted(common)]) for table in tables]
    clock_summary = {
        "scenarios": len(clock),
        "n_range": [min(item["n"] for item in clock), max(item["n"] for item in clock)],
        "unsupported": sum(not supported(item) for item in clock),
        "changed_assignments": sum(len(values) > 1 for values in assignment.values()),
        "noncommon_rows": len(assignment) - len(common),
        "common_n": len(common),
        "gains_range": gain_ranges(clock),
        "common_gains_range": gain_ranges(common_clock),
    }
    checks = [*tag_drop.values(), *block_drop.values(), after_first, barred_summary, *clock]
    if primary["n"] < 20 or primary["targets"] < 3 or primary["blocks"] < 3:
        verdict = "UNRESOLVED"
    elif min(primary["gains"]) <= 0:
        verdict = "DID_NOT_BEAT_BOTH_CONTROLS"
    elif min(primary["gains"]) >= 5 and all(
        supported(item) and min(item["gains"]) > 0 for item in checks
    ):
        verdict = "RECENT_DEPTH_ADVANTAGE"
    else:
        verdict = "UNRESOLVED"

    output = {
        "march": primary,
        "april": roster_summary(april, april_rejected),
        "drop_tag": tag_drop,
        "drop_six_hour_block": block_drop,
        "omit_first_six_hours": after_first,
        "bar_clock_pair": barred_summary,
        "clock": clock_summary,
        "verdict": verdict,
    }
    private = {
        panel: {"covered": [asdict(row) for row in rows], "excluded": rejected}
        for panel, rows, rejected in (
            ("march", march, march_rejected), ("april", april, april_rejected),
            ("bar_clock_pair", barred, barred_rejected),
        )
    }
    return output, private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aggregate", type=Path)
    parser.add_argument("--cases", type=Path, help="write case-level results to a private path")
    args = parser.parse_args()
    output, cases = evaluate(read_roster())
    if args.aggregate:
        args.aggregate.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    for panel in ("march", "april"):
        summary = output[panel]
        scores = " ".join(f"{value:.3f}" for value in summary["mae"]) if summary["mae"] else "undefined"
        print(f"{panel} candidates={summary['candidates']} covered={summary['n']} mae_m={scores}")
    print(f"clock scenarios={output['clock']['scenarios']} common={output['clock']['common_n']}")
    print(output["verdict"])


if __name__ == "__main__":
    main()

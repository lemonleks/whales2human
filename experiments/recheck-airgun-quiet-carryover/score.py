"""Frozen T-2565 follow-up. Run --self-test before reading the pinned input."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import gzip
import hashlib
import io
import json
from pathlib import Path
import random
import re
import statistics
import subprocess

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/day-pace-canada/recordings.csv.gz"
DIGEST = "fa9b1b830b848f366daf917d7dc74b89fd314d15a28ec38677b59ed805399e1a"
ORIGIN = date(2015, 1, 5)
STEP = timedelta(minutes=20)
DEPLOYMENTS = {
    "386": "stn13", "507": "stn13", "376": "stn14", "504": "stn14",
    "377": "stn15", "506": "stn15", "384": "stn16", "510": "stn16",
    "383": "stn17", "505": "stn17", "385": "stn19", "509": "stn19",
}
FILENAME = re.compile(r"AMAR([0-9]+)\.1\.([0-9]{8}T[0-9]{6})Z\.flac")


@dataclass(frozen=True)
class Sample:
    deployment: str
    when: datetime
    shots: int
    pieces: int
    readable: bool = True

    @property
    def block(self):
        return (self.when.date() - ORIGIN).days // 14


def load():
    packed = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(packed).hexdigest() != DIGEST:
        raise ValueError("unexpected archive")
    rows = {}
    for row in csv.DictReader(io.StringIO(gzip.decompress(packed).decode("utf-8"))):
        match = FILENAME.fullmatch(row["recording"])
        if not match:
            raise ValueError("unexpected filename")
        deployment, stamp = match.groups()
        if deployment != row["deployment"] or DEPLOYMENTS[deployment] != row["station"]:
            raise ValueError("unexpected deployment or station")
        when = datetime.strptime(stamp, "%Y%m%dT%H%M%S")
        key = deployment, when
        if key in rows or row["unreadable"] not in {"0", "1"}:
            raise ValueError("duplicate start or unexpected readability flag")
        readable = row["unreadable"] == "0"
        shots, pieces = (int(row[field]) for field in ("shots", "whale_minutes")) if readable else (0, 0)
        if shots < 0 or not 0 <= pieces <= 11:
            raise ValueError("unexpected count")
        rows[key] = Sample(deployment, when, shots, pieces, readable)
    if len(rows) != 104_063:
        raise ValueError("unexpected row count")
    return rows


def state(pieces):
    return 0 if pieces == 0 else 1 if pieces < 3 else 2


def make_pairs(rows, lead=False):
    strata = defaultdict(lambda: ([], []))
    counts = Counter()
    roster = []
    offset = 4 if lead else 3
    for target in rows.values():
        dep, when = target.deployment, target.when
        if (when - offset * STEP).date() != when.date():
            counts["cross_day"] += 1
            roster.append((target, "cross_day"))
            continue
        window = tuple(rows.get((dep, when - i * STEP)) for i in range(offset, -1, -1))
        if any(sample is None or not sample.readable for sample in window):
            counts["missing_or_unreadable"] += 1
            roster.append((target, "missing_or_unreadable"))
            continue
        shots = [sample.shots for sample in window]
        if max(shots) < 8:
            arm = 0
        elif min(shots[-2], 20) == 20 and max(shots[:-2] + shots[-1:]) < 8:
            arm = 1
        else:
            counts["other_exposure_profile"] += 1
            roster.append((target, "other_exposure_profile"))
            continue
        key = (dep, when.time(), target.block, *(state(sample.pieces) for sample in window[:2]))
        strata[key][arm].append(window)
        counts["exposed" if arm else "quiet"] += 1
    pairs = []
    for quiet, exposed in strata.values():
        for candidate in sorted(exposed, key=lambda window: window[-1].when):
            t = candidate[-1].when
            options = [(abs((t.date() - ref[-1].when.date()).days), ref[-1].when, index)
                       for index, ref in enumerate(quiet) if t.date() != ref[-1].when.date()]
            if not options:
                roster.append((candidate[-1], "exposed_unmatched"))
                continue
            _, _, index = min(options)
            pairs.append((candidate, quiet.pop(index)))
        roster.extend((ref[-1], "quiet_unused") for ref in quiet)
    counts["unmatched_exposed"] = counts["exposed"] - len(pairs)
    counts["unused_quiet"] = counts["quiet"] - len(pairs)
    return pairs, counts, roster


def block_means(pairs, offset, paired_lead=False):
    values = defaultdict(list)
    cells = Counter()
    for exposed, quiet in pairs:
        left, right = (int(window[offset].pieces >= 3) for window in (exposed, quiet))
        cells[f"{left}{right}"] += 1
        difference = left - right
        if paired_lead:
            difference -= int(exposed[-3].pieces >= 3) - int(quiet[-3].pieces >= 3)
        values[exposed[-1].block].append((left, right, difference))
    return {block: tuple(map(statistics.mean, zip(*values[block]))) for block in sorted(values)}, cells


def average(blocks):
    return tuple(map(statistics.mean, zip(*blocks.values()))) if blocks else None


def interval(blocks, span):
    groups = defaultdict(list)
    for block, value in blocks.items():
        groups[block // span].append(value)
    if not groups:
        return None
    choices = list(groups.values())
    rng = random.Random(2565)
    draws = [[], [], []]
    for _ in range(20_000):
        selected = [value for _ in choices for value in choices[rng.randrange(len(choices))]]
        for column, entries in zip(draws, zip(*selected)):
            column.append(sum(entries) / len(entries))
    bounds = []
    for column in draws:
        column.sort()
        endpoints = []
        for p in (0.025, 0.975):
            rank = (len(column) - 1) * p
            below = int(rank)
            endpoints.append(column[below] + (rank - below) * (column[below + 1] - column[below]))
        bounds.append(endpoints)
    return bounds


def summarize(pairs, offset, paired_lead=False, coarse=False):
    blocks, cells = block_means(pairs, offset, paired_lead)
    out = {"point": average(blocks), "cells": dict(sorted(cells.items())), "ci14": interval(blocks, 1)}
    if coarse:
        out["ci28"] = interval(blocks, 2)
    return out


def summarize_roster(pairs):
    block_ids = {left[-1].block for left, _ in pairs}
    return {
        "pairs": len(pairs),
        "blocks14": len(block_ids),
        "blocks28": len({block // 2 for block in block_ids}),
        "station_pairs": dict(sorted(Counter(DEPLOYMENTS[left[-1].deployment] for left, _ in pairs).items())),
        "deployments": len({left[-1].deployment for left, _ in pairs}),
        "exposed_dates": len({left[-1].when.date() for left, _ in pairs}),
        "quiet_dates": len({right[-1].when.date() for _, right in pairs}),
    }


def leave_one(pairs, groups, classify):
    estimates = {}
    for group in groups:
        kept = [pair for pair in pairs if classify(pair[0][-1]) != group]
        point = average(block_means(kept, -1)[0])
        estimates[group] = None if point is None else point[2]
    return estimates


def verdict(roster, outcome, stations, lead_roster, lead_delta):
    if (roster["pairs"] < 120 or roster["blocks14"] < 15 or roster["blocks28"] < 10
            or sum(count >= 10 for count in roster["station_pairs"].values()) < 4):
        return "coverage only"
    margin = -0.10
    ends = outcome["ci14"][2], outcome["ci28"][2]
    if (outcome["point"][2] <= margin and all(upper < 0 for _, upper in ends)
            and all(value is not None and value < 0 for value in stations.values())
            and lead_roster["pairs"] >= 80 and lead_roster["blocks14"] >= 12
            and lead_delta["ci14"][2][1] < 0):
        return "lagged detection deficit supported"
    if all(lower > 0 for lower, _ in ends):
        return "opposite direction; ten-point deficit excluded"
    if all(lower > margin for lower, _ in ends):
        return "ten-point deficit excluded"
    return "inconclusive"


def dump_private(folder, pairs_by_analysis, excluded_by_analysis):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "cases.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["analysis", "pair", "arm", "deployment", "target", "block14",
                         "weight", "offset_minutes", "shots", "marked_pieces"])
        for analysis, pairs in pairs_by_analysis.items():
            blocks = Counter(left[-1].block for left, _ in pairs)
            for key, (left, right) in enumerate(pairs, start=1):
                for arm, window in (("exposed", left), ("quiet", right)):
                    target = window[-1]
                    weight = 1 / (len(blocks) * blocks[target.block])
                    for sample in window:
                        offset = int((sample.when - target.when).total_seconds() // 60)
                        writer.writerow([analysis, key, arm, target.deployment, target.when, target.block,
                                         weight, offset, sample.shots, sample.pieces])
    with (folder / "excluded.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["analysis", "deployment", "target", "category"])
        for analysis, roster in excluded_by_analysis.items():
            for target, category in roster:
                writer.writerow([analysis, target.deployment, target.when, category])


def self_test():
    first = datetime(2015, 1, 7, 12)
    second = first + timedelta(days=2)
    for delayed in (False, True):
        rows = {}
        for exposed, finish in enumerate((first, second)):
            for i, (shots, pieces) in enumerate([(0, 3), (0, 3), (20 * exposed, 3 * (not exposed)),
                                                  (0, 3 * (not (delayed and exposed)))]):
                when = finish + (i - 3) * STEP
                rows["386", when] = Sample("386", when, shots, pieces)
        pairs, _, _ = make_pairs(rows)
        assert len(pairs) == 1
        assert average(block_means(pairs, -2)[0])[2] == -1
        assert average(block_means(pairs, -1)[0])[2] == -int(delayed)
    print("SELF-TEST PASS: concurrent deficit alone 0; lagged deficit -1")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--private-dir", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    rows = load()
    primary, counts, excluded = make_pairs(rows)
    lead, lead_counts, lead_excluded = make_pairs(rows, lead=True)
    if args.private_dir:
        dump_private(args.private_dir, {"primary": primary, "lead": lead},
                     {"primary": excluded, "lead": lead_excluded})
    roster, lead_roster = summarize_roster(primary), summarize_roster(lead)
    main_score = summarize(primary, -1, coarse=True)
    lead_delta = summarize(lead, -1, paired_lead=True)
    stations = leave_one(primary, sorted(roster["station_pairs"]), lambda sample: DEPLOYMENTS[sample.deployment])
    deployments = sorted({left[-1].deployment for left, _ in primary})
    output = {
        "input_rows": len(rows), "primary_counts": dict(counts), "primary_roster": roster,
        "target": main_score, "concurrent": summarize(primary, -2),
        "lead_counts": dict(lead_counts), "lead_roster": lead_roster,
        "lead": summarize(lead, -3), "lead_roster_target": summarize(lead, -1),
        "target_minus_lead": lead_delta, "leave_station": stations,
        "leave_deployment": leave_one(primary, deployments, lambda sample: sample.deployment),
        "clock_audited": summarize([p for p in primary if DEPLOYMENTS[p[0][-1].deployment] in
                                   {"stn14", "stn15", "stn19"}], -1),
        "verdict": verdict(roster, main_score, stations, lead_roster, lead_delta),
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

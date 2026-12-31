"""Score the two frozen pace forecasts against the two target labels."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean, median
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PINS = {
    "whale-clicks.csv": "776d48e43b525fe59e5fbc4df1ab2160770f5e5f2ef2a872941c95c80004a994",
    "held-out.csv": "9e6e45bf4b0ec0574634c8920df635bd8a1638582769e1659c88a96f857b2c27",
}
LIMIT = 60_000
TOLERANCE = 1e-12


def records(name):
    path = f"experiments/pacific-pace/{name}"
    local = ROOT / path
    data = local.read_bytes() if local.is_file() else subprocess.check_output(
        ["git", "show", f"{BASE}:{path}"], cwd=ROOT
    )
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        data = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != PINS[name]:
            raise ValueError(f"Incorrect input digest for {name}")
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def steady_value(marks):
    gaps = [
        last - middle
        for first, middle, last in zip(marks, marks[1:], marks[2:])
        if 350 < middle - first < 2000
        and 350 < last - middle < 2000
        and 5 * abs(last - 2 * middle + first) < last - middle
    ]
    return math.log(median(gaps) / 1000) if len(gaps) >= 10 else None


def prefix(marks):
    return [mark for mark in marks if 0 <= mark < LIMIT]


def suffix(marks):
    return [mark for mark in marks if LIMIT <= mark < 2 * LIMIT]


def load():
    clicks = {}
    for row in records("whale-clicks.csv"):
        key = row["file"], row["whale"]
        marks = list(map(int, row["clicks_ms"].split()))
        if key in clicks or not marks or any(a >= b for a, b in zip(marks, marks[1:])):
            raise ValueError(f"Invalid click row {key}")
        clicks[key] = marks

    groups = defaultdict(list)
    used = set()
    for row in records("held-out.csv"):
        key = row["file"], row["whale"]
        if key in used or key not in clicks:
            raise ValueError(f"Invalid track key {key}")
        used.add(key)
        delay, pace = Decimal(row["delay"]), float(row["pace"])
        if not delay.is_finite() or not math.isfinite(pace) or pace <= 0:
            raise ValueError(f"Invalid track metadata {key}")
        groups[key[0]].append((key[1], row["encounter"], delay, math.log(pace), clicks[key]))
    if used != clicks.keys():
        raise ValueError("A click row has no track metadata")
    if any(len({track[1] for track in group}) != 1 for group in groups.values()):
        raise ValueError("Conflicting file encounters")
    return groups


def forecasts(group):
    visible = {track[0]: prefix(track[4]) for track in group}
    values = {key: steady_value(marks) for key, marks in visible.items()}
    for receiver, _, delay, _, _ in group:
        own = values[receiver]
        if own is None:
            yield receiver, "short_prefix", None, None, []
            continue
        marks = visible[receiver]
        peers = []
        for sender, _, other_delay, _, _ in group:
            if sender == receiver or values[sender] is None or abs(delay - other_delay) < Decimal("0.3"):
                continue
            other_marks = visible[sender]
            overlap = min(marks[-1], other_marks[-1]) - max(marks[0], other_marks[0])
            if overlap >= 20_000:
                peers.append(sender)
        if peers:
            yield receiver, "issued", own, median(values[peer] for peer in peers), sorted(peers)
        else:
            yield receiver, "no_companion", own, None, []


def cases(groups):
    out = []
    for file, group in sorted(groups.items()):
        originals = {track[0]: track for track in group}
        for receiver, status, own, companion, peers in forecasts(group):
            _, encounter, _, whole, marks = originals[receiver]
            outcome = steady_value(suffix(marks)) if status == "issued" else None
            if "160905013146" in file:
                status, own, companion, peers, outcome = "fault_alias", None, None, [], None
            elif status == "issued":
                status = "scored" if outcome is not None else "outcome_missing"
            case = {
                "file": file, "encounter": encounter, "receiver": receiver, "status": status,
                "own": own, "companion": companion, "peers": peers,
                "whole": whole, "outcome": outcome,
            }
            if status == "scored":
                case["replayed_whole"] = steady_value([t for t in marks if 0 <= t < 2 * LIMIT])
                for label, actual in (("whole", whole), ("outcome", outcome)):
                    case[f"own_{label}_loss"] = (own - actual) ** 2
                    case[f"companion_{label}_loss"] = (companion - actual) ** 2
                    case[f"advantage_{label}"] = case[f"companion_{label}_loss"] - case[f"own_{label}_loss"]
                case["delta"] = case["advantage_whole"] - case["advantage_outcome"]
            if status in {"scored", "outcome_missing"}:
                if outcome is None:
                    bounds = [
                        2 * (own - companion) * (whole - endpoint)
                        for endpoint in (math.log(.35), math.log(2))
                    ]
                    case["lower"], case["upper"] = sorted(bounds)
                else:
                    case["lower"] = case["upper"] = case["delta"]
            out.append(case)
    return out


def weights(rows, name):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["encounter"]][row["file"]].append(row)
    for files in groups.values():
        for cases_in_file in files.values():
            for row in cases_in_file:
                row[name] = 1 / (len(groups) * len(files) * len(cases_in_file))
    return groups


def average(rows, value, weight="common_weight"):
    return math.fsum(value(row) * row[weight] for row in rows)


def sign(value):
    if abs(value) <= TOLERANCE:
        return 0
    return 1 if value > 0 else -1


def quantile(values, q):
    index = q * (len(values) - 1)
    low = math.floor(index)
    return values[low] + (index - low) * (values[math.ceil(index)] - values[low])


def guard_forecasts(groups):
    for original in groups.values():
        # A mark at the boundary is outside the issue prefix even when its former suffix is erased.
        mutated = [(*track[:4], prefix(track[4]) + [LIMIT, 74_321]) for track in original]
        if list(forecasts(original)) != list(forecasts(mutated)):
            raise ValueError("A later mark changed a forecast")
    regular = list(range(0, 120_000, 500))
    changed = list(range(0, 60_000, 500)) + list(range(60_000, 120_000, 750))
    assert steady_value(regular) == steady_value(suffix(regular))
    assert steady_value(changed) != steady_value(suffix(changed))
    assert prefix(regular) == prefix(changed)


def summarize(rows):
    common = [row for row in rows if row["status"] == "scored"]
    issued = [row for row in rows if row["status"] in {"scored", "outcome_missing"}]
    all_groups = weights(issued, "issued_weight")
    groups = weights(common, "common_weight")
    files = sum(len(group) for group in groups.values())
    print(f"Coverage: {len(rows)} tracks; {len(issued)} issued; {len(common)} scored; "
          f"{len(issued) - len(common)} missing outcome; {files} scored files; {len(groups)} encounters")
    print("Encounters (tracks / issued / scored / missing; delta):")
    effects = {}
    for key in sorted({row["encounter"] for row in rows}):
        group = groups.get(key, {})
        score_count = sum(map(len, group.values()))
        issued_count = sum(map(len, all_groups.get(key, {}).values()))
        track_count = sum(row["encounter"] == key for row in rows)
        effect = mean(mean(row["delta"] for row in cases_in_file) for cases_in_file in group.values()) if group else None
        if effect is not None:
            effects[key] = effect
        label = f"{effect:+.8f}" if effect is not None else "unavailable"
        print(f"  {key}: {track_count} / {issued_count} / {score_count} / {issued_count - score_count}; {label}")
    if not common:
        print("Verdict: insufficient coverage")
        return
    advantages = {}
    for label in ("whole", "outcome"):
        own = average(common, lambda row: row[f"own_{label}_loss"])
        companion = average(common, lambda row: row[f"companion_{label}_loss"])
        advantages[label] = companion - own
        votes = [sign(row[f"advantage_{label}"]) for row in common]
        print(f"{label}: self {own:.8f}, companion {companion:.8f}, self advantage {companion - own:+.8f}; "
              f"{votes.count(1)}/{votes.count(-1)}/{votes.count(0)} self better/worse/tied")
    delta = average(common, lambda row: row["delta"])
    source_effects = list(effects.values())
    rng = random.Random(1979)
    n = len(source_effects)
    samples = sorted(mean(source_effects[rng.randrange(n)] for _ in range(n)) for _ in range(10_000))
    lo, hi = quantile(samples, .025), quantile(samples, .975)
    print(f"Label contrast: {delta:+.8f}, bootstrap 95% [{lo:+.8f}, {hi:+.8f}]")
    swaps = sum(sign(row["advantage_whole"]) * sign(row["advantage_outcome"]) == -1 for row in common)
    ties = sum(not sign(row["advantage_whole"]) or not sign(row["advantage_outcome"]) for row in common)
    print(f"Strict case rank switches: {swaps}; cases tied on at least one label: {ties}")
    print(f"Aggregate rank switched: {sign(advantages['whole']) * sign(advantages['outcome']) == -1}")
    omitted = [mean(v for j, v in effects.items() if i != j) for i in effects] if n > 1 else []
    subset = [v for key, v in effects.items() if key not in {"24", "29"}]
    if omitted:
        print(f"Single-encounter omission range: [{min(omitted):+.8f}, {max(omitted):+.8f}]")
    double = mean(subset) if subset else None
    if double is not None:
        print(f"Omit 24 and 29: {double:+.8f} across {len(subset)} encounters")
    low = average(issued, lambda row: row["lower"], "issued_weight")
    high = average(issued, lambda row: row["upper"], "issued_weight")
    print(f"All-issued conditional bounds: [{low:+.8f}, {high:+.8f}]")
    replayed = [row for row in common if row["replayed_whole"] is not None]
    weights(replayed, "replay_weight")
    replayed_delta = average(
        replayed,
        lambda row: 2 * (row["own"] - row["companion"]) * (row["replayed_whole"] - row["outcome"]),
        "replay_weight",
    )
    print(f"Rounded-click whole-label replay: {replayed_delta:+.8f}; "
          f"{len(common) - len(replayed)} unavailable; max gap from published pace "
          f"{max((1000 * abs(math.exp(r['whole']) - math.exp(r['replayed_whole'])) for r in replayed), default=0):.3f} ms")
    if n < 6 or files < 20 or len(subset) < 4:
        print("Verdict: insufficient coverage")
    elif delta >= .0025 and lo > 0 and min(omitted) > 0 and double > 0:
        print("Verdict: material change supported")
    else:
        print("Verdict: material change unsupported")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    groups = load()
    guard_forecasts(groups)
    rows = cases(groups)
    summarize(rows)
    if args.cases:
        args.cases.write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

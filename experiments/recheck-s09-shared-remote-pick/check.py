"""Independent inverted-index recount of the frozen T-1469 audit."""

import csv
import hashlib
import io
import json
import subprocess
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
INPUTS = {
    "rows": "134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399",
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
}


def export(which):
    path = f"experiments/s09-3of4-pace-{which}.tsv"
    raw = (ROOT / path).read_bytes() if (ROOT / path).exists() else subprocess.check_output(
        ["git", "cat-file", "blob", f"{PIN}:{path}"], cwd=ROOT
    )
    assert hashlib.sha256(raw).hexdigest() == INPUTS[which]
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))


def file_key(row):
    return row["wave"], row["date"], row["file"], int(row["seg_start"]), row["ref"]


def sample(moment):
    ticks = moment * 2000
    assert ticks.denominator == 1
    return ticks.numerator


def linked_rows(left, right, receivers, slack):
    # Each indexed entry is an observed sample, not a reference-clock time.
    found = defaultdict(list)
    for receiver in receivers:
        index = []
        for line, _, arrivals in right:
            if receiver in arrivals:
                index.append((arrivals[receiver], line))
        index.sort()
        times = [time for time, _ in index]
        for left_line, _, arrivals in left:
            if receiver not in arrivals:
                continue
            observed = arrivals[receiver]
            start = bisect_left(times, observed - slack)
            end = bisect_right(times, observed + slack)
            for _, right_line in index[start:end]:
                found[left_line, right_line].append((receiver, observed))
    return found


def frontier(left, right, links):
    left_lines = [line for line, _, _ in left]
    right_lines = {line for line, _, _ in right}
    best = {}
    for a_size in range(len(left) + 1):
        for group in combinations(left_lines, a_size):
            removed = {b for a, b in links if a in group}
            best[a_size] = max(best.get(a_size, 0), len(right_lines - removed))
    return [
        [a_size, b_size] for a_size, b_size in best.items()
        if all(later < b_size for size, later in best.items() if size > a_size)
    ]


def synthetic():
    for n in (6, 7):
        left = [(i, 2000 * i, {"A": 2000 * i, "C": 2000 * i + 500}) for i in range(n)]
        right = [
            (i + 10, 2000 * i + 200, {"A": 2000 * i + 200, "C": 2000 * i + 500 + (10 * i)})
            for i in range(n)
        ]
        exact = linked_rows(left, right, "C", 0)
        assert dict(exact) == {(0, 10): [("C", 500)]}
        hypothetical = linked_rows(left, right, "AC", 6)
        assert all(len(matches) < 2 for matches in hypothetical.values())
        assert any(a >= 6 and b >= 6 for a, b in frontier(left, right, exact)) == (n == 7)
        right[0][2]["C"] += 4
        assert not linked_rows(left, right, "C", 0)
        assert len(linked_rows(left, right, "C", 6)) == 1
        assert frontier(left, right, {}) == [[n, n]]


def independent_rows():
    tracks = defaultdict(list)
    orders = defaultdict(set)
    for line, row in enumerate(export("clicks"), 2):
        key = file_key(row)
        clock = Fraction(row["t_abs_s"]) - key[3]
        assert clock == Fraction(row["t_rel_s"])
        ref_tick = sample(clock)
        arrivals = {
            channel: sample(clock + Fraction(row[f"tau_{channel}_ms"]) / 1000)
            for channel in "ABCD" if row[f"tau_{channel}_ms"]
        }
        assert row["is_3of4"] in {"0", "1"}
        assert len(arrivals) == 4 - int(row["is_3of4"])
        assert arrivals[key[4]] == ref_tick and ref_tick not in orders[key]
        orders[key].add(ref_tick)
        tracks[key, int(row["tid"])].append((line, ref_tick, arrivals))

    for row in export("rows"):
        if row["causal_verified"] != "1":
            continue
        key = file_key(row)
        cut = sample(Fraction(row["t0_rel"]))
        a, b = int(row["tid_a"]), int(row["tid_b"])
        remotes = set("ABCD") - {key[4]}
        prefixes = [
            sorted((record for record in tracks[key, label] if record[1] < cut),
                   key=lambda record: record[1])
            for label in (a, b)
        ]
        parent_left, parent_right = [
            [record for record in prefix if cut - 40000 <= record[1]]
            for prefix in prefixes
        ]
        time = {line: tick for side in (parent_left, parent_right) for line, tick, _ in side}
        parent = linked_rows(parent_left, parent_right, "ABCD", 6)
        assert not any(
            abs(time[l] - time[r]) <= 1000 and len(matches) >= 2
            for (l, r), matches in parent.items()
        )

        left, right = [[record for record in prefix if len(record[2]) == 4][-7:] for prefix in prefixes]
        assert len(left) >= 6 and len(right) >= 6
        reference_delays = {
            channel: [
                median(Fraction(arrivals[channel] - tick, 2) for _, tick, arrivals in side)
                for side in (left, right)
            ] for channel in remotes
        }
        sep = sum((diffs[0] - diffs[1]) ** 2 for diffs in reference_delays.values())
        assert abs(float(sep) ** 0.5 - float(row["sep_ms"])) <= 0.0001
        causes = [Fraction(row[f"dcausal_{solver}_s"]) for solver in ("trf", "lbfgs")]
        assert max(causes) <= 4 and abs(causes[0] - causes[1]) <= Fraction(1, 2)

        time = {line: tick for side in (left, right) for line, tick, _ in side}
        exact = linked_rows(left, right, remotes, 0)
        approximate = linked_rows(left, right, remotes, 6)
        options = frontier(left, right, exact)
        reused = [
            (l, r, time[l], time[r], receiver, tick)
            for (l, r), matches in exact.items() for receiver, tick in matches
        ]
        repeated = 0
        all_before = True
        for side in (left, right):
            seen = []
            for _, _, arrivals in side:
                seen.extend((receiver, arrivals[receiver]) for receiver in remotes)
            repeated += len(seen) - len(set(seen))
            all_before &= all(tick < cut for _, tick in seen)
        yield {
            "key": [list(key), cut, a, b],
            "sizes": [len(left), len(right)],
            "exact": sorted(reused),
            "near": bool(approximate),
            "frontier": options,
            "six": any(n >= 6 and m >= 6 for n, m in options),
            "remote_before": all_before,
            "within_track": repeated,
        }


def independent_measures(by_date):
    key_to_test = {
        "exact": lambda item: bool(item["exact"]),
        "all_complete": lambda item: not item["exact"],
        "near": lambda item: item["near"],
        "six": lambda item: item["six"],
    }
    for measure, test in key_to_test.items():
        proportions = [Fraction(sum(bool(test(item)) for item in items), len(items))
                       for items in by_date.values()]
        draws = sorted(sum(draw) / 4 for draw in product(proportions, repeat=4))
        yield measure, {
            "mean": sum(proportions) / 4,
            "interval": [draws[6], draws[249]],
            "omit": [(sum(proportions) - dropped) / 3 for dropped in proportions],
        }


def main():
    synthetic()
    scorer = Path(__file__).with_name("score.py")
    published = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-B", str(scorer), "--cases"], cwd=ROOT, encoding="utf-8"
    ))
    own = list(independent_rows())
    by_date = defaultdict(list)
    for expected, actual in zip(published["cases"], own, strict=True):
        expected["exact"] = sorted(tuple(pair) for pair in expected["exact"])
        assert expected == actual, (expected, actual)
        by_date[actual["key"][0][1]].append(actual)
    by_date = dict(sorted(by_date.items()))
    assert [len(items) for items in by_date.values()] == [23, 96, 17, 4]
    assert len(own) == 140

    for measure, stats in independent_measures(by_date):
        parent = published["summary"]["date_stats"][measure]
        assert abs(stats["mean"] - parent["mean"]) < 1e-12
        for part in ("interval", "omit"):
            assert all(abs(a - b) < 1e-12 for a, b in zip(stats[part], parent[part], strict=True))
    unordered = set()
    affected = set()
    samples = set()
    for item in own:
        segment, cut, a, b = item["key"]
        opportunity = tuple(segment), cut, min(a, b), max(a, b)
        unordered.add(opportunity)
        if item["exact"]:
            affected.add(opportunity)
        samples.update((tuple(segment), pair[4], pair[5]) for pair in item["exact"])
    assert len(samples) == published["summary"]["shared_samples"]
    assert len({(group, a, b) for group, _, a, b in unordered}) == published["summary"]["track_pairs"]
    count = sum(bool(item["exact"]) for item in own)
    near = sum(item["near"] for item in own)
    possible = sum(item["six"] for item in own)
    print(f"Independent check: {len(own)} windows, {count} exact affected, {near} within 3 ms, {possible} with six each")
    print(f"Unordered pair-times: {len(affected)}/{len(unordered)} affected")
    print("Independent edge, frontier, date resampling and synthetic checks passed")


if __name__ == "__main__":
    main()

"""Audit the published T-1469 localization support without refitting it."""

import argparse
import csv
import hashlib
import io
import json
import math
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PINS = {
    "rows": "134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399",
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
}
DATES = {"2023-12-24": 23, "2023-12-29": 96, "2024-01-04": 17, "2024-01-11": 4}
RECEIVERS = "ABCD"


@dataclass(frozen=True)
class Click:
    line: int
    ref_tick: int
    samples: tuple
    complete: bool


def read_rows(name):
    relative = f"experiments/s09-3of4-pace-{name}.tsv"
    local = ROOT / relative
    data = local.read_bytes() if local.is_file() else subprocess.check_output(
        ["git", "show", f"{BASE}:{relative}"], cwd=ROOT
    )
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f"input digest mismatch: {relative}")
    with io.StringIO(data.decode("utf-8"), newline="") as stream:
        yield from enumerate(csv.DictReader(stream, delimiter="\t"), 2)


def integer(value):
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError(f"not an integral sample quantity: {value}")
    return int(value)


def segment(row):
    return row["wave"], row["date"], row["file"], int(row["seg_start"]), row["ref"]


def load_clicks():
    tracks = defaultdict(list)
    used = defaultdict(set)
    for line, row in read_rows("clicks"):
        key = segment(row)
        ref_sec = Decimal(row["t_rel_s"])
        ref_tick = integer(2000 * ref_sec)
        delays = [row[f"tau_{receiver}_ms"] for receiver in RECEIVERS]
        samples = tuple(
            ref_tick + integer(2 * Decimal(delay)) if delay else None for delay in delays
        )
        complete = row["is_3of4"] == "0"
        if (
            row["is_3of4"] not in {"0", "1"}
            or row["ref"] not in RECEIVERS
            or Decimal(row["t_abs_s"]) != key[3] + ref_sec
            or samples[RECEIVERS.index(row["ref"])] != ref_tick
            or any(tick is not None and tick < 0 for tick in samples)
            or sum(tick is not None for tick in samples) != (4 if complete else 3)
            or ref_tick in used[key]
        ):
            raise ValueError(f"invalid click or duplicate reference sample at line {line}")
        used[key].add(ref_tick)
        tracks[key, int(row["tid"])].append(Click(line, ref_tick, samples, complete))
    return {key: sorted(clicks, key=lambda click: click.ref_tick) for key, clicks in tracks.items()}


def overlapping(left, right, tolerance):
    return [
        index for index, (first, second) in enumerate(zip(left.samples, right.samples))
        if first is not None and second is not None and abs(first - second) <= tolerance
    ]


def veto(left, right, cut):
    start = cut - 40000
    return any(
        abs(first.ref_tick - second.ref_tick) <= 1000 and len(overlapping(first, second, 6)) >= 2
        for first in left if start <= first.ref_tick < cut
        for second in right if start <= second.ref_tick < cut
    )


def edges(left, right, ref_index, tolerance):
    return {
        (i, j): receivers
        for i, first in enumerate(left) for j, second in enumerate(right)
        if (receivers := [r for r in overlapping(first, second, tolerance) if r != ref_index])
    }


def feasible_frontier(left_count, right_count, edges_found):
    possible = set()
    left_subsets = [
        subset for size in range(left_count + 1) for subset in combinations(range(left_count), size)
    ]
    right_subsets = [
        subset for size in range(right_count + 1) for subset in combinations(range(right_count), size)
    ]
    for left, right in product(left_subsets, right_subsets):
        if all((i, j) not in edges_found for i, j in product(left, right)):
            possible.add((len(left), len(right)))
    return sorted(
        (a, b) for a, b in possible
        if not any(other_a >= a and other_b >= b and (other_a, other_b) != (a, b)
                   for other_a, other_b in possible)
    )


def support(prefix, ref_index):
    fit = [click for click in prefix if click.complete][-7:]
    if len(fit) < 6:
        raise ValueError("parent fit has fewer than six complete rows")
    delays = [
        median((click.samples[r] - click.ref_tick) / 2 for click in fit)
        for r in range(4) if r != ref_index
    ]
    return fit, delays


def within_track_reuse(fit, ref_index):
    keys = [(r, tick) for click in fit for r, tick in enumerate(click.samples) if r != ref_index]
    return len(keys) - len(set(keys))


def audit():
    tracks = load_clicks()
    cases = {}
    dates = Counter()
    for _, row in read_rows("rows"):
        if row["causal_verified"] not in {"0", "1"}:
            raise ValueError("unknown causal flag")
        if row["causal_verified"] == "0":
            continue
        group = segment(row)
        cut = integer(2000 * Decimal(row["t0_rel"]))
        a, b = int(row["tid_a"]), int(row["tid_b"])
        key = group, cut, a, b
        if key in cases or a == b or Decimal(row["t0_abs"]) != group[3] + Decimal(row["t0_rel"]):
            raise ValueError(f"invalid window identity: {key}")
        ref_index = RECEIVERS.index(group[4])
        left = [click for click in tracks[group, a] if click.ref_tick < cut]
        right = [click for click in tracks[group, b] if click.ref_tick < cut]
        if veto(left, right, cut):
            raise ValueError(f"accepted opportunity fails the published veto: {key}")
        fit_left, left_delays = support(left, ref_index)
        fit_right, right_delays = support(right, ref_index)
        if abs(math.dist(left_delays, right_delays) - float(row["sep_ms"])) > 0.0001:
            raise ValueError(f"published delay separation mismatch: {key}")
        corrections = [Decimal(row[f"dcausal_{solver}_s"]) for solver in ("trf", "lbfgs")]
        if max(corrections) > 4 or abs(corrections[0] - corrections[1]) > Decimal("0.5"):
            raise ValueError(f"published correction mismatch: {key}")

        exact = edges(fit_left, fit_right, ref_index, 0)
        near = edges(fit_left, fit_right, ref_index, 6)
        frontier = (
            feasible_frontier(len(fit_left), len(fit_right), exact)
            if exact else [(len(fit_left), len(fit_right))]
        )
        six = any(left_n >= 6 and right_n >= 6 for left_n, right_n in frontier)
        reused = []
        for (i, j), receivers in exact.items():
            first, second = fit_left[i], fit_right[j]
            for r in receivers:
                reused.append([
                    first.line, second.line, first.ref_tick, second.ref_tick,
                    RECEIVERS[r], first.samples[r],
                ])
        before = all(
            sample < cut for click in fit_left + fit_right
            for r, sample in enumerate(click.samples) if r != ref_index
        )
        cases[key] = {
            "key": [list(group), cut, a, b],
            "sizes": [len(fit_left), len(fit_right)],
            "exact": reused,
            "near": bool(near),
            "frontier": [list(counts) for counts in frontier],
            "six": six,
            "remote_before": before,
            "within_track": within_track_reuse(fit_left, ref_index)
            + within_track_reuse(fit_right, ref_index),
        }
        dates[group[1]] += 1
    if dict(dates) != DATES:
        raise ValueError(f"fixed panel changed: {dates}")
    return list(cases.values())


def count_summary(cases):
    affected = [case for case in cases if case["exact"]]
    return {
        "windows": len(cases),
        "exact": len(affected),
        "all_complete": len(cases) - len(affected),
        "near": sum(case["near"] for case in cases),
        "six": sum(case["six"] for case in cases),
        "all_remote_before": sum(case["remote_before"] for case in cases),
        "exact_remote_before": sum(case["remote_before"] for case in affected),
        "outside_history": sum(
            any(min(pair[2:4]) < case["key"][1] - 40000 for pair in case["exact"])
            for case in affected
        ),
        "ref_separated": sum(
            any(abs(pair[2] - pair[3]) > 1000 for pair in case["exact"]) for case in affected
        ),
        "within_track": sum(case["within_track"] > 0 for case in cases),
    }


def date_interval(dates, measure):
    fractions = [summary[measure] / summary["windows"] for summary in dates.values()]
    replicates = sorted(sum(draw) / 4 for draw in product(fractions, repeat=4))
    return {
        "mean": sum(fractions) / 4,
        "interval": [replicates[6], replicates[249]],
        "omit": [
            sum(other for index, other in enumerate(fractions) if index != omitted) / 3
            for omitted in range(4)
        ],
    }


def summarize(cases):
    impacted = [case for case in cases if case["exact"]]
    dates = {
        date: count_summary([case for case in cases if case["key"][0][1] == date])
        for date in DATES
    }

    def track_pairs(items, file_only):
        return len({
            (case["key"][0][2] if file_only else tuple(case["key"][0]),
             tuple(sorted(case["key"][2:]))) for case in items
        })

    return {
        "all": count_summary(cases),
        "dates": dates,
        "track_pairs": track_pairs(cases, False),
        "file_track_pairs": track_pairs(cases, True),
        "affected_track_pairs": track_pairs(impacted, False),
        "affected_file_track_pairs": track_pairs(impacted, True),
        "shared_samples": len({
            (tuple(case["key"][0]), pair[4], pair[5])
            for case in impacted for pair in case["exact"]
        }),
        "fit_row_uses_by_side": [
            sum(len({pair[side] for pair in case["exact"]}) for case in impacted)
            for side in (0, 1)
        ],
        "unique_fit_rows": len({
            line for case in impacted for pair in case["exact"] for line in pair[:2]
        }),
        "date_stats": {
            measure: date_interval(dates, measure)
            for measure in ("exact", "all_complete", "near", "six")
        },
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json", action="store_true")
    cli.add_argument("--cases", action="store_true")
    args = cli.parse_args()
    cases = audit()
    summary = summarize(cases)
    if args.cases or args.json:
        print(json.dumps({"summary": summary, "cases": cases} if args.cases else summary))
        return

    totals = summary["all"]
    n = totals["windows"]
    print(f"Original complete support: {n}/{n}; exclusive complete support: {totals['all_complete']}/{n}")
    print(f"Exact affected: {totals['exact']}/{n}; within 3 ms: {totals['near']}/{n}")
    print(f"At least six complete rows on both sides possible: {totals['six']}/{n}")
    print(f"Exact affected with all remote picks before cutoff: "
          f"{totals['exact_remote_before']}/{totals['all_remote_before']}")
    print(f"Unique shared samples: {summary['shared_samples']}; affected segment/track pairs: "
          f"{summary['affected_track_pairs']}/{summary['track_pairs']}")
    for date, counts in summary["dates"].items():
        print(f"{date}: affected {counts['exact']}/{counts['windows']}, "
              f"within 3 ms {counts['near']}/{counts['windows']}, six each {counts['six']}/{counts['windows']}")
    stats = summary["date_stats"]["exact"]
    print(f"Equal-date lost-support fraction: {stats['mean']:.4f}; "
          f"descriptive interval {stats['interval'][0]:.4f}–{stats['interval'][1]:.4f}")


if __name__ == "__main__":
    main()

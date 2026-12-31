"""Independently rebuild timestamp joins and estimate held predictions."""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import sys
import math
from statistics import mean

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Case, cases, inputs, run, summarize


def time_map(table, offset):
    bins = defaultdict(list)
    for index, start in enumerate(table["t"]):
        key = int(start) + offset
        bins[key // 500].append((key, index))
    return bins


def entries(bins, lo, hi):
    return [
        (ms, index)
        for bucket in range(lo // 500, hi // 500 + 1)
        for ms, index in bins.get(bucket, ())
        if lo <= ms <= hi
    ]


def nearest(bins, requested):
    found = entries(bins, requested - 500, requested + 500)
    return found[0] if len(found) == 1 else None


def covered(raw, item, omit, floor=100):
    if item is None:
        return False
    _, index = item
    depth = raw["d"][index]
    return (
        raw["unique"][index] and raw["base"][index] and raw["pre"][index]
        and math.isfinite(depth) and depth >= floor
        and not (omit and raw["bad"][index])
    )


def alternative_join(tables, groups, shift, omit):
    cases, flow = [], {}
    for group, tags in groups:
        counts = flow[group] = Counter()
        for donor, recipient in permutations(tags, 2):
            raw_a, raw_b = tables[donor], tables[recipient]
            offset_a = shift if donor < recipient else 0
            offset_b = shift if recipient < donor else 0
            a, b = time_map(raw_a, offset_a), time_map(raw_b, offset_b)
            for ib, native in enumerate(raw_b["t"]):
                counts["candidates"] += 1
                t = int(native) + offset_b
                ends = entries(a, t - 124999, t - 65000)
                if not ends:
                    counts["donor boundary"] += 1
                    continue
                c, ic = max(ends)
                past = entries(b, c - 59999, c)
                if not past:
                    counts["pre-cue boundary"] += 1
                    continue
                pre, ip = max(past)
                aa = [nearest(a, c - 120000), nearest(a, c - 60000), (c, ic)]
                bb = [
                    nearest(b, pre - 60000), (pre, ip), nearest(b, t - 120000),
                    nearest(b, t - 60000), (t, ib),
                ]
                if not all(covered(raw_a, item, omit) for item in aa) or not all(
                    covered(raw_b, item, omit) for item in bb
                ):
                    counts["prior coverage"] += 1
                    continue
                af = [float(raw_a["flag"][index]) for _, index in aa]
                bf = [float(raw_b["flag"][index]) for _, index in bb[2:4]]
                if any(not math.isfinite(x) for x in af + bf) or any(
                    time + 60000 > t for time, _ in bb[2:4]
                ):
                    counts["mark coverage"] += 1
                    continue
                a0, a1, a2 = [float(raw_a["d"][index]) for _, index in aa]
                b0, b1, b2, b3, b4 = [float(raw_b["d"][index]) for _, index in bb]
                gap = a2 - b1
                sign = -1 if gap < 0 else 1
                advance = sign * (b1 - b0)
                if abs(gap) < 30 or advance < 10:
                    counts["no prior approach"] += 1
                    continue
                later = nearest(b, t + 60000)
                if not covered(raw_b, later, omit, 0):
                    counts["outcome coverage"] += 1
                    continue
                after_depth = float(raw_b["d"][later[1]])
                placebo = min(entries(a, t + 65000, t + 124999), default=None)
                future = float(raw_a["flag"][placebo[1]]) if covered(raw_a, placebo, omit) else math.nan
                features = (
                    a2, b4, a2 - b4, abs(gap), sign, advance, sign * (b3 - b2),
                    sign * (b4 - b3), a1 - a0, a2 - a1, sum(af[:2]) / 2,
                    sum(bf) / 2, (t - c) / 1000,
                )
                cases.append(Case(
                    (donor, recipient, int(native), c - offset_a), group, features,
                    af[2], future, sign * ((b4 - b3) - (after_depth - b4)),
                ))
                counts["eligible"] += 1
    return cases, flow


def augmented_fit(features, y, weights, test, has_cue=False):
    means = weights @ features / sum(weights)
    constant = np.ptp(features, axis=0) == 0
    means[constant] = features[0, constant]
    deviations = features - means
    scales = np.linalg.norm(deviations * np.sqrt(weights[:, None]), axis=0) / math.sqrt(sum(weights))
    scales[constant] = 1
    design = np.column_stack((np.ones(len(y)), deviations / scales))
    penalty = np.column_stack((np.zeros(features.shape[1]), np.eye(features.shape[1]) * math.sqrt(20)))
    design = np.vstack((design * np.sqrt(weights[:, None]), penalty))
    rhs = np.r_[y * np.sqrt(weights), np.zeros(features.shape[1])]
    coefficients = np.linalg.lstsq(design, rhs, rcond=None)[0]
    if has_cue and coefficients[-1] < 0:
        return augmented_fit(features[:, :-1], y, weights, test[:, :-1])
    return coefficients[0] + ((test - means) / scales) @ coefficients[1:]


def verify_cutoff():
    times = np.arange(-120000, 480000, 60000)
    valid = np.ones(len(times), dtype=bool)
    shared = dict(t=times, unique=valid, base=valid, pre=valid, bad=~valid)
    a = dict(shared, d=np.full(len(times), 800.0), flag=np.ones(len(times)))
    b = dict(shared, d=400.0 + np.arange(len(times)) * 20, flag=np.zeros(len(times)))
    issue = 180000

    def at_issue(donor, recipient):
        rows, _ = cases({"A": donor, "B": recipient}, (("synthetic", ("A", "B")),))
        return next(row for row in rows if row.key[:3] == ("A", "B", issue))

    original = at_issue(a, b)
    changed_a = dict(a, flag=np.where(times >= issue, 0.0, a["flag"]))
    changed_b = dict(b, d=b["d"] + np.where(times == issue + 60000, 3, 0))
    changed = at_issue(changed_a, changed_b)
    assert (original.key, original.features, original.mark) == (
        changed.key, changed.features, changed.mark
    )
    assert original.future != changed.future and changed.target == original.target - 3


def main(folder):
    verify_cutoff()
    tables, groups = inputs(folder)
    original = run(tables, groups)
    alternate = run(tables, groups, alternative_join, augmented_fit)
    maximum = 0.0
    for name, (left, left_flow) in original.items():
        right, right_flow = alternate[name]
        assert left_flow == right_flow and len(left) == len(right), name
        for x, y in zip(sorted(left), sorted(right)):
            assert x[:3] == y[:3], (name, x[:3], y[:3])
            maximum = max(maximum, *(abs(first - second) for first, second in zip(x[3:], y[3:])))
    assert maximum < 1e-8, maximum
    report = summarize(alternate)
    for name, (rows, _) in alternate.items():
        by_date = defaultdict(list)
        for _, date, _, y, baseline, mark in rows:
            by_date[date].append(abs(y - baseline) - abs(y - mark))
        if by_date:
            independent_gain = mean(mean(values) for values in by_date.values())
            assert abs(independent_gain - report[name]["gain"]) < 1e-8, name
    for label in ("primary", "omit", "minus", "plus", "past_common", "future_common"):
        part = report[label]
        if part["n"]:
            zero, baseline, cue = part["mae"]
            print(f"{label} n={part['n']} zero={zero:.6f} baseline={baseline:.6f} cue={cue:.6f} gain={part['gain']:+.6f}")
        else:
            print(f"{label} n=0")
    print(f"Independent joins and predictions agree (max difference < 1e-8). {report['verdict']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    main(parser.parse_args().inputs)

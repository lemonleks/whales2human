"""Find relative arrival offsets from local seconds. No clock prior in the search."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from math import isfinite
from statistics import median

S = 1_000_000
TOL = 4_000


def regular(clicks, blocked=()):
    """Eight consecutive arrivals, away from exclusions. All arguments in us."""
    times = sorted(set(clicks))
    blocked = sorted(blocked)
    stop = -float("inf")
    j = streak = 0
    for i, t in enumerate(times):
        while j < len(blocked) and blocked[j][0] <= t:
            stop = max(stop, blocked[j][1])
            j += 1
        streak = streak + 1 if i and 250000 <= t-times[i-1] <= 1500000 else 1
        if streak >= 8 and times[i-7] > stop:
            yield tuple(times[i-7:i+1])


def matches(streams):
    """Match all streams, only comparing trains in nearby duration bins."""
    buckets = defaultdict(list)
    candidates = defaultdict(list)
    shifts = list(product((-1, 0, 1), repeat=3))
    for b in sorted(streams):
        pending = []
        for j, y in enumerate(streams[b]):
            n = len(y)
            u, v, w = ((y[k]-y[0])//TOL for k in (1, n//2, n-1))
            for du, dv, dw in shifts:
                for a, i, x in buckets.get((n, u+du, v+dv, w+dw), ()):
                    diff = [p-q for p, q in zip(x, y)]
                    if max(diff)-min(diff) <= TOL:
                        candidates[a, b].append((i, j, median(diff)))
            pending.append(((n, u, v, w), (b, j, y)))
        for key, entry in pending:
            buckets[key].append(entry)
    return {pair: distinct(rows, streams[pair[0]], streams[pair[1]])
            for pair, rows in candidates.items()}


def distinct(rows, left, right):
    na = Counter(i for i, j, d in rows)
    nb = Counter(j for i, j, d in rows)
    eligible = sorted((left[i][0], right[j][0], left[i][-1], right[j][-1], d)
                      for i, j, d in rows if na[i] == nb[j] == 1)
    ends, kept = [], []
    for a, b, x, y, d in eligible:
        if any(a <= ax and x >= aa or b <= by and y >= bb for aa, bb, ax, by in ends):
            continue
        ends.append((a, b, x, y))
        kept.append((d, a))
    return sorted(kept)


def band(rows):
    start = end = left = 0
    for right, (delta, _) in enumerate(rows):
        while delta-rows[left][0] > S:
            left += 1
        if right+1-left > end-start:
            start, end = left, right+1
    return rows[start:end]


def span(rows):
    times = [t for d, t in rows]
    return (max(times)-min(times))/S if times else 0


def estimate(rows):
    if not rows:
        return dict(status="no_match", n=0)
    core = band(sorted(rows))
    center = median(d for d, t in core)
    errors = [abs(d-center) for d, t in core]
    other = band(sorted((d, t) for d, t in rows if abs(d-center) > S))
    status = "supported"
    if len(core) < 3 or span(core) < 30:
        status = "sparse"
    elif len(core) <= 2*len(other) or (len(other) >= 3 and span(other) >= 30):
        status = "competing"
    return dict(status=status, n=len(core), total=len(rows), delta_s=center/S,
                span_s=span(core), first_s=min(t for d, t in core)/S,
                last_s=max(t for d, t in core)/S, mad_ms=median(errors)/1000,
                max_ms=max(errors)/1000, rival=len(other), rival_span_s=span(other))


def compare(c, r, listed=None):
    if c["status"] != "supported" or r["status"] != "supported":
        return "insufficient"
    if abs(c["delta_s"]-r["delta_s"]) > 1:
        return "disagree"
    if max(c["first_s"], r["first_s"]) > min(c["last_s"], r["last_s"]):
        return "separate_spans"
    if listed is None:
        return "no_start"
    diff = abs(c["delta_s"]-listed)
    if diff <= 2:
        return "consistent"
    return "hour_error" if abs(diff-3600) <= 2 else "discrepancy"


def read_pair(path):
    streams = {"A": [], "B": []}
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        if next(reader, []) != ["side", "seconds"]:
            raise ValueError("Expected side,seconds")
        for side, stamp in reader:
            if side not in streams or not isfinite(float(stamp)):
                raise ValueError("Expected A or B and finite local seconds")
            streams[side].append(round(float(stamp)*S))
    return {k: list(regular(v)) for k, v in streams.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="side,seconds with A/B local click arrivals")
    parser.add_argument("--listed", type=float, help="nominal start B minus start A, seconds")
    args = parser.parse_args()
    result = estimate(matches(read_pair(args.csv)).get(("A", "B"), []))
    if args.listed is not None and result["status"] == "supported":
        if not isfinite(args.listed):
            parser.error("nonfinite reference")
        result["difference_from_log_s"] = round(result["delta_s"]-args.listed, 7)
    print(json.dumps({"regular_only": result, "independent_check": "required"}, indent=2))

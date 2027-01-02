"""Recount the case panel and held-out score without importing the scorer."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import gzip
from hashlib import sha256
from itertools import combinations_with_replacement
import json
from math import factorial, isclose, isfinite, log1p
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
AUDIT = "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
MINUTES = "experiments/tagged-course/norway/headings.csv.gz"
AUDIT_SHA = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
MINUTE_SHA = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
TAG_GROUP = {}
for group, prefix, suffixes in (
    (0, "sw05_", ("199a", "199b", "199c")),
    (1, "sw17_", ("182a", "182b")),
    (2, "sw17_", ("186a", "186b")),
    (3, "sw19_", ("244a", "245a")),
    (4, "sw19_", ("255b", "255c")),
    (5, "sw19_", ("259a", "259b")),
):
    TAG_GROUP.update((prefix + suffix, group) for suffix in suffixes)


def table(path, digest):
    blob = subprocess.run(["git", "show", f"{PIN}:{path}"], cwd=ROOT,
                          check=True, stdout=subprocess.PIPE).stdout
    if sha256(blob).hexdigest() != digest:
        raise ValueError(path)
    records = csv.reader(gzip.decompress(blob).decode("utf-8").splitlines())
    cols = next(records)
    return [dict(zip(cols, record)) for record in records]


def sweep(records):
    """Build intervals from a count of marks crossing each boundary."""
    deltas = Counter()
    first_row = {}
    for start, end, row in records:
        deltas[start] += 1
        deltas[end] -= 1
        first_row.setdefault(start, row)
    open_count = 0
    runs = []
    for point, delta in sorted(deltas.items()):
        if open_count == 0 and delta > 0:
            origin = point
        open_count += delta
        if open_count == 0:
            runs.append((origin, point, first_row[origin]))
    return runs


def extract():
    bad_tags = set()
    limits = defaultdict(list)
    depths = defaultdict(lambda: defaultdict(list))
    markers = defaultdict(list)
    for record in table(MINUTES, MINUTE_SHA):
        tag = record["tag"]
        if tag not in TAG_GROUP:
            continue
        try:
            timestamp = datetime.fromisoformat(record["start_utc"])
            elapsed = (timestamp - datetime(1970, 1, 1)).total_seconds()
            start = round(elapsed * 1000)
        except (ValueError, OverflowError):
            bad_tags.add(tag)
            continue
        value = record["least_depth_m"]
        depths[tag][start].append((float(value) if value else float("nan"),
                                   record["session"], record["sonar"]))
    for row, record in enumerate(table(AUDIT, AUDIT_SHA), start=1):
        tag, mode = record["ind"], record["label"]
        if tag not in TAG_GROUP or mode not in {"RC", "BUZZ"}:
            continue
        try:
            s = round(float(record["GMTtime"]) * 1000)
        except (ValueError, OverflowError):
            bad_tags.add(tag)
            continue
        try:
            duration = round(float(record["duration"]) * 1000)
        except (ValueError, OverflowError):
            duration = 0
        if duration <= 0:
            limits[tag].append(s)
        else:
            markers[tag, mode].append((s, s + duration, row))
    return bad_tags, limits, depths, markers


def deep(rows):
    return len(rows) == 1 and isfinite(rows[0][0]) and rows[0][0] >= 100


def recount():
    bad_tags, limits, depths, markers = extract()
    panel, rejected = {}, {}
    for tag, group in TAG_GROUP.items():
        if tag in bad_tags:
            continue
        limit = min(limits[tag], default=float("inf"))
        depth_rows = depths[tag]
        rc = sweep(markers[tag, "RC"])
        buzz = sweep(markers[tag, "BUZZ"])
        clock = [start + 60_000 for start, rows in sorted(depth_rows.items()) if len(rows) == 1]
        for start, end, locator in rc:
            for t in clock:
                if t > min(end, limit):
                    break
                if t < start + 15_000:
                    continue
                window = [depth_rows.get(x, []) for x in range(t - 300_000, t, 60_000)]
                prior_buzz = [mark for mark in buzz if mark[0] < t]
                if not all(map(deep, window)) or any(x[1] > t for x in prior_buzz):
                    continue
                break
            else:
                continue
            if t > min(end, limit):
                continue
            h = t + 60_000
            key = tag, t, locator
            follow = [event for event in buzz if t <= event[0] < h]
            b = follow[0][0] if follow else None

            if len(depth_rows.get(t, [])) != 1:
                rejected[key] = "missing target minute"
            elif limit < h:
                rejected[key] = "target crosses invalid marker"
            elif b is not None and b - end <= 1000:
                label = 0
            elif end >= h:
                label = 2
            elif h - end <= 1000:
                rejected[key] = "incomplete end grace"
            else:
                label = 1
            if key in rejected:
                continue

            z = [x[0][0] for x in window]
            steps = [right - left for left, right in zip(z, z[1:])]
            recent = steps[2] > 0 > steps[3] or steps[2] < 0 < steps[3]
            stale = steps[0] > 0 > steps[1] or steps[0] < 0 < steps[1]
            depths_so_far = []
            key_min = t - 60_000
            while deep(row := depth_rows.get(key_min, [])):
                depths_so_far.append(row[0][0])
                key_min -= 60_000
            occupancy = sum(max(0, min(e, t) - max(s, t - 60_000)) for s, e, _ in rc)
            last = max((e for _, e, _ in prior_buzz), default=t - 600_000)
            x = (z[4], steps[3], log1p(len(depths_so_far)), max(depths_so_far) - z[4],
                 log1p((t - start) / 1000), occupancy / 1000,
                 log1p(min(600, (t - last) / 1000)),
                 sum(s >= t - 300_000 for s, _, _ in prior_buzz),
                 int(window[-1][0][1] == "Baseline"), int(window[-1][0][2] == "yes"))
            boundary = (any(abs(end - edge) <= 1000 for edge in (t, h)) or
                        any(abs(s - edge) <= 1000 for s, _, _ in buzz for edge in (t, h)) or
                        any(abs(s - end) <= 1000 for s, _, _ in follow))
            quiet = all(row[0][1:] == ("Baseline", "no") for row in window)
            panel[key] = (group, label, recent, stale, b, not boundary, quiet, x,
                          start, end, follow[0][2] if follow else None)
    return panel, rejected


def key(case):
    return case["tag"], case["t"], case["rc_row"]


def score(payload):
    eligible, rejected = recount()
    actual = {key(row): row for row in payload["cases"]}
    skips = {key(row): row["reason"] for row in payload["excluded"]}
    assert len(actual) == len(payload["cases"])
    assert len(skips) == len(payload["excluded"])
    failed = set(skips) - set(rejected)
    assert failed <= set(eligible)
    assert set(actual) | failed == set(eligible)
    assert rejected == {k: skips[k] for k in rejected}
    metrics = defaultdict(lambda: [Decimal(0)] * 4)
    groups = Counter(value[0] for case_key, value in eligible.items() if case_key in actual)
    classes, turns = Counter(), Counter()
    for k, record in actual.items():
        group, truth, signal, stale, start, timing, quiet, vector, a, b, buzz_row = eligible[k]
        assert (group, truth, signal, stale, start, timing, quiet, a, b, buzz_row) == tuple(
            record[field] for field in ("group", "label", "latest", "stale", "buzz_start",
                                        "timing", "quiet", "rc_start", "rc_end", "buzz_row")
        ), k
        assert all(isclose(i, j, rel_tol=1e-13, abs_tol=1e-13) for i, j in zip(vector, record["x"])), k
        classes[group, truth] += 1
        turns[group] += signal
        assert len(record["probabilities"]) == 4
        assert all(len(ps) == 3 and isclose(sum(ps), 1) and min(ps) >= 0 for ps in record["probabilities"])
        assert len({model[2] for model in record["probabilities"][1:]}) == 1
        for i, probs in enumerate(record["probabilities"]):
            error = sum((Decimal(str(p)) - int(j == truth)) ** 2 for j, p in enumerate(probs))
            metrics[group][i] += error / groups[group]
    assert all(isclose(float(sum(totals[i] for totals in metrics.values()) / len(groups)),
                       loss, rel_tol=1e-13) for i, loss in enumerate(payload["losses"]))

    observed = [metrics[group][1] - metrics[group][2] for group in sorted(groups)]
    assert all(isclose(float(x), y, rel_tol=1e-11, abs_tol=1e-13)
               for x, y in zip(observed, payload["group_gains"]))
    # Ordered-bootstrap multiplicities from unordered draws, independently of the scorer.
    n = len(observed)
    replicates = []
    for indices in combinations_with_replacement(range(n), n):
        multiplicity = factorial(n)
        for count in Counter(indices).values():
            multiplicity //= factorial(count)
        replicates.extend([sum(observed[i] for i in indices) / n] * multiplicity)
    replicates.sort()
    for p, actual_bound in zip((Decimal(".025"), Decimal(".975")), payload["primary_interval"]):
        rank = (len(replicates) - 1) * p
        lower_index = int(rank)
        lo, hi = replicates[lower_index:lower_index + 2]
        assert isclose(float(lo + (rank - lower_index) * (hi - lo)), actual_bound, abs_tol=1e-13)
    adequate = sum(count >= 30 and turns[group] >= 8 for group, count in groups.items())
    assert adequate == payload["adequate_groups"]
    print(f"Independent recount matched {len(actual)} scored rows and {len(skips)} censored rows")
    print(f"Independent primary gain {float(sum(observed) / n):+.9f}; {adequate} adequate groups")
    print("Independent features, marker locators, group weights and bootstrap bounds matched")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="?", type=Path)
    args = parser.parse_args()
    if args.cases:
        score(json.loads(args.cases.read_text(encoding="utf-8")))
        return
    with TemporaryDirectory() as work:
        path = Path(work) / "cases.json"
        subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("score.py")),
                        "--cases", str(path)], cwd=ROOT, check=True, stdout=subprocess.PIPE)
        score(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()

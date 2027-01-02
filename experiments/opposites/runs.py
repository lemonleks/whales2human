"""Pair 6. Audit the original day keys and remove the copied list before scoring."""

from array import array
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import runpy
import sys

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
COPIED = "sw19_243a"


def load(path):
    with open(path, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise SystemExit("Unexpected S429C release")
    lists = defaultdict(lambda: array("d"))
    with open(path) as f:
        next(f)
        for line in f:
            _, time, tag, _ = line.split()
            lists[tag.strip('"')].append(float(time))
    return lists


def overlap(lists):
    a, b = (np.unique(lists[tag]) for tag in (COPIED, "sw19_241a"))
    print("sw19_243a vs sw19_241a: shift, unique times, <2 ms, <=2 ms")
    for shift in (0, 0.31, -0.47, 1.13):
        t = a + shift
        j = np.searchsorted(b, t).clip(1, len(b) - 1)
        nearest = np.minimum(abs(b[j] - t), abs(b[j - 1] - t))
        print(shift, len(a), sum(nearest < 0.002), sum(nearest <= 0.002))


def extract(lists):
    cases = defaultdict(list)
    audit = defaultdict(lambda: np.zeros(10, dtype=int))
    for tag, times in lists.items():
        day = tag[:-1]
        d = np.diff(np.sort(times))
        edges = np.flatnonzero(np.diff(np.r_[0, (d >= 0.2) & (d <= 2.5), 0]))
        spans = edges.reshape(-1, 2)
        widths = spans[:, 1] - spans[:, 0]
        runs = [d[i:j] for i, j in spans if j - i >= 128]
        n = sum(map(len, runs))
        keep = n >= 1000
        short = widths[widths < 128]
        audit[day] += [
            1,
            len(times),
            len(d) - widths.sum(),
            len(short),
            short.sum(),
            int(not keep),
            0 if keep else n,
            int(keep),
            len(runs) if keep else 0,
            n if keep else 0,
        ]
        if keep:
            cases[day].append([score["alpha"](runs), n])
    return cases, audit


def table(cases, audit):
    print(
        "group tags clicks gap_out short_runs short_gaps failed_tags failed_gaps used_tags used_runs used_gaps mean_minus_one"
    )
    for day, counts in sorted(audit.items()):
        tags, clicks, outside, _, short, failed, lost, used, _, kept = counts
        assert tags == failed + used and clicks - tags == outside + short + lost + kept
        estimate = f"{score['memory'](np.array(cases[day])):+.6f}" if used else "NA"
        print(day, *counts, estimate)


def summarize(name, cases, audit):
    rng = np.random.default_rng(1)
    # The original score shares the generator across all eligible tests.
    for groups in [14] * 5 + [33] * 4 + [36] * 4:
        rng.integers(0, groups, (score["DRAWS"], groups))
    print(name, "totals", *sum(audit.values()))
    score["verdict"](
        name,
        cases,
        score["memory"],
        "wanders",
        "held",
        lambda n, d: n >= 30 and d >= 15,
        rng,
    )
    by_day = np.array([score["memory"](np.array(v)) for v in cases.values()])
    a = np.array([x for rows in cases.values() for x, _ in rows])
    print(
        "groups + - zero",
        sum(by_day > 0),
        sum(by_day < 0),
        sum(by_day == 0),
        "quartiles",
        *(f"{q:.4f}" for q in np.percentile(a, [25, 50, 75])),
        "tags above 1",
        sum(a > 1),
    )


if __name__ == "__main__":
    lists = load(sys.argv[1])
    overlap(lists)
    raw, counts = extract(lists)
    table(raw, counts)
    summarize("original", raw, counts)
    del lists[COPIED]
    kept, audit = extract(lists)
    assert all(np.array_equal(v, counts[k]) for k, v in audit.items())
    assert set(counts) - set(audit) == {COPIED[:-1]}
    summarize("corrected", kept, audit)
    daily = defaultdict(list)
    calendar = defaultdict(lambda: np.zeros(10, dtype=int))
    for key, v in audit.items():
        calendar[key[:8]] += v
        if key in kept:
            daily[key[:8]].extend(kept[key])
    print("Calendar replacement row")
    table(daily, {"sw16_134": calendar["sw16_134"]})
    summarize("calendar", daily, calendar)

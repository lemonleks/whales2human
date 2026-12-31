"""Post-review sensitivity in T-5218. Read exact audit.py --pairs CSV from stdin."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys


def rows():
    # Report supplies only the group IDs. Recompute scores with exact fractions.
    listed = {}
    for line in Path(__file__).with_name("summary.txt").read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1] == "encounters":
            panel = fields[0]
        if len(fields) == 10 and fields[0].isdigit() and fields[2].startswith("dep"):
            key = panel, int(fields[0])
            assert key not in listed
            listed[key] = int(fields[1]), F(fields[-1])
    assert len(listed) == 142
    raw = defaultdict(dict)
    for r in csv.DictReader(sys.stdin):
        if r["window"] != "after":
            continue
        key = r["panel"], int(r["id"])
        assert r["moment"] not in raw[key]
        raw[key][r["moment"]] = 100*(F(r["Q1"])-F(r["Q2"]))
    assert raw.keys() == listed.keys()
    for key in listed:
        assert len(raw[key]) == 3
        score = mean(raw[key].values())
        group, reference = listed[key]
        assert abs(score-reference) <= F(1, 200000000)
        yield *key, group, score


def fmt(value):
    return f"{float(value):+.8f}"


def by_unit(groups):
    # Every remaining denominator is positive. The k largest group sums
    # therefore minimize the numerator for k removals, even for unequal groups.
    totals = {i: sum(items) for i, items in groups.items()}
    n = sum(map(len, groups.values()))
    ordered = sorted(totals, key=lambda i: (-totals[i], i))
    left, count = sum(totals.values()), n
    assert left > 0
    for k, i in enumerate(ordered, 1):
        before = left/count
        left -= totals[i]
        count -= len(groups[i])
        if left <= 0:
            assert count > 0
            print("minimum units", k, "IDs", *ordered[:k], "remaining encounters", count,
                  "before and after (same order)", fmt(before), fmt(left/count))
            break
    else:
        raise ValueError("no nonpositive subset")
    # Extremes of the actual mean for all one- and two-unit deletions.
    for k in (1, 2):
        s = sum(totals.values())
        values = [(s-sum(totals[i] for i in ids))/(n-sum(len(groups[i]) for i in ids))
                  for ids in combinations(totals, k)]
        print("delete", k, "range", fmt(min(values)), fmt(max(values)))


def main():
    data = list(rows())
    for name in ("new", "known"):
        cases, dates = {}, defaultdict(list)
        for panel, i, group, score in data:
            if panel == name:
                cases[i] = [score]
                dates[group].append(score)
        x = sorted(v[0] for v in cases.values())
        print(name, len(x), "mean in points", fmt(mean(x)))
        print("k, drop highest, drop lowest, trim k each end")
        for k in (3, 5):
            print(k, fmt(mean(x[:-k])), fmt(mean(x[k:])), fmt(mean(x[k:-k])))
        print("encounters", len(cases))
        by_unit(cases)
        print("UTC components", len(dates))
        by_unit(dates)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()

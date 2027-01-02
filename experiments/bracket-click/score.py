"""Estimate the timestamp of a masked click. Standard library, Python 3.9+."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction
from pathlib import Path
from random import Random
from statistics import fmean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
COPIES = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
          2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
SHARED = {date(2006, 7, day) for day in (23, 24)}
RULES = ("switch", "midpoint", "local", "reversed")


def predict(a, span, d):
    mid = span / 2
    inside = min(a, d) <= mid <= max(a, d)
    offset = (a - d) / 6
    local = min(span, max(0, mid + offset))
    return inside, (local if inside else mid, mid, local, span - local if inside else mid)


def select(rows, audit):
    counts = Counter()
    visible = defaultdict(list)
    days = defaultdict(list)
    for row in rows:
        n = int(row["codanum"])
        if n in COPIES:
            counts["copy"] += 1
            continue
        if int(row["nclicks"]) != 5:
            counts["other_length"] += 1
            continue
        day = date(*(int(row[k]) for k in ("year", "month", "day")))
        if day != datetime.strptime(row["date"], "%m/%d/%Y").date():
            raise ValueError(n)
        if day in SHARED:
            counts["shared"] += 1
            continue
        days[day]  # Keep empty dates in the audit.
        gaps = [1000 * Fraction(row[f"ICI{i}"]) for i in range(1, 10)]
        a, b, c, d = gaps[:4]
        span = b + c
        if min(a, b, c, d) <= 0 or any(gaps[4:]):
            counts["invalid"] += 1
            continue
        if min(a, d) < 15 or span < 30:
            counts["spacing"] += 1
            continue
        if any(abs(a-x) <= 2 and abs(span-y) <= 4 and abs(d-z) <= 2
               for x, y, z in visible[day]):
            counts["near"] += 1
            continue
        visible[day].append((a, span, d))
        inside, estimates = predict(a, span, d)
        errors = tuple(abs(p - b) for p in estimates)
        days[day].append((inside, errors))
        counts["kept"] += 1
        counts["short_hidden_gaps"] += int(b < 15) + int(c < 15)
        if audit:
            print("case", row["loc"], day, n, int(inside), *errors)
    if audit:
        for day in sorted(days):
            print("date", day, len(days[day]))
    print("input", len(rows), *(f"{k}={counts[k]}" for k in
          "copy other_length shared invalid spacing near kept short_hidden_gaps".split()))
    return {d: cases for d, cases in sorted(days.items()) if cases}


def interval(gains):
    years = sorted({d.year for d in gains})
    blocks = [[g for d, g in gains.items() if d.year == y] for y in years]
    rng = Random(654)
    draws = sorted(fmean(g for _ in years for g in rng.choice(blocks))
                   for _ in range(10000))
    omit = [fmean(g for d, g in gains.items() if d.year != y) for y in years]
    return fmean(gains.values()), draws[249], draws[9749], min(omit), max(omit)


def summarize(days):
    means = {}
    print("date n inside", *RULES)
    for day, cases in days.items():
        means[day] = [fmean(column) for column in zip(*(e for _, e in cases))]
        print(day, len(cases), sum(flag for flag, _ in cases),
              *(f"{x:.4f}" for x in means[day]))
    cases = [case for group in days.values() for case in group]
    years = len({d.year for d in days})
    overall = [fmean(col) for col in zip(*means.values())]
    print("all", len(cases), "dates", len(days), "years", years,
          *(f"{x:.4f}" for x in overall))
    support = len(days) >= 10 and years >= 5
    for side in (True, False):
        subset = [e for flag, e in cases if flag == side]
        support &= len(subset) >= 10
        print("inside" if side else "outside", len(subset), "call means",
              *(f"{fmean(col):.4f}" for col in zip(*subset)))
    if not support:
        return "insufficient"
    passes, fails = overall[0] < overall[3], False
    for i in (1, 2):
        wins = sum(e[0] < e[i] for _, e in cases)
        ties = sum(e[0] == e[i] for _, e in cases)
        stats = interval({d: m[i] - m[0] for d, m in means.items()})
        print("vs", RULES[i], "W/T/L", wins, ties, len(cases)-wins-ties,
              "gain CI omit", *(f"{x:.4f}" for x in stats))
        gain, lo, hi, worst, _ = stats
        passes &= gain >= 1 and lo > 0 and worst > 0
        fails |= hi < 1
    return "retire" if fails else "pass" if passes else "unresolved"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if hashlib.sha256(args.csv.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected S782M input digest")
    with args.csv.open(newline="") as f:
        rows = list(csv.DictReader(f))
    results = []
    for basin in ("BAL", "HEL"):
        print(basin)
        days = select([r for r in rows if r["loc"] == basin], args.audit)
        results.append(summarize(days))
        print(basin, results[-1])
    print("joint", "retire" if "retire" in results else
          "pass" if results == ["pass", "pass"] else "inconclusive")


if __name__ == "__main__":
    main()

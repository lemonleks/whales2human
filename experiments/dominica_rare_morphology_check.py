"""Recount the frozen eligibility gate and the superseded subset diagnostic."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

EXPECTED = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def valid_target(row):
    n = int(row["nClicks"])
    gaps = [Decimal(row[f"ICI{i}"] or "0") for i in range(1, 10)]
    return (3 <= n <= 8 and all(g > 0 for g in gaps[:n-1])
            and not any(g > 0 for g in gaps[n-1:]) and Decimal(row["Duration"]) > 0)


def subset_diagnostic(old):
    counts = Counter(row["CodaType"] for row in old if row["CodaType"])
    labels = {label: n for label, n in counts.items() if 1 <= n <= 5}
    rare = [row for row in old if row["CodaType"] in labels]
    valid = [row for row in rare if valid_target(row)]
    controls = defaultdict(list)
    for row in old:
        if counts[row["CodaType"]] >= 20 and valid_target(row):
            controls[row["Date"], row["nClicks"]].append(row)
    used = set()
    dates = Counter()
    for row in sorted(valid, key=lambda r: (r["Date"], int(r["codaNUM2018"]))):
        candidates = []
        for control in controls[row["Date"], row["nClicks"]]:
            number = int(control["codaNUM2018"])
            gap = abs(Decimal(control["Duration"]) / Decimal(row["Duration"]) - 1)
            if number not in used and gap <= Decimal("0.10"):
                candidates.append((gap, number))
        if candidates:
            used.add(min(candidates)[1])
            dates[row["Date"]] += 1
    return labels, len(rare), len(valid), dates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--review", action="store_true", help="also recount the superseded subset diagnostic")
    args = parser.parse_args()
    if hashlib.sha256(args.input.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit("input SHA-256 mismatch")
    with args.input.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    counts = Counter(row["CodaType"] for row in rows if row["CodaType"])
    old = [row for row in rows if 1 <= int(row["codaNUM2018"]) <= 4930]
    rare = {label for label, n in counts.items() if 1 <= n <= 5}
    rare_old = [row for row in old if row["CodaType"] in rare]
    primary = (len(rows), len(counts), min(counts.values()), max(counts.values()), len(old), len(rare), len(rare_old))
    print(*primary)
    assert primary == (8719, 35, 6, 3589, 4930, 0, 0)
    if args.review:
        low = {label for label, n in counts.items() if n < 20}
        classified_floor = min((n, label) for label, n in counts.items() if not label.endswith("-NOISE"))
        labels, n, valid, dates = subset_diagnostic(old)
        print("full-table labels below 20", len(low), "all-noise", all(label.endswith("-NOISE") for label in low))
        print("smallest classified count and label", *classified_floor)
        print("old-only labels and counts", " ".join(f"{label}={count}" for label, count in sorted(labels.items())))
        print("old-only rare rows", n, "eligible 3-8-click rows", valid, "duration controls by date", dict(dates))
        assert len(low) == 6 and all(label.endswith("-NOISE") for label in low)
        assert classified_floor == (20, "8D")
        assert labels == {"9-NOISE": 3, "8D": 2, "7D2": 2}
        assert (n, valid, dates) == (7, 4, {"12/02/2010": 2})


if __name__ == "__main__":
    main()

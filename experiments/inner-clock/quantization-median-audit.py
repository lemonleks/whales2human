"""Audit the strict 50% S02 median exclusion using exact stored decimals."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import math
from pathlib import Path
from statistics import median
import sys

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "1.#IND", "1.#QNAN",
           "<NA>", "N/A", "NA", "NULL", "NaN", "n/a", "nan", "null"}


def read_candidates(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("S02 checksum mismatch")
    candidates = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle), start=2):
            if len(row["date"]) != 10 or row["date"] in MISSING:
                continue
            try:
                n = int(float(row["nclicks"]))
                if not 5 <= n <= 10:
                    continue
                values = [row[f"ICI{i}"] for i in range(1, n)]
                binary = list(map(float, values))
                exact = list(map(Fraction, values))
            except (ValueError, OverflowError):
                continue
            if any(not math.isfinite(value) or value <= 0 for value in binary):
                continue
            key = tuple(row[field] if row[field] not in MISSING else None
                        for field in ("loc", "date", "clan_name", "coda_type")) + (n,)
            candidates[key].append((number, binary, exact))
    return candidates


def classify(kept):
    if len(kept) < 8:
        return "group_under_8"
    columns = list(zip(*(binary for _, binary, _ in kept)))
    if any(min(column) == max(column) for column in columns):
        return "constant_position"
    means = [sum(column) / len(column) for column in columns]
    if len(columns) < 6 or max(means) / min(means) >= 1.3:
        return "not_long_even"
    return "eligible"


def audit(candidates):
    counts = {method: Counter() for method in ("binary", "exact")}
    panels = {method: {} for method in counts}
    changed = Counter()
    deviations = set()
    for key, rows in candidates.items():
        binary_med = [median(col) for col in zip(*(row[1] for row in rows))]
        exact_med = [median(col) for col in zip(*(row[2] for row in rows))]
        kept = {method: [] for method in counts}
        recovered = 0
        for row in rows:
            _, binary, exact = row
            binary_delta = [abs(value / mid - 1) for value, mid in zip(binary, binary_med)]
            exact_delta = [abs(value - mid) / mid for value, mid in zip(exact, exact_med)]
            keeps_binary = max(binary_delta) <= .5
            keeps_exact = max(exact_delta) <= Fraction(1, 2)
            if keeps_binary != keeps_exact:
                if keeps_binary or max(exact_delta) != Fraction(1, 2):
                    raise AssertionError("Unexpected median-screen discrepancy")
                recovered += 1
                deviations.add(max(binary_delta))
            for method, keep in (("binary", keeps_binary), ("exact", keeps_exact)):
                if keep:
                    kept[method].append(row)
                else:
                    counts[method]["median_outlier"] += 1
        for method, passing in kept.items():
            reason = classify(passing)
            counts[method][reason] += len(passing)
            if reason == "eligible":
                panels[method][key] = tuple(row[0] for row in passing)
            if method == "exact" and recovered:
                changed[reason] += recovered
    if panels["binary"] != panels["exact"]:
        raise AssertionError("The eligible panel changed")
    for method, count in counts.items():
        print(f"{method}: outliers={count['median_outlier']} under_8={count['group_under_8']} "
              f"outside_long_even={count['not_long_even']} constant={count['constant_position']}")
    print("recovered:", dict(sorted(changed.items())))
    print("maximum binary deviations of recovered rows:", ", ".join(map(repr, sorted(deviations))))
    panel = panels["exact"]
    print(f"identical panel: groups={len(panel)} calls={sum(map(len, panel.values()))} "
          f"dates={len({key[1] for key in panel})}")
    return panels


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply the pinned S02 CSV")
    audit(read_candidates(Path(sys.argv[1])))

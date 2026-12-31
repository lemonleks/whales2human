"""Inspect a fixed focal start and the pooled nested score."""

import csv
from pathlib import Path

for version in ["original", "clicks", "s01"]:
    base = Path(version)
    with (base / "S19/motion/cases.csv").open() as f:
        (row,) = [r for r in csv.DictReader(f) if r["B"] == "3230"]
    assert row["tag"] == "106a" and float(row["t"]) == 10013.6878
    with (base / "S19-nested.csv").open() as f:
        days = list(csv.DictReader(f))
    assert len(days) == 13
    n = sum(int(d["N"]) for d in days)
    gain = sum(int(d["N"]) * float(d["gain_bits"]) for d in days) / n
    print(
        version,
        "A B clicks_A P1 P2 bits",
        *(row[k] for k in ("A", "B", "n", "p1", "p2", "g21"))
    )
    print(
        version,
        "N zero_alpha_dates nested_bits",
        n,
        sum(float(d["alpha"]) == 0 for d in days),
        gain,
    )

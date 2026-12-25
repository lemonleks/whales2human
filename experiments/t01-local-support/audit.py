"""Audit support, without treating repeated forecasts as independent dives."""
import csv
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "t01-listener-events.csv"
if sha256(source.read_bytes()).hexdigest() != "95b89c5076d2f372b1fe1b3776d468ccae54cd2e18d51787ebeb9278c2dd78d6":
    raise ValueError("Check input version")
with source.open() as f:
    rows = list(csv.DictReader(f))
kept = [r for r in rows if r["overlap"] == r["cross_tag_dup"] == "0"]
dives = [{223}, {932, 935, 938, 940}]


def count(group, field):
    return sum(int(r[field]) for r in group)


print("input, screened, unique", len(rows), sum(r["overlap"] == "0" for r in rows), len(kept))
print("date cues fast departures fast-departures")
for day in sorted({r["date"] for r in rows}):
    sample = [r for r in kept if r["date"] == day]
    print(day, len(sample), count(sample, "fast"), count(sample, "departed"),
          count([r for r in sample if r["fast"] == "1"], "departed"))

for fields in ("date tag", "date tag rec", "date tag rec whale descending"):
    groups = defaultdict(list)
    for r in kept:
        groups[tuple(r[k] for k in fields.split())].append(r)
    probability = Fraction(1)
    supported = set()
    print(fields, ":", len(groups), "cells")
    for key, group in sorted(groups.items()):
        n, fast = len(group), count(group, "fast")
        hits = [int(r["dialogue_row"]) for r in group if r["departed"] == "1"]
        if not hits:
            continue
        print(*key, "n", n, "fast", fast, "departure rows", hits)
        if 0 < fast < n:
            supported.update(hits)
        probability *= Fraction(comb(n-fast, len(hits)), comb(n, len(hits)))
    print("supported rows", len(supported), "dives", sum(bool(d & supported) for d in dives),
          "P(zero)", probability, float(probability))

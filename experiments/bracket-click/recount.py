"""Rebuild absolute timestamps, compare each audit row and recompute the ranges."""
import csv
import random
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

source, audit = map(Path, sys.argv[1:])
with source.open(newline="") as f:
    rows = list(csv.DictReader(f))
by_region = [[r for r in rows if r["loc"] == region] for region in ("BAL", "HEL")]
west, east = by_region
assert not {r["file"] for r in west}.intersection(r["file"] for r in east)
common = {r["date"] for r in west}.intersection(r["date"] for r in east)
assert common == {"7/23/2006", "7/24/2006"}
skip = {135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148,
        278, 279, 1029, 1030, 1032, 1033, 1034, 1035, 1036, 1037, 1038,
        2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
lines = audit.read_text().splitlines()
expected = {}
for line in lines:
    if line.startswith("case "):
        _, region, day, n, flag, *err = line.split()
        expected[region, day, n] = (int(flag), *map(Fraction, err))

for region, group in zip(("BAL", "HEL"), by_region):
    files = set()
    seen = defaultdict(list)
    errors = defaultdict(list)
    for r in group:
        n = r["codanum"]
        if r["nclicks"] != "5" or int(n) in skip or r["date"] in common:
            continue
        day = datetime.strptime(r["date"], "%m/%d/%Y").date().isoformat()
        times = list(accumulate((Decimal(r[f"ICI{i}"]) * 1000 for i in range(1, 10)),
                                initial=Decimal(0)))
        start, left, target, right, end = times[:5]
        if not (start < left < target < right < end) or set(times[4:]) != {end}:
            print(region, "invalid", n)
            continue
        first, half, last = left, (right-left)/2, end-right
        if min(first, half, last) < 15:
            continue
        vector = (first, half, last)
        if any(max(abs(x-y) for x, y in zip(vector, old)) <= 2 for old in seen[day]):
            print(region, "near", n)
            continue
        seen[day].append(vector)
        files.add(r["file"])
        # Six times the absolute timestamp avoids any division rounding.
        mid = 3*(left+right)
        trend = sorted([6*left, mid-last+first, 6*right])[1]
        use = (first-half)*(last-half) <= 0
        chosen = trend if use else mid
        guesses = (chosen, mid, trend, 2*mid-chosen)
        losses = [Fraction(abs(t-6*target))/6 for t in guesses]
        assert expected.pop((region, day, n)) == (use, *losses)
        errors[day].append(losses)
    print(region, len(files), "files", len(errors), "dates", sum(map(len, errors.values())), "calls")
    rng = random.Random(654)
    years = sorted({d[:4] for d in errors})
    draws = [[rng.randrange(len(years)) for _ in years] for _ in range(10000)]
    for rival in (1, 2):
        blocks = [[sum(e[rival]-e[0] for e in calls)/len(calls)
                   for d, calls in errors.items() if d.startswith(year)] for year in years]
        totals = [float(sum(block)) for block in blocks]

        def gain(indices):
            return sum(totals[i] for i in indices)/sum(len(blocks[i]) for i in indices)

        ids = set(range(len(years)))
        omit = [gain(ids-{i}) for i in ids]
        boot = sorted(map(gain, draws))
        values = gain(ids), boot[249], boot[9749], min(omit), max(omit)
        check = "gain CI omit " + " ".join(f"{v:.4f}" for v in values)
        assert any(line.endswith(check) for line in lines)
        print(check)
assert not expected

"""Recount alarms and paired leave-one-date-out ranges without audio."""
import csv
from datetime import date, timedelta
from pathlib import Path

with Path(__file__).with_name("steps.csv").open() as f:
    rows = list(csv.DictReader(f))
assert [r["date"] for r in rows] == [
    str(date(2020, 4, 13) + timedelta(days=i)) for i in range(56)
]

for period in ("noon", "pm"):
    def flags(suffix):
        return [int(r[period + suffix]) > int(r[period + "99"]) for r in rows]

    normal = flags("_normal")
    print(period, "ordinary", sum(normal))
    for suffix in ("", "_skip"):
        test = flags(suffix)
        delta = sum(test) - sum(normal)
        drop = [delta - x + y for x, y in zip(test, normal)]
        print(period + suffix, sum(test), "excess", delta, "drop one", min(drop), max(drop))

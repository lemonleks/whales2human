"""Recount the primary comparison using the separate tag manifest and ordered pairs."""
import csv
import sys
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path

base = Path(__file__).resolve().parents[1] / "still-bouts"
with open(sys.argv[1], encoding="utf8", newline="") as f:
    raw = list(csv.reader(f))
idx = raw[0].index("nClicks")
motion = {}
for line in (base / "result.txt").read_text().splitlines():
    if line.startswith("case sw"):
        fields = line.split()
        if fields[3] == "0":
            motion[fields[2]] = tuple(abs(Decimal(v)) for v in fields[6:8])

seen = []
records = []
for line in (base / "verify.txt").read_text().splitlines():
    if not line.startswith("sw"):
        continue
    tag, role, *ids = line.split()
    if role != "0":
        continue
    seen.extend(ids)
    if len(ids) > 1:
        records.append((tag[:-1], ids))
assert sorted(seen) == sorted(motion)
dates = [d for d, ids in records]
count = prior = 0
phases = []
for date, ids in records:
    n = len(ids)
    scale = Fraction(1, len(set(dates)) * dates.count(date) * n * (n-1))
    x = [int(raw[int(i)-1][idx]) for i in ids]
    b, y = zip(*(motion[i] for i in ids))

    def concordance(a, target):
        balance = 0
        for i in range(n):
            for j in range(n):
                if target[i] > target[j]:
                    balance += (a[i] > a[j]) - (a[i] < a[j])
        return scale * (n*(n-1)//2 + balance)

    count += concordance(x, y)
    prior += concordance(b, y)
    delta = [m-p for m, p in zip(y, b)]
    phases.append([concordance([x[i-k] for i in range(n)], delta) for k in range(n)])
observed = sum(p[0] for p in phases)
totals = list(map(sum, product(*phases)))
print(len(seen), len(records), len(set(dates)), count, prior, count-prior, observed)
print(sum(v >= observed for v in totals), len(totals))

# Post-score ceiling via frequencies, independent of the pair credit table.
from collections import Counter

bound = 1
for date, ids in records:
    freq = Counter(raw[int(i)-1][idx] for i in ids)
    ties = sum(m*(m-1) for m in freq.values())
    bound -= Fraction(ties, 2*len(ids)*(len(ids)-1)*dates.count(date)*len(set(dates)))
print("ceiling", bound)

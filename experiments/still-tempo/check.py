"""Recount by ordered pairs and deployment day from the alternate manifest."""
import csv
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from statistics import mean

base = Path(__file__).resolve().parents[1]
manifest = (base / 'still-bouts/verify.txt').read_bytes()
assert sha256(manifest).hexdigest() == 'f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32'
with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
    calls = list(csv.reader(f))
flags = {s.split(',')[0] for s in (base / 's19a-rows/rows.csv').read_text().splitlines()}
cases = {s[2]: s for s in map(str.split, (base / 'still-bouts/result.txt').read_text().splitlines())
         if s[:1] == ['case'] and s[3] == '0'}

for strict in (False, True):
    days = defaultdict(list)
    total = fixed = lost = 0
    for line in manifest.decode().splitlines():
        tag, role, *ids = line.split()
        if not tag.startswith('sw') or role != '0':
            continue
        if strict:
            ids = [i for i in ids if i not in flags and cases[i][4:6] == ['1', '1']]
        votes = []
        for i, j in permutations(ids, 2):
            a, b = calls[int(i)-1], calls[int(j)-1]
            if a[15] != b[15]:
                continue
            p, q = abs(Decimal(cases[i][6])), abs(Decimal(cases[j][6]))
            y = abs(Decimal(cases[i][7])) - abs(Decimal(cases[j][7]))
            if y < 0:
                continue
            assert y and p != q and p * Decimal(b[2]) != q * Decimal(a[2])
            old, new = p > q, p * Decimal(b[2]) > q * Decimal(a[2])
            votes.append((int(old), int(new)))
            total += 1
            fixed += new and not old
            lost += old and not new
        if votes:
            days[tag[:-1]].append([Fraction(sum(v), len(v)) for v in zip(*votes)])
    daily = [list(map(mean, zip(*rows))) for rows in days.values()]
    print(strict, total, fixed, lost, *map(mean, zip(*daily)))

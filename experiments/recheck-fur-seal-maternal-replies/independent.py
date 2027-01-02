"""Independently tally the focal pup pairs with openpyxl."""

from collections import Counter
from datetime import time, timedelta
from fractions import Fraction
from pathlib import Path
import sys
from statistics import mean
from openpyxl import load_workbook

file = Path(sys.argv[1])
workbook = load_workbook(file, read_only=True, data_only=True)
sheet = workbook['Playbacks performed on pups']

def minutes(value):
    if isinstance(value, time):
        return value.hour * 60 + value.minute
    if isinstance(value, timedelta):
        return round(value.total_seconds() / 60)
    if isinstance(value, str):
        h, m = map(int, value.split(':'))
        return h * 60 + m
    return round(value * 1440)

rows = [row for row in sheet.iter_rows(min_row=2, values_only=True) if row[2]]
pairs = {}
for row in rows:
    date, pup, elapsed, band, stimulus, order = row[1:7]
    key = (pup, minutes(elapsed), date, band)
    assert stimulus not in pairs.get(key, {})
    pairs.setdefault(key, {})[stimulus] = (order, row[8])

assert len(pairs) == 80
assert sum(all(number == 0 for _, number in measures.values()) for measures in pairs.values()) == 23
chosen = {}
for key in sorted(pairs):
    if key[-1] != '[2h-4h)':
        chosen.setdefault(key[0], key)

by_order = {1: Counter(), 2: Counter()}
for key in chosen.values():
    pair = pairs[key]
    own_order, own = pair['Mother']
    stranger_order, stranger = pair['Non-mother']
    assert own_order + stranger_order == 3 and isinstance(own, int) and isinstance(stranger, int)
    by_order[own_order][int(own > 0), int(stranger > 0)] += 1

assert len({key[2] for key in chosen.values()}) == 22
assert len(chosen) == 35
assert by_order == {1: Counter({(1,1):6,(1,0):5,(0,0):3}), 2: Counter({(1,1):7,(1,0):6,(0,0):8})}
own = mean(Fraction(sum(n for (a, b), n in tally.items() if a), tally.total()) for tally in by_order.values())
other = mean(Fraction(sum(n for (a, b), n in tally.items() if b), tally.total()) for tally in by_order.values())
assert (own, other, own - other) == (Fraction(59, 84), Fraction(8, 21), Fraction(9, 28))
print('Independent XLSX recount: 80 paired, 23 both silent, 35 selected across 22 dates.')
print('Mother first: 6 both, 5 mother only, 0 stranger only, 3 silent.')
print('Mother second: 7 both, 6 mother only, 0 stranger only, 8 silent.')
print(f'Exact order-balanced risks: {own}, {other}; difference {own - other}.')

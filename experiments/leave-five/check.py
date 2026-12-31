"""Independent event index and section totals. Run after score.py verifies inputs."""
import csv
import sys
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate, takewhile
from pathlib import Path


def read(name):
    with (Path(sys.argv[1]) / name).open(encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)


limits = dict(sw106a=30625, sw114b=23360, sw119a=33440, sw061b=26800,
              sw078a=35570, sw085a=34230, sw090b=32455)
names = {Decimal(r['TsTo']): r['REC'] for r in read('dialogues.csv')
         if r['REC'].startswith('sw061b')}
events = defaultdict(list)
focals = defaultdict(list)
for i, r in enumerate(read('retag.csv'), 2):
    tag = r['Tag']
    if tag not in limits:
        continue
    rec = names[Decimal(r['TsTo'])] if r['REC'] == 'sw061b00' else r['REC']
    n = int(float(r['nClicks']))
    gaps = (float(r[f'ICI{k}'] or 0) for k in range(1, min(41, n)))
    ticks = list(accumulate(takewhile(lambda x: x > 0, gaps), initial=float(r['TsTo'])))
    if r['Focal'] == '0.0':
        events[tag, rec].extend((x, i, k) for k, x in enumerate(ticks, 1))
    elif r['Focal'] == '1.0':
        focals[tag, rec].append((ticks[0], i, ticks, n))


def contrast(rows):
    # Count discordances by multiplying section margins.
    left = [y for k, y, _ in rows if k != 5]
    right = [y for k, y, _ in rows if k == 5]
    return (sum(left)*right.count(False), sum(right)*left.count(False), len(left)*len(right))


def total(groups):
    return tuple(map(sum, zip(*groups)))


assert contrast([(6, True, True), (5, False, True)]) == (1, 0, 1)
assert contrast([(6, False, True), (5, False, True)]) == (0, 0, 1)
cases = []
checks = []
for key, calls in focals.items():
    calls.sort()
    index = sorted(events[key])
    rows = []
    for j in range(1, len(calls)):
        t, line, _, count = calls[j]
        s, p, marks, _ = calls[j-1]
        if t >= limits[key[0]] or bisect_left(marks, t) != 5 or t-marks[4] > 30:
            continue
        pos = bisect_left(index, (t,))
        if not pos:
            continue
        x, a, k = index[pos-1]
        if x <= marks[4] or k < 3:
            continue
        run = j >= 2 and bisect_left(calls[j-2][2], s) == 5
        rows.append((k, count != 5, run))
        cases.append(' '.join(map(str, (*key, p, a, line, k, count, run))))
    checks.append([contrast(rows), contrast([r for r in rows if r[0] >= 5]),
                   contrast([r for r in rows if r[2]])])

with open(sys.argv[2]) as f:
    assert sorted(cases) == sorted(s.strip() for s in f if s.startswith('sw') and '/' not in s)
print(len(cases), 'identical cases, (wins, losses, pairs) primary, 6+, run')
print(*map(total, zip(*checks)))

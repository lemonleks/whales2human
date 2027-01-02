"""Separate recount from source and direct averaging. No imports from the scorer."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
source = Path(sys.argv[1])
parent = ROOT / 'experiments/rise-clock/results.txt'
suspects = ROOT / 'experiments/s19a-rows/rows.csv'
for file, expected in [
    (source, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
    (parent, 'ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808'),
    (suspects, 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494')
]:
    assert hashlib.sha256(file.read_bytes()).hexdigest() == expected

skip = {int(s.split(',')[0]) for s in suspects.read_text().splitlines()[1:]}
bins = Counter()
with source.open(newline='') as f:
    for i, row in enumerate(csv.reader(f), 1):
        if i == 1 or i in skip or not row[4] or float(row[4]) or float(row[15]) < 3:
            continue
        bins[row[0][2:], math.ceil((float(row[1]) + float(row[2])) / 10)] += 1

cases = []
changed = {}
for s in parent.read_text().splitlines():
    if s.startswith('case sw'):
        words = s.split()
        tag, tick = words[1][5:], int(words[2])
        n, old = bins[tag, tick], bins[tag, tick - 6]
        assert (n > 0) == bool(int(words[3]))
        p = float(words[7])
        cases.append((tag, p, words[4] == '1', (n > 1, False, n > 0, old > 1, True)))
        if n > 1:
            changed[tag, tick * 10] = int(words[4]), p, round(p * 0.8, 8)


def loss(rule, discount):
    dates = defaultdict(lambda: defaultdict(list))
    for tag, p, y, use in cases:
        q = p * (1 - discount) if use[rule] else p
        dates[tag[:-1]][tag].append((q - y)**2)
    return mean(mean(mean(v) for v in d.values()) for d in dates.values())


report = Path(__file__).with_name('results.txt').read_text().splitlines()
saved = {}
for line in report:
    if line.startswith('change '):
        _, tag, t, side, p, q = line.split()
        saved[tag[5:], int(t)] = int(side), float(p), float(q)
assert len(cases) == 194 and len(changed) == 74 and saved == changed
scores = [f'{loss(i, 0.2):.8f}' for i in range(5)]
assert scores == report[1].split()[7:12]
print('Verified', len(cases), 'ticks and', len(changed), 'changes. R H A L G', *scores)

# Difference divided by d is linear. Recover its zero from two direct scores.
for i in (1, 2):
    half = 2 * (loss(i, 0.5) - loss(0, 0.5))
    full = loss(i, 1) - loss(0, 1)
    root = 0.5 - 0.5 * half / (full - half)
    assert f'{root:.8f}' in next(s for s in report if s.startswith('beats ' + 'RHA'[i]))
    print('R beats', 'RHA'[i], 'below' if full < half else 'above', f'{root:.8f}')

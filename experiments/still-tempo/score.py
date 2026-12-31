"""Rank movement with and without a tempo multiplier on #5159 decisions."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path
from statistics import mean


def read(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    return data.decode('utf-8-sig').splitlines()


root = Path(__file__).resolve().parents[1]
table = read(root / 'still-bouts/result.txt',
             'ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa')
calls = dict(enumerate(csv.DictReader(read(Path(sys.argv[1]),
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')), 2))
flags = read(root / 's19a-rows/rows.csv',
             'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494')
suspect = {int(r['line']) for r in csv.DictReader(flags)}
dates = {}
samples = {'full': defaultdict(list), 'restricted': defaultdict(list)}
for line in table:
    fields = line.split()
    if line.startswith('tag 20'):
        dates[fields[2]] = fields[1]
    if not line.startswith('case sw') or fields[3] != '0':
        continue
    _, tag, number, _, clear, still, before, after, *_ = fields
    i = int(number)
    r = calls[i]
    duration = F(r['Duration'])
    if r['Tag'] != tag or F(r['Focal']) or duration <= 0:
        raise ValueError(i)
    key = dates[tag], tag, int(r['nClicks'])
    row = (float(r['TsTo']) + float(r['Duration']), i, duration,
           abs(F(before)), abs(F(after)))
    samples['full'][key].append(row)
    if clear == still == '1' and i not in suspect:
        samples['restricted'][key].append(row)
    else:
        print('excluded from restricted', i, 'clear', clear, 'still', still,
              'suspect', i in suspect)


def rotations(values):
    return [values[k:] + values[:k] for k in range(len(values))]


def credit(x, y):
    return F(1, 2) if not x or not y else int(x * y > 0)


for name, groups in samples.items():
    distinct = []
    varying = set()
    print(name, 'date tag count cases durations lines')
    for (day, tag, n), rows in sorted(groups.items()):
        rows.sort()
        durations = [r[2] for r in rows]
        distinct.append(len(set(map(tuple, rotations(durations)))))
        if len(set(durations)) > 1:
            varying.add(day)
        print(day, tag, n, len(rows), len(set(durations)), *(r[1] for r in rows))
    print('variable dates', len(varying), 'distinct alignments', prod(distinct))

for name, groups in samples.items():
    pairs = Counter()
    for (day, tag, n), rows in groups.items():
        pairs[tag] += len(rows) * (len(rows) - 1) // 2
    support = Counter(dates[tag] for tag in pairs if pairs[tag])
    phases = []
    daily = defaultdict(lambda: [F(0), F(0)])
    print(name, sum(pairs.values()), 'pairs, lines prior combined')
    for (day, tag, n), rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        _, lines, durations, prior, outcome = zip(*rows)
        weight = F(1, pairs[tag] * support[day])
        gains = []
        for k, shifted in enumerate(rotations(durations)):
            combined = [b * (n - 1) / d for b, d in zip(prior, shifted)]
            gain = F(0)
            for i, j in combinations(range(len(rows)), 2):
                y = outcome[i] - outcome[j]
                a = credit(prior[i] - prior[j], y)
                b = credit(combined[i] - combined[j], y)
                gain += (b - a) * weight
                if k == 0:
                    print(lines[i], lines[j], a, b)
                    daily[day][0] += weight * a
                    daily[day][1] += weight * b
            gains.append(gain)
        phases.append(gains)

    def report(label, rows):
        a, b = map(mean, zip(*rows))
        print(label, *(f'{float(v):.6f}' for v in (a, b, b-a)))

    print('date prior combined gain')
    for day, row in daily.items():
        report(day, [row])
    report('all', daily.values())
    for day in daily:
        report('omit ' + day, [v for d, v in daily.items() if d != day])
    dist = Counter(map(sum, product(*phases)))
    observed = sum(b-a for a, b in daily.values())
    print('at least observed, total, at maximum',
          sum(v for x, v in dist.items() if x >= observed),
          sum(dist.values()), dist[max(dist)])

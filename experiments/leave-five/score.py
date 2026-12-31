"""Departures from five. Input and prefix reconstruction adapted from ../visible-five/check.py."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path

FLAGS = dict(sw106a=30655, sw114b=23390, sw119a=33470, sw061b=26830,
             sw078a=35600, sw085a=34260, sw090b=32485)
raw = (Path(sys.argv[1]) / 'retag.csv').read_bytes()
if hashlib.sha256(raw).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError("Expected S19A retag.csv")
names = defaultdict(set)
source = (Path(sys.argv[1]) / "dialogues.csv").read_bytes()
if hashlib.sha256(source).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError("Expected S01 dialogues.csv")
for r in csv.DictReader(source.decode('utf-8-sig').splitlines()):
    if r['REC'].startswith('sw061b'):
        names[Decimal(r['TsTo'])].add(r['REC'])

sections = defaultdict(list)
stats = Counter()
for line, row in enumerate(csv.DictReader(raw.decode().splitlines()), 2):
    if row['Tag'] not in FLAGS or row['Focal'] not in ('0.0', '1.0'):
        stats['outside'] += 1
        continue
    n = int(float(row['nClicks']))
    times = [float(row['TsTo'])]
    for k in range(1, min(n, 41)):
        gap = float(row[f'ICI{k}'] or 0)
        if not gap > 0:
            break
        times.append(times[-1] + gap)
    stats['B' if row['Focal'] == '1.0' else 'A'] += 1
    if row['REC'] == 'sw061b00':
        row['REC'], = names[Decimal(row['TsTo'])]
        stats['restored'] += 1
    sections[row['Tag'], row['REC']].append((times[0], line, row['Focal'], times, n))

flagged = set()
if '--screen' in sys.argv:
    faults = (Path(__file__).resolve().parents[1] / 's19a-rows' / 'rows.csv').read_bytes()
    if hashlib.sha256(faults).hexdigest() != 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494':
        raise ValueError("Expected T-4592 row list")
    flagged = {int(r['line']) for r in csv.DictReader(faults.decode().splitlines())}

groups = defaultdict(list)
for (tag, rec), calls in sections.items():
    previous = None
    run = False
    others = []
    for t, line, role, marks, n in sorted(calls):
        if role == '0.0':
            others.append((line, marks))
            continue
        p, previous = previous, (line, marks)
        prior_run = run
        run = bool(p) and sum(x < t for x in p[1]) == 5
        if t >= FLAGS[tag] - 30:
            stats['late'] += 1
            continue
        prior = [x for x in p[1] if x < t] if p else []
        if not prior or t - prior[-1] > 30:
            stats['no recent P'] += 1
            continue
        if len(prior) != 5:
            stats['P other'] += 1
            continue
        choices = [(x, i, k) for i, xs in others
                   for k, x in enumerate(xs, 1) if prior[-1] < x < t]
        if not choices:
            stats['no A'] += 1
            continue
        _, a, k = max(choices)
        if k < 3:
            stats['short'] += 1
            continue
        if flagged.intersection((p[0], a, line)):
            stats['flagged'] += 1
            continue
        stats['used'] += 1
        groups[tag, rec].append((t, k, n != 5, prior_run, line))
        if '--cases' in sys.argv:
            print(tag, rec, p[0], a, line, k, n, prior_run)

print(stats, 'sections', len(sections), 'groups', len(groups))


def report(label, tags):
    totals = Counter()
    scores = [Counter() for _ in range(4)]
    matched = [set() for _ in scores]
    for (tag, rec), rows in groups.items():
        if tag not in tags:
            continue
        other = [r for r in rows if r[1] != 5]
        five = [r for r in rows if r[1] == 5]
        totals.update((k != 5, y) for _, k, y, _, _ in rows)
        for (s, k, y, run1, i), (t, _, z, run2, j) in product(other, five):
            for m, keep in enumerate((True, k >= 6, abs(s-t) <= 60, run1 and run2)):
                if keep:
                    scores[m][y-z] += 1
                    matched[m].update((i, j))
                    if '--cases' in sys.argv and label == 'all' and y != z:
                        print('discordant', m, tag, i, j, y-z)
    print(label, *(f'{totals[a,True]}/{totals[a,True]+totals[a,False]}' for a in (True, False)),
          *[(c[1], c[-1], c[0], len(ids)) for c, ids in zip(scores, matched)])


print('tag, switches/other, switches/five, (wins losses ties unique returns) primary, 6+, nearby, run')
for tag in FLAGS:
    report(tag, [tag])
report('all', FLAGS)
for tag in FLAGS:
    report('omit '+tag, FLAGS.keys() - {tag})

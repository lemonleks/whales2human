"""Signed fifth-click forecast. Python 3.11, standard library."""
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from hashlib import sha256
from pathlib import Path
from statistics import median, mean
import csv
import math
import sys

data = Path(sys.argv[1]).read_bytes()
assert sha256(data).hexdigest() == '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
tags = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a'.split()
ms = 10**6
rows = defaultdict(list)
times, role, gaps = {}, {}, {}


def ns(value):
    return int(Decimal(value)*10**9)


counts = Counter()
for i, row in enumerate(csv.DictReader(data.decode().splitlines()), 2):
    rec = row['REC']
    if rec[2:6] not in tags:
        counts['unused tag'] += 1
        continue
    rows[rec].append(i)
    role[i] = row['Whale']
    times[i] = [ns(row['TsTo'])]
    gaps[i] = []
    if i in (52, 129, 3514):
        continue
    for j in range(1, min(int(row['nClicks']), 5)):
        g = ns(row[f'ICI{j}'])
        if g < 15*ms:
            break
        gaps[i].append(g)
        times[i].append(times[i][-1]+g)


def library(tag):
    train = [i for rec in rows if rec[2:6] in tags[:7] and rec[2:6] != tag
             for i in rows[rec] if len(times[i]) == 5]
    assert len(train) >= 24
    logs = {i: [math.log(g/1e9) for g in gaps[i]] for i in train}

    @cache
    def center(prefix):
        x, y, z = [math.log(g/1e9) for g in prefix]
        def distance(k):
            a, b, c = logs[k][:3]
            return ((a-x)**2+(b-y)**2+(c-z)**2, k)
        return median(logs[k][3] for k in sorted(train, key=distance)[:24])
    return center


def predict(a, b, marks, center, lead, sep):
    if len(marks[b]) < 4 or len(marks[a]) < 5:
        return 'prefix'
    if marks[b][3]-marks[a][4] < lead*ms:
        return 'late'
    if min(abs(t-u) for t in marks[a] for u in marks[b][:4]) <= sep*ms:
        return 'conflict'
    prior = defaultdict(list)
    for k, ts in marks.items():
        if len(ts) == 5 and ts[4] < marks[a][0]:
            prior[role[k]].append((ts[4], k))
    if not prior[role[a]] or not prior[role[b]]:
        return 'history'
    pa, pb = (max(prior[role[k]])[1] for k in (a, b))

    def expected(k):
        return center(tuple(marks[k][j]-marks[k][j-1] for j in (1, 2, 3)))

    def surprise(k):
        return math.log((marks[k][4]-marks[k][3])/1e9)-expected(k)
    base = expected(b) + surprise(pb)/2
    live = surprise(a)
    forecasts = [1000*math.exp(base+s/2) for s in (0, live, surprise(pa))]
    return pa, pb, live, forecasts+[(marks[b][3]-marks[b][2])/ms]


def average(records):
    return [mean(col) for col in zip(*records)]


def show(values):
    return ' '.join(f'{v:.4f}' for v in values)


def run(lead, sep):
    by_tag = defaultdict(list)
    print('lead separation', lead, sep, 'errors: own live stale repeat')
    for tag in tags:
        center = library(tag)
        cut = Counter()
        for rec, ids in rows.items():
            if rec[2:6] != tag:
                continue
            marks = {i: times[i] for i in ids}
            order = sorted(ids, key=lambda i: (times[i][0], i))
            freq = Counter(times[i][0] for i in ids)
            cut['first'] += 1
            for a, b in zip(order, order[1:]):
                if (not role[a] or not role[b] or role[a] == role[b]
                        or any(freq[times[i][0]] != 1 for i in (a, b))
                        or times[b][0]-times[a][0] > 5000*ms):
                    cut['starts'] += 1
                    continue
                p = predict(a, b, marks, center, lead, sep)
                if isinstance(p, str):
                    cut[p] += 1
                    continue
                limit = times[b][3]
                masked = {i: [t for t in ts if t <= limit] for i, ts in marks.items()}
                masked[b].append(limit)
                assert p == predict(a, b, masked, center, lead, sep)
                pa, pb, live, forecasts = p
                sign = '+' if live >= 0 else '-'
                if len(times[b]) < 5:
                    cut['missing'+sign] += 1
                    continue
                cut['score'+sign] += 1
                errors = [abs(v-gaps[b][3]/ms) for v in forecasts]
                by_tag[tag].append(errors)
                if lead == 50:
                    print('pair', tag, a, b, pa, pb, sign, show(errors))
        print('date', tag, dict(cut), show(average(by_tag[tag])))
    for panel in (tags[:7], tags[7:]):
        d = [average(by_tag[t]) for t in panel if by_tag[t]]
        print('panel', len(d), show(average(d)))
        for k in (0, 2):
            diff = [r[k]-r[1] for r in d]
            loo = [mean(diff[:i]+diff[i+1:]) for i in range(len(d))]
            print('gain, omission range', show([mean(diff), min(loo), max(loo)]))


print(counts, len(rows), sum(map(len, rows.values())))
run(50, 2)
run(54, 6)

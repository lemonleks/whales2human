"""Independent T-5285 recount using integer arrival times and direct ridge fitting."""
import argparse
import csv
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

SECOND = 10 ** 24
WINDOW = 3 * SECOND // 5
DAYS = '106 114 119 061 078 085 090 091 097 100 115 133 134'.split()
DAY_NAMES = (
    '2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 '
    '2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13'
).split()
CALENDAR = dict(zip(DAYS, DAY_NAMES))


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def ticks(s):
    return round(Fraction(s) * SECOND)


def maybe_int(text):
    try:
        return int(text.removesuffix('.0'))
    except ValueError:
        return 0


def records(dialogues, pairs):
    text = read(dialogues, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    duplicates = read(pairs, '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    relationships = [
        (int(row['line']), int(row['other_line'])) for row in duplicates if row['table'] == 'dialogues'
    ]
    all_links = {j for p in relationships for j in p}
    tag_of = {n: re.match(r'^sw\d{3}[a-z]', row['REC']) for n, row in enumerate(text, 2)}
    count = Counter(m[0] for m in tag_of.values() if m and m[0] != 'sw133a' and m[0][2:5] in CALENDAR)
    allowed = [min((tag for tag in count if tag[2:5] == day), key=lambda tag: (-count[tag], tag)) for day in DAYS]
    roles = {
        n: maybe_int(row['Whale']) for n, row in enumerate(text, 2)
        if tag_of[n] and tag_of[n][0] in count
    }
    conflict = {j for p in relationships if all(roles.get(k) == 1 for k in p) for j in p}
    views = defaultdict(dict)
    for n, row in enumerate(text, 2):
        tag = tag_of[n]
        if not tag or tag[0] not in allowed or n in {52, 129, 3514}:
            continue
        role = roles[n]
        declared = maybe_int(row['nClicks'])
        try:
            start = ticks(row['TsTo'])
        except ValueError:
            continue
        attached = 30625 * SECOND if tag[0] == 'sw106a' else math.inf
        if declared < 1 or start >= attached:
            continue
        marks = [start]
        for k in range(1, declared):
            try:
                gap = ticks(row[f'ICI{k}'])
            except (KeyError, ValueError):
                break
            if not SECOND // 1000 <= gap <= 3 * SECOND or marks[-1] + gap >= attached:
                break
            marks.append(marks[-1] + gap)
        views[row['REC']][n] = marks, role, declared, attached, CALENDAR[tag[0][2:5]]
    return views, conflict, all_links


def inventory(views, conflict, all_links, delay_ms=25, proximity_ms=1):
    tested = {}
    near = proximity_ms * SECOND // 1000
    min_delay = delay_ms * SECOND // 1000
    for rec, view in views.items():
        rec_end = max(marks[0] for marks, *_ in view.values())
        for target, (own, role, count, attached, day) in view.items():
            if role != 1 or target in conflict:
                continue
            for rank in range(2, len(own)):
                t = own[rank]
                candidates = []
                for source, (marks, speaker, *_) in view.items():
                    if speaker <= 1 or source in conflict or marks[0] <= own[0]:
                        continue
                    known = tuple(m for m in marks if m <= t)
                    if len(known) >= 3 and own[rank - 1] < known[-1] and t - known[-1] >= min_delay:
                        candidates.append((source, known))
                if not candidates:
                    continue
                row = {'date': day, 'rec': rec, 'b': target, 'k': rank + 1, 'a': None, 'h': None,
                       'state': 'multiple_partners', 'features': None, 'y': None,
                       'endpoint_near_mark': False, 'linked': False}
                tested[target] = row
                if len(candidates) > 1:
                    break
                source, marks = candidates[0]
                row.update(a=source, h=len(marks), linked=target in all_links or source in all_links)
                if (min(abs(m - q) for m in marks for q in own[:rank + 1]) <= near
                        or any(0 <= t - m <= near
                               for n, (all_marks, *_) in view.items() if n not in (target, source)
                               for m in all_marks)):
                    row['state'] = 'ambiguous_prefix'
                    break
                x = math.log((marks[-1] - marks[-2]) / (marks[-2] - marks[-3]))
                age_bin = SECOND // 10
                row['features'] = [
                    math.log((t - own[rank - 1]) / SECOND),
                    math.log((own[rank - 1] - own[rank - 2]) / SECOND),
                    math.log((marks[-2] - marks[-3]) / SECOND),
                    min(rank + 1, 10), min(len(marks), 10),
                    min((marks[0] - own[0]) // age_bin, 20),
                    min((t - marks[0]) // age_bin, 20),
                    (t - marks[-1]) / SECOND,
                    sum(t - 2 * SECOND <= other[0] < t for n, (other, *_) in view.items()
                        if n not in (target, source)),
                    abs(x), x,
                ]
                if attached <= t + WINDOW:
                    row['state'] = 'cutoff'
                elif len(own) <= rank + 1 and len(own) != count:
                    row['state'] = 'incomplete_continuation'
                elif rec_end < t + WINDOW:
                    row['state'] = 'unbracketed'
                else:
                    observed = own[rank + 1] if len(own) > rank + 1 else math.inf
                    row['y'] = min(observed - t, WINDOW) / SECOND
                    row['state'] = 'marked' if observed < t + WINDOW else 'capped'
                    row['endpoint_near_mark'] = observed <= t + WINDOW and any(
                        abs(observed - m) <= SECOND // 1000
                        for other, speaker, *_ in view.values() if speaker > 1 for m in other
                    )
                break
    return tested


def eliminate(matrix):
    n = len(matrix)
    for i in range(n):
        pivot = max(range(i, n), key=lambda j: abs(matrix[j][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        denom = matrix[i][i]
        matrix[i] = [v / denom for v in matrix[i]]
        for j, row in enumerate(matrix):
            if j == i:
                continue
            factor = row[i]
            matrix[j] = [x - factor * y for x, y in zip(row, matrix[i])]
    return [row[-1] for row in matrix]


def regress(training, width):
    features = [row['features'][:width] for row in training]
    y = [row['y'] for row in training]
    counts = Counter(row['date'] for row in training)
    weights = [1 / counts[row['date']] / len(counts) for row in training]
    columns = list(zip(*features))
    avg = [math.fsum(x * w for x, w in zip(col, weights)) for col in columns]
    sigma = [math.sqrt(math.fsum((x - center) ** 2 * w for x, w in zip(col, weights)))
             for col, center in zip(columns, avg)]
    sigma = [s if s >= 1e-10 else 1.0 for s in sigma]
    x = [tuple((v - center) / scale for v, center, scale in zip(row, avg, sigma)) for row in features]
    cols = list(zip(*x))
    mean_y = math.fsum(v * w for v, w in zip(y, weights))
    matrix = []
    for i, col in enumerate(cols):
        matrix.append([
            math.fsum(a * b * w for a, b, w in zip(col, other, weights)) + (0.05 if i == j else 0)
            for j, other in enumerate(cols)
        ] + [math.fsum(a * (b - mean_y) * w for a, b, w in zip(col, y, weights))])
    coefficients = eliminate(matrix)

    def prediction(row):
        x = [(v - center) / scale for v, center, scale in zip(row['features'], avg, sigma)]
        y = mean_y + math.fsum(a * b for a, b in zip(x, coefficients))
        return min(max(y, 0), 0.6)

    return prediction, coefficients[-1]


def estimate(rows):
    cases = [row for row in rows if row['y'] is not None]
    dates = sorted({row['date'] for row in cases})
    base, plus = [], []
    case_results = {}
    if len(dates) < 2:
        return {'n': len(cases), 'dates': len(dates), 'gain': None, 'cases': {}}
    for held in dates:
        train = [row for row in cases if row['date'] != held]
        test = [row for row in cases if row['date'] == held]
        base_predict, _ = regress(train, 10)
        plus_predict, _ = regress(train, 11)
        losses = [[], []]
        for row in test:
            p0, p1 = base_predict(row), plus_predict(row)
            losses[0].append(abs(row['y'] - p0))
            losses[1].append(abs(row['y'] - p1))
            case_results[row['b']] = p0, p1, 1 / len(test) / len(dates)
        base.append(math.fsum(losses[0]) / len(test))
        plus.append(math.fsum(losses[1]) / len(test))
    difference = [(b - a) for b, a in zip(base, plus)]
    rng = random.Random(482026)
    sample = sorted(math.fsum(rng.choices(difference, k=len(dates))) / len(dates) for _ in range(10000))
    low = sample[249] * .025 + sample[250] * .975
    high = sample[9749] * .975 + sample[9750] * .025
    return {'n': len(cases), 'dates': len(dates), 'base': math.fsum(base) / len(dates),
            'added': math.fsum(plus) / len(dates), 'gain': math.fsum(difference) / len(dates),
            'interval': [low, high], 'slope': regress(cases, 11)[1], 'cases': case_results}


def check_entry_control():
    for strength in (0.0, 0.06):
        rows = []
        for day in range(6):
            for placement in range(4):
                # Late entry opportunities have longer target gaps even without an update.
                lead = 0.03 + 0.02 * placement
                for direction in (-1, 1):
                    signed = 0.4 * direction * (1 + placement / 10)
                    rows.append({
                        'date': str(day), 'b': len(rows),
                        'features': [0.2, 0.3, 0.1, 3, 3, placement, placement, lead, 1, abs(signed), signed],
                        'y': 0.15 + 0.03 * placement + strength * signed,
                    })
        gain = estimate(rows)['gain']
        assert abs(gain) < 1e-12 if strength == 0 else gain > 0.02


def compare(audit, rows, estimates):
    base = {row['b']: row for row in audit['decisions']}
    assert base.keys() == rows.keys()
    for key, expected in rows.items():
        given = base[key]
        for field in ('date', 'rec', 'a', 'k', 'h', 'state', 'y', 'endpoint_near_mark', 'linked'):
            assert given[field] == expected[field], (key, field)
        if expected['features'] is not None:
            assert max(abs(x - y) for x, y in zip(given['features'], expected['features'])) < 1e-10
    maximum = 0
    for row in audit['main']['cases']:
        expected = estimates['main']['cases'][row['b']]
        maximum = max(maximum, *(abs(row[field] - value) for field, value in zip(('base', 'added', 'weight'), expected)))
    for name, result in estimates.items():
        given = audit[name]
        assert given['n'] == result['n'] and given['dates'] == result['dates']
        if result['gain'] is not None:
            assert abs(given['gain'] - result['gain']) < 1e-9
            assert abs(given['slope'] - result['slope']) < 1e-9
    assert maximum < 1e-9
    assert max(abs(v - w) for v, w in zip(audit['main']['interval'], estimates['main']['interval'])) < 1e-9
    return maximum


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('dialogues', type=Path)
    parser.add_argument('pairs', type=Path)
    parser.add_argument('--audit', type=Path)
    args = parser.parse_args()
    check_entry_control()
    views, conflicts, links = records(args.dialogues, args.pairs)
    rows = inventory(views, conflicts, links)
    sample = list(rows.values())
    estimates = {
        'main': estimate(sample),
        'without_061': estimate([row for row in sample if row['date'] != '2015-03-02']),
        'continuations': estimate([row for row in sample if row['state'] == 'marked']),
        'distinct_endpoint': estimate([row for row in sample if not row['endpoint_near_mark']]),
        'without_links': estimate([row for row in sample if not row['linked']]),
        'lead50': estimate(inventory(views, conflicts, links, delay_ms=50).values()),
        'marks2ms': estimate(inventory(views, conflicts, links, proximity_ms=2).values()),
    }
    print(f'INDEPENDENT decisions={len(rows)}')
    for name, result in estimates.items():
        if result['gain'] is not None:
            print(f"{name}: n={result['n']} dates={result['dates']} gain={result['gain']:+.9f}")
    if args.audit:
        audit = json.loads(args.audit.read_text(encoding='utf-8'))
        maximum = compare(audit, rows, estimates)
        print(f"RECOUNT PASS cases={len(estimates['main']['cases'])} max_prediction_weight_diff={maximum:.3g}")


if __name__ == '__main__':
    main()

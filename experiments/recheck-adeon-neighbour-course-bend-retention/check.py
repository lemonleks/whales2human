"""Reconstruct the field cases and forecast from the plan with Cartesian angles."""
import argparse
import importlib.util
import json
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

# Reuse only the byte verifier. All selections, geometry and forecasts below
# start from the decoded source tables and do not call the scorer.
spec = importlib.util.spec_from_file_location('input_reader', Path(__file__).with_name('score.py'))
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)

PREFIX = 'experiments/whale-minutes/'
CODES = ('BLE2018-508', 'BLE2019-705')


def utc(name):
    return datetime.strptime(name, '%Y%m%dT%H%M%SZ')


def day_numbers(begin, seconds):
    last_second = begin + timedelta(seconds=seconds, microseconds=-1)
    return range(begin.date().toordinal(), last_second.date().toordinal() + 1)


def mean(values):
    return sum(values) / len(values)


def nested(values):
    files = defaultdict(list)
    for (group, file), value in values:
        files[group, file].append(value)
    blocks = defaultdict(list)
    for (group, _file), observations in files.items():
        blocks[group].append(mean(observations))
    return {group: mean(observations) for group, observations in blocks.items()}


def signed(x):
    return int(x > 1e-12) - int(x < -1e-12)


def bearing_gap(a, b):
    return abs(math.remainder(a - b, 360))


def step(points, left, right):
    if left not in points or right not in points:
        return None
    x, y, _ = points[left]
    xx, yy, _ = points[right]
    speed = math.hypot(xx - x, yy - y) / 60
    return math.degrees(math.atan2(yy - y, xx - x)), speed


def valid(step_value):
    return step_value is not None and .4 <= step_value[1] <= 3


def reconstruct(tables, stress):
    guards = set()
    for record in tables['experiments/adeon-coupling-files.csv']:
        if (record['site'], record['split']) == ('BLE', 'held'):
            day = utc(record['path'].split('.')[-2]).date().toordinal()
            guards.update(range(day - 1, day + 2))
    coda = {(r['recorder'], r['recording']) for r in tables['experiments/coda-answer/rows.csv']
            if r['recorder'].startswith('BLE')}
    coda_days = {r[1][:8] for r in coda}
    kinds = {(r['recorder'], r['day']): r['kind'] for r in tables[PREFIX + 'days.csv']}
    power = {(r['recorder'], r['recording'], int(r['whale'])): float(r['power'])
             for r in tables[PREFIX + 'beats.csv.gz']}
    allowed_dates = {}
    record_traits = {}
    for code in CODES:
        tracks = defaultdict(dict)
        for row in tables[f'{PREFIX}whales/{code}.csv.gz']:
            file = row['recording']
            subject = int(row['whale'])
            uneven = float(row['uneven'] or 'nan')
            steady = float(row['steady'] or 'nan')
            tracks[file][subject] = (.5 <= uneven < 10 and steady >= 60
                                     and (uneven < 8 or power[code, file, subject] < 6))
        minutes = defaultdict(lambda: defaultdict(dict))
        for row in tables[f'{PREFIX}minutes/{code}.csv.gz']:
            minutes[row['recording']][int(row['whale'])][int(row['minute'])] = row
        for entry in tables[f'{PREFIX}recordings/{code}.csv.gz']:
            file = entry['recording']
            seconds = float(entry['seconds'])
            file_days = set(day_numbers(utc(file), seconds))
            if not tracks[file] or guards & file_days or not float(entry['fit'] or 'nan') >= 70:
                continue
            if kinds[code, file[:8]] == 'other':
                continue
            masks = {}
            cartesian = {}
            for subject, rows in minutes[file].items():
                occupancy = set()
                for i, row in rows.items():
                    if not 0 <= i < seconds // 60 or int(row['clicks']) < 10:
                        continue
                    if not (row['range'].strip() and row['bearing'].strip()):
                        continue
                    occupancy.add(i)
                    if not tracks[file][subject]:
                        continue
                    r = float(row['range']) * (1 + stress * (.03 if i % 2 == 0 else -.03))
                    a = float(row['bearing'])
                    if 200 <= r <= 4000 and math.isfinite(a):
                        x = r * math.cos(math.radians(a))
                        y = r * math.sin(math.radians(a))
                        cartesian.setdefault(subject, {})[i] = (x, y, a)
                masks[subject] = {i for i in occupancy if set(range(i - 3, i + 1)) <= occupancy}
            starts = Counter(i for starts in masks.values() for i in starts)
            if any(value >= 2 for value in starts.values()):
                allowed_dates[code, file] = file_days
                record_traits[code, file] = (seconds, cartesian)
    group_of_day = {}
    dates = sorted(set().union(*allowed_dates.values()))
    last = -10
    for day in dates:
        if day - last > 2:
            group = datetime.fromordinal(day).date().isoformat()
        group_of_day[day] = group
        last = day
    groups = set(group_of_day.values())
    cases = []
    for (code, file), (seconds, positions) in sorted(record_traits.items()):
        for b, points in sorted(positions.items()):
            hits = []
            for a, peer in sorted(positions.items()):
                if a == b:
                    continue
                for k in sorted(points.keys() & peer.keys()):
                    if (k + 3) * 60 > seconds:
                        continue
                    before, recent = step(points, k-3, k-2), step(points, k-1, k)
                    stale_peer, recent_peer = step(peer, k-3, k-2), step(peer, k-1, k)
                    if not all(map(valid, (before, recent, stale_peer, recent_peer))):
                        continue
                    bend = bearing_gap(before[0], recent[0])
                    if not 25 <= bend <= 120:
                        continue
                    if min(bearing_gap(peer[j][2], points[j][2]) for j in (k-1, k)) < 15:
                        continue
                    if not 300 <= math.dist(peer[k][:2], points[k][:2]) <= 4000:
                        continue
                    hits.append((k, a, before, recent, stale_peer, recent_peer, bend))
            if not hits:
                continue
            k, a, before, recent, stale_peer, recent_peer, bend = min(hits)
            followup = step(points, k+1, k+2)
            def cosine_difference(heading):
                return (math.cos(math.radians(heading - recent[0]))
                        - math.cos(math.radians(heading - before[0])))
            axis_size = 2 * math.sin(math.radians(bend / 2))
            score = (1 + signed(cosine_difference(followup[0]))) / 2 if valid(followup) else None
            block = group_of_day[min(allowed_dates[code, file])]
            cases.append(dict(recorder=code, recording=file, b=b, a=a, k=k, bend=bend, earlier=before[1],
                              recent=recent[1], block=block, outcome=score,
                              flag='' if score is not None else ('followup_speed' if followup else 'followup_missing'),
                              q_recent=cosine_difference(recent_peer[0]) / axis_size,
                              q_stale=cosine_difference(stale_peer[0]) / axis_size,
                              coda_file=(code, file) in coda, coda_date=file[:8] in coda_days))
    return cases, groups


def calc(cases):
    complete = [r for r in cases if r['outcome'] is not None]
    for r in complete:
        r['ident'] = (r['block'], (r['recorder'], r['recording']))
        r['stratum'] = int(r['bend'] >= 60) * 2 + (r['recent'] / r['earlier'] >= 1)
    for invalid in sorted({r['block'] for r in complete}):
        training = [r for r in complete if r['block'] != invalid]
        group_means = nested((r['ident'], r['outcome']) for r in training)
        pooled = mean(list(group_means.values())) if group_means else .5
        for r in complete:
            if r['block'] != invalid:
                continue
            selected = nested((row['ident'], row['outcome']) for row in training if r['stratum'] == row['stratum'])
            own = min(.95, max(.05, mean([*selected.values(), pooled, pooled])))
            for name, delta in (('own', 0), ('recent', .2 * r['q_recent']), ('stale', .2 * r['q_stale'])):
                r['p_' + name] = min(.95, max(.05, own + delta))
                r['loss_' + name] = pow(r['p_' + name] - r['outcome'], 2)
    return complete


def aggregate(rows):
    return {c: mean(list(nested((r['ident'], r['loss_' + c]) for r in rows).values()))
            for c in ('own', 'recent', 'stale')} if rows else {}


def replicate_intervals(rows):
    totals = {c: nested((r['ident'], r['loss_' + c]) for r in rows) for c in ('own', 'recent', 'stale')}
    labels = sorted(totals['recent'])
    differences = [[totals[c][label] - totals['recent'][label] for label in labels] for c in ('own', 'stale')]
    rng = random.Random(298699)
    simulations = [[], []]
    for _ in range(9999):
        indices = [rng.randrange(len(labels)) for _ in labels]
        for distribution, gains in zip(simulations, differences):
            distribution.append(mean([gains[i] for i in indices]))
    bounds = []
    for distribution in simulations:
        distribution.sort()
        endpoints = []
        for q in (.025, .975):
            rank = q * (len(distribution) - 1)
            lower = math.floor(rank)
            upper = math.ceil(rank)
            endpoints.append(distribution[lower] + (rank - lower) * (distribution[upper] - distribution[lower]))
        bounds.append(endpoints)
    return dict(zip(('own', 'stale'), bounds))


def case_key(row):
    return tuple(row[key] for key in ('recorder', 'recording', 'b'))


def compare(left, right, fields):
    indexed = {case_key(r): r for r in right}
    assert len(left) == len(right)
    for r in left:
        other = indexed.pop(case_key(r))
        for attr in fields:
            first, second = r[attr], other[attr]
            if isinstance(first, float) and isinstance(second, float):
                assert abs(first - second) < 1e-10, (case_key(r), attr, first, second)
            else:
                assert first == second, (case_key(r), attr, first, second)
    assert not indexed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input_root', nargs='?', type=Path)
    parser.add_argument('--cases', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    tables = reader.read_inputs(args.input_root)
    cases, groups = reconstruct(tables, 0)
    scores = calc(cases)
    opposite = [r for r in scores if signed(r['q_recent']) * signed(r['q_stale']) < 0]
    values = aggregate(scores)
    print(f'independent: {len(cases)} issued, {len(scores)} scored, {len({r["block"] for r in scores})} scored blocks, '
          f'{len(opposite)} opposite-sign cases, {len(groups)} roster blocks')
    print('independent losses: ' + ', '.join(f'{c} {values[c]:.6f}' for c in ('own', 'recent', 'stale')))
    if args.cases:
        original = json.loads(args.cases.read_text(encoding='utf-8'))
        compare(cases, original['issued'], ('a', 'k', 'block', 'flag', 'outcome', 'bend', 'earlier', 'recent',
                                          'q_recent', 'q_stale', 'coda_file', 'coda_date'))
        compare(scores, original['scored'], tuple('p_' + c for c in ('own', 'recent', 'stale')))
        print('case comparison: all issued and scored rows agree')
    if args.report:
        report = json.loads(args.report.read_text(encoding='utf-8'))
        def close(actual, expected):
            assert actual.keys() == expected.keys()
            assert all(abs(actual[k] - expected[k]) < 1e-10 for k in actual)
        close(values, report['summary']['losses'])
        for name, interval in replicate_intervals(scores).items():
            assert all(abs(a - b) < 1e-10 for a, b in zip(interval, report['intervals'][name]))
        print('interval comparison: both block bootstrap intervals agree')
        close(aggregate(opposite), report['opposite']['losses'])
        for group in groups:
            subset = [r.copy() for r in cases if r['block'] != group]
            close(aggregate(calc(subset)), report['removals'][group]['losses'])
        for stress in (-1, 1):
            perturbed, _ = reconstruct(tables, stress)
            original = report['range_stress'][str(stress)]
            assert len(perturbed) == original['issued']
            close(aggregate(calc(perturbed)), original.get('losses', {}))
        print('loss comparison: full sample, opposite signs, omissions and range stresses agree')


if __name__ == '__main__':
    main()

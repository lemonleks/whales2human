import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import random
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

PIN = '34c5f5b107269ce2d2b4ea72fefae4b7247a8393'
HERE = Path(__file__).resolve().parent
ROOT = 'experiments/whale-minutes/'
RECORDERS = ('BLE2018-508', 'BLE2019-705')
EPS = 1e-12
DAY = timedelta(days=1)


def stamp(value):
    return datetime.strptime(value, '%Y%m%dT%H%M%SZ')


def read_inputs(root):
    files = {}
    plan = (HERE / 'plan.md').read_text(encoding='utf-8')
    for digest, path in re.findall(r'^\| ([0-9a-f]{64}) \| (experiments/[^ ]+) \|$', plan, re.M):
        raw = (root / path).read_bytes() if root else subprocess.check_output(['git', 'show', f'{PIN}:{path}'])
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f'input checksum mismatch: {path}')
        content = gzip.decompress(raw) if path.endswith('.gz') else raw
        files[path] = list(csv.DictReader(io.StringIO(content.decode('utf-8'))))
    if len(files) != 10:
        raise ValueError('expected ten pinned inputs')
    return files


def keyed(rows, key):
    result = {}
    for row in rows:
        k = key(row)
        if k in result:
            raise ValueError(f'duplicate key: {k}')
        result[k] = row
    return result


def source(files):
    held = set()
    for row in files['experiments/adeon-coupling-files.csv']:
        if row['site'] == 'BLE' and row['split'] == 'held':
            name = row['path'].rsplit('/', 1)[-1]
            when = stamp(re.fullmatch(r'AMAR\d+\.(\d{8}T\d{6}Z)\.flac', name)[1]).date()
            held.update((when - DAY, when, when + DAY))
    coda = {(row['recorder'], row['recording']) for row in files['experiments/coda-answer/rows.csv']
            if row['recorder'].startswith('BLE')}
    coda_days = {stamp(when).date() for _, when in coda}
    days = keyed(files[ROOT + 'days.csv'], lambda r: (r['recorder'], r['day']))
    beats = keyed(files[ROOT + 'beats.csv.gz'], lambda r: (r['recorder'], r['recording'], int(r['whale'])))
    records, excluded = {}, Counter()
    for rec in RECORDERS:
        rows = keyed(files[f'{ROOT}recordings/{rec}.csv.gz'], lambda r: r['recording'])
        tracks = keyed(files[f'{ROOT}whales/{rec}.csv.gz'], lambda r: (r['recording'], int(r['whale'])))
        mins = keyed(files[f'{ROOT}minutes/{rec}.csv.gz'], lambda r: (r['recording'], int(r['whale']), int(r['minute'])))
        minute_lists = defaultdict(lambda: defaultdict(dict))
        track_reasons = defaultdict(dict)
        for (name, track), row in tracks.items():
            rows[name]
            power = float(beats[rec, name, track]['power'])
            uneven = float(row['uneven'] or 'nan')
            if uneven >= 8 and power >= 6:
                reason = 'propeller'
            elif not 0.5 <= uneven < 10 or float(row['steady'] or 'nan') < 60:
                reason = 'track_quality'
            else:
                reason = ''
            track_reasons[name][track] = reason
        for (name, track, minute), row in mins.items():
            tracks[name, track]
            minute_lists[name][track][minute] = row
        for name, row in rows.items():
            start = stamp(name)
            seconds = float(row['seconds'])
            if not seconds > 0:
                raise ValueError(f'nonpositive file duration: {name}')
            last = (start + timedelta(seconds=seconds, microseconds=-1)).date()
            dates = {start.date() + offset * DAY for offset in range((last - start.date()).days + 1)}
            # The source day table covers only recordings containing tracks.
            if name not in track_reasons:
                excluded['recording_no_track'] += 1
                continue
            kind = days[rec, name[:8]]['kind']
            if dates & held:
                excluded['recording_held'] += 1
                continue
            if kind == 'other' or not float(row['fit'] or 'nan') >= 70:
                excluded['recording_quality'] += 1
                continue
            records[rec, name] = {'dates': dates, 'seconds': seconds, 'minutes': minute_lists[name],
                                  'flags': track_reasons[name], 'coda_file': (rec, name) in coda,
                                  'coda_date': start.date() in coda_days}
    return records, excluded


def covered(row, minute, seconds):
    return (0 <= minute and (minute + 1) * 60 <= seconds and int(row['clicks']) >= 10
            and bool(row['range'].strip() and row['bearing'].strip()))


def block_roster(records):
    admitted = {}
    for key, record in records.items():
        windows = Counter()
        for rows in record['minutes'].values():
            indices = {i for i, row in rows.items() if covered(row, i, record['seconds'])}
            windows.update(k for k in indices if all(k - step in indices for step in (1, 2, 3)))
        if any(n >= 2 for n in windows.values()):
            admitted[key] = record['dates']
    starts = {}
    prev = None
    for date in sorted(set().union(*admitted.values())):
        if prev is None or date - prev > 2 * DAY:
            start = date.isoformat()
        starts[date] = start
        prev = date
    return {key: starts[min(dates)] for key, dates in admitted.items()}


def sign(x):
    return int(x > EPS) - int(x < -EPS)


def projection(a, b):
    return (a * b.conjugate()).real


def points(rows, seconds, stress):
    result = {}
    for index, row in rows.items():
        if not covered(row, index, seconds):
            continue
        radius = float(row['range']) * (1 + 0.03 * stress * (-1)**index)
        angle = float(row['bearing'])
        if 200 <= radius <= 4000 and math.isfinite(angle):
            ang = math.radians(angle)
            result[index] = (radius * complex(math.cos(ang), math.sin(ang)), angle)
    return result


def motion(positions, i):
    if i not in positions or i + 1 not in positions:
        return None, None
    d = positions[i + 1][0] - positions[i][0]
    speed = abs(d) / 60
    return (d / abs(d) if 0.4 <= speed <= 3 else None), speed


def candidates(records, roster, excluded, stress=0):
    cases = []
    tally = excluded.copy()
    for key, record in sorted(records.items()):
        if key not in roster:
            tally['recording_no_common_prefix'] += 1
            continue
        for reason in record['flags'].values():
            if reason:
                tally[reason] += 1
        positions = {t: points(rows, record['seconds'], stress)
                     for t, rows in record['minutes'].items() if not record['flags'][t]}
        for b, pb in sorted(positions.items()):
            issued = False
            for k in sorted(pb):
                if (k + 3) * 60 > record['seconds']:
                    continue
                u, earlier = motion(pb, k - 3)
                v, recent = motion(pb, k - 1)
                if u is None or v is None:
                    continue
                angle = math.degrees(math.acos(max(-1, min(1, projection(u, v)))))
                if not 25 <= angle <= 120:
                    continue
                tally['focal_bend_anchors'] += 1
                axis = (v - u) / abs(v - u)
                for a, pa in sorted(positions.items()):
                    if a == b:
                        continue
                    ao, _ = motion(pa, k - 3)
                    an, _ = motion(pa, k - 1)
                    if ao is None or an is None:
                        continue
                    if any(abs((pa[i][1] - pb[i][1] + 180) % 360 - 180) < 15 for i in (k - 1, k)):
                        continue
                    if not 300 <= abs(pa[k][0] - pb[k][0]) <= 4000:
                        continue
                    post, post_speed = motion(pb, k + 1)
                    y = None if post is None else (sign(projection(post, v - u)) + 1) / 2
                    flag = '' if y is not None else ('followup_missing' if post_speed is None else 'followup_speed')
                    tally[flag or 'scored'] += 1
                    cases.append(dict(recorder=key[0], recording=key[1], block=roster[key], a=a, b=b, k=k,
                                      bend=angle, earlier=earlier, recent=recent, outcome=y, flag=flag,
                                      q_recent=projection(an, axis), q_stale=projection(ao, axis),
                                      coda_file=record['coda_file'], coda_date=record['coda_date']))
                    issued = True
                    break
                if issued:
                    break
                tally['bend_without_neighbour'] += 1
            if not issued:
                tally['focal_without_issue'] += 1
    return cases, dict(tally)


def block_average(rows, value):
    by_file = defaultdict(list)
    for r in rows:
        by_file[r['block'], r['recorder'], r['recording']].append(value(r))
    blocks = defaultdict(list)
    for key, values in by_file.items():
        blocks[key[0]].append(mean(values))
    return {key: mean(values) for key, values in blocks.items()}


def stratum(r):
    return r['bend'] >= 60, r['recent'] >= r['earlier']


def clipping(value):
    return max(0.05, min(0.95, value))


def fit(cases):
    rows = [case.copy() for case in cases if case['outcome'] is not None]
    counts = Counter((r['block'], r['recorder'], r['recording']) for r in rows)
    files = Counter(k[0] for k in counts)
    groups = sorted(files)
    for block in groups:
        training = [r for r in rows if r['block'] != block]
        averages = block_average(training, lambda r: r['outcome'])
        pooled = mean(averages.values()) if averages else 0.5
        for row in rows:
            if row['block'] != block:
                continue
            relevant = [r for r in training if stratum(r) == stratum(row)]
            matched = block_average(relevant, lambda r: r['outcome'])
            p = clipping((sum(matched.values()) + 2 * pooled) / (len(matched) + 2))
            row['p_own'] = p
            row['p_recent'] = clipping(p + 0.20 * row['q_recent'])
            row['p_stale'] = clipping(p + 0.20 * row['q_stale'])
            for c in ('own', 'recent', 'stale'):
                row['loss_' + c] = (row['p_' + c] - row['outcome'])**2
            row['miss_own'] = row['loss_recent'] >= row['loss_own']
            row['miss_stale'] = row['loss_recent'] >= row['loss_stale']
            key = (block, row['recorder'], row['recording'])
            row['weight_denominator'] = len(groups) * files[block] * counts[key]
    return rows


def metrics(rows):
    if not rows:
        return dict(n=0, blocks=0)
    by = {c: block_average(rows, lambda r: r['loss_' + c]) for c in ('own', 'recent', 'stale')}
    losses = {c: mean(m.values()) for c, m in by.items()}
    gains = {c: losses[c] - losses['recent'] for c in ('own', 'stale')}
    return dict(n=len(rows), blocks=len(by['own']), losses=losses, gains=gains, by_block=by)


def percentile(ordered, q):
    k = (len(ordered) - 1) * q
    i = int(k)
    return ordered[i] + (ordered[min(i + 1, len(ordered) - 1)] - ordered[i]) * (k - i)


def interval(by_block):
    labels = sorted(by_block['own'])
    if not labels:
        return {}
    rng = random.Random(298699)
    draws = {c: [] for c in ('own', 'stale')}
    for _ in range(9999):
        sample = [rng.choice(labels) for _ in labels]
        for c in draws:
            draws[c].append(mean(by_block[c][b] - by_block['recent'][b] for b in sample))
    return {c: [percentile(sorted(draw), p) for p in (.025, .975)] for c, draw in draws.items()}


def report(cases, rows, roster, tally):
    summary = metrics(rows)
    opp = [r for r in rows if sign(r['q_recent']) * sign(r['q_stale']) == -1]
    opposite = metrics(opp)
    bounds = interval(summary.get('by_block', {'own': {}}))
    removals = {b: metrics(fit([r for r in cases if r['block'] != b])) for b in sorted(set(roster.values()))}
    support = summary['blocks'] >= 6 and len(rows) >= 30 and len(opp) >= 10 and opposite['blocks'] >= 4
    verdict = 'coverage_unresolved'
    if support:
        verdict = 'fixed_forecast_failed' if min(summary['gains'].values()) <= 0 else 'unresolved'
        if (min(v[0] for v in bounds.values()) > 0
                and opposite['gains']['stale'] > 0
                and all(min(r.get('gains', {'own': 0}).values()) > 0 for r in removals.values())):
            verdict = 'supported'
    group_cues = {}
    for c in ('recent', 'stale'):
        group_cues[c] = {}
        for side in (-1, 0, 1):
            group = [r for r in cases if sign(r['q_' + c]) == side]
            obs = [r['outcome'] for r in group if r['outcome'] is not None]
            group_cues[c][side] = dict(issued=len(group), scored=len(obs), new_sum=sum(obs))
    donors = Counter((r['recorder'], r['recording'], r['a']) for r in rows)
    return dict(summary=summary, opposite=opposite, intervals=bounds, removals=removals,
                coverage=tally, cues=group_cues, verdict=verdict, donors=len(donors),
                reused_donors=sum(n > 1 for n in donors.values()),
                block_roster=len(set(roster.values())), issued=len(cases),
                equal=sum(abs(r['p_recent'] - r['p_stale']) <= EPS for r in rows),
                exposure={f: [sum(r[f] for r in x) for x in (cases, rows)] for f in ('coda_file', 'coda_date')},
                by_recorder={rec: metrics([r for r in rows if r['recorder'] == rec]) for rec in RECORDERS},
                outside_coda=metrics([r for r in rows if not r['coda_date']]))


def rehearse():
    key = ('BLE2018-508', '20000101T000000Z')
    def minute_row(point):
        return {'range': str(abs(point)), 'bearing': str(math.degrees(math.atan2(point.imag, point.real))),
                'clicks': '30'}
    b = [1000 + 0j, 1060 + 0j, 1060 + 60j, 1060 + 120j, 1060 + 180j, 1060 + 240j]
    a = [1200j, 60 + 1200j, 60 + 1260j, 60 + 1320j]
    record = {'minutes': {}, 'flags': {1: '', 2: ''}, 'seconds': 360, 'coda_file': False, 'coda_date': False}
    def replay(a_points, b_points):
        record['minutes'] = {i: {j: minute_row(p) for j, p in enumerate(track)}
                             for i, track in ((1, b_points), (2, a_points))}
        issued, _ = candidates({key: record}, {key: '2000-01-01'}, Counter())
        return issued[0]
    disagree = replay(a, b)
    agree = replay([1200j + 60*i for i in range(4)], b)
    missing = replay(a, b[:4])
    a1, a2 = fit([disagree])[0], fit([agree])[0]
    assert disagree['outcome'] == 1 and a1['p_recent'] > .5 > a1['p_stale']
    assert abs(a2['p_recent'] - a2['p_stale']) <= EPS
    assert missing['outcome'] is None
    for field in ('a', 'b', 'k', 'bend', 'earlier', 'recent', 'q_recent', 'q_stale'):
        assert missing[field] == disagree[field]
    print('synthetic: disagree, agree, prefix invariant')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input_root', type=Path, nargs='?')
    parser.add_argument('--cases', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    rehearse()
    records, excluded = source(read_inputs(args.input_root))
    roster = block_roster(records)
    issued, tally = candidates(records, roster, excluded)
    rows = fit(issued)
    result = report(issued, rows, roster, tally)
    result['range_stress'] = {}
    for stress in (1, -1):
        other, losses = candidates(records, roster, excluded, stress)
        result['range_stress'][stress] = dict(issued=len(other), coverage=losses, **metrics(fit(other)))
    for name, value in result.items():
        if name not in ('removals', 'range_stress'):
            print(f'{name}: {value}')
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    if args.cases:
        args.cases.write_text(json.dumps({'issued': issued, 'scored': rows}, indent=2) + '\n',
                              encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()

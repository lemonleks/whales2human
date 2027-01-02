"""Independent recount using runs of shallow minutes and integer weights for matching."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from itertools import combinations, groupby, pairwise
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import math
import subprocess


REF = ('39df4cc25ff3271bc66df2bb73a8aa34e459c36d:'
       'experiments/tagged-course/norway/headings.csv.gz')
DIGEST = '40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b'
ONE = timedelta(seconds=60)
ACTIVE = {'CAS', 'CAS2', 'HPAS', 'HPAS_ds', 'HPASF-C', 'HPASS-C', 'HPASS-D', 'MPAS',
          'MPASS-C', 'PAS_mf', 'XHPAS-C', 'XHPAS-D'}
SILENT = {'NSF', 'NSS'}


def arm(mark, session):
    if mark == 'yes':
        return ('A' if session in ACTIVE else 'X', session)
    if mark == 'no':
        if session in SILENT:
            return ('S', session)
        return ('Q' if session == 'Baseline' else 'X', session)
    return ('?', '')


def load():
    packed = subprocess.run(['git', 'show', REF], check=True, capture_output=True).stdout
    assert hashlib.sha256(packed).hexdigest() == DIGEST
    source = defaultdict(lambda: defaultdict(list))
    for line in csv.DictReader(gzip.decompress(packed).decode('utf-8').splitlines()):
        t = datetime.fromisoformat(line['start_utc'].replace('Z', '+00:00'))
        source[line['tag']][t].append(line)
    depths, phases, contamination = {}, {}, {}
    for tag, rows in source.items():
        depths[tag], phases[tag] = {}, {}
        bad = []
        for t, group in rows.items():
            if any(r['sonar'] == 'yes' or r['session'] not in ('Baseline', 'Post Tagging', '') for r in group):
                bad.append(t)
            if len(group) != 1:
                continue
            row, = group
            phases[tag][t] = arm(row['sonar'], row['session']) if row['session'] else ('?', '')
            try:
                depth = float(row['least_depth_m'])
            except ValueError:
                continue
            if math.isfinite(depth):
                depths[tag][t] = max(0, round(depth * 10))
        contamination[tag] = min(bad) if bad else None
    return source, depths, phases, contamination


def date_components(source):
    spans = {tag: (min(rows).date(), (max(rows) + ONE - timedelta(microseconds=1)).date())
             for tag, rows in source.items()}
    relations = [set([a, b]) for a, b in combinations(source, 2)
                 if max(spans[a][0], spans[b][0]) <= min(spans[a][1], spans[b][1])]
    for known in ('05_199a 05_199b 05_199c', '16_134a 16_134b 16_135a 16_136a',
                  '17_182a 17_182b', '17_186a 17_186b', '19_241a 19_241b', '19_244a 19_245a',
                  '19_248a 19_248b', '19_250a 19_250b', '19_253b 19_253c',
                  '19_255b 19_255c 19_255d', '19_259a 19_259b'):
        relations.append({f'sw{suffix}' for suffix in known.split()} & source.keys())
    groups = {}
    for tag in source:
        cluster = {tag}
        while True:
            larger = cluster.union(*(relation for relation in relations if cluster & relation))
            if larger == cluster:
                break
            cluster = larger
        groups[tag] = min(cluster, key=lambda member: (min(source[member]), member))
    return groups


def contiguous(timestamps):
    for _, group in groupby(enumerate(sorted(timestamps)), key=lambda item: item[1] - item[0] * ONE):
        yield [t for _, t in group]


def risk_set(depths, phases, contamination):
    anchors = {}
    pressure_anchors = 0
    for tag, meter in depths.items():
        if tag in {'sw05_199a', 'sw05_199b', 'sw05_199c', 'sw19_255d'}:
            continue
        schedule = phases[tag]
        for block in contiguous(meter):
            runs = [run for run in contiguous(t for t in block if meter[t] <= 100) if len(run) >= 2]
            for before, after in pairwise(runs):
                prior_depth_times = (t for t in block if before[-1] < t < after[0])
                dive = [t for t, u in pairwise(prior_depth_times) if meter[t] >= 400 and meter[u] >= 400]
                if not dive:
                    continue
                pressure_anchors += 1
                t = after[0] + 2 * ONE
                first, second = t - 2 * ONE, t - ONE
                session = schedule.get(first)
                if session != schedule.get(second) or session[0] not in ('A', 'S', 'Q'):
                    continue
                pass_start = None
                category = session[0]
                if category == 'Q':
                    if contamination[tag] is not None and contamination[tag] < t:
                        continue
                else:
                    pass_start = first
                    while schedule.get(pass_start - ONE) == session:
                        pass_start -= ONE
                    prev = schedule.get(pass_start - ONE)
                    if prev is None or prev[0] == '?':
                        continue
                peak_min = max(meter[point] for point in block if dive[0] <= point < first)
                metrics = (int((first - dive[0]) / ONE), peak_min, len(before), before[0] == block[0])
                follow = [t + i * ONE for i in range(6)]
                low = any(meter.get(x, 0) >= 400 and meter.get(y, 0) >= 400 for x, y in pairwise(follow))
                high = any(meter.get(x, 400) >= 400 and meter.get(y, 400) >= 400 for x, y in pairwise(follow))
                labels = [schedule.get(x, ('?', '')) for x in follow]
                stays = all(label == session for label in labels)
                anchors[tag, t] = (category, pass_start, metrics, (int(low), int(high)), stays)
    return anchors, pressure_anchors


def ranking(a, b, age=None):
    if a[-1] != b[-1]:
        return None
    differences = [abs(x - y) for x, y in zip(a[:3], b[:3])]
    scales = [10, 1500, 3]
    if age is not None:
        differences.append(age)
        scales.append(20)
    if any(difference > scale for difference, scale in zip(differences, scales)):
        return None
    return sum((difference * (1500 // scale)) ** 2 for difference, scale in zip(differences, scales))


def matched_cases(anchors):
    matches = {'A': [], 'S': []}
    quiet = defaultdict(list)
    for case, (category, _, features, _, _) in anchors.items():
        if category == 'Q':
            quiet[case[0]].append((case, features))
    for case, (category, _, features, _, _) in anchors.items():
        if category == 'Q':
            continue
        choices = []
        for ref, ref_features in quiet[case[0]]:
            age = case[1] - ref[1]
            if age >= 8 * ONE:
                rank = ranking(features, ref_features)
                if rank is not None:
                    choices.append((rank, age, ref))
        if choices:
            matches[category].append((case, min(choices)[2]))
    edges = []
    for a, ar in matches['A']:
        for s, sr in matches['S']:
            if a[0] != s[0]:
                continue
            _, apass, af, _, _ = anchors[a]
            _, spass, sf, _, _ = anchors[s]
            age = abs((a[1] - apass) - (s[1] - spass)) // ONE
            rank = ranking(af, sf, age)
            if rank is not None:
                edges.append((rank, a[1], s[1], a, ar, s, sr))
    consumed, pairs = set(), []
    for _, _, _, active, ar, silent, sr in sorted(edges):
        if active not in consumed and silent not in consumed:
            pairs.append((active, ar, silent, sr))
            consumed |= {active, silent}
    return {**matches, 'P': pairs}


def describe(cases, anchors, groups, signs):
    by_tag = Counter(case[0][0] for case in cases)
    by_group = Counter(groups[tag] for tag in by_tag)
    offset = Counter()
    for case in cases:
        tag = case[0][0]
        factor = Fraction(1, by_tag[tag] * by_group[groups[tag]] * len(by_group))
        for t, sign in zip(case, signs):
            offset[t] += sign * factor
    intervals = []
    for hold_phase in (False, True):
        low = high = Fraction()
        for t, factor in offset.items():
            lo, hi = anchors[t][3]
            if hold_phase and not anchors[t][4]:
                lo, hi = 0, 1
            contribution = sorted([factor * lo, factor * hi])
            low += contribution[0]
            high += contribution[1]
        intervals.append((low, high))
    return len(cases), len(by_group), *intervals


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', type=Path)
    args = parser.parse_args()
    source, depths, schedules, forbidden = load()
    groups = date_components(source)
    observations, n_pressure = risk_set(depths, schedules, forbidden)
    matches = matched_cases(observations)
    assert n_pressure == 755
    assert Counter(v[0] for v in observations.values()) == {'A': 71, 'S': 19, 'Q': 276}
    results = {}
    for label, signs in [('A', (1, -1)), ('S', (1, -1)), ('P', (1, -1, -1, 1))]:
        results[label] = describe(matches[label], observations, groups, signs)
    assert results == {'A': (40, 15, (Fraction(1, 45), Fraction(1, 45)), (Fraction(-7, 90), Fraction(1, 6))),
                       'S': (13, 8, (Fraction(-1, 8), Fraction(-1, 8)), (Fraction(-1, 8), Fraction(5, 24))),
                       'P': (7, 5, (0, 0), (Fraction(-2, 5), 0))}
    if args.cases:
        original = json.loads(args.cases.read_text(encoding='utf-8'))
        recorded = defaultdict(set)
        keys_by_name = {'active': 'A', 'silent': 'S', 'specificity': 'P'}
        for row in original['cases']:
            case = tuple((tag, datetime.fromisoformat(t)) for tag, t in row['anchors'])
            assert row['component'] == groups[case[0][0]]
            recorded[keys_by_name[row['arm']]].add(case)
        assert all(recorded[label] == set(cases) for label, cases in matches.items())
        for row in original['anchors']:
            tag, t, _, _, _ = row['anchor']
            recounted = observations[tag, datetime.fromisoformat(t)]
            y = row['outcome']['y']
            assert recounted[3] == ((0, 1) if y is None else (y, y))
            assert recounted[4] == (row['outcome']['phase'] == 'continuing')
    print('CHECK_PASS pressure=755 anchors=366 active=40/15 silent=13/8 paired=7/5')
    print('CHECK_PASS active=1/45 phase=[-7/90,1/6] silent=-1/8 paired=0')


if __name__ == '__main__':
    main()

"""Score T-5285 on the pinned S01 annotation table."""
import argparse
import bisect
import collections
import csv
import hashlib
import itertools
import json
import math
import random
import re
import statistics
from dataclasses import asdict, dataclass
from decimal import Decimal as D
from pathlib import Path

DIALOGUE_SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
PAIRS_SHA = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
DATES = {
    '106': '2014-04-16', '114': '2014-04-24', '119': '2014-04-29',
    '061': '2015-03-02', '078': '2015-03-19', '085': '2015-03-26',
    '090': '2015-03-31', '091': '2015-04-01', '097': '2015-04-07',
    '100': '2015-04-10', '115': '2016-04-24', '133': '2016-05-12',
    '134': '2016-05-13',
}
DOMINANT = '2015-03-02'
HORIZON = D('0.60')
MARK = D('0.001')
TAG_OFF = D('30625')
EXCLUDED = {52, 129, 3514}


@dataclass
class Call:
    line: int
    rec: str
    tag: str
    role: int | None
    times: list
    complete: bool


@dataclass
class Case:
    date: str
    rec: str
    b: int
    k: int
    t: str
    state: str
    a: int | None = None
    h: int | None = None
    role_a: int | None = None
    features: tuple | None = None
    y: float | None = None
    endpoint_near_mark: bool = False
    linked: bool = False


def verify(path, expected):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f'{path.name}: {actual} differs from {expected}')


def integral(value):
    try:
        number = D(value)
    except ArithmeticError:
        return None
    return int(number) if number.is_finite() and number == number.to_integral_value() else None


def parse(dialogues, pairs):
    verify(dialogues, DIALOGUE_SHA)
    verify(pairs, PAIRS_SHA)
    raw_counts = collections.Counter()
    groups = collections.defaultdict(list)
    roles = {}
    exclusions = collections.Counter()
    with dialogues.open(encoding='utf-8-sig', newline='') as file:
        for line, row in enumerate(csv.DictReader(file), 2):
            rec = row['REC']
            match = re.match(r'sw([0-9]{3})[a-z]', rec)
            if match is None or match[1] not in DATES or match[0] == 'sw133a':
                exclusions['unlisted_or_clock_tag'] += 1
                continue
            tag = match[0]
            raw_counts[tag] += 1
            role = integral(row['Whale'])
            roles[line] = role
            if line in EXCLUDED:
                exclusions['known_fault'] += 1
                continue
            start = D(row['TsTo'] or 'NaN')
            count = integral(row['nClicks'])
            if not start.is_finite() or count is None or count < 1:
                exclusions['invalid_row'] += 1
                continue
            if tag == 'sw106a' and start >= TAG_OFF:
                exclusions['detached_tag'] += 1
                continue
            times = [start]
            for idx in range(1, count):
                gap = D(row.get(f'ICI{idx}', '') or 'NaN')
                if not gap.is_finite() or not MARK <= gap <= D(3):
                    break
                arrival = times[-1] + gap
                if tag == 'sw106a' and arrival >= TAG_OFF:
                    break
                times.append(arrival)
            if len(times) != count:
                exclusions['incomplete_prefix'] += 1
            groups[rec].append(Call(line, rec, tag, role, times, len(times) == count))
    selected = {}
    for tag in sorted(raw_counts, key=lambda key: (-raw_counts[key], key)):
        selected.setdefault(tag[2:5], tag)
    linked = set()
    conflicts = set()
    with pairs.open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            if row['table'] != 'dialogues':
                continue
            first, second = int(row['line']), int(row['other_line'])
            linked.update((first, second))
            if roles.get(first) == roles.get(second) == 1:
                conflicts.update((first, second))
    return [calls for calls in groups.values() if calls[0].tag in selected.values()], linked, conflicts, selected, exclusions


def predictors(b, k, a, h, calls):
    t = b.times[k]
    partner_gap = a.times[h] - a.times[h - 1]
    partner_previous = a.times[h - 1] - a.times[h - 2]
    x = math.log(partner_gap / partner_previous)
    activity = sum(t - 2 <= c.times[0] < t for c in calls if c.line not in (b.line, a.line))
    return (
        math.log(t - b.times[k - 1]),
        math.log(b.times[k - 1] - b.times[k - 2]),
        math.log(partner_previous),
        min(k + 1, 10),
        min(h + 1, 10),
        min(int((a.times[0] - b.times[0]) // D('0.10')), 20),
        min(int((t - a.times[0]) // D('0.10')), 20),
        float(t - a.times[h]),
        activity,
        abs(x),
        x,
    )


def find_candidate(b, k, partners, lead):
    t = b.times[k]
    for a in partners:
        if not b.times[0] < a.times[0] < t:
            continue
        h = bisect.bisect_right(a.times, t) - 1
        if h >= 2 and b.times[k - 1] < a.times[h] <= t - lead:
            yield a, h


def opportunities(groups, linked, conflicts, lead=D('0.025'), mark=MARK):
    output = []
    for calls in groups:
        latest_start = max(c.times[0] for c in calls)
        a_roles = [c for c in calls if (c.role or 0) > 1 and c.line not in conflicts]
        for b in calls:
            if b.role != 1 or b.line in conflicts:
                continue
            for k, t in enumerate(b.times[2:], 2):
                candidates = list(find_candidate(b, k, a_roles, lead))
                if not candidates:
                    continue
                case = Case(DATES[b.tag[2:5]], b.rec, b.line, k + 1, str(t), 'issued')
                output.append(case)
                if len(candidates) != 1:
                    case.state = 'multiple_partners'
                    break
                a, h = candidates[0]
                case.a, case.h, case.role_a = a.line, h + 1, a.role
                case.linked = a.line in linked or b.line in linked
                shared = any(abs(x - z) <= mark for x in b.times[:k + 1] for z in a.times[:h + 1])
                other = any(t - mark <= x <= t for c in calls if c.line not in (a.line, b.line) for x in c.times)
                if shared or other:
                    case.state = 'ambiguous_prefix'
                    break
                case.features = predictors(b, k, a, h, calls)
                end = t + HORIZON
                if b.tag == 'sw106a' and end >= TAG_OFF:
                    case.state = 'cutoff'
                elif k + 1 == len(b.times) and not b.complete:
                    case.state = 'incomplete_continuation'
                elif latest_start < end:
                    case.state = 'unbracketed'
                else:
                    following = b.times[k + 1] if k + 1 < len(b.times) else None
                    case.y = float(min(following - t, HORIZON)) if following is not None else float(HORIZON)
                    case.state = 'marked' if case.y < float(HORIZON) else 'capped'
                    if following is not None and following <= end:
                        case.endpoint_near_mark = any(
                            abs(click - following) <= MARK
                            for c in calls if c.role is not None and c.role > 0 and c.role != b.role
                            for click in c.times
                        )
                break
    return output


def date_groups(cases):
    groups = collections.defaultdict(list)
    for case in cases:
        if case.y is not None:
            groups[case.date].append(case)
    return dict(sorted(groups.items()))


def solve(matrix, values):
    lower = [[0.0] * len(values) for _ in values]
    for i, row in enumerate(lower):
        for j in range(i + 1):
            pivot = matrix[i][j] - sum(row[k] * lower[j][k] for k in range(j))
            row[j] = math.sqrt(pivot) if i == j else pivot / lower[j][j]
    forward = []
    for i, value in enumerate(values):
        forward.append((value - sum(lower[i][j] * forward[j] for j in range(i))) / lower[i][i])
    result = [0.0] * len(values)
    for i in reversed(range(len(values))):
        result[i] = (forward[i] - sum(lower[j][i] * result[j] for j in range(i + 1, len(values)))) / lower[i][i]
    return result


def moments(groups):
    result = {}
    for date, cases in groups.items():
        sample = [(*case.features, case.y) for case in cases]
        columns = list(zip(*sample))
        n = len(sample)
        first = [sum(column) / n for column in columns]
        second = [[sum(x * y for x, y in zip(left, right)) / n for right in columns] for left in columns]
        result[date] = first, second
    return result


def fit(dates, stats, signed, signs):
    width = 11 if signed else 10
    cols = [*range(width), 11]
    n = len(dates)
    mu = [0.0] * len(cols)
    raw = [[0.0] * len(cols) for _ in cols]
    for date in dates:
        first, second = stats[date]
        factors = [signs.get(date, 1) if j == 10 else 1 for j in cols]
        for i, (idx, factor) in enumerate(zip(cols, factors)):
            mu[i] += factor * first[idx] / n
            for j, (jdx, jfactor) in enumerate(zip(cols[:i + 1], factors)):
                raw[i][j] += factor * jfactor * second[idx][jdx] / n
    scale = [math.sqrt(max(0.0, raw[i][i] - mu[i] ** 2)) for i in range(width)]
    scale = [value if value >= 1e-10 else 1.0 for value in scale]
    # Moment subtraction can leave a tiny variance for a constant column.
    for i in range(width):
        if all(stats[date][1][i][i] - stats[date][0][i] ** 2 < 1e-13 for date in dates):
            means = [stats[date][0][i] * (signs.get(date, 1) if i == 10 else 1) for date in dates]
            if max(means) == min(means):
                scale[i] = 1.0
    covariance = [
        [(raw[max(i, j)][min(i, j)] - mu[i] * mu[j]) / (scale[i] * scale[j]) + (0.05 if i == j else 0.0)
         for j in range(width)]
        for i in range(width)
    ]
    response = [(raw[-1][i] - mu[-1] * mu[i]) / scale[i] for i in range(width)]
    slopes = solve(covariance, response)
    return mu, scale, slopes


def prediction(case, model, sign):
    mu, scale, slopes = model
    features = (*case.features[:-1], case.features[-1] * sign)
    result = mu[-1] + sum((x - u) / s * beta for x, u, s, beta in zip(features, mu, scale, slopes))
    return min(max(result, 0.0), float(HORIZON))


def analyze(cases, signs=None, baselines=None, stats=None, details=False):
    groups = date_groups(cases)
    signs = {} if signs is None else signs
    if len(groups) < 2:
        return {'n': sum(map(len, groups.values())), 'dates': len(groups), 'gain': None, 'slope': None}
    stats = moments(groups) if stats is None else stats
    baselines = {} if baselines is None else baselines
    by_date = {}
    audit = []
    for date, group in groups.items():
        training = [item for item in groups if item != date]
        if date not in baselines:
            base = fit(training, stats, False, {})
            baselines[date] = [prediction(case, base, 1) for case in group]
        added = fit(training, stats, True, signs)
        predictions = [prediction(case, added, signs.get(date, 1)) for case in group]
        base_loss = [abs(value - case.y) for value, case in zip(baselines[date], group)]
        added_loss = [abs(value - case.y) for value, case in zip(predictions, group)]
        by_date[date] = {
            'n': len(group), 'base': statistics.mean(base_loss), 'added': statistics.mean(added_loss),
            'gain': statistics.mean(a - b for a, b in zip(base_loss, added_loss)),
        }
        if details:
            for case, p0, p1, e0, e1 in zip(group, baselines[date], predictions, base_loss, added_loss):
                audit.append({
                    **asdict(case), 'base': p0, 'added': p1, 'base_error': e0, 'added_error': e1,
                    'gain': e0 - e1, 'weight': 1 / (len(group) * len(groups)),
                })
    mean = lambda key: statistics.mean(day[key] for day in by_date.values())
    return {
        'n': sum(map(len, groups.values())), 'dates': len(groups), 'base': mean('base'), 'added': mean('added'),
        'gain': mean('gain'), 'median_gain': statistics.median(day['gain'] for day in by_date.values()),
        'slope': fit(groups, stats, True, signs)[2][-1], 'by_date': by_date, 'cases': audit,
    }


def bootstrap(by_date):
    rng = random.Random(482026)
    gains = [day['gain'] for day in by_date.values()]
    resampled = sorted(sum(rng.choices(gains, k=len(gains))) / len(gains) for _ in range(10000))
    limits = []
    for quantile in (0.025, 0.975):
        idx = quantile * (len(resampled) - 1)
        left = int(idx)
        limits.append(resampled[left] + (idx - left) * (resampled[left + 1] - resampled[left]))
    return limits


def sign_diagnostic(cases, observed, stats, baselines):
    dates = sorted(stats)
    count = 0
    for pattern in itertools.product((-1, 1), repeat=len(dates)):
        swapped = analyze(cases, dict(zip(dates, pattern)), baselines, stats)['gain']
        count += swapped >= observed - 1e-12
    return count, 2 ** len(dates)


def adequate(result, n=25, dates=5):
    return result['n'] >= n and result['dates'] >= dates


def verdict(main, no_dominant, continuing, distinct_endpoints):
    if adequate(main, 40, 6) and adequate(no_dominant):
        if main['gain'] <= 0 or no_dominant['gain'] <= 0 or main['slope'] <= 0:
            return 'RETIRED'
        if (main['gain'] >= 0.002 and main['interval'][0] > 0
                and all(adequate(guard) and guard['gain'] > 0 for guard in (continuing, distinct_endpoints))):
            return 'INCREMENTAL_PATTERN'
    return 'INCONCLUSIVE'


def synthetic():
    baseline = (math.log(.1), math.log(.1), math.log(.1), 3, 3, 1, 3, .06, 0, .5)
    for update in (0.0, .05):
        cases = [
            Case(str(day), 'synthetic', row, 3, '0.4', 'marked', features=(*baseline, x),
                 y=.20 + (row // 2) * .001 + update * x)
            for day in range(6) for row, x in enumerate([-.5, .5] * 6)
        ]
        gain = analyze(cases)['gain']
        assert gain > .02 if update else abs(gain) < 1e-12
    b = Call(10, 'synthetic', 'sw061b', 1, list(map(D, ['0', '.10', '.26', '.38'])), True)
    a = Call(11, b.rec, b.tag, 2, list(map(D, ['.02', '.09', '.19', '.31'])), True)
    follow = Call(12, b.rec, b.tag, 0, [D('2.0')], True)
    original, = opportunities([[b, a, follow]], set(), set())
    a.times[3] = D('.75')
    b.times[-1] = D('.41')
    changed, = opportunities([[b, a, follow]], set(), set())
    assert original.features == changed.features and original.y != changed.y
    b.times.insert(3, b.times[2])
    assert predictors(b, 2, a, 2, [b, a, follow]) == original.features
    print('SYNTHETIC signed update, no update, and cutoff checks passed')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('dialogues', type=Path, nargs='?')
    parser.add_argument('pairs', type=Path, nargs='?')
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--synthetic-only', action='store_true')
    args = parser.parse_args()
    synthetic()
    if args.synthetic_only:
        return
    if args.dialogues is None or args.pairs is None:
        parser.error('dialogues and pairs are required')
    groups, linked, conflicts, selected, exclusions = parse(args.dialogues, args.pairs)
    cases = opportunities(groups, linked, conflicts)
    stats = moments(date_groups(cases))
    baselines = {}
    result = {'main': analyze(cases, baselines=baselines, stats=stats, details=True)}
    if result['main']['gain'] is not None:
        result['main']['interval'] = bootstrap(result['main']['by_date'])
        result['sign_patterns'] = sign_diagnostic(cases, result['main']['gain'], stats, baselines)
    guards = {
        'without_061': [case for case in cases if case.date != DOMINANT],
        'continuations': [case for case in cases if case.state == 'marked'],
        'distinct_endpoint': [case for case in cases if not case.endpoint_near_mark],
        'without_links': [case for case in cases if not case.linked],
        'lead50': opportunities(groups, linked, conflicts, lead=D('.050')),
        'marks2ms': opportunities(groups, linked, conflicts, mark=D('.002')),
    }
    for name, cohort in guards.items():
        result[name] = analyze(cohort)
    result['verdict'] = verdict(result['main'], result['without_061'], result['continuations'], result['distinct_endpoint'])
    result.update(selected_tags=selected, excluded_rows=exclusions, conflicts=sorted(conflicts),
                  states=collections.Counter(case.state for case in cases),
                  decisions=[asdict(case) for case in cases])
    print('STATES', json.dumps(result['states'], sort_keys=True))
    for key in ('main', *guards):
        data = result[key]
        info = 'unresolved' if data['gain'] is None else (
            f"base={data['base']:.9f} added={data['added']:.9f} gain={data['gain']:+.9f} slope={data['slope']:+.9f}"
        )
        print(f"{key}: n={data['n']} dates={data['dates']} {info}")
    if 'sign_patterns' in result:
        print(f"DATE INTERVAL {result['main']['interval'][0]:+.9f} {result['main']['interval'][1]:+.9f}")
        print('DIRECTION PATTERNS', '/'.join(map(str, result['sign_patterns'])))
    print('VERDICT', result['verdict'])
    if args.audit:
        args.audit.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()

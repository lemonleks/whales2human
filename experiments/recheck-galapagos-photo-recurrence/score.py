from __future__ import annotations

import argparse
import csv
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import subprocess


PIN = '39df4cc25ff3271bc66df2bb73a8aa34e459c36d'
ROOT = 'experiments/galapagos-ocean/'
INPUTS = {
    'context/daily.csv': '012903394c1c295b3ac0057cdbd06cd655aac74b289592f0a533c2d9d0c208b7',
    'data/codas.csv': '503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709',
    'data/pairs.csv': '73bab2daf8c91be2c163a2bd0af3593bf69ea2812aeb9fc574978cca6d918774',
}
BINS = ('2', '3', '4', '5', '6', '7', '8', '9', '10plus')
PRIMARY = (1987, 1989, 1995)
EVAL = (*PRIMARY, 1999)
FEATURES = (
    'log1p(days)', 'log1p(km)', 'target season_day0',
    'log1p(donor codas)', 'log1p(target codas)',
    'log1p(donor photo_n)', 'log1p(target photo_n)',
    'donor photo_q13_frac', 'target photo_q13_frac', 'target photo_days_prior7',
)


@dataclass(frozen=True)
class Case:
    target: str
    donor: str
    year: int
    clan: str
    controls: tuple[float, ...]
    ppi: float
    raw: float
    unique: float


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_inputs():
    for name, pin in INPUTS.items():
        data = subprocess.check_output(['git', 'show', f'{PIN}:{ROOT}{name}'])
        require(sha256(data).hexdigest() == pin, f'Digest mismatch for {name}')
        yield list(csv.DictReader(io.StringIO(data.decode('utf-8'))))


def index(rows, fields):
    entries = {tuple(row[field] for field in fields): row for row in rows}
    require(len(entries) == len(rows), f'Duplicate key in {fields}')
    return entries


def scalar(row, field, low=0, high=math.inf):
    value = float(row[field])
    require(math.isfinite(value) and low <= value <= high, f'Invalid {field}')
    return value


def histogram(row):
    raw = tuple(int(row['n' + suffix]) for suffix in BINS)
    unique = tuple(int(row['unique' + suffix]) for suffix in BINS)
    require(sum(raw) == int(row['n']), 'Raw histogram total disagrees')
    require(sum(raw) > 0 and sum(unique) > 0, 'Empty histogram')
    require(all(0 <= u <= n for u, n in zip(unique, raw)), 'Invalid raw or unique bin')
    return raw, unique


def hellinger(a, b):
    a_total, b_total = sum(a), sum(b)
    return math.fsum((math.sqrt(x / a_total) - math.sqrt(y / b_total)) ** 2
                     for x, y in zip(a, b)) / 2


def cases_from_tables(context, acoustic, pairs):
    fields = ('date', 'clan')
    context_by_key = index(context, fields)
    acoustic_by_key = index(acoustic, fields)
    require(context_by_key.keys() == acoustic_by_key.keys(), 'Different daily keys')
    require(len({key[0] for key in context_by_key}) == len(context), 'Nonunique date')
    pairs_by_key = index(pairs, ('year', 'clan', 'date_a', 'date_b'))
    for (year, clan, a, b), row in pairs_by_key.items():
        da, db = date.fromisoformat(a), date.fromisoformat(b)
        require(a == da.isoformat() and b == db.isoformat(), 'Noncanonical pair date')
        require(str(da.year) == str(db.year) == year and 0 < (db - da).days == int(row['days']),
                'Invalid pair year or days')
        require((a, clan) in context_by_key and (b, clan) in context_by_key, 'Unknown pair date')
        scalar(row, 'km')
    last = {}
    cases = []
    exclusions = []
    for (day, clan), target in sorted(context_by_key.items()):
        instant = date.fromisoformat(day)
        require(day == instant.isoformat(), 'Noncanonical daily date')
        require(int(target['codas']) == int(acoustic_by_key[(day, clan)]['n']), 'Date total disagrees')
        require(target['photo_match'] in ('0', '1'), 'Invalid photo match flag')
        exclusion = {'target': day, 'clan': clan}
        if not clan.strip():
            exclusions.append(dict(exclusion, reason='missing clan'))
            continue
        if target['photo_match'] != '1':
            exclusions.append(dict(exclusion, reason='no photo match'))
            continue
        if int(target['photo_n']) < 3:
            exclusions.append(dict(exclusion, reason='fewer than three photo identifications'))
            continue
        if int(target['codas']) < 20:
            exclusions.append(dict(exclusion, reason='fewer than twenty codas'))
            continue
        key = instant.year, clan
        donor = last.get(key)
        last[key] = target
        if donor is None:
            exclusions.append(dict(exclusion, reason='no earlier eligible donor'))
            continue
        elapsed = (instant - date.fromisoformat(donor['date'])).days
        exclusion['donor'] = donor['date']
        if elapsed > 30:
            exclusions.append(dict(exclusion, reason='latest donor more than 30 days earlier'))
            continue
        pair = pairs_by_key.get((str(instant.year), clan, donor['date'], day))
        if pair is None:
            exclusions.append(dict(exclusion, reason='no published donor distance'))
            continue
        controls = (
            math.log1p(elapsed), math.log1p(scalar(pair, 'km')), scalar(target, 'season_day0'),
            math.log1p(int(donor['codas'])), math.log1p(int(target['codas'])),
            math.log1p(int(donor['photo_n'])), math.log1p(int(target['photo_n'])),
            scalar(donor, 'photo_q13_frac', 0, 1), scalar(target, 'photo_q13_frac', 0, 1),
            scalar(target, 'photo_days_prior7', 0, 7),
        )
        target_raw, target_unique = histogram(acoustic_by_key[(day, clan)])
        donor_raw, donor_unique = histogram(acoustic_by_key[(donor['date'], clan)])
        cases.append(Case(day, donor['date'], instant.year, clan, controls,
                          scalar(target, 'ppi_history', 0, 1),
                          hellinger(target_raw, donor_raw), hellinger(target_unique, donor_unique)))
    return cases, exclusions


def solve(matrix, response):
    upper = [list(row) + [value] for row, value in zip(matrix, response)]
    for i in range(len(upper)):
        lead = max(range(i, len(upper)), key=lambda j: abs(upper[j][i]))
        upper[i], upper[lead] = upper[lead], upper[i]
        require(abs(upper[i][i]) > 1e-14, 'Singular regression matrix')
        for j in range(i + 1, len(upper)):
            scale = upper[j][i] / upper[i][i]
            for k in range(i + 1, len(upper[j])):
                upper[j][k] -= scale * upper[i][k]
    beta = [0.0] * len(upper)
    for i in reversed(range(len(upper))):
        residual = upper[i][-1] - math.fsum(upper[i][j] * beta[j]
                                            for j in range(i + 1, len(upper)))
        beta[i] = residual / upper[i][i]
    return beta


def model(training, variant, added):
    counts = Counter(case.year for case in training)
    weights = [1 / counts[case.year] for case in training]
    total = math.fsum(weights)
    clans = sorted({case.clan for case in training})
    names = (*FEATURES, *('clan ' + clan for clan in clans))
    if added:
        names += ('ppi_history',)

    def features(case):
        baseline = (*case.controls, *(float(case.clan == clan) for clan in clans))
        return (*baseline, case.ppi) if added else baseline

    active = []
    for position, column in enumerate(zip(*(features(case) for case in training))):
        if min(column) == max(column):
            continue
        mean = math.fsum(w * x for w, x in zip(weights, column)) / total
        scale = math.sqrt(math.fsum(w * (x - mean) ** 2 for w, x in zip(weights, column)) / total)
        active.append((position, mean, scale))

    def design(case):
        row = features(case)
        return [1.0, *((row[i] - mean) / scale for i, mean, scale in active)]

    rows = [design(case) for case in training]
    values = [getattr(case, variant) for case in training]
    columns = list(zip(*rows))
    matrix = [[math.fsum(w * a * b for w, a, b in zip(weights, c1, c2)) + (i == j and i > 0)
               for j, c2 in enumerate(columns)] for i, c1 in enumerate(columns)]
    rhs = [math.fsum(w * x * y for w, x, y in zip(weights, column, values)) for column in columns]
    beta = solve(matrix, rhs)
    coefficients = {names[i]: value for (i, _, _), value in zip(active, beta[1:])}

    def predict(case):
        return max(0.0, min(1.0, math.fsum(a * b for a, b in zip(design(case), beta))))

    return predict, coefficients


def mean(values):
    values = list(values)
    return math.fsum(values) / len(values)


def evaluate(cases, variant, years=EVAL):
    seasons = {}
    for year in years:
        training = [c for c in cases if c.year < year]
        testing = [c for c in cases if c.year == year]
        if not training or not testing:
            continue
        base, _ = model(training, variant, False)
        added, coefs = model(training, variant, True)
        coefficient = coefs.get('ppi_history')
        counts = Counter(c.year for c in training)
        cases_scored = []
        for case in testing:
            actual, p1, p2 = getattr(case, variant), base(case), added(case)
            cases_scored.append(dict(target=case.target, donor=case.donor, observed=actual,
                                     baseline=p1, added=p2, baseline_error=abs(actual - p1),
                                     added_error=abs(actual - p2), within_year_weight=1 / len(testing)))
        mae_base = mean(row['baseline_error'] for row in cases_scored)
        mae_added = mean(row['added_error'] for row in cases_scored)
        seasons[year] = dict(n=len(testing), recurrence_values=len({c.ppi for c in testing}),
                             clan_seen=sorted({c.clan for c in testing} & {c.clan for c in training}),
                             test_clans=sorted({c.clan for c in testing}),
                             baseline_mae=mae_base, added_mae=mae_added, gain=mae_base - mae_added,
                             coefficient=coefficient, cases=cases_scored,
                             training_years=dict(sorted(counts.items())),
                             training_weights={c.target: 1 / counts[c.year] for c in training})
    return seasons


def verdict(seasons):
    if any(y not in seasons or seasons[y]['n'] < 5 or seasons[y]['recurrence_values'] < 2 for y in PRIMARY):
        return 'coverage finding'
    chosen = [seasons[y] for y in PRIMARY]
    gain = mean(s['gain'] for s in chosen)
    if gain <= 0:
        return 'miss'
    negative = sum(s['coefficient'] is not None and s['coefficient'] < 0 for s in chosen)
    if gain >= 0.005 and all(s['gain'] > 0 for s in chosen) and negative >= 2:
        return 'candidate advantage'
    return 'inconclusive'


def synthetic_checks():
    def case(year, day, ppi, value):
        return Case(f'{year}-01-{day:02d}', f'{year}-01-01', year, 'PO',
                    (0.0,) * len(FEATURES), ppi, value, value)

    test = [case(2001, 2, 0.0, 0.9), case(2001, 3, 1.0, 0.1)]
    training = [case(2000, 2, 0.0, 0.9), case(2000, 3, 1.0, 0.1)]
    original = evaluate(training + test, 'raw', (2001,))[2001]
    require(original['gain'] > 0 and original['coefficient'] < 0, 'Synthetic recurrence should help')
    constant = [case(2000, 2, 0.5, 0.9), case(2000, 3, 0.5, 0.1)]
    unchanged = evaluate(constant + test, 'raw', (2001,))[2001]
    require(unchanged['gain'] == 0 and unchanged['coefficient'] is None, 'Constant recurrence must agree')
    future = [case(2002, 2, 0.0, 0.0), case(2002, 3, 1.0, 1.0)]
    require(original == evaluate(training + test + future, 'raw', (2001,))[2001], 'Later outcome leakage')


def print_results(variant, seasons):
    for year, s in seasons.items():
        beta = s['coefficient']
        beta_text = 'omitted' if beta is None else f'{beta:+.6f}'
        print(f'{variant} {year} n={s["n"]} recurrence_values={s["recurrence_values"]} '
              f'MAE={s["baseline_mae"]:.6f}->{s["added_mae"]:.6f} '
              f'gain={s["gain"]:+.6f} beta={beta_text} '
              f'clans_seen={len(s["clan_seen"])}/{len(s["test_clans"])}')
    if all(year in seasons for year in PRIMARY):
        base, added = (mean(seasons[y][field] for y in PRIMARY) for field in ('baseline_mae', 'added_mae'))
        omissions = [mean(seasons[z]['gain'] for z in PRIMARY if z != y) for y in PRIMARY]
        print(f'{variant} PRIMARY n={sum(seasons[y]["n"] for y in PRIMARY)} '
              f'MAE={base:.6f}->{added:.6f} gain={base - added:+.6f} '
              f'omit_year=[{min(omissions):+.6f},{max(omissions):+.6f}] verdict={verdict(seasons)}')
    else:
        print(f'{variant} PRIMARY verdict={verdict(seasons)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', type=Path, help='write private date-level replay JSON')
    args = parser.parse_args()
    synthetic_checks()
    cases, exclusions = cases_from_tables(*read_inputs())
    counts = dict(sorted(Counter(c.year for c in cases).items()))
    print(f'coverage retained={len(cases)} by_year={counts}; excluded={len(exclusions)}')
    for reason, n in sorted(Counter(row['reason'] for row in exclusions).items()):
        print(f'excluded {n}: {reason}')
    print(f'distinct donor dates={len({case.donor for case in cases})}')
    scores = {variant: evaluate(cases, variant) for variant in ('raw', 'unique')}
    for variant, seasons in scores.items():
        print_results(variant, seasons)
    if args.cases:
        payload = dict(control_fields=FEATURES, cases=[asdict(case) for case in cases], exclusions=exclusions,
                       scores=scores, primary_years=PRIMARY,
                       primary_weight='1 / number of primary test years / number of test dates in year')
        args.cases.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()

import argparse
import csv
from datetime import date
from hashlib import sha256
import io
import json
from math import fsum, isclose, log1p, sqrt
from pathlib import Path
import re
from statistics import mean
import subprocess
import sys


PIN = '39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/galapagos-ocean/'
PRIMARY = (1987, 1989, 1995)


def read(file, digest):
    blob = subprocess.check_output(['git', 'show', PIN + file])
    assert sha256(blob).hexdigest() == digest
    return tuple(csv.DictReader(io.StringIO(blob.decode())))


def recount():
    days = read('context/daily.csv', '012903394c1c295b3ac0057cdbd06cd655aac74b289592f0a533c2d9d0c208b7')
    lengths = {r['date']: r for r in read(
        'data/codas.csv', '503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709')}
    edges = {(r['date_a'], r['date_b']): float(r['km']) for r in read(
        'data/pairs.csv', '73bab2daf8c91be2c163a2bd0af3593bf69ea2812aeb9fc574978cca6d918774')}
    available = []
    exclusions = {}
    for row in days:
        day = row['date']
        if not row['clan'].strip():
            exclusions[day] = 'missing clan'
        elif row['photo_match'] != '1':
            exclusions[day] = 'no photo match'
        elif int(row['photo_n']) < 3:
            exclusions[day] = 'fewer than three photo identifications'
        elif int(row['codas']) < 20:
            exclusions[day] = 'fewer than twenty codas'
        else:
            available.append(row)
    opportunities = []
    for target in available:
        day = target['date']
        earlier = [r for r in available if r['date'][:4] == day[:4] and r['date'] < day
                   and r['clan'] == target['clan']]
        if not earlier:
            exclusions[day] = 'no earlier eligible donor'
            continue
        source = max(earlier, key=lambda r: r['date'])
        donor = source['date']
        age = (date.fromisoformat(day) - date.fromisoformat(donor)).days
        if age > 30:
            exclusions[day] = 'latest donor more than 30 days earlier'
            continue
        if (donor, day) not in edges:
            exclusions[day] = 'no published donor distance'
            continue
        acoustic = []
        for prefix in ('n', 'unique'):
            bins = [prefix + str(n) for n in range(2, 10)] + [prefix + '10plus']
            a = [int(lengths[day][col]) for col in bins]
            b = [int(lengths[donor][col]) for col in bins]
            affinity = fsum(sqrt(x * y) for x, y in zip(a, b)) / sqrt(sum(a) * sum(b))
            acoustic.append(1 - affinity)
        features = [log1p(age), log1p(edges[donor, day]), float(target['season_day0'])]
        for field in ('codas', 'photo_n'):
            features.extend(log1p(int(r[field])) for r in (source, target))
        features.extend(float(r['photo_q13_frac']) for r in (source, target))
        features.append(float(target['photo_days_prior7']))
        opportunities.append(dict(target=day, donor=donor, year=int(day[:4]), clan=target['clan'],
                                  controls=features, ppi=float(target['ppi_history']),
                                  raw=acoustic[0], unique=acoustic[1]))
    return opportunities, exclusions


def dot(row, vector):
    return fsum(a * b for a, b in zip(row, vector))


def cholesky(matrix, rhs):
    size = len(rhs)
    lower = [[0.0] * size for _ in rhs]
    for i in range(size):
        for j in range(i + 1):
            subtotal = fsum(lower[i][k] * lower[j][k] for k in range(j))
            remainder = matrix[i][j] - subtotal
            lower[i][j] = sqrt(remainder) if i == j else remainder / lower[j][j]
    forward = []
    for i in range(size):
        forward.append((rhs[i] - dot(lower[i], forward)) / lower[i][i])
    output = [0.0] * size
    for i in reversed(range(size)):
        output[i] = (forward[i] - fsum(lower[j][i] * output[j] for j in range(i + 1, size))) / lower[i][i]
    return output


def fit(train, test, kind, plus):
    values = [r[kind] for r in train]
    years = {r['year'] for r in train}
    weight = {y: 1 / sum(r['year'] == y for r in train) for y in years}
    weights = [weight[r['year']] for r in train]
    clans = sorted({r['clan'] for r in train})

    def columns(row):
        x = row['controls'] + [float(row['clan'] == clan) for clan in clans]
        return x + [row['ppi']] if plus else x

    z_train = [[] for _ in train]
    z_test = [[] for _ in test]
    recurrence_col = None
    for i, raw in enumerate(zip(*(columns(r) for r in train))):
        if len(set(raw)) == 1:
            continue
        center = dot(raw, weights) / len(years)
        sigma = sqrt(dot(tuple((x - center) ** 2 for x in raw), weights) / len(years))
        if plus and i == len(columns(train[0])) - 1:
            recurrence_col = len(z_train[0])
        for row, x in zip(z_train, raw):
            row.append((x - center) / sigma)
        for row, record in zip(z_test, test):
            row.append((columns(record)[i] - center) / sigma)

    target_mean = dot(values, weights) / len(years)
    root_weights = [sqrt(w) for w in weights]
    weighted_z = [[a * w for a in row] for row, w in zip(z_train, root_weights)]
    gram = [[dot(a, b) + (i == j) for j, b in enumerate(weighted_z)]
            for i, a in enumerate(weighted_z)]
    dual = cholesky(gram, [(y - target_mean) * w for y, w in zip(values, root_weights)])
    slopes = [dot(column, dual) for column in zip(*weighted_z)]
    predictions = [min(1.0, max(0.0, target_mean + dot(row, slopes))) for row in z_test]
    beta = None if recurrence_col is None else slopes[recurrence_col]
    return predictions, beta, {r['target']: weight[r['year']] for r in train}


def compare(cases, exclusions, private):
    output = subprocess.check_output([sys.executable, '-I', '-B', '-X', 'utf8',
                                      str(Path(__file__).with_name('score.py'))], text=True)
    assert f'coverage retained={len(cases)} ' in output
    assert f'excluded={len(exclusions)}' in output
    if private:
        assert exclusions == {r['target']: r['reason'] for r in private['exclusions']}
        saved_cases = {r['target']: r for r in private['cases']}
        assert set(saved_cases) == {r['target'] for r in cases}
        for case in cases:
            saved = saved_cases[case['target']]
            for field in ('target', 'donor', 'year', 'clan', 'controls', 'ppi'):
                assert case[field] == saved[field], (case['target'], field)
            for field in ('raw', 'unique'):
                assert isclose(case[field], saved[field], abs_tol=1e-12), (case['target'], field)

    for kind in ('raw', 'unique'):
        season_losses = {}
        coefficients = {}
        for year in (*PRIMARY, 1999):
            train = [r for r in cases if r['year'] < year]
            test = [r for r in cases if r['year'] == year]
            before, _, weights = fit(train, test, kind, False)
            after, beta, _ = fit(train, test, kind, True)
            mae = [mean(abs(r[kind] - p) for r, p in zip(test, predicted)) for predicted in (before, after)]
            season_losses[year] = mae
            coefficients[year] = beta
            line = re.search(rf'^{kind} {year} n=(\d+) recurrence_values=(\d+) MAE=([.\d]+)->([.\d]+) '
                             r'gain=([.+\-\d]+) beta=([.+\-\d]+)', output, re.MULTILINE)
            assert line, (kind, year)
            assert int(line[1]) == len(test) and int(line[2]) == len({r['ppi'] for r in test})
            for actual, reported in zip((*mae, mae[0] - mae[1], beta), line.groups()[2:]):
                assert abs(actual - float(reported)) < 5.1e-7, (actual, reported)
            if private:
                saved = private['scores'][kind][str(year)]
                assert weights == saved['training_weights']
                cells = {r['target']: r for r in saved['cases']}
                assert len(cells) == len(test)
                for row, base, added in zip(test, before, after):
                    cell = cells[row['target']]
                    assert row['donor'] == cell['donor']
                    assert isclose(base, cell['baseline'], abs_tol=1e-12)
                    assert isclose(added, cell['added'], abs_tol=1e-12)
                    assert isclose(1 / len(test), cell['within_year_weight'], abs_tol=1e-12)

        base, added = (mean(season_losses[y][i] for y in PRIMARY) for i in (0, 1))
        by_year = {y: season_losses[y][0] - season_losses[y][1] for y in PRIMARY}
        gain = base - added
        omissions = [mean(by_year[z] for z in PRIMARY if z != y) for y in PRIMARY]
        meets = gain >= 0.005 and min(by_year.values()) > 0 and sum(coefficients[y] < 0 for y in PRIMARY) >= 2
        verdict = 'candidate advantage' if meets else ('miss' if gain <= 0 else 'inconclusive')
        assert f'{kind} PRIMARY n=27 MAE={base:.6f}->{added:.6f} gain={gain:+.6f} ' \
            f'omit_year=[{min(omissions):+.6f},{max(omissions):+.6f}] verdict={verdict}' in output
        print(f'{kind} independent n=27 MAE={base:.6f}->{added:.6f} verdict={verdict}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', type=Path, help='optionally verify the scorer private evidence')
    args = parser.parse_args()
    cases, exclusions = recount()
    assert len(cases) == 48 and len(exclusions) == 55
    private = json.loads(args.cases.read_text(encoding='utf-8')) if args.cases else None
    compare(cases, exclusions, private)
    print(f'CHECK PASS eligible={len(cases)} excluded={len(exclusions)} private_cases={private is not None}')


if __name__ == '__main__':
    main()

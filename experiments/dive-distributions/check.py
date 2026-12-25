"""Photo labels and pulse profiles. Run with the folder containing both inputs."""
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median

import openpyxl

DIGEST = {
    'output.txt': 'edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774',
    'IPI_dataset.xlsx': '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e',
}
METHODS = ('profile', 'shape', 'median', 'mode')


def features(values, mode):
    x = sorted(values)

    def quantile(percent):
        i, r = divmod((len(x) - 1) * percent, 100)
        return x[i] + (x[i + 1] - x[i]) * Fraction(r, 100)

    q = tuple(quantile(p) for p in (10, 25, 50, 75, 90))
    return {'profile': q, 'shape': tuple(v - q[2] for v in q),
            'median': (q[2],), 'mode': (mode,)}


def load(folder):
    for name, expected in DIGEST.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Unexpected input version: ' + name)
    keys = {}
    for line in (folder / 'output.txt').read_text(encoding='utf8').splitlines()[2:41]:
        sheet, whale, date, file, mode = (s.strip() for s in line.split('|')[1:6])
        if (sheet, file) in keys:
            raise ValueError('Multiple labels for a file')
        keys[sheet, file] = (whale, date, Fraction(mode))

    workbook = openpyxl.load_workbook(folder / 'IPI_dataset.xlsx', read_only=True, data_only=True)
    phases = defaultdict(list)
    matched = 0
    for ws in workbook:
        if ws.title not in {k[0] for k in keys}:
            continue
        for year, kind, _, name, _, x in ws.iter_rows(min_row=2, max_col=6, values_only=True):
            key = ws.title, str(name).strip()
            if year not in (2015, 2016) or not str(kind).startswith('1') or key not in keys:
                continue
            matched += 1
            if isinstance(x, (int, float)) and 2 <= x <= 6:
                phases[key].append(Fraction(str(x)))
    workbook.close()
    rows = [(s, w, d, features(phases[s, f], mode))
            for (s, f), (w, d, mode) in keys.items() if len(phases[s, f]) >= 20]
    print('keys', len(keys), 'matched rows', matched,
          'in range', sum(map(len, phases.values())), 'files under 20', len(keys) - len(rows))
    return rows


def center(vectors):
    return tuple(median(column) for column in zip(*vectors))


def classify(rows):
    by_day = defaultdict(list)
    for sheet, whale, day, vector in rows:
        by_day[sheet, whale, day].append(vector)
    daily = {key: {m: center(v[m] for v in files) for m in METHODS}
             for key, files in by_day.items()}
    groups = defaultdict(list)
    excluded = Counter()
    for sheet, whale, day, target in rows:
        gallery = defaultdict(list)
        for (s, w, d), profile in daily.items():
            if sheet == s and day != d:
                gallery[w].append(profile)
        if whale not in gallery:
            excluded['absent'] += 1
            continue
        if len(gallery) < 2:
            excluded['single'] += 1
            continue
        scores = []
        for m in METHODS:
            distances = {}
            for w, days in gallery.items():
                ref = center(v[m] for v in days)
                distances[w] = mean(abs(a - b) for a, b in zip(target[m], ref))
            best = min(distances.values())
            ties = sum(v == best for v in distances.values())
            scores.append(Fraction(int(distances[whale] == best), ties))
        groups[day].append(scores + [Fraction(1, len(gallery))])
    return groups, excluded


def averages(rows):
    return [mean(col) for col in zip(*rows)]


def show(label, n, days, scores):
    if not scores:
        print(label, n, days, 'unavailable')
        return
    p, _, med, mode, _ = scores
    print(label, n, days, *(f'{float(x):.5f}' for x in scores + [p - med, p - mode]))


def report(label, rows, full=False):
    groups, skipped = classify(rows)
    daily = [averages(groups[d]) for d in sorted(groups)]
    pooled = [v for date in groups.values() for v in date]
    if full:
        print('files', len(rows), 'dates', len({r[2] for r in rows}),
              'excluded in order: missing true name', skipped['absent'],
              'fewer than two remaining names', skipped['single'])
        print('subset files dates', *METHODS, 'uniform profile-minus-median profile-minus-mode')
        for d in sorted({r[2] for r in rows}):
            show(d, len(groups[d]), int(bool(groups[d])), averages(groups[d]))
        show('file-weighted', len(pooled), len(daily), averages(pooled))
    scores = averages(daily)
    show(label, len(pooled), len(daily), scores)
    return len(daily), scores


if __name__ == '__main__':
    rows = load(Path(sys.argv[1]))
    n, scores = report('date-weighted', rows, full=True)
    folds = []
    for sheet in sorted({r[0] for r in rows}):
        _, result = report('omit-' + sheet, [r for r in rows if r[0] != sheet])
        folds.append(result)
    for day in sorted({r[2] for r in rows}):
        report('omit-' + day, [r for r in rows if r[2] != day])
    if n < 8 or not all(folds):
        print('Primary: insufficient coverage')
    else:
        profile, _, med, mode, chance = scores
        gain = profile - max(med, mode)
        passed = (gain >= Fraction(1, 10) and profile > chance
                  and all(r[0] > max(r[2], r[3]) for r in folds))
        print('Primary:', 'pass' if passed else 'fail')

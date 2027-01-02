"""Summarize private output of measure.py. Group by recording date."""
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inputs import roster


def summary(rows):
    dates = sorted({r['day'] for r in rows})
    print('n files dates', len(rows), len({r['name'].split('_')[1] for r in rows}), len(dates))
    if not rows:
        return
    groups = [[r for r in rows if r['day'] == d] for d in dates]
    for field in ('change', 'gain', 'before', 'difference', 'N', 'P'):
        if field not in rows[0]:
            continue
        x = [mean(r[field] for r in g) for g in groups]
        omit = [mean(x[:i]+x[i+1:]) for i in range(len(x))] if len(x)>1 else []
        print(field, '%.5f' % mean(x), 'positive dates', sum(v > 0 for v in x),
              'omit %.5f %.5f' % (min(omit), max(omit)) if omit else 'no omission')


def distance(a, b):
    return abs(a['sep']-b['sep'])/20 + abs(a['drift']-b['drift']) + abs(a['level']-b['level'])/6


def report(rows, detail):
    focal = [r.copy() for r in rows if r['label'] == 'B']
    if not focal:
        print('no focal grades')
        return
    for r in focal:
        r['difference'] = r['gain']-r['before']
    for label in 'NP':
        controls = [r for r in rows if r['label'] == label]
        print(label, 'available', len(controls))
        if controls:
            matched = [min(controls, key=lambda q: (distance(r, q), q['name'])) for r in focal]
            for r, q in zip(focal, matched):
                r[label] = r['gain']-q['gain']
            print('used cases dates mean distance', len({q['name'] for q in matched}),
                  len({q['day'] for q in matched}),
                  '%.3f' % mean(distance(r, q) for r, q in zip(focal, matched)))
    summary(focal)
    if detail:
        # Post-plan diagnostic. Would a fixed one-degree adjustment help?
        for field in ('change', 'gain'):
            print('MAE', field)
            for step in (0, 1):
                days = sorted({r['day'] for r in focal})
                errors = [mean(abs(r[field]-step) for r in focal if r['day'] == d)
                          for d in days]
                print('step', step, '%.5f' % mean(errors))
        print('positive cases', sum(r['gain'] > 0 for r in focal))
        for day in sorted({r['day'] for r in focal}):
            g = [r for r in focal if r['day'] == day]
            print(day, len(g), *(f'{mean(r[k] for r in g):.5f}' for k in ('change','gain','before')))
        for fn in (min, max):
            r = fn(focal, key=lambda r: r['gain'])
            print(r['name'], 'gain %.5f' % r['gain'], 'angles',
                  *(f'{a:.3f}' for a in r['angles']), 'counts', *r['counts'])
        print('low coincidence, original controls')
        summary([r for r in focal if r['fraction'] < .5])


with Path(sys.argv[1]).open(encoding='utf-8-sig') as f:
    data = sorted(json.loads(line) for line in f)
expected = {(r['buzz'], r['reader_one'], k) for r in roster()
            if r['lasts_s'] and r['db_over_noise'] for k in (20, 40)}
assert len(data) == len(expected) and {tuple(x[:3]) for x in data} == expected
with (HERE.parents[0]/'turn-to-hunter'/'minutes.csv').open() as f:
    previous = [r for r in csv.DictReader(f) if r['what'] == 'buzz']
for site in ('J', 'S'):
    for threshold in (20, 40):
        panel = [x for x in data if x[2] == threshold and x[0].startswith('AEON') == (site == 'J')]
        print(site, threshold)
        rows = [x[-1] for x in panel if x[-1]]
        for label in 'BNP':
            counts = Counter(x[3] for x in panel if x[1] == label)
            print(label, sum(counts.values()), sorted(counts.items()))
        keys = {(r['recorder'],r['recording']) for r in previous}
        names = {r['buzz'] for r in previous}
        print('focal overlap at file and mark',
              sum(tuple(r['name'].split('_')[:2]) in keys for r in rows if r['label']=='B'),
              sum(r['name'] in names for r in rows if r['label']=='B'))
        report(rows, threshold == 20)

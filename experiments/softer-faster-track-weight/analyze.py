"""T-4436 sensitivity analysis from half minutes. Standard library only."""
import csv
import gzip
import hashlib
import math
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from statistics import fmean
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLES = HERE.parent / 'whale-minutes'
PLAN = 'bc9bfa0adec3bda306e1acc8384a40d7207e322dec299eaf4144b30398f26cff'


def require(ok, message):
    if not ok:
        raise SystemExit('INCONCLUSIVE: ' + message)


def verify():
    plan = (HERE / 'plan.md').read_bytes()
    require(hashlib.sha256(plan).hexdigest() == PLAN, 'plan changed')
    entries = re.findall(r'^([0-9a-f]{64})  (.+)$', plan.decode(), re.M)
    require(len(entries) == 49, 'manifest')
    for digest, name in entries:
        require(hashlib.sha256(as_published(ROOT / name, digest).read_bytes()).hexdigest() == digest, name)


def rows(path):
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def unique(path, key):
    index = {}
    for r in rows(path):
        k = key(r)
        require(k not in index, f'duplicate {k}')
        index[k] = r
    return index


def cohort():
    blocks = defaultdict(dict)
    for r in rows(HERE.parent / 'softer-when-faster/blocks.csv.gz'):
        k = r['recorder'], r['recording'], int(r['whale'])
        h = int(r['half'])
        require(h not in blocks[k], 'duplicate half')
        blocks[k][h] = r
    require((len(blocks), sum(map(len, blocks.values()))) == (2271, 22978), 'input size')
    days = unique(TABLES / 'days.csv', lambda r: (r['recorder'], r['day']))
    kept, meta, losses = {}, {}, Counter()
    for rec in sorted({k[0] for k in blocks} - {'2022'}):
        files = unique(TABLES / 'recordings' / (rec+'.csv.gz'), lambda r: r['recording'])
        whales = unique(TABLES / 'whales' / (rec+'.csv.gz'), lambda r: (r['recording'], int(r['whale'])))
        for k, data in blocks.items():
            if k[0] != rec:
                continue
            _, stamp, who = k
            require(stamp in files and (stamp, who) in whales, 'missing track')
            f, w = files[stamp], whales[stamp, who]
            if (days.get((rec, stamp[:8]), {}).get('kind') == 'other'
                    or float(f['fit']) < 70 or not 0.5 <= float(w['uneven']) < 10
                    or int(w['steady']) < 60
                    or (float(w['interval']) >= 1.4 and float(w['low']) >= 0.9)):
                losses['quality'] += 1
                continue
            if abs(float(w['height'])) > 10:
                losses['angle'] += 1
                continue
            good = []
            for h, r in data.items():
                if not r['gap']:
                    losses['missing'] += 1
                elif 0.5 <= int(r['clicks']) * float(r['gap']) / 30 <= 1.1:
                    good.append((h, float(r['gap']), float(r['level'])))
                else:
                    losses['coverage'] += 1
            if len(good) < 5:
                losses['short'] += 1
                losses['remnants'] += len(good)
                continue
            kept[k] = sorted(good)
            meta[k] = float(w['loud']), int(f['whales']), float(f['noise'])
    trial = [v for k, v in blocks.items() if k[0] == '2022']
    print('raw tracks halves 2271 22978 | trial', len(trial), sum(map(len, trial)))
    print('excluded tracks quality angle short', losses['quality'], losses['angle'], losses['short'])
    print('after angle missing coverage remnants', losses['missing'], losses['coverage'], losses['remnants'])
    return kept, meta


class Fit(NamedTuple):
    n: int
    xx: float
    xy: float

    @property
    def slope(self):
        return self.xy / self.xx


def fit(data):
    times, gaps, levels = zip(*data)
    center = fmean(times)
    t = [v-center for v in times]
    tt = math.fsum(v*v for v in t)

    def residuals(values):
        mean = fmean(values)
        b = math.fsum(u*(v-mean) for u, v in zip(t, values)) / tt
        return [v-mean-b*u for u, v in zip(t, values)]

    x = residuals(list(map(math.log2, gaps)))
    y = residuals(levels)
    result = Fit(len(t), math.fsum(v*v for v in x), math.fsum(a*b for a, b in zip(x, y)))
    require(result.xx > 0 and math.isfinite(result.slope), 'undefined slope')
    return result


def week(k):
    year, number, _ = date.fromisoformat(k[1][:8]).isocalendar()
    return f'{k[0][:2]}{year}{number:02}'


def day(k):
    return k[1][:8]


def groups(data, by):
    out = defaultdict(dict)
    for k, v in data.items():
        out[by(k)][k] = v
    return out


def indices(size):
    state = 207833532711051698738587646355624148094
    while True:
        state = (47026247687942121848144207491837523525 * state +
                 194290289479364712180083596243593368443) % 2**128
        mixed = (state >> 64) ^ (state % 2**64)
        rotation = state >> 122
        value = ((mixed >> rotation) | (mixed << (64-rotation))) % 2**64
        for word in (value % 2**32, value >> 32):
            product = word * size
            if product % 2**32 >= 2**32 % size:
                yield product >> 32


def totals(data, by, replay):
    a = [math.fsum(f.xy for f in data.values()), math.fsum(f.xx for f in data.values())]
    if not replay:
        date_key = day if by == day else lambda k: k[0][:2]+day(k)
        for unit in (lambda k: k, lambda k: k[:2], date_key):
            cells = groups(data, unit)
            a.extend((math.fsum(fmean(t.slope for t in cell.values()) for cell in cells.values()), len(cells)))
    return a


def estimates(sums):
    scores = [a/b for a, b in zip(sums[::2], sums[1::2])]
    if len(scores) > 1:
        scores.append(scores[0]-scores[1])
    return scores


def bootstrap(data, by, replay=False):
    cells = groups(data, by)
    matrix = [totals(cells[k], by, replay) for k in sorted(cells)]
    counts = list(map(math.fsum, zip(*matrix)))
    stream = indices(len(matrix))
    samples = []
    for _ in range(10000):
        draw = [matrix[next(stream)] for _ in matrix]
        samples.append(estimates(list(map(sum, zip(*draw)))))
    result = []
    for point, column in zip(estimates(counts), zip(*samples)):
        s = sorted(column)
        result.append((point, .025*s[249]+.975*s[250], .975*s[9749]+.025*s[9750]))
    return result, list(map(int, counts[3::2]))


def two(data):
    return (math.fsum(f.xy for f in data.values()) / math.fsum(f.xx for f in data.values()),
            fmean(f.slope for f in data.values()))


def show(label, data):
    p, e = two(data)
    print(f'{label} {len(data)} {sum(f.n for f in data.values())} {p:+.6f} {e:+.6f}')


def tag(k):
    return '/'.join(map(str, k)) if isinstance(k, tuple) else k


def influence(data, raw):
    order = sorted(data, key=lambda k: (data[k].xx, k))
    weight = math.fsum(f.xx for f in data.values())
    print('quartile xx% | tracks halves pooled equal')
    for i in range(4):
        part = {k: data[k] for j, k in enumerate(order) if 4*j//len(order) == i}
        show(f'Q{i+1} {100*math.fsum(f.xx for f in part.values())/weight:.4f}', part)
    show('without-Q4', {k: data[k] for j, k in enumerate(order) if 4*j//len(order) < 3})
    print('track halves xx share% slope')
    slopes = sorted(data, key=lambda k: data[k].slope)
    for k in order[:-4:-1]+[slopes[0], slopes[-1]]:
        f = data[k]
        print(f'{tag(k)} {f.n} {f.xx:.6f} {100*f.xx/weight:.5f} {f.slope:+.6f}')
    halves = [(gap, k, h) for k, seq in raw.items() for h, gap, _ in seq]
    gap, first, h = min(halves)
    print(f'fastest {tag(first)} half={h} gap={gap:.4f}')
    print('omission unit count | pooled min max | equal min max')
    for name, unit in [('track', lambda k: k), ('file', lambda k: k[:2]), ('day', day),
                       ('recorder', lambda k: k[0]), ('week', week)]:
        cells = groups(data, unit)
        runs = {key: two({k: v for k, v in data.items() if k not in cell}) for key, cell in cells.items()}
        limits = []
        for j in (0, 1):
            a = sorted((v[j], tag(k)) for k, v in runs.items())
            limits.extend(f'{n:+.6f}@{label}' for n, label in (a[0], a[-1]))
        print(name, len(cells), *limits)
        if name != 'week':
            show('fastest-'+name, {k: v for k, v in data.items() if unit(k) != unit(first)})

    def trim(label, drop):
        out = {}
        for k, seq in raw.items():
            left = [r for r in seq if (k, r[0]) not in drop]
            if len(left) >= 5:
                out[k] = fit(left)
        show(label, out)

    print('cut tracks halves pooled equal')
    trim('fastest-half', {(first, h)})
    show('six-plus', {k: v for k, v in data.items() if v.n >= 6})
    for sign, side in [(1, 'fast'), (-1, 'slow')]:
        ranked = sorted(halves, key=lambda r: (sign*r[0], *r[1:]))
        one = {}
        for _, k, h in ranked:
            one.setdefault(k, h)
        trim(side+'-one-each', set(one.items()))
        tail = ranked[:len(ranked)//20]
        trim(f'{side}-5%({tail[-1][0]:.4f})', {(k, h) for _, k, h in tail})


def faults(data, meta):
    print('fault scope (tracks on listed deployments)')
    for r in rows(as_published(ROOT / 'tools/known-faults.csv',
                               'ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049')):
        sources = set(r['sources'].split())
        if sources & {'SADEON', 'S-AEON'}:
            names = {s.split('/')[-1] for s in r['recordings'].split()}
            count = 0
            for rec, _, _ in data:
                source = 'S-AEON' if rec in {'2023', '2024', 'AE22023-705'} else 'SADEON'
                count += int(source in sources and ('all' in names or rec in names))
            print(r['id'], count)
    cuts = {
        'dead-window': lambda k: (k[0] == 'WIL2020-371' and '20210109' <= day(k) <= '20210721')
                            or (k[0] == 'VAC2019-510' and '20191026' <= day(k) <= '20200714'),
        'lift': lambda k: day(k) >= {'VAC2018-510': '20190711', 'VAC2019-510': '20200630'}.get(k[0], '9'),
        'overlap': lambda k: k[0] == 'BLE2019-705' and '20191028' <= day(k) <= '20191116',
        'Blake': lambda k: k[0].startswith('BL'),
        'hum-recorder': lambda k: k[0] == 'BLE2018-384',
        'loud20': lambda k: meta[k][0] < 20,
        'alone': lambda k: meta[k][1] != 1,
    }
    window = [k for k in data if cuts['dead-window'](k)]
    print('dead-window files above -40', len({k[:2] for k in window if meta[k][2] > -40}))
    print('screen tracks halves pooled equal')
    for name, omit in cuts.items():
        show(name, {k: v for k, v in data.items() if not omit(k)})


def main():
    verify()
    raw, meta = cohort()
    data = {k: fit(seq) for k, seq in raw.items()}
    positive = sum(f.xy > 0 for f in data.values())
    check = (len(data), sum(f.n for f in data.values()), len({k[0] for k in data}),
             len({k[0][:2] for k in data}), len(groups(data, week)),
             sum(k[0][:2] == 'BL' for k in data), round(100*positive/len(data)))
    replay = bootstrap(data, week, replay=True)[0][0]
    require(check == (1183, 9810, 18, 9, 170, 662, 55)
            and tuple(round(v, 2) for v in replay) == (1.54, .98, 2.18), f'replay {check} {replay}')
    print('replay PASS tracks halves recorders places weeks Blake percent-positive', *check, 'positive', positive)
    print('UTC date range', min(map(day, data)), max(map(day, data)))
    for by in (week, day):
        results, counts = bootstrap(data, by)
        print(by.__name__, len(groups(data, by)), 'tracks files days', *counts)
        for label, (p, lo, hi) in zip(('pooled', 'equal', 'file', 'day', 'paired'), results):
            print(f'{label} {p:+.6f} [{lo:+.6f}, {hi:+.6f}]')
        if by == week:
            p, lo, _ = results[1]
            print('robustness', 'PASS' if p >= .77 and lo > 0 else 'FAIL')
    influence(data, raw)
    faults(data, meta)


if __name__ == '__main__':
    main()

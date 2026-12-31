"""Independent join of T-2930's published decisions. No import of the scorer."""
import csv
import hashlib
from collections import defaultdict
from datetime import datetime
from math import log
from pathlib import Path
from random import Random
from statistics import fmean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PARENT = ROOT / 'forward-pace'
EPS = 1e-10


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def clock(row):
    return datetime.strptime(row['recording'].split('.')[1], '%Y%m%dT%H%M%SZ')


def bound(pairs):
    # (day, stricter, current half-gap, later half-gap, later mean minus H mean)
    residuals = [(center + sign*(later - .7*g), -sign*g)
                 for _, _, g, later, center in pairs for sign in (-1, 1)]
    slope = 100*fmean(d if r > 0 else -d if r < 0 else -abs(d) for r, d in residuals)
    bends = {0., .7} | {r/d for r, d in residuals if d and 0 <= r/d <= .7}
    gains = {}
    for t in sorted(bends):
        direct = 100*fmean(abs(r) - abs(r-t*d) for r, d in residuals)
        gain = 100*fmean(max(abs(c), abs(y-.7*g)) - max(abs(c), abs(y-(.7-t)*g))
                         for _, _, g, y, c in pairs)
        assert abs(gain-direct) < EPS
        gains[t] = gain
    best = max(gains.values())
    first = min(t for t, gain in gains.items() if gain >= best-EPS)
    if abs(slope) > EPS:
        assert (slope > 0) == (best > EPS)
    print(len(pairs), len(bends), f'{slope:+.6f} {first:.8f} {best:+.8f}')


def check_interval(result, checked, losses):
    # Independently index weeks by ISO year and week. Resample totals and sizes.
    def week(day):
        return datetime.fromisoformat(day).isocalendar()[:2]

    groups = {week(r['date']): [] for r in result}
    for (day, *_), (h, g, *_) in zip(checked, losses):
        groups[week(day)].append(h-g)
    blocks = [(sum(groups[w]), len(groups[w])) for w in sorted(groups)]
    rng = Random(2930)
    samples = []
    for _ in range(10000):
        total = n = 0
        for _ in blocks:
            value, count = blocks[int(rng.random()*len(blocks))]
            total += value
            n += count
        if n:
            samples.append(total/n)
    samples.sort()

    def percentile(p):
        x = p*(len(samples)-1)
        j = int(x)
        return samples[j] + (x-j)*(samples[j+1]-samples[j])

    print('95% week interval', f'{percentile(.025):+.6f}', f'{percentile(.975):+.6f}',
          'empty', 10000-len(samples))


def run():
    for line in (PARENT / 'tables.sha256').read_text().splitlines():
        digest, path = line.split()
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    source = PARENT / 'results/decisions.csv'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == (
        'b43425d8971b7b00a9b4dbf9cabcd61c86e6f4f02c942ffb5c5637fbcd6c11f1')
    issued = {(r['deployment'], int(r['B'])): r for r in rows(source)}
    result = rows(HERE / 'pairs.csv')
    published = {(r['deployment'], int(r['B'])): r for r in result}
    assert len(issued) == 386 and len(published) == len(result)
    split, checked, losses = defaultdict(list), [], []
    tables = {p: dict(enumerate(rows(ROOT / 'aeon' / (p+'pace.csv')), 2))
              for p in ('sides-', '', 'last-', 'inner-')}
    for (name, b), r in issued.items():
        a = int(r['A'])
        partner = issued.get((name, a))
        if not partner or int(partner['A']) != b:
            if r['target']:
                split['nonreciprocal'].append(float(r['gain']))
            continue
        if b > a:
            continue
        out = published.pop((name, b))
        assert out['date'] == r['date'] == partner['date'] and int(out['A']) == a
        for label, direction in [('B', r), ('A', partner)]:
            assert out[label+'_next'] == direction['target']
            assert out[label+'_status'] == direction['status']
        prefix = {'2022': 'sides-', '2023': '', '2024': 'last-',
                  'georges2023': 'sides-'}.get(name, 'inner-')
        table = tables[prefix]
        targets = [int(x['target']) for x in (r, partner) if x['target']]
        state = ['neither', 'one', 'apart'][len(targets)]
        if len(targets) == 2:
            y, z = targets
            if table[y]['recording'] == table[z]['recording']:
                state = 'joint'
        assert state == out['outcome']
        split[state].extend(float(x['gain']) for x in (r, partner) if x['target'])
        if state != 'joint':
            continue
        again = (issued.get((name, y), {}).get('A') == str(z)
                 and issued.get((name, z), {}).get('A') == str(y))
        assert again == bool(int(out['reciprocal_again']))
        file = table[b]
        assert file['recording'] == table[a]['recording']
        c = fmean(log(float(w['pace'])) for w in table.values()
                  if w['station_day'][:-8] == file['station_day'][:-8]
                  and 600 < (clock(file)-clock(w)).total_seconds() < 648000)
        pb, pa, py, pz = [float(table[k]['pace']) for k in (b, a, y, z)]
        m, g = log(pb*pa)/2, log(pb/pa)/2
        later, gap = log(py*pz)/2, log(py/pz)/2
        base, moved = [abs(later - (c + u*(m-c))) for u in (.7, .9)]
        e = [abs(gap - v*g) for v in (.7, .5, 0, -.5)]
        values = [100*max(x, h) for x in (base, moved) for h in e[:2]]
        assert int(out['masked']) == (base >= max(e[:2]))
        product = (pb-pa)*(py-pz)
        assert out['order'] == ('kept' if product > 0 else 'flipped' if product < 0 else 'tie')
        for k, value in zip('H G M Q gap70 gap50 gap0 swap'.split(), values + [100*x for x in e]):
            assert abs(value-float(out[k])) < 1e-9
        assert abs(values[0]-values[3]-fmean(split[state][-2:])) < 1e-8
        checked.append((r['date'], again, g, gap, later-.7*m-.3*c))
        losses.append(values)
    assert not published and sum(map(len, split.values())) == 165
    print('Verified reciprocal pairs', len(result), 'joint', len(checked))
    print('H G M Q', *(f'{fmean(v):.6f}' for v in zip(*losses)))
    check_interval(result, checked, losses)
    print('Parent H minus Q by direction: count sum mean')
    for label, vals in sorted(split.items()):
        if vals:
            print(label, len(vals), f'{sum(vals):+.6f} {fmean(vals):+.6f}')
    print('Bound: pairs candidates slope earliest_t greatest_gain')
    print('all', end=' ')
    bound(checked)
    print('stricter', end=' ')
    bound([x for x in checked if x[1]])
    for day in sorted({x[0] for x in checked}):
        print('omit', day, end=' ')
        bound([x for x in checked if x[0] != day])


if __name__ == '__main__':
    run()

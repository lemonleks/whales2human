"""Independent check using ordered blocks, pair differences and additive contributions."""
from collections import Counter
from csv import reader
from dataclasses import dataclass
from datetime import datetime
from gzip import open as gzopen
from hashlib import file_digest
from itertools import combinations, groupby, islice
from math import fsum, isfinite, log
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from statistics import quantiles
from struct import unpack

base = Path(__file__).resolve().parents[2]
folder = base / 'experiments' / 'whale-minutes'


def check(test, reason):
    if not test:
        raise SystemExit(f'INCONCLUSIVE: {reason}')


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def manifest():
    plan = Path(__file__).with_name('plan.md')
    check(digest(plan) == 'bc9bfa0adec3bda306e1acc8384a40d7207e322dec299eaf4144b30398f26cff', 'plan')
    records = plan.read_text().split('```text\n')[1].split('```')[0].splitlines()
    check(len(records) == 49, 'input count')
    for record in records:
        expected, filename = record.split()
        check(digest(as_published(base / filename, expected)) == expected, filename)


def table(path):
    with (gzopen if path.name.endswith('.gz') else open)(path, 'rt') as stream:
        csv = reader(stream)
        next(csv)
        yield from csv


@dataclass
class Track:
    name: str
    blocks: list
    volume: float
    alone: bool
    noise: float

    def __post_init__(self):
        self.file = self.name.rsplit('/', 1)[0]
        self.recorder, stamp = self.file.split('/')
        self.day = stamp[:8]
        place = self.recorder[:2]
        self.week = place + datetime.strptime(self.day, '%Y%m%d').strftime('%G%V')
        self.local = place + self.day
        self.n = len(self.blocks)
        # Pair differences remove the intercept. Project out time by a Schur complement.
        tt = tx = ty = xx = xy = 0.
        for (g, i, a), (h, j, b) in combinations(self.blocks, 2):
            t, x, y = i-j, log(g/h, 2), a-b
            tt += t*t
            tx += t*x
            ty += t*y
            xx += x*x
            xy += x*y
        self.weight = (xx-tx*tx/tt)/self.n
        self.cross = (xy-tx*ty/tt)/self.n
        check(self.weight > 0 and isfinite(self.cross / self.weight), self.name)
        self.value = self.cross / self.weight


def load():
    other = {(r[0], r[1]) for r in table(folder/'days.csv') if r[-1] == 'other'}
    raw = table(base/'experiments/softer-when-faster/blocks.csv.gz')
    total = rows = trial = discarded = angle = short = missing = sparse = leftover = bad = 0
    out = []
    previous = None
    for rec, chunk in groupby(raw, lambda row: row[0]):
        if rec != '2022':
            library = {}
            for stamp, _, _, fit, count, noise, *_ in table(folder/'recordings'/(rec+'.csv.gz')):
                check(stamp not in library, 'file key')
                library[stamp] = (float(fit or 0), count, noise)
            animal = {}
            for r in table(folder/'whales'/(rec+'.csv.gz')):
                identity = (r[0], int(r[1]))
                check(identity not in animal, 'track key')
                animal[identity] = r
        for (stamp, num), seq in groupby(chunk, lambda row: (row[1], int(row[2]))):
            key = (rec, stamp, num)
            check(previous is None or key > previous, 'track order')
            previous = key
            halves = list(seq)
            total += 1
            rows += len(halves)
            indices = [int(h[3]) for h in halves]
            check(indices == sorted(set(indices)), 'half order')
            if rec == '2022':
                trial += 1
                discarded += len(halves)
                continue
            check((stamp, num) in animal and stamp in library, 'join')
            fit, count, noise = library[stamp]
            row = animal[stamp, num]
            interval, steady, uneven, loud, low = map(float, row[8:13])
            if not (fit >= 70 and (rec, stamp[:8]) not in other and 0.5 <= uneven < 10
                    and steady >= 60 and (interval < 1.4 or low < .9)):
                bad += 1
                continue
            if not -10 <= float(row[6]) <= 10:
                angle += 1
                continue
            usable = []
            for _, _, _, index, clicks, gap, level, *_ in halves:
                if gap == '':
                    missing += 1
                elif 15 <= float(gap)*int(clicks) <= 33:
                    usable.append((float(gap), int(index), float(level)))
                else:
                    sparse += 1
            if len(usable) >= 5:
                out.append(Track(f'{rec}/{stamp}/{num}', usable, loud, int(count) == 1, float(noise)))
            else:
                short += 1
                leftover += len(usable)
    check((total, rows) == (2271, 22978), 'inventory')
    print('raw tracks halves', total, rows, '| trial', trial, discarded)
    print('excluded tracks quality angle short', bad, angle, short)
    print('after angle missing coverage remnants', missing, sparse, leftover)
    return out


def sample_stream(m):
    # Read a circular 64-bit window, then consume the low and high words.
    x = 207833532711051698738587646355624148094
    limit = 1 << 32
    threshold = limit - (limit//m)*m
    while True:
        x = (x*47026247687942121848144207491837523525 +
             194290289479364712180083596243593368443) & ((1 << 128)-1)
        high, low = unpack('>QQ', x.to_bytes(16, 'big'))
        shift = 64 - (high >> 58)
        bits = f'{high ^ low:064b}' * 2
        pair = int(bits[shift:shift+64], 2)
        for w in unpack('<II', pair.to_bytes(8, 'little')):
            index, remainder = divmod(m*w, limit)
            if remainder >= threshold:
                yield index


def contributions(items, unit, full):
    names = sorted({getattr(t, unit) for t in items})
    length = 8 if full else 2
    cells = {k: [0.]*length for k in names}
    date_field = 'local' if unit == 'week' else 'day'
    files = Counter(t.file for t in items)
    dates = Counter(getattr(t, date_field) for t in items)
    for t in items:
        v = cells[getattr(t, unit)]
        v[0] += t.weight
        v[1] += t.cross
        if full:
            v[2] += 1
            v[3] += t.value
            for p, n in [(4, files[t.file]), (6, dates[getattr(t, date_field)])]:
                v[p] += 1/n
                v[p+1] += t.value/n
    return list(cells.values()), (len(items), len(files), len(dates))


def simulate(items, unit, full=True):
    vectors, inventory = contributions(items, unit, full)
    size = len(vectors)
    stream = sample_stream(size)

    def calculate(sample):
        sums = [sum(column) for column in zip(*sample)]
        rates = [sums[j+1]/sums[j] for j in range(0, len(sums), 2)]
        if full:
            rates += [rates[0]-rates[1]]
        return rates

    points = calculate(vectors)
    distribution = [[] for _ in points]
    for _ in range(10000):
        scores = calculate(map(vectors.__getitem__, islice(stream, size)))
        for col, score in zip(distribution, scores):
            col.append(score)
    intervals = []
    for point, sample in zip(points, distribution):
        ends = quantiles(sample, n=40, method='inclusive')
        intervals.append((point, ends[0], ends[-1]))
    if full:
        print(unit, size, 'tracks files days', *inventory)
        for label, triple in zip('pooled equal file day paired'.split(), intervals):
            print('%s %+.6f [%+.6f, %+.6f]' % (label, *triple))
    return intervals


def gate(items):
    summary = (len(items), sum(t.n for t in items), len({t.recorder for t in items}),
               len({t.week[:2] for t in items}), len({t.week for t in items}),
               sum(t.week.startswith('BL') for t in items))
    positive = sum(t.value > 0 for t in items)
    check(summary == (1183, 9810, 18, 9, 170, 662) and f'{positive/len(items):.0%}' == '55%', 'coverage')
    result = simulate(items, 'week', False)[0]
    check('%.2f %.2f %.2f' % result == '1.54 0.98 2.18', 'published estimate')
    print('replay PASS tracks halves recorders places weeks Blake percent-positive', *summary, 55, 'positive', positive)
    stamps = sorted(t.day for t in items)
    print('UTC date range', stamps[0], stamps[-1])


def subtotal(items):
    return fsum(t.weight for t in items), fsum(t.cross for t in items), fsum(t.value for t in items)


def line(name, items):
    w, x, s = subtotal(items)
    print('%s %d %d %+.6f %+.6f' % (name, len(items), sum(t.n for t in items), x/w, s/len(items)))


def quarters(items):
    ordered = sorted(items, key=lambda t: t.weight)
    whole = subtotal(items)[0]
    stops = [(j*len(items)+3)//4 for j in range(5)]
    print('quartile xx% | tracks halves pooled equal')
    for i in range(1, 5):
        bunch = ordered[stops[i-1]:stops[i]]
        line('Q%d %.4f' % (i, 100*subtotal(bunch)[0]/whole), bunch)
    line('without-Q4', ordered[:stops[3]])
    print('track halves xx share% slope')
    for t in [ordered[-1], ordered[-2], ordered[-3], min(items, key=lambda u: u.value),
              max(items, key=lambda u: u.value)]:
        print('%s %d %.6f %.5f %+.6f' % (t.name, t.n, t.weight, 100*t.weight/whole, t.value))


def leave_out(items, first):
    print('omission unit count | pooled min max | equal min max')
    w, x, s = subtotal(items)
    for attr in ('name', 'file', 'day', 'recorder', 'week'):
        label = 'track' if attr == 'name' else attr
        def key(t):
            return getattr(t, attr)
        common, average = [], []
        for name, values in groupby(sorted(items, key=key), key):
            gone = list(values)
            a, b, c = subtotal(gone)
            common.append(((x-b)/(w-a), name))
            average.append(((s-c)/(len(items)-len(gone)), name))
        bounds = min(common), max(common), min(average), max(average)
        print(label, len(common), *['%+.6f@%s' % b for b in bounds])
        if attr != 'week':
            line('fastest-'+label, [t for t in items if key(t) != key(first)])


def tails(items):
    # Original table is ordered by recorder, stamp, integer track and half.
    flat = [(g, j, h) for j, t in enumerate(items) for g, h, _ in t.blocks]
    gap, j, h = min(flat)
    print('fastest %s half=%d gap=%.4f' % (items[j].name, h, gap))
    leave_out(items, items[j])
    print('cut tracks halves pooled equal')

    def refit(label, excluded):
        selected = []
        for idx, t in enumerate(items):
            keep = [row for row in t.blocks if (idx, row[1]) not in excluded]
            if len(keep) > 4:
                selected.append(Track(t.name, keep, t.volume, t.alone, t.noise))
        line(label, selected)

    refit('fastest-half', {(j, h)})
    line('six-plus', [t for t in items if t.n > 5])
    for side, extreme in [('fast', min), ('slow', max)]:
        remove = {(i, extreme(t.blocks, key=lambda r: r[0])[1]) for i, t in enumerate(items)}
        refit(side+'-one-each', remove)
        cut = sorted(flat, key=lambda r: r[0], reverse=side == 'slow')[:int(.05*len(flat))]
        refit('%s-5%%(%.4f)' % (side, cut[-1][0]), {(i, h) for _, i, h in cut})


def screens(items):
    print('fault scope (tracks on listed deployments)')
    counts = Counter(t.recorder for t in items)
    for name, source, scope, *_ in table(as_published(base/'tools/known-faults.csv',
                                                  'ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049')):
        origins = source.split()
        if 'SADEON' not in origins and 'S-AEON' not in origins:
            continue
        if scope == 'all':
            affected = [r for r in counts if ('S-AEON' if r.startswith(('20', 'AE')) else 'SADEON') in origins]
        else:
            affected = scope.replace('S-AEON/', '').split()
        print(name, sum(counts[r] for r in affected))
    windows = {'WIL2020-371': range(20210109, 20210722), 'VAC2019-510': range(20191026, 20200715)}
    inside = [t for t in items if int(t.day) in windows.get(t.recorder, ())]
    print('dead-window files above -40', len({t.file for t in inside if t.noise > -40}))
    print('screen tracks halves pooled equal')
    line('dead-window', [t for t in items if t not in inside])
    line('lift', [t for t in items if not (t.recorder == 'VAC2018-510' and int(t.day) >= 20190711
                                           or t.recorder == 'VAC2019-510' and int(t.day) >= 20200630)])
    line('overlap', [t for t in items if t.recorder != 'BLE2019-705' or not 20191028 <= int(t.day) <= 20191116])
    line('Blake', [t for t in items if not t.recorder.startswith('BLE')])
    line('hum-recorder', [t for t in items if t.recorder != 'BLE2018-384'])
    line('loud20', [t for t in items if t.volume >= 20])
    line('alone', [t for t in items if t.alone])


if __name__ == '__main__':
    manifest()
    sample = load()
    gate(sample)
    point, lower, upper = simulate(sample, 'week')[1]
    print('robustness', 'FAIL' if lower <= 0 or point < 0.77 else 'PASS')
    simulate(sample, 'day')
    quarters(sample)
    tails(sample)
    screens(sample)

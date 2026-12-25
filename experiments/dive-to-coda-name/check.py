"""Cross-context ID check. Pass photo-names/output.txt, S19A, deployments.csv."""
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median, mean
import sys

HASHES = (
    'edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774',
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
)


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def day(text):
    d, m, y = text.replace('מרץ', '03').replace('מאי', '05').split('-')
    return date(int(y), int(m), int(d))


def load():
    photo, data, deployment = map(Path, sys.argv[1:])
    for path, expected in zip((photo, data, deployment), HASHES):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Wrong version of ' + path.name)
    dives = []
    for line in photo.read_text(encoding='utf8').splitlines()[2:41]:
        sheet, idn, stamp, _, mode = (x.strip() for x in line.split('|')[1:6])
        dives.append((sheet, int(idn), date.fromisoformat(stamp), D(mode)))
    rows = read(data)
    bounds = {r['tag']: (D(r['on_whale_s']) + 60, D(r['off_whale_s']) - 60)
              for r in read(deployment)}
    ids = defaultdict(set)
    labels = defaultdict(set)
    aliases = defaultdict(set)
    for row in rows:
        if (row['Whale'] == '1') != (row['Focal'] == '1.0'):
            raise ValueError('Inconsistent wearer flags')
        who = int(row['IDN'])
        if (who > 0) != (row['Whale'] == '1'):
            raise ValueError('Unexpected IDN presence')
        if who > 0:
            ids[row['Tag']].add(who)
            labels[who].add(row['Name'])
            aliases[row['Name']].add(who)
    if any(len(x) != 1 for m in (ids, labels, aliases) for x in m.values()):
        raise ValueError('Inconsistent IDN, description or tag')
    print('Wearer flag and IDN checks passed on', len(rows), 'rows')
    return dives, rows, bounds


def references(rows, bounds, drop=None):
    counts = Counter(r['codaNUM2018'].strip() for r in rows)
    rejected = Counter()
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        tag, stamp = row['Tag'], day(row['Date'])
        key = f'sw{stamp.year % 100:02d}_{tag[2:]}'
        start = D(row['TsTo'])
        number = row['codaNUM2018'].strip()
        n = int(row['nClicks'])
        if tag == drop:
            rejected['omitted tag'] += 1
        elif tag in ('sw133b', 'sw091a', 'sw078c') or row['Name'] == 'UNID':
            rejected['tag or UNID'] += 1
        elif row['Focal'] != '1.0' or row['Whale'] != '1' or int(row['IDN']) in (0, 9999):
            rejected['wearer or IDN'] += 1
        elif not bounds[key][0] <= start <= start + D(row['Duration']) <= bounds[key][1]:
            rejected['attachment'] += 1
        elif not number or counts[number] != 1:
            rejected['coda number'] += 1
        elif n not in range(3, 42):
            rejected['length'] += 1
        else:
            gaps = [D(row[f'ICI{j}']) for j in range(1, n)]
            if not all(x.is_finite() and x > 0 for x in gaps):
                rejected['gaps'] += 1
                continue
            groups[stamp, n].append((i, tag, gaps))

    # Mark all duplicate candidates first. Never prune within a search.
    shared = set()
    for batch in groups.values():
        for (i, a, x), (j, b, y) in combinations(batch, 2):
            if a != b and all(abs(p - q) <= D('.002') for p, q in zip(x, y)):
                shared.update((i, j))
    pulses = defaultdict(list)
    for (stamp, _), batch in groups.items():
        for i, tag, _ in batch:
            if i in shared:
                rejected['cross-tag'] += 1
                continue
            v = [D(rows[i][f'IPI{j}']) for j in (1, 2, 3)]
            if not all(x.is_finite() and 1 <= x <= 7 for x in v):
                rejected['pulse'] += 1
                continue
            pulses[tag, stamp, int(rows[i]['IDN'])].append(median(v))
    result = []
    for (tag, stamp, who), v in sorted(pulses.items()):
        if len(v) >= 5:
            result.append((tag, stamp, who, median(v)))
        else:
            rejected['under five'] += len(v)
    if len({r[0] for r in result}) != len(result):
        raise ValueError('Ambiguous tag date or ID')
    stages = ('omitted tag', 'tag or UNID', 'wearer or IDN', 'attachment',
              'coda number', 'length', 'gaps', 'cross-tag', 'pulse', 'under five')
    print('excluded in order', {k: rejected[k] for k in stages})
    print('retained codas', len(rows) - sum(rejected.values()), 'tags', len(result),
          'dates', len({r[1] for r in result}), 'IDs', len({r[2] for r in result}))
    print('tag counts', ' '.join(f'{t}={len(v)}' for (t, _, _), v in sorted(pulses.items())))
    return result


def accept(dist):
    first, second = sorted(dist.values())[:2]
    if first <= D('.050') and second >= D('.100'):
        return min(dist, key=dist.get)
    return None


def score(dives, tags, earlier=False, oracle=False):
    known = []
    calls = Counter()
    coverage = Counter()
    for sheet, who, stamp, mode in dives:
        sheet_ids = {r[1] for r in dives if r[0] == sheet}
        pool = defaultdict(list)
        for _, d, name, pulse in tags:
            if d == stamp or (earlier and d > stamp) or (oracle and name not in sheet_ids):
                continue
            pool[name].append(pulse)
        dist = {n: abs(median(v) - mode) for n, v in pool.items()}
        if len(dist) < 2:
            calls['under two'] += 1
            coverage[stamp, 'skip'] += 1
            continue
        call = accept(dist)
        if who not in dist:
            calls['absent refuse' if call is None else 'absent wrong'] += 1
            coverage[stamp, 'absent'] += 1
            continue
        best = min(dist.values())
        credit = Fraction(int(dist[who] == best), sum(x == best for x in dist.values()))
        known.append((stamp, who, credit, Fraction(1, len(dist))))
        calls['refuse' if call is None else 'right' if call == who else 'wrong'] += 1
        masked = {name: v for name, v in dist.items() if name != who}
        if len(masked) < 2:
            calls['masked under two'] += 1
        else:
            calls['masked refuse' if accept(masked) is None else 'masked wrong'] += 1
    return known, calls, coverage


def averages(rows):
    dates = sorted({v[0] for v in rows})
    if not dates:
        return 0, None, None
    def equal(i):
        return mean(mean(v[i] for v in rows if v[0] == d) for d in dates)
    return len(dates), equal(2), equal(3)


def pair(a, b):
    return '-' if a is None else f'{float(a):.5f} {float(b):.5f}'


def report(label, dives, tags, **opts):
    known, calls, coverage = score(dives, tags, **opts)
    dates, hit, guess = averages(known)
    ids = sorted({r[1] for r in known})
    print(label, 'known files', len(known), 'days', dates, 'IDs', len(ids),
          'date-weighted nearest and chance', pair(hit, guess))
    print('nearest credit total', sum(r[2] for r in known), 'of', len(known))
    print('known right wrong refused', calls['right'], calls['wrong'], calls['refuse'],
          'absent wrong refused', calls['absent wrong'], calls['absent refuse'],
          'under two', calls['under two'], 'masked wrong refused under two',
          calls['masked wrong'], calls['masked refuse'], calls['masked under two'])
    print('date known absent skipped nearest chance')
    for d in sorted({v[2] for v in dives}):
        sample = [v for v in known if v[0] == d]
        print(d, len(sample), coverage[d, 'absent'], coverage[d, 'skip'], pair(*averages(sample)[1:]))
    print('omit-test-ID known days nearest chance')
    gains = []
    for who in ids:
        other = [v for v in known if v[1] != who]
        days, a, b = averages(other)
        gains.append(days and a > b)
        print(who, len(other), days, pair(a, b))
    if label == 'primary':
        enough = len(known) >= 10 and dates >= 5 and len(ids) >= 3
        ok = (enough and hit >= Fraction(3, 5) and all(gains)
              and 2 * calls['right'] >= len(known)
              and not (calls['wrong'] or calls['absent wrong'] or calls['masked wrong']))
        print('Primary:', 'insufficient' if not enough else 'pass' if ok else 'fail')


if __name__ == '__main__':
    dives, rows, bounds = load()
    tags = references(rows, bounds)
    report('primary', dives, tags)
    report('sheet oracle', dives, tags, oracle=True)
    report('earlier only', dives, tags, earlier=True)
    report('omit sw106a', dives, references(rows, bounds, drop='sw106a'))

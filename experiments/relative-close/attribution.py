"""Retrospective T02 screens on fixed held-block predictions; no refitting.

python3 -IB experiments/relative-close/attribution.py S19A.csv SCORES.tsv
Links are overlapping views of DSWP recordings (S19A), not independent trials.
Rhythm helps align clocks; Focal is annotation credit, not caller identification.
"""

import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parents[2]
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
REPAIRS = 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'
SHARED = '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2'
HEADER = 'block tag prev line D A W y b0 b'.split()
PANEL = {
    'sw106a': ('106', '2014-04-16'), 'sw114b': ('114', '2014-04-24'),
    'sw119a': ('119', '2014-04-29'), 'sw061b': ('061', '2015-03-02'),
    'sw078a': ('078', '2015-03-19'), 'sw085a': ('085', '2015-03-26'),
    'sw090a': ('090', '2015-03-31'), 'sw091a': ('090', '2015-04-01'),
    'sw097a': ('097', '2015-04-07'), 'sw100b': ('097', '2015-04-10'),
    'sw103a': ('103', '2016-04-12'), 'sw115b': ('115', '2016-04-24'),
    'sw133a': ('133', '2016-05-12'), 'sw134a': ('133', '2016-05-13'),
}


def pinned(path, digest):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'SHA-256 mismatch: {path.name}')
        f.seek(0)
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8', newline=''))


def screens():
    faults = {52, 129, 3608}
    faults.update(int(r['line']) for r in pinned(ROOT / 'experiments/s19a-rows/rows.csv', REPAIRS))
    for r in pinned(ROOT / 'tools/shared-clicks.csv', SHARED):
        if r['table'] == 'S19A':
            faults.update((int(r['line']), int(r['other_line'])))
    links = defaultdict(list)
    for r in pinned(ROOT / 'tools/coda-pairs.csv', PAIRS):
        if r['table'] == 'S19A' and r['part'] == '0':
            a, b = int(r['line']), int(r['other_line'])
            links[a].append(b)
            links[b].append(a)
    return faults, links


def stream(row):
    return row['Tag'], row['REC'], row['Bout'], int(row['Whale'])


def ratio(row):
    gaps = [Fraction(row[k]) for k in ('ICI1', 'ICI2', 'ICI3', 'ICI4')]
    if min(gaps) >= Fraction(15, 1000) and sum(gaps) <= 2:
        return gaps[3] / gaps[2]
    return None


def direction(prev, now):
    a, b = ratio(prev), ratio(now)
    if a is None or b is None:
        return None
    return (a > b) - (a < b)


def report(name, rows):
    if not rows:
        print(name, 0, 0, 'NA NA NA')
        return
    blocks = defaultdict(list)
    for block, baseline, relative in rows:
        blocks[block].append((baseline, relative))
    b, rel = (fmean(fmean(pair[i] for pair in group) for group in blocks.values())
              for i in (0, 1))
    print(name, len(rows), len(blocks), f'{b:.9f} {rel:.9f} {b-rel:+.9f}')


def main(source, scores):
    faults, links = screens()
    with scores.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        if reader.fieldnames != HEADER:
            raise ValueError('unexpected scores header')
        cases = list(reader)
    needed = {int(r[k]) for r in cases for k in ('prev', 'line')}
    needed |= {j for i in needed for j in links.get(i, ())}
    calls = {i: r for i, r in enumerate(pinned(source, S19A), 2) if i in needed}
    losses = {k: [] for k in ('fault-free', 'five-same-guy_coda_type', 'dual',
                              'dual-valid', 'dual-agree', 'dual-disagree', 'dual-invalid')}
    by_tag = defaultdict(Counter)
    excluded = Counter()
    seen = set()
    print('S19A line pairs in matched order: selected / linked, D selected / linked; flags do not exclude')
    for r in cases:
        i, j = int(r['prev']), int(r['line'])
        p, q = calls[i], calls[j]
        block, date = PANEL[r['tag']]
        d = direction(p, q)
        if (j in seen or r['block'] != block or p['Tag'] != r['tag'] or stream(p) != stream(q)
                or p['Focal'] != '0.0' or q['Focal'] != '0.0' or d != Fraction(r['D'])):
            raise ValueError(f'inconsistent score or source D at S19A {i},{j}')
        seen.add(j)
        y, b = float(r['y']), float(r['b'])
        loss = block, (y - b)**2, (y - b * (1 + 0.1 * d))**2
        if i not in faults and j not in faults:
            losses['fault-free'].append(loss)
        if p['nClicks'] == q['nClicks'] == '5' and p['guy_coda_type'] == q['guy_coda_type']:
            losses['five-same-guy_coda_type'].append(loss)

        # Uniqueness precedes the credit check. Neither earlier screen applies here.
        if len(links[i]) != 1 or len(links[j]) != 1:
            excluded['multiple' if max(len(links[i]), len(links[j])) > 1 else 'missing'] += 1
            continue
        a, c = links[i][0], links[j][0]
        x, z = calls[a], calls[c]
        if x['Tag'] != z['Tag'] or x['Tag'] == p['Tag']:
            excluded['different-partner-tags'] += 1
            continue
        if x['Focal'] != '1.0' or z['Focal'] != '1.0':
            excluded['incompatible-credit'] += 1
            continue
        losses['dual'].append(loss)
        key = date, p['Tag'], x['Tag']
        counts = by_tag[key]
        counts['linked'] += 1
        flags = []
        start, end = Decimal(x['TsTo']), Decimal(z['TsTo'])
        if start >= end:
            flags.append('reversed' if start > end else 'same-onset')
        if stream(x) != stream(z):
            flags.append('different-stream')
        other = direction(x, z)
        if other is None:
            flags.append('invalid')
            losses['dual-invalid'].append(loss)
        else:
            counts['valid'] += 1
            losses['dual-valid'].append(loss)
            if d == other:
                counts['agree'] += 1
                losses['dual-agree'].append(loss)
            else:
                flags.append('disagree')
                losses['dual-disagree'].append(loss)
            if d == 0:
                flags.append('tie-selected')
            if other == 0:
                flags.append('tie-linked')
            if d == other == 0:
                flags.append('tie-both')
        if flags:
            counts.update(flags)
            print(*key, f'{i},{j}/{a},{c}', f'{d}/{other}', *flags)

    print('screen cases blocks MSE_b MSE_relative gain_m2')
    for name, rows in losses.items():
        report(name, rows)
    print('Dual exclusions (first reason, nonpartial links):', dict(excluded))
    print('Agreement = equal D including zero; tie counts overlap and refer to valid comparisons.')
    fields = ('linked valid agree disagree invalid tie-selected tie-linked tie-both '
              'reversed same-onset different-stream').split()
    print('date selected linked-tag', *fields)
    for key, counts in sorted(by_tag.items()):
        print(*key, *(counts[k] for k in fields))
    print('Overlapping recordings; Focal credits and rhythm-assisted links do not establish identity or receipt.')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: attribution.py S19A.csv SCORES.tsv')
    main(Path(sys.argv[1]), Path(sys.argv[2]))

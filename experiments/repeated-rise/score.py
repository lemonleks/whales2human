"""Stress-test a repeat-specific adjustment to the published T-5480 forecasts."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / 'experiments/rise-clock'
PIN = 'ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808'
RULES = 'RHALG'
D = F(1, 5)


class Tick(NamedTuple):
    tag: str
    t: int
    side: int
    low: int
    prior: int
    p: F
    now: int
    lag: int

    @property
    def day(self):
        return self.tag[:-1]

    def selected(self):
        return dict(R=self.now >= 2, H=False, A=self.now >= 1,
                    L=self.lag >= 2, G=True)

    def forecast(self, rule):
        return self.p * (1 - D * self.selected()[rule])


def verify(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f'Wrong version of {path.name}')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as src:
        yield from csv.DictReader(src)


def inputs(path):
    verify(PARENT / 'results.txt', PIN)
    pins = {}
    for name in ('inputs', 'repo'):
        for line in (PARENT / (name + '.sha256')).read_text().splitlines():
            digest, key = line.split()
            pins[key] = digest
    verify(path, pins['S19A/dswp-2014-2016-retagged-maor-2025.csv'])

    def checked(key):
        verify(ROOT / key, pins[key])
        return read(ROOT / key)

    bad = {int(r['line']) for r in checked('experiments/s19a-rows/rows.csv')}
    shared = {int(r[k]) for f in ('shared-clicks', 'coda-pairs')
              for r in checked(f'tools/{f}.csv') if r['table'] == 'S19A'
              for k in ('line', 'other_line')}
    marks = defaultdict(list)
    for i, r in enumerate(read(path), 2):
        if (r['Focal'] and float(r['Focal']) == 0 and
                float(r['nClicks']) >= 3 and i not in bad):
            marks[r['Tag']].append((float(r['TsTo']) + float(r['Duration']), i in shared))
    return marks


def count(ends, t):
    return sum(t - 10 < e <= t for e in ends)


def schedule(marks, shift=0, clean=False):
    result = []
    for line in (PARENT / 'results.txt').read_text().splitlines():
        if not line.startswith('case sw'):
            continue
        _, tag, tick, flag, side, low, prior, p, *_ = line.split()
        t = 10 * int(tick)
        ends = [e + shift for e, shared in marks['sw' + tag[5:]] if not (clean and shared)]
        now = count(ends, t)
        if not shift and not clean and bool(now) != int(flag):
            raise ValueError(f'Presence mismatch at {tag} {t}')
        result.append(Tick(tag, t, int(side), int(low), int(prior), F(p), now, count(ends, t-60)))
    assert len(result) == len({(r.tag, r.t) for r in result}) == 194
    return sorted(result)


def thin(rows):
    last = {}
    for r in rows:
        if r.tag not in last or r.t - last[r.tag] >= 30:
            yield r
            last[r.tag] = r.t


def coefficients(rows):
    n = Counter(r.tag for r in rows)
    tags = Counter(tag[:-1] for tag in n)
    base = F(0)
    a, b = Counter(), Counter()
    for r in rows:
        w = F(1, len(tags) * tags[r.day] * n[r.tag])
        error = r.p - (r.side == 1)
        base += w * error**2
        for k, selected in r.selected().items():
            if selected:
                a[k] += w * 2 * r.p * error
                b[k] += w * r.p**2
    return base, a, b


def interval(conditions):
    """Intersect strict u > d*v with (0,1]."""
    lo, hi = F(0), F(1)
    closed = True
    for u, v in conditions:
        if v > 0 and u / v <= hi:
            hi, closed = u / v, False
        elif v < 0:
            lo = max(lo, u / v)
        elif v == 0 and u <= 0:
            return 'empty'
    if lo >= hi:
        return 'empty'
    return f'({float(lo):.8f},{float(hi):.8f}' + (']' if closed else ')')


def report(name, rows):
    base, a, b = coefficients(rows)
    losses = {k: base - D * (a[k] - D*b[k]) for k in RULES}
    cond = [(a['R']-a[k], b['R']-b[k]) for k in RULES[1:]]
    rep = [r for r in rows if r.now >= 2]
    one = [r for r in rows if r.now == 1]
    print(name, len(rows), len(one), len(rep), sum(r.side == 1 for r in rep),
          sum(r.prior for r in rep), sum(r.lag >= 2 for r in rows),
          *(f'{float(x):.8f}' for x in losses.values()), interval(cond))
    if name == 'all':
        for k in RULES:
            print('gain', k, f'a={float(a[k]):.10f}', f'b={float(b[k]):.10f}',
                  'hits', sum(r.side == 1 and r.forecast(k) >= F(1, 2) for r in rows),
                  'false', sum(r.side != 1 and r.forecast(k) >= F(1, 2) for r in rows))
        print('repeat/single dates', len({r.day for r in rep}), len({r.day for r in one}))
        for k, c in zip(RULES[1:], cond):
            print('beats', k, interval([c]))
    return cond


def main(path):
    marks = inputs(path)
    rows = schedule(marks)
    print('sample ticks single repeat up_in_R nominal_prior_in_R lag R H A L G winning_d')
    joint = report('all', rows)
    for day in sorted({r.day for r in rows}):
        report(day, [r for r in rows if r.day == day])
        joint.extend(report('omit-' + day, [r for r in rows if r.day != day]))
    for name, subset in [('thin', list(thin(rows))), ('low', [r for r in rows if r.low]),
                         ('early', schedule(marks, -1)), ('late', schedule(marks, 1)),
                         ('clean', schedule(marks, clean=True))]:
        joint.extend(report(name, subset))
    print('joint', interval(joint))
    print('changed tag seconds side history repeat')
    for r in rows:
        if r.selected()['R']:
            print('change', r.tag, r.t, r.side, f'{float(r.p):.7f}', f'{float(r.forecast("R")):.8f}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))

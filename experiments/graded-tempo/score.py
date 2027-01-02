"""Date-held threshold and optimistic loss bound, in metres."""
from collections import defaultdict
import csv
from dataclasses import dataclass, replace
from fractions import Fraction as Q
import hashlib
from itertools import accumulate
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / 'experiments/paired-bend/result.txt'
SHARED = ROOT / 'tools/shared-clicks.csv'
DATES = {'sw106': '2014-04-16', 'sw114': '2014-04-24', 'sw100': '2015-04-10'}


@dataclass(frozen=True)
class Case:
    day: str
    line: int
    tag: str
    side: int
    x: Q
    travel: Q
    toward: Q
    recent: Q
    tempo: Q


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Wrong version of {path.name}')


def panels(path):
    verify(path, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    verify(RESULT, 'ca9cb7ecece1fe875459d6e734bff4cf0e2210d2770500158108c910f50cedaf')
    verify(SHARED, '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2')
    with path.open(encoding='utf-8-sig', newline='') as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    with SHARED.open() as f:
        shared = {int(r[key]) for r in csv.DictReader(f) if r['table'] == 'S19A'
                  for key in ('line', 'other_line')}
    cases = []
    for s in RESULT.read_text().splitlines():
        if s.startswith('spaced removed'):
            excluded = set(map(int, s.split('[')[1].split(']')[0].split(',')))
        if not s.startswith('case '):
            continue
        _, day, line, shape, side, *loss = s.split()
        row = source[int(line)]
        tag = row['Tag']
        assert Q(row['Focal']) == 1 and DATES[tag[:-1]] == day
        n = int(Q(row['nClicks']))
        x = 1 - Q(row[f'ICI{n-1}']) / Q(row['ICI1'])
        assert (x > 0) - (x < 0) == int(shape) and abs(int(side)) == 1
        travel, tempo, reverse, toward, away, recent = map(Q, loss)
        assert (tempo, reverse) == ((toward, away) if x > 0 else (away, toward))
        assert abs(toward - travel) <= 1
        cases.append(Case(day, int(line), tag, int(side), x, travel, toward, recent, tempo))
    assert len(cases) == len({c.line for c in cases}) == 57
    yield 'full', cases
    for name, omit in [('spaced', excluded), ('unshared', shared)]:
        print(name, 'removed', *sorted(c.line for c in cases if c.line in omit))
        yield name, [c for c in cases if c.line not in omit]


def group(cases, key=lambda c: c.day):
    groups = defaultdict(list)
    for c in cases:
        groups[key(c)].append(c)
    return groups


def rotate(cases):
    lookup = {}
    for block in group(cases, lambda c: (c.day, c.tag, c.side)).values():
        for i, c in enumerate(block):
            lookup[c.line] = block[i - len(block)//2].x
    return [replace(c, x=lookup[c.line]) for c in cases]


def fit(train):
    days = group(train).values()

    def risk(k):
        return mean(mean(c.toward if c.x >= k else c.travel for c in day) for day in days)

    # x is strictly below 1. A threshold of 1 implements never.
    best = min({Q(1)} | {c.x for c in train if c.x > 0}, key=lambda k: (risk(k), -k))
    return best, risk(-float('inf')) < risk(1)


def decisions(cases):
    rules = {d: fit([c for c in cases if c.day != d]) for d in group(cases)}
    return rules, {c.line for c in cases if c.x >= rules[c.day][0]}


def bound(cases):
    """Smallest possible loss envelope on a common ordered grid."""
    dates = group(cases)
    weights = {day: Q(1, len(rows)*len(dates)) for day, rows in dates.items()}
    knots = {Q(0), Q(1)}
    for c in cases:
        knots.update((c.travel, 1 - c.toward, (1 + c.travel - c.toward)/2))
    grid = sorted(k for k in knots if 0 <= k <= 1)
    base = sum(weights[c.day]*c.travel for c in cases if c.x <= 0)
    dp = [base]*len(grid)
    for _, block in sorted(group([c for c in cases if c.x > 0], lambda c: c.x).items()):
        dp = [prev + sum(weights[c.day]*max(0, c.travel-h, c.toward+h-1)
                         for c in block)
              for h, prev in zip(grid, accumulate(dp, min))]
    return min(dp)


def fmt(values):
    return ' '.join(f'{float(v):.9f}' for v in values)


def report(name, cases):
    assert len(group(cases)) >= 2
    rules, selected = decisions(cases)
    shifted = rotate(cases)
    other, decoy = decisions(shifted)
    print(name, 'N', len(cases), 'rotated x changes', sum(a.x != b.x for a,b in zip(cases, shifted)))
    print('line step rotated-step gate-minus-travel gate-minus-recent (m)')
    scores = {}
    for d, rows in group(cases).items():
        losses = []
        for c in rows:
            gate = c.toward if c.line in selected else c.travel
            rot = c.toward if c.line in decoy else c.travel
            constant = c.toward if rules[d][1] else c.travel
            losses.append((gate, c.travel, c.recent, c.toward, c.tempo, constant, rot))
            print(c.line, int(c.line in selected), int(c.line in decoy),
                  fmt([gate-c.travel, gate-c.recent]))
        scores[d] = list(map(mean, zip(*losses)))
        print('held', d, len(rows), 'steps', sum(c.line in selected for c in rows),
              'constant toward', int(rules[d][1]), 'cutoffs (1=never)',
              fmt((rules[d][0], other[d][0])))
    print('gate travel recent toward tempo trained-constant rotated')
    for d, s in scores.items():
        print(d, fmt(s))
    summary = list(map(mean, zip(*scores.values())))
    print(name, 'mean', fmt(summary))
    if name == 'full':
        for skip in scores:
            print('omit', skip, fmt(map(mean, zip(*(s for d,s in scores.items() if d != skip)))))
    lower = bound(cases)
    print(name, 'optimistic minimum, excess over recent', fmt([lower, lower-summary[2]]))
    return summary, lower, selected


if __name__ == '__main__':
    for name, cases in panels(Path(sys.argv[1])):
        report(name, cases)

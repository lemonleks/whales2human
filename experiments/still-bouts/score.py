"""Forecast a 30 s vertical change on a tag, conditional on a still history."""
import csv
import hashlib
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import s06


@dataclass(frozen=True)
class Mark:
    line: int
    start: float
    t: float
    role: int


@dataclass(frozen=True)
class Case:
    day: str
    tag: str
    mark: Mark
    depth: float
    trend: float
    y: float
    clear: bool
    before: bool

    @property
    def residual(self):
        return self.y - self.trend

    @property
    def gain(self):
        return gain(self.residual)


def gain(residual):
    return abs(residual) - abs(residual - 2)


def table(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def sources(folder):
    pins = (ROOT / 'experiments/still-listener-coda/plan.md').read_text()
    entries = re.findall(r'`((?:S06/)?[^\s`]+\.(?:csv|mat))` \| `([a-f0-9]{64})`', pins)
    if len(entries) != 23:
        raise ValueError('parent input table changed')
    paths = {}
    for name, digest in entries:
        file = folder / ('S19A' if name.endswith('.csv') else '') / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError('wrong version ' + name)
        tag = s06.tag_of(file)
        paths['sw' + tag[5:] if tag else 'codas'] = file
    return paths


def spaced(rows):
    last = -math.inf
    for m in rows:
        if m.t - last >= 60:
            yield m
            last = m.t


class Track:
    def __init__(self, path, deployment):
        data = s06.loadmat(path, variable_names=['p', 'fs'], repair=('faults', 'end'))
        self.z = data['p'].astype(float).ravel()
        self.fs = f = float(data['fs'].item())
        self.tag = tag = s06.tag_of(path)
        self.on = float(deployment['on_whale_s'])
        self.off = float(deployment['off_whale_s'])
        self.bad = [(round(a*f)-round(f), round(b*f)+round(f))
                    for a, b in s06.FAULTS.get(tag, [])]

    def at(self, t):
        return float(self.z[math.floor(t * self.fs)])

    def covered(self, a, b):
        i, j = math.floor(a*self.fs), math.floor(b*self.fs)
        if not (self.on <= a <= b < self.off and 0 <= i <= j < len(self.z)):
            return False
        if self.tag == 'sw15_091a' and a <= 6432 <= b:
            return False
        if self.tag == 'sw15_078c' and b >= 16346:
            return False
        if any(lo <= j and hi >= i for lo, hi in self.bad):
            return False
        return bool(np.isfinite(self.z[i:j+1]).all())

    def history(self, t):
        if not self.covered(t-30, t):
            return 'coverage'
        values = [self.at(t-30), self.at(t)]
        values.extend(self.at(u) for u in range(math.ceil(t-30), math.floor(t)+1))
        if min(values) < 10 or max(values) > 400:
            return 'band'
        return 'moving' if max(values) - min(values) > 2 else 'still'

    def parent(self, t):
        end = s06.END.get(self.tag, len(self.z)/self.fs)
        if t < 30 or t+30 > end:
            return 'coverage'
        a = math.ceil(t-30-1e-12)
        b, c = math.floor(t+1e-12), math.floor(t+30+1e-12)
        if math.floor(c*self.fs) >= len(self.z):
            return 'coverage'
        past = [self.at(u) for u in range(a, b+1)]
        both = past + [self.at(t)] + [self.at(u) for u in range(b+1, c+1)]
        if not all(map(math.isfinite, both)):
            return 'coverage'
        if min(both) < 10 or max(both) > 400:
            return 'band'
        return 'moving' if max(past)-min(past) > 2 else 'still'


def select(track, day, tag, marks, flagged, counts):
    marks.sort(key=lambda m: (m.t, m.line))
    pool = [m for m in marks if m.role == 0 and not (tag == 'sw106a' and m.t > 30625)]
    for m in spaced(sorted(pool, key=lambda x: (x.start, x.t, x.line))):
        counts['parent_' + track.parent(m.t)] += 1
    eligible = [[], []]
    for m in marks:
        reason = track.history(m.t)
        counts[f'{m.role}_{reason}'] += 1
        if reason == 'still':
            eligible[m.role].append(m)

    early = list(spaced(m for m in marks if m.role == 0))
    counts['first_slots'] += len(early)
    counts['first_covered'] += sum(m in eligible[0] and track.covered(m.t, m.t+30)
                                   for m in early)
    slots = [list(spaced(group)) for group in eligible]
    pooled = len(list(spaced(sorted(eligible[0]+eligible[1], key=lambda m: m.t))))
    cap = min(len(slots[0]), len(slots[1]), pooled//2)
    cases = []
    for role, group in enumerate(slots):
        counts[f'{role}_spacing'] += len(eligible[role]) - len(group)
        for m in group:
            t = m.t
            if not track.covered(t, t+30):
                counts[f'{role}_lost'] += 1
                continue
            z = track.at(t)
            cases.append(Case(day, tag, m, z, z-track.at(t-30), track.at(t+30)-z,
                              m.line not in flagged, track.history(m.start) == 'still'))
    print('tag', day, tag, len(marks), *map(len, slots), pooled, cap,
          *(sum(c.mark.role == r for c in cases) for r in (0, 1)))
    return cases, cap


def pair(cases):
    used = defaultdict(list)

    def free(c):
        return all(abs(c.mark.t-t) >= 60 for t in used[c.tag])

    for a in cases:  # chronological within each tag and role
        if a.mark.role or not free(a):
            continue
        choices = [b for b in cases if b.tag == a.tag and b.mark.role == 1
                   and abs(a.mark.t-b.mark.t) >= 60 and abs(a.depth-b.depth) <= 20 and free(b)]
        if choices:
            b = min(choices, key=lambda x: (abs(a.trend-x.trend), abs(a.depth-x.depth),
                                             abs(a.mark.t-x.mark.t), x.mark.line))
            used[a.tag].extend([a.mark.t, b.mark.t])
            yield a, b


def days(items, value):
    by = defaultdict(lambda: defaultdict(list))
    for x in items:
        c = x if isinstance(x, Case) else x[0]
        by[c.day][c.tag].append(value(x))
    return {d: mean(mean(v) for v in group.values()) for d, group in sorted(by.items())}


def summary(label, items, measure):
    daily = days(items, measure)
    if not daily:
        print(label, 'empty')
        return
    z = np.array(list(daily.values()), dtype=float)
    sims = np.random.default_rng(0).choice(z, (4000, len(z))).mean(axis=1)
    lo, hi = np.percentile(sims, [2.5, 97.5])
    values = [measure(x) for x in items]
    w, l = sum(v > 0 for v in values), sum(v < 0 for v in values)
    print(label, 'n days win tie loss mean low high', len(items), len(z), w, len(items)-w-l, l,
          f'{z.mean():.9f} {lo:.9f} {hi:.9f}')
    for day, v in daily.items():
        others = [x for d, x in daily.items() if d != day]
        print(day, f'{v:.9f}', 'omit', f'{mean(others):.9f}' if others else 'NA')


def report(label, cases):
    for role in (0, 1):
        block = [c for c in cases if c.mark.role == role]
        name = f'{label}-{role}'
        summary(name+'-trend', block, lambda c: c.gain)
        summary(name+'-hold', block, lambda c: gain(c.y))
        if block:
            measures = [lambda c: abs(c.residual), lambda c: abs(c.residual-2),
                        lambda c: float(c.residual > 0), lambda c: c.y, lambda c: c.trend]
            print(name, 'MAE shifted positive_share change trend',
                  *(f'{mean(days(block, fn).values()):.9f}' for fn in measures))
    pairs = list(pair(cases))
    print(label, 'pairs', *(f'{a.mark.line}/{b.mark.line}' for a, b in pairs))
    summary(label+'-contrast', pairs, lambda p: p[0].gain-p[1].gain)
    summary(label+'-residual-diff', pairs, lambda p: p[0].residual-p[1].residual)


def main(folder, omit=frozenset()):
    paths = sources(folder)
    deployments = {r['tag']: r for r in table(ROOT/'experiments/behaviour-labels/deployments.csv')}
    flagged = {int(r[k]) for name in ('shared-clicks', 'coda-pairs')
               for r in table(ROOT/'tools'/(name+'.csv')) if r['table'] == 'S19A'
               for k in ('line', 'other_line')}
    marks, counts = defaultdict(list), Counter()
    for i, row in enumerate(table(paths.pop('codas')), 2):
        counts['records'] += 1
        tag = row['Tag']
        if i in omit or tag not in paths or not row['Focal'] or float(row['nClicks']) < 3:
            counts['not_used'] += 1
            continue
        start = float(row['TsTo'])
        role = float(row['Focal'])
        if role not in (0, 1):
            raise ValueError(i)
        marks[tag].append(Mark(i, start, start+float(row['Duration']), int(role)))
    cases, cap = [], 0
    print('tag date view marks slots0 slots1 pooled pair_cap covered0 covered1')
    for tag, path in sorted(paths.items()):
        full = s06.tag_of(path)
        day = datetime.strptime(full[2:4]+full[5:8], '%y%j').date().isoformat()
        found, bound = select(Track(path, deployments[full]), day, tag, marks[tag], flagged, counts)
        cases.extend(found)
        cap += bound
    print('upper_bound', cap)
    print('counts', *[f'{k}={counts[k]}' for k in sorted(counts)])
    print('case tag line role clear still_at_start trend change baseline_loss shifted_loss')
    for c in cases:
        print('case', c.tag, c.mark.line, c.mark.role, int(c.clear), int(c.before),
              *(f'{x:.9f}' for x in (c.trend, c.y, abs(c.residual), abs(c.residual-2))))
    report('all', cases)
    report('unflagged', [c for c in cases if c.clear])
    report('prestart', [c for c in cases if c.before])


if __name__ == '__main__':
    main(Path(sys.argv[1]))

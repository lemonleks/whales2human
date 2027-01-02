"""Independent reconstruction of T-2357 from pinned tables."""

import csv
import io
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']


PINS = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv': '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv': 'c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0',
}
SEC = 10**40
MS = SEC//1000


def read(path, key):
    raw = as_published(path, PINS[key]).read_bytes()
    if key.endswith('.csv'):
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError(f'Check version of {key}')
    return csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))


def ticks(s):
    v = Q(s)*SEC
    assert v.denominator == 1
    return v.numerator


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    w: bool | None
    t: int
    n: int
    gaps: tuple
    clicks: tuple

    @property
    def duration(self):
        return self.clicks[-1]

    @property
    def end(self):
        return self.t+self.duration

    @property
    def usable(self):
        return 3 <= self.n <= 41 and len(self.gaps) == self.n-1 and min(self.gaps) >= 15*MS


def parse(i, r):
    raw = r['Focal'].strip()
    w = bool(Q(raw)) if raw and Q(raw) in (0, 1) else None
    n = int(r['nClicks'])
    gaps, clicks = [], [0]
    for k in range(1, min(n, 41)):
        h = ticks(r[f'ICI{k}'] or '0')
        if h <= 0:
            break
        gaps.append(h)
        clicks.append(clicks[-1]+h)
    return Mark(i, r['REC'], w, ticks(r['TsTo']), n, tuple(gaps), tuple(clicks))


class Screen:
    """Track both pair flags on all O rows before exclusions."""

    def __init__(self, rows):
        self.others = [r for r in rows if r.w is False]
        self.times = [r.t for r in self.others]
        self.back = max([2*SEC] + [o.duration+MS for o in self.others])
        self.observed = {w.line: self.signature(w, w.t) for w in rows if w.w}
        self.discard = {i for mask in self.observed.values() for i, b in mask}

    def signature(self, w, start):
        a = bisect_left(self.times, start-self.back)
        b = bisect_right(self.times, start+max(2*SEC, w.duration+MS))
        flags = []
        for o in self.others[a:b]:
            dt = start-o.t
            shared = any(abs(dt+x-y) <= MS for x in w.clicks for y in o.clicks)
            similar = (abs(dt) <= 2*SEC and w.n == o.n and len(w.gaps) == len(o.gaps)
                       and all(abs(x-y) <= 10*MS for x, y in zip(w.gaps, o.gaps)))
            if shared or similar:
                flags.append((o.line, shared+2*similar))
        return tuple(flags)


@dataclass
class Cluster:
    day: date
    rows: tuple
    screen: Screen
    start: int
    end: int

    @property
    def w(self):
        return [r for r in self.rows if r.w]

    @property
    def o(self):
        return [r for r in self.rows if not r.w]


def clusters(day, rows, screen):
    blocks = []
    for r in rows:
        if r.line in screen.discard:
            continue
        if not blocks or r.t > blocks[-1][1]+30*SEC:
            blocks.append(([r], r.end))
        else:
            group, tail = blocks[-1]
            group.append(r)
            blocks[-1] = group, max(tail, r.end)
    for group, end in blocks:
        n = sum(r.w for r in group)
        if 2 <= n <= len(group)-2 and end-group[0].t >= 25*SEC:
            yield Cluster(day, tuple(group), screen, group[0].t, end)


class Roster:
    def __init__(self, path, calendar, tools='tools'):
        def aux(k):
            return read(Path(tools)/k, k)

        lookup = {r['codaNUM2018'].strip(): r['Date'].strip().replace('/', '-')
                  for r in read(calendar, 'S01')}
        data, tags, votes = {}, defaultdict(list), defaultdict(Counter)
        for i, r in enumerate(read(path, 'S19A'), 2):
            tag = r['Tag']
            key = r['codaNUM2018'].strip().split('.')[0]
            if key in lookup:
                votes[tag][lookup[key]] += 1
            x = data[i] = parse(i, r)
            tags[tag].append(x)
        self.total = len(data)
        self.tags = len(tags)
        self.unlabeled = sum(x.w is None for x in data.values())
        disputed = {i for i, x in data.items() if not x.usable}

        def resolve(suffix):
            (tag,) = [t for t in tags if t.endswith(suffix)]
            return tag

        register = {}
        for r in aux('encounters.csv'):
            for z in r['views'].split():
                if z.startswith('S19A:'):
                    register[resolve(z.split(':')[1])] = date.fromisoformat(r['date'])
        assert register.keys() == tags.keys()
        for r in aux('known-faults.csv'):
            if r['id'] == 's06-skipped-seconds':
                seconds = re.findall(r'\bat ([\d,]+) s', r['fault'])
                for k, s in zip(r['recordings'].split(), seconds, strict=True):
                    t = int(s.replace(',', ''))*SEC
                    disputed.update(z.line for z in tags[resolve(k[-4:])] if z.t >= t)
        for r in aux('coda-pairs.csv'):
            if r['table'] == 'S19A':
                i, j = int(r['line']), int(r['other_line'])
                if int(r['part']) or (data[i].w and data[j].w):
                    disputed.update((i, j))
        choices = defaultdict(list)
        for tag, rows in tags.items():
            n = sum(r.w is True for r in rows)
            freq = Counter(r.t for r in rows)
            disputed.update(r.line for r in rows if freq[r.t] > 1)
            if n:
                d = votes[tag].most_common(1)[0][0]
                day = datetime.strptime(d, '%d-%m-%Y').date()
                assert day == register[tag]
                choices[day].append((-n, tag))
        self.days = sorted(choices)
        assert len(self.days) == 14
        self.views = {d: min(choices[d])[1] for d in self.days}
        self.bad = disputed
        self.kept = []
        self.rows = self.excluded = 0
        self.unfiltered = {}
        sizes = Counter()
        for d in self.days:
            raw = tags[self.views[d]]
            rows = sorted((x for x in raw if x.w is not None), key=lambda x: (x.t, x.line))
            self.unfiltered[d] = rows
            gate = Screen(rows)
            self.rows += len(rows)
            self.excluded += len(gate.discard)
            for block in clusters(d, rows, gate):
                self.kept.append(block)
                sizes[d] += len(block.rows)
        self.largest = max(self.days, key=lambda d: sizes[d])


def shifted(c, t, others, r=150*MS):
    """Integral over wrapped shifts for one W and the given O set."""
    span = c.end-c.start
    l, h = max(t-r, c.start), min(t+r, c.end)
    total = 0
    for o in others:
        for v in (o.t-span, o.t, o.t+span):
            for a, b in ((-10*SEC, -2*SEC), (2*SEC, 10*SEC)):
                total += max(0, min(h-v, b) - max(l-v, a))
    return Q(total, 16*SEC)


def baseline(panel):
    n = m = 0
    expected = Q(0)
    for c in panel.kept:
        other = c.o
        for w in c.w:
            n += sum(abs(w.t-o.t) < 150*MS for o in other)
            m += sum(abs(w.t-o.t) < 300*MS for o in other)
            expected += shifted(c, w.t, other)
    print('S19A', panel.total, 'views', panel.tags, 'missing labels', panel.unlabeled)
    print('Chosen rows', panel.rows, 'screened O', panel.excluded)
    print('Clusters', len(panel.kept), 'W', sum(len(c.w) for c in panel.kept),
          'O', sum(len(c.o) for c in panel.kept))
    print('Historical N', n, 'T', m, 'shifted mean', f'{float(expected):.6f}',
          'ratio', f'{float(n/expected):.6f}')
    assert len(panel.kept) == 65 and sum(len(c.rows) for c in panel.kept) == 2559
    assert n == 116 and round(float(expected), 1) == 48.4
    return n, expected

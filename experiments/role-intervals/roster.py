"""Rebuild the fixed roster of #3974, then split on specified screens."""

import csv
import io
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']


PINS = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv': '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv': 'c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0',
}


def read(path, key):
    raw = as_published(path, PINS[key]).read_bytes()
    if key.endswith('.csv'):
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError(f'Check version of {key}')
    return csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    role: int | None
    t: Q
    gaps: tuple | None

    @property
    def clicks(self):
        t = self.t
        yield t
        for d in self.gaps:
            t += d
            yield t

    @property
    def end(self):
        return self.t + sum(self.gaps)


def parse(line, row):
    n = Q(row['nClicks'] or '0')
    gaps = None
    if 3 <= n <= 41 and int(n) == n:
        q = tuple(Q(row[f'ICI{i}'] or '0') for i in range(1, int(n)))
        if min(q) >= Q(15, 1000):
            gaps = q
    v = row['Focal']
    label = int(Q(v)) if v and Q(v) in (0, 1) else None
    return Mark(line, row['Tag'], row['REC'], label, Q(row['TsTo']), gaps)


@dataclass(frozen=True)
class Piece:
    day: date
    rows: tuple

    @property
    def roles(self):
        return tuple(x.role for x in self.rows)

    def geometry(self):
        return tuple((x.t, x.end) for x in self.rows)


def pieces(day, rows, excluded):
    current = []
    for x in rows:
        stop = x.line in excluded
        if current and (stop or current[-1].rec != x.rec or x.t-current[-1].t > 10):
            yield Piece(day, tuple(current))
            current = []
        if not stop:
            current.append(x)
    if current:
        yield Piece(day, tuple(current))


def conflicts(p, tolerance, protected):
    occupied = Counter()
    for i, x in enumerate(p.rows):
        if x.role not in protected:
            continue
        for y in p.rows[i+1:]:
            if y.t >= x.end-tolerance:
                break
            if y.role == x.role:
                occupied[x.role] += 1
    return occupied


class Roster:
    def __init__(self, path, tools):
        table = {i: parse(i, r) for i, r in enumerate(read(path, 'S19A'), 2)}
        bytag = defaultdict(list)
        for x in table.values():
            bytag[x.tag].append(x)

        def resolve(suffix):
            (tag,) = [t for t in bytag if t.endswith(suffix)]
            return tag

        def aux(key):
            return read(Path(tools) / key, key)

        self.views = {}
        self.base = []
        self.losses = Counter()
        for r in aux('encounters.csv'):
            tags = tuple(resolve(z.split(':')[1]) for z in r['views'].split()
                         if z.startswith('S19A:'))
            if not tags:
                continue
            d = date.fromisoformat(r['date'])
            assert d not in self.views
            self.views[d] = tags
            raw = sorted(bytag[tags[0]], key=lambda x: (x.t, x.line))
            times = Counter(x.t for x in raw)
            tied = {x.line for x in raw if times[x.t] > 1}
            unclear = {x.line for x in raw if x.role is None}
            self.losses.update(rows=len(raw), tied=len(tied), nonbinary=len(unclear),
                               dropped=len(tied | unclear))
            self.base.extend(pieces(d, raw, tied | unclear))
        self.base.sort(key=lambda p: p.day)
        self.days = sorted(self.views)
        assert set(bytag) == set().union(*self.views.values())
        assert len(self.days) == 14 and len(self.base) == 221
        self.roster = {x.line for p in self.base for x in p.rows}
        assert len(self.roster) == 2888
        self.all_rows = len(table)
        sizes = Counter()
        for p in self.base:
            sizes[p.day] += len(p.rows)
        self.largest = max(self.days, key=lambda d: sizes[d])

        late = {}
        for r in aux('known-faults.csv'):
            if r['id'] == 's06-skipped-seconds':
                seconds = re.findall(r'\bat ([\d,]+) s', r['fault'])
                for k, s in zip(r['recordings'].split(), seconds, strict=True):
                    late[resolve(k[-4:])] = int(s.replace(',', ''))
        assert len(late) == 2

        flags = {s: set() for s in ('invalid', 'shared', 'copy', 'both', 'part', 'late', 'link')}
        self.flags = flags
        for r in aux('coda-pairs.csv'):
            if r['table'] != 'S19A':
                continue
            i, j = int(r['line']), int(r['other_line'])
            assert (table[i].tag, table[j].tag) == (r['tag'], r['other_tag'])
            flags['link'].update((i, j))
            if table[i].role == table[j].role == 1:
                flags['both'].update((i, j))
            if int(r['part']):
                flags['part'].update((i, j))

        for p in self.base:
            for x in p.rows:
                if x.gaps is None:
                    flags['invalid'].add(x.line)
                if x.tag in late and x.t >= late[x.tag]:
                    flags['late'].add(x.line)
            rows = [x for x in p.rows if x.gaps is not None]
            for i, x in enumerate(rows):
                for y in rows[i+1:]:
                    if y.t > max(x.t+1, x.end+Q(1, 1000)):
                        break
                    if any(abs(u-v) <= Q(1, 1000) for u in x.clicks for v in y.clicks):
                        flags['shared'].update((x.line, y.line))
                    if (y.t-x.t <= 1 and len(x.gaps) == len(y.gaps)
                            and max(abs(u-v) for u, v in zip(x.gaps, y.gaps)) <= Q(2, 1000)):
                        flags['copy'].update((x.line, y.line))
        for v in flags.values():
            v.intersection_update(self.roster)

    def split(self, mode):
        if mode == 'valid':
            excluded = self.flags['invalid']
        elif mode == 'screen':
            excluded = set().union(*(s for k, s in self.flags.items() if k != 'link'))
        elif mode == 'unlinked':
            excluded = set().union(*self.flags.values())
        else:
            raise ValueError(mode)
        return [q for p in self.base for q in pieces(p.day, p.rows, excluded)]


def admissible(panel, tolerance, protected):
    rejected = []
    keep = []
    clashes = Counter()
    for p in panel:
        counts = conflicts(p, tolerance, protected)
        clashes.update(counts)
        (rejected if counts else keep).append(p)
    return keep, rejected, clashes

"""Anonymous nominated pairs from the pinned retagged table and project registers."""
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import csv
import io
import re


getcontext().prec = 80
MS = 10**24
LIMIT = 36*MS
FILES = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'deployments.csv': 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
    'coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv': '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv': '54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb',
}


def data(path, name):
    raw = as_published(path, FILES[name]).read_bytes()
    if name != 'S19A':
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != FILES[name]:
        raise ValueError(f'Check version of {name} in plan.md')
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


def time(s):
    v = D(s)*1000*MS
    assert v == int(v)
    return int(v)


@dataclass(frozen=True)
class Train:
    line: int
    tag: str
    file: str
    role: object
    clicks: tuple
    partial: bool
    stop: int

    @property
    def start(self):
        return self.clicks[0]

    @property
    def last(self):
        return self.clicks[-1]


@dataclass(frozen=True)
class Entry:
    group: int
    cluster: int
    own: tuple      # From the last prior click, including that mark.
    external: tuple
    isolated: bool
    paired: bool
    both_external: bool


def panel(source, root):
    def aux(name):
        base = 'experiments/behaviour-labels' if name == 'deployments.csv' else 'tools'
        return data(Path(root)/base/name, name)

    rows = {}
    tags, files = defaultdict(list), defaultdict(list)
    for i, r in enumerate(data(source, 'S19A'), 2):
        n = D(r['nClicks'])
        assert n == int(n) and 1 <= n
        gaps = [time(r['ICI'+str(j)]) for j in range(1, min(int(n), 41))]
        assert all(g >= 0 for g in gaps)
        marks = tuple(accumulate(gaps, initial=time(r['TsTo'])))
        f = D(r['Focal']) if r['Focal'] else None
        stop = max(marks[-1], marks[0]+time(r['Duration'])) if n > 41 else marks[-1]
        a = rows[i] = Train(i, r['Tag'], r['REC'], f, marks, n > 41, stop)
        tags[a.tag].append(a)
        files[a.tag, a.file].append(a)

    def resolve(s):
        (tag,) = [t for t in tags if t.endswith(s)]
        return tag

    days = []
    for r in aux('encounters.csv'):
        ts = tuple(resolve(x.split(':')[1]) for x in r['views'].split()
                   if x.startswith('S19A:'))
        if ts:
            days.append((date.fromisoformat(r['date']), r['encounter'], ts))
    groups = sorted({g for _, g, _ in days})
    assert sorted(t for _, _, ts in days for t in ts) == sorted(tags)
    limits = defaultdict(list)
    for r in aux('deployments.csv'):
        name = r['tag']
        limits[name[:2]+name[-4:]].append((r['on_whale_s'], r['off_whale_s']))
    cuts = {}
    for r in aux('known-faults.csv'):
        if r['id'] == 's06-skipped-seconds':
            ss = re.findall(r'\bat ([\d,]+) s', r['fault'])
            for k, s in zip(r['recordings'].split(), ss, strict=True):
                cuts[resolve(k[-4:])] = time(s.replace(',', ''))
    assert len(cuts) == 2
    (affected,) = [t for t, seq in tags.items() if sum(x.role == 1 for x in seq) == 50
                   and Counter(x.role for x in seq if x.start >= time('30625')) == {0: 34, 1: 25}]
    cuts[affected] = min(cuts.get(affected, time('30625')), time('30625'))

    eligible, shared = set(), set()
    for tag, seq in tags.items():
        stamps = Counter(x.start for x in seq)
        marks = sorted((t, x.line) for x in seq for t in x.clicks)
        for (u, i), (v, j) in zip(marks, marks[1:]):
            if i != j and v-u <= 5*MS:
                shared.update((i, j))
        if len(limits[tag]) != 1 or not all(limits[tag][0]):
            continue
        lo, hi = map(time, limits[tag][0])
        for x in seq:
            if not (not x.partial and x.file and stamps[x.start] == 1 and 3 <= len(x.clicks) <= 41):
                continue
            if (lo <= x.start and x.last < min(hi, cuts.get(tag, hi))
                    and all(v-u >= 15*MS for u, v in zip(x.clicks, x.clicks[1:]))):
                eligible.add(x.line)

    # Rows exceeding the number of ICI fields cannot be nominated.
    # Verify that their full reported spans cannot affect the shared-mark screen.
    for tag, seq in tags.items():
        for z in seq:
            if z.partial:
                assert not any(z.start-5*MS <= t <= z.stop+5*MS
                               for x in seq if x.line in eligible and x.line not in shared
                               for t in x.clicks)

    links = defaultdict(list)
    for r in aux('coda-pairs.csv'):
        if r['table'] == 'S19A':
            i, j, p = int(r['line']), int(r['other_line']), int(r['part'])
            assert rows[i].tag == r['tag'] and rows[j].tag == r['other_tag']
            links[i, rows[j].tag].append((j, p))
            links[j, rows[i].tag].append((i, p))

    def partner(a, tag, role):
        dest = links[a.line, tag]
        if len(dest) != 1:
            return None
        j, p = dest[0]
        if p or len(links[j, a.tag]) != 1 or j not in eligible or j in shared:
            return None
        y = rows[j]
        if y.role != role or len(a.clicks) != len(y.clicks):
            return None
        d = [v-u for u, v in zip(a.clicks, y.clicks)]
        return y if max(d)-min(d) <= 5*MS else None

    def dual(c, x, others):
        count['other_tag'] += int(bool(others))
        linked = [t for t in others if links[c.line, t] and links[x.line, t]]
        count['both_linked'] += int(bool(linked))
        matches = set()
        for other in linked:
            cc = partner(c, other, 0)
            for role in (0, 1):
                xx = partner(x, other, role)
                if cc and xx and cc.file == xx.file:
                    matches.add(role)
        return 1 in matches, 0 in matches

    count = Counter(days=len(days), groups=len(groups), raw=len(rows))
    results = []
    before, cluster = None, -1
    for day, group, ts in sorted(days):
        if before is None or (day-before).days > 3:
            cluster += 1
        before = day
        tag = ts[0]
        count['primary_rows'] += len(tags[tag])
        count['eligible_wearer'] += sum(y.role == 1 and y.line in eligible for y in tags[tag])
        for file in sorted({z.file for z in tags[tag]}):
            seq = sorted(files[tag, file], key=lambda x: (x.start, x.line))
            for c, x in zip(seq, seq[1:]):
                if c.role != 1 or x.role != 0:
                    continue
                count['adjacent_roles'] += 1
                if c.line not in eligible or x.line not in eligible:
                    continue
                count['eligible_roles'] += 1
                n = bisect_left(c.clicks, x.start)
                if n < 2:
                    continue
                start = c.clicks[n-1]
                if not LIMIT < x.start-start <= 350*MS:
                    continue
                count['nominated'] += 1
                if c.line in shared or x.line in shared:
                    count['shared'] += 1
                    continue
                if all(abs((c.clicks[k]-c.clicks[k-1]) - (x.clicks[k]-x.clicks[k-1]))
                       <= 2*MS for k in (1, 2)):
                    count['repeated'] += 1
                    continue
                isolated = not any(z.start <= max(c.last, x.last)+LIMIT
                                   and z.stop >= c.start-LIMIT
                                   for z in tags[tag] if z.line not in (c.line, x.line))
                entry = Entry(groups.index(group), cluster, tuple(t-start for t in c.clicks[n-1:]),
                              tuple(t-start for t in x.clicks), isolated, *dual(c, x, ts[1:]))
                results.append(entry)
    count['clusters'] = cluster+1
    return results, count

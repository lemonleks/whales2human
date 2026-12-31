"""T-5300. Rebuild the schedule and all eligible alternatives from two archives."""
import ast
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def check(folder, manifest):
    files = []
    for line in (HERE / manifest).read_text().splitlines():
        pin, name = line.split('  ')
        f = folder / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Wrong version of {name}')
        files.append(f)
    return files


def rows(f):
    with f.open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def constants():
    # Read the two dictionaries as data. Do not run a reader or modify raw pressure.
    tree = ast.parse((ROOT / 'tools/s06.py').read_text())
    return {s.targets[0].id: ast.literal_eval(s.value) for s in tree.body
            if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name)
            and s.targets[0].id in ('FAULTS', 'END')}


@dataclass(frozen=True)
class End:
    tag: str
    day: str
    line: int
    role: int
    t: float
    z: float
    b: float
    r: float
    clear: bool
    before: bool
    shifted: tuple


class Record:
    def __init__(self, path, meta, limits):
        m = loadmat(path, variable_names=['fs', 'p'])
        self.tag = key = path.name[:9]
        self.fs = f = float(m['fs'].item())
        self.p = m['p'].astype(float).ravel()
        if key in limits['END']:
            self.p = self.p[:int(limits['END'][key]*f)]
        self.on, self.off = (float(meta[key][field]) for field in ('on_whale_s', 'off_whale_s'))
        self.bad = [(round(a*f)-round(f), round(b*f)+round(f))
                    for a, b in limits['FAULTS'].get(key, [])]

    def good(self, a, b):
        i, j = math.floor(a*self.fs), math.floor(b*self.fs)
        return (self.on <= a <= b < self.off and 0 <= i <= j < self.p.size
                and not (self.tag == 'sw15_091a' and a <= 6432 <= b)
                and not (self.tag == 'sw15_078c' and b >= 16346)
                and all(j < u or i > v for u, v in self.bad)
                and np.isfinite(self.p[i:j+1]).all())

    def at(self, t):
        return float(self.p[math.floor(t*self.fs)])

    def screen(self, t):
        if not self.good(t-30, t):
            return 'coverage'
        points = [t-30, t, *range(math.ceil(t-30), math.floor(t)+1)]
        z = list(map(self.at, points))
        if min(z) < 10 or max(z) > 400:
            return 'band'
        return 'moving' if max(z)-min(z) > 2 else 'still'

    def residual(self, t):
        if self.good(t-30, t+30):
            return (self.at(t+30)-self.at(t)) - (self.at(t)-self.at(t-30))
        return None


def load(folder, verbose=True):
    check(ROOT, 'repo.sha256')
    files = check(folder, 'inputs.sha256')
    meta = {d['tag']: d for d in rows(ROOT/'experiments/behaviour-labels/deployments.csv')}
    suspect = {int(d['line']) for d in rows(ROOT/'experiments/s19a-rows/rows.csv')}
    for name in ['shared-clicks', 'coda-pairs']:
        suspect.update(int(d[k]) for d in rows(ROOT/f'tools/{name}.csv')
                       if d['table'] == 'S19A' for k in ('line', 'other_line'))
    table, = [f for f in files if f.suffix == '.csv']
    files = {'sw'+p.name[5:9]: p for p in files if p.suffix == '.mat'}
    assert len(files) == 22
    limits = constants()
    by = defaultdict(list)
    tally = Counter()
    for line, d in enumerate(rows(table), 2):
        tally['all'] += 1
        if d['Tag'] not in files or not d['Focal'] or float(d['nClicks']) < 3:
            tally['unused'] += 1
            continue
        role = float(d['Focal'])
        assert role in (0, 1)
        start = float(d['TsTo'])
        by[d['Tag']].append((start+float(d['Duration']), line, int(role), start))
    pool, slots = [], []
    if verbose:
        print('day tag listed pool0 pool1 slots0 slots1')
    for tag, p in sorted(files.items()):
        day = datetime.strptime(p.name[2:8], '%y_%j').date().isoformat()
        rec = Record(p, meta, limits)
        last = [-math.inf, -math.inf]
        for t, line, role, start in sorted(by[tag]):
            status = rec.screen(t)
            tally[f'{role}-{status}'] += 1
            if status != 'still':
                continue
            take = t-last[role] >= 60
            if take:
                last[role] = t  # A missing outcome cannot free a slot.
            r = rec.residual(t)
            if r is None:
                tally[f'{role}-lost'] += 1
                tally[f'{role}-lost-slot'] += int(take)
                continue
            e = End(tag, day, line, role, t, rec.at(t), rec.at(t)-rec.at(t-30),
                    r, line not in suspect, rec.screen(start) == 'still',
                    tuple(rec.residual(t+s) for s in (-60, -1, 1)))
            pool.append(e)
            if take:
                slots.append(e)
        if verbose:
            print(day, tag, len(by[tag]), *(sum(x.role == v and x.tag == tag for x in cases)
                                          for cases in (pool, slots) for v in (0, 1)))
    if verbose:
        print('exclusions and eligibility', *[f'{k}={v}' for k, v in sorted(tally.items())])
        for role in (0, 1):
            print('lost', role, tally[f'{role}-lost'], 'lost after spacing', tally[f'{role}-lost-slot'])
    return pool, slots


def compatible(a, b):
    return (a.tag == b.tag and a.role == 0 and b.role == 1
            and abs(a.t-b.t) >= 60 and abs(a.z-b.z) <= 20)


def original(slots):
    used = defaultdict(list)
    pairs = []
    for a in slots:
        if a.role or any(abs(a.t-t) < 60 for t in used[a.tag]):
            continue
        choices = [b for b in slots if compatible(a, b) and
                   all(abs(b.t-t) >= 60 for t in used[b.tag])]
        if choices:
            b = min(choices, key=lambda c: (abs(a.b-c.b), abs(a.z-c.z), abs(a.t-c.t), c.line))
            pairs.append((a, b))
            used[a.tag].extend([a.t, b.t])
    return pairs

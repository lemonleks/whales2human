"""T-5480. Choose times without using the current coda, then measure crossings."""
import ast
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def files(root, name):
    out = []
    for entry in (HERE / name).read_text().splitlines():
        pin, path = entry.split()
        with (root / path).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != pin:
                raise ValueError('Check version of ' + path)
        out.append(root / path)
    return out


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def limits():
    # Read the pinned constants as data, without executing the reader.
    result = {}
    for node in ast.parse((ROOT / 'tools/s06.py').read_text()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in ('END', 'FAULTS'):
                result[key] = ast.literal_eval(node.value)
    return result


def crossing(z, i):
    w = np.lib.stride_tricks.sliding_window_view(z[i+1:i+301]-z[i], 10)
    up = w.max(1) <= -2
    found = np.flatnonzero(up | (w.min(1) >= 2))
    return 0 if not found.size else (1 if up[found[0]] else -1)


def gain(z, i):
    return z[i-100:i+1].max()-z[i]


def motion(a):
    scatter = np.sqrt(np.square(a-a.mean(0)).sum()/len(a))
    return scatter, np.linalg.norm(a[:50].mean(0)-a[50:].mean(0))


def features(z, a, i):
    d = z[i]
    g = gain(z, i)
    p = (d, *(d-z[i-k] for k in (20, 100, 300, 1200)),
         np.abs(np.diff(z[i-300:i+1:10])).sum(), g, g >= .5,
         z[i-1200:i+1:10].min() < 10)
    return p + motion(a[i-99:i+1])


def band(z, i):
    h = z[i-300:i+1:10]
    if h.min() < 10 or h.max() > 400:
        return 'band'
    return 'moving' if np.ptp(h) > 2 else None


def reissue(tag, marks, z, covered):
    last = -math.inf
    for start, _, line, role in sorted(marks, key=lambda r: (math.ceil(10*r[0]), r[2])):
        j = math.ceil(10*start)-1
        if role or not covered(j-300, j) or band(z, j) or j-last < 600:
            continue
        last = j
        if covered(j, j+300):
            yield tag, line, crossing(z, j), int(gain(z, j) >= .5)


def context(marks, t, shift=0):
    old = [0, 0]
    now = [[], []]
    lag = False
    for start, end, line, role in marks:
        e = end+shift
        if t-310 < e <= t-10:
            old[role] += 1
        if t-10 < e <= t:
            now[role].append(start+shift)
        if role == 0 and t-70 < e <= t-60:
            lag = True
    if not sum(old):
        return None
    return (*np.log1p(old), bool(now[1]), bool(now[0]), lag), now[0]


@dataclass(frozen=True)
class Tick:
    tag: str
    i: int
    x: tuple
    side: int
    low_gain: bool  # No half-metre gain at either checkpoint. No inference about sound.
    prior: bool

    @property
    def key(self):
        return self.tag, self.i

    @property
    def cue(self):
        return self.x[-2]


def build(folder):
    files(ROOT, 'repo.sha256')
    paths = files(folder, 'inputs.sha256')
    csv_path, = [p for p in paths if p.suffix == '.csv']
    deployments = {r['tag']: r for r in read(ROOT/'experiments/behaviour-labels/deployments.csv')}
    bad = {int(r['line']) for r in read(ROOT/'experiments/s19a-rows/rows.csv')}
    extra = {int(r[k]) for f in ('shared-clicks', 'coda-pairs')
             for r in read(ROOT/f'tools/{f}.csv') if r['table'] == 'S19A'
             for k in ('line', 'other_line')}
    lim = limits()
    marks = defaultdict(list)
    flow = Counter()
    for line, r in enumerate(read(csv_path), 2):
        if not r['Focal'] or float(r['nClicks']) < 3 or line in bad:
            flow['flag-count-or-suspect'] += 1
            continue
        start = float(r['TsTo'])
        marks[r['Tag']].append((start, start+float(r['Duration']), line, int(float(r['Focal']))))
    runs = {k: [] for k in ('main', 'early', 'late', 'clear')}
    original = []
    for path in paths:
        if path.suffix != '.mat':
            continue
        tag = path.name[:9]
        m = loadmat(path, variable_names=['fs', 'A', 'p'])
        z, a = m['p'].astype(float).ravel(), m['A'].astype(float)
        assert m['fs'].item() == 10 and a.shape == (len(z), 3)
        meta = deployments[tag]
        lo = int(float(meta['on_whale_s'])*10)
        stop = min(len(z), int(10*float(meta['off_whale_s'])),
                   10*lim['END'].get(tag, len(z)), 163460 if tag == 'sw15_078c' else len(z))
        valid = np.isfinite(z)
        for u, v in lim['FAULTS'].get(tag, []):
            valid[max(0, round(10*u)-10):round(10*v)+11] = False

        def covered(l, h):
            return lo <= l <= h < stop and valid[l:h+1].all()

        calls = marks.pop('sw'+tag[5:])
        clean = [r for r in calls if r[2] not in extra]
        flow['marks'] += len(calls)
        flow['shared-or-view'] += len(calls)-len(clean)
        original.extend(reissue(tag, calls, z, covered))
        for i in range(100, len(z), 100):
            flow['grid'] += 1
            if not covered(i-3100, i) or not np.isfinite(a[i-99:i+1]).all():
                flow['history'] += 1
                continue
            reason = band(z, i)
            if reason:
                flow[reason] += 1
                continue
            for name, seq, shift in (('main', calls, 0), ('early', calls, -1),
                                     ('late', calls, 1), ('clear', clean, 0)):
                c = context(seq, i//10, shift)
                if c is None:
                    flow[name+'-inactive'] += 1
                    continue
                info, starts = c
                if not covered(i+1, i+300):
                    flow[name+'-lost-'+str(int(info[-2]))] += 1
                    continue
                x = features(z, a, i) + info
                low_gain = max(gain(z, i), gain(z, i-100)) < .5
                j = math.ceil(min(starts)*10)-1 if starts else None
                assert j is None or i-3000 <= j <= i
                prior = j is not None and gain(z, j) >= .5
                runs[name].append(Tick(tag, i, x, crossing(z, i), low_gain, prior))
    flow['outside'] = sum(map(len, marks.values()))
    for name in runs:
        for flag in (0, 1):
            flow[name+'-lost-'+str(flag)] += 0
    ref = [s.split() for s in (HERE.parent/'rise-prefix/reissue.txt').read_text().splitlines()
           if s.startswith('start ')]
    assert sorted(original) == sorted((r[1], int(r[2]), int(r[4]), int(r[6])) for r in ref)
    return original, runs, flow

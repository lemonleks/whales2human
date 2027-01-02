"""T02: compare prescribed corrections on the same held-out pressure windows."""
import argparse
import csv
import hashlib
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as Dec
from pathlib import Path

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from s06 import FAULTS

PANEL = '14_106a 14_114b 14_119a 15_061b 15_078a 15_085a 15_090a 15_091a 15_097a 15_100b 16_103a 16_115b 16_133a 16_134a'
TAGS = {'sw' + v[3:]: 'sw' + v for v in PANEL.split()}
BLOCK = {'091': '090', '100': '097', '134': '133'}
SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def checked(path, expected):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    if h.hexdigest() != expected:
        raise ValueError(f'Wrong SHA-256 for {path.name}')
    return path


@dataclass(frozen=True)
class Opening:
    line: int
    stream: tuple
    start: Dec
    gaps: tuple
    other: bool

    @property
    def span(self):
        return sum(self.gaps)

    @property
    def ratio(self):
        return self.gaps[3] / self.gaps[2]


def sign(x):
    return int(x > 0) - int(x < 0)


@dataclass(frozen=True)
class Cue:
    prev: Opening
    now: Opening
    count: int

    @property
    def tag(self):
        return self.now.stream[0]

    @property
    def t(self):
        return self.now.start + self.now.span

    @property
    def directions(self):
        a, b = self.prev, self.now
        return (sign(a.gaps[3]*b.gaps[2] - b.gaps[3]*a.gaps[2]),
                sign(b.gaps[2] - b.gaps[3]), sign(a.span - b.span))


def parse(line, row):
    stream = row['Tag'], row['REC'], row['Bout'], int(row['Whale'])
    return Opening(line, stream, Dec(row['TsTo']), tuple(Dec(row[f'ICI{k}']) for k in range(1, 5)),
                   row['Focal'] == '0.0' and stream[-1] > 1)


def pair(a, b, starts, clock):
    if not (a.other and b.other):
        return 'label'
    if starts[a.start] != 1 or starts[b.start] != 1:
        return 'tied start'
    if not 1 <= b.start - a.start <= 10:
        return 'lag'
    if min(a.gaps+b.gaps) < Dec('.015') or max(a.span, b.span) > 2:
        return 'prefix'
    if a.start+a.span >= b.start:
        return 'overlapping prefixes'
    t = b.start+b.span
    return Cue(a, b, bisect_left(clock, t) - bisect_left(clock, t-10))


def candidates(source):
    series, clocks = defaultdict(list), defaultdict(list)
    excluded = Counter()
    with checked(source, SOURCE).open(newline='', encoding='utf8') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            c = parse(i, row)
            if c.stream[0] not in TAGS:
                excluded['off panel'] += 1
                continue
            clocks[c.stream[0]].append(c.start)
            if c.stream[1] == 'sw061b00':
                excluded['ambiguous REC'] += 1
                continue
            series[c.stream].append(c)
    for clock in clocks.values():
        clock.sort()
    out = []
    for key, rows in series.items():
        rows.sort(key=lambda c: (c.start, c.line))
        starts = Counter(c.start for c in rows)
        excluded['first in stream'] += 1
        for a, b in zip(rows, rows[1:]):
            result = pair(a, b, starts, clocks[key[0]])
            if isinstance(result, Cue):
                out.append(result)
            else:
                excluded[result] += 1
    print('S19A', sum(excluded.values())+len(out), dict(excluded), 'cues', len(out))
    return sorted(out, key=lambda c: (c.tag, c.t, c.now.line))


def pressure(directory, cues):
    wear = checked(ROOT / 'experiments/behaviour-labels/deployments.csv',
                   'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    manifest = checked(ROOT / 'experiments/frame-qc/files.tsv',
                       '6fbcdbfe1206de33110a96be663a8aa88d1ad541a325c8f7a4bfd9b9216c5a42')
    with wear.open() as f:
        bounds = {r['tag']: (Dec(r['on_whale_s']), Dec(r['off_whale_s'])-30) for r in csv.DictReader(f)}
    with manifest.open() as f:
        files = {name.split('prh')[0]: (directory/name, sha, int(n))
                 for name, sha, n, *_ in csv.reader(f, delimiter='\t')}
    by_tag = defaultdict(list)
    for c in cues:
        by_tag[c.tag].append(c)
    removed, kept, records = Counter(), [], {}
    for tag, items in by_tag.items():
        full = TAGS[tag]
        path, sha, size = files[full]
        if path.stat().st_size != size:
            raise ValueError(f'Wrong file size for {path.name}')
        raw = loadmat(checked(path, sha), variable_names=['p', 'fs'])
        fs = Dec(str(raw['fs'].item()))
        p = raw['p'].ravel().astype(float, copy=False)
        records[tag] = (p, fs)
        on, off = bounds[full]
        faults = [(round(a*float(fs))-round(fs), round(b*float(fs))+round(fs)) for a, b in FAULTS.get(full, [])]
        for c in items:
            lo, hi = c.t-42, c.t+7
            j, k = math.floor(lo*fs), math.floor(hi*fs)
            if lo < on or j < 0:
                reason = 'before wear/history'
            elif hi > off or k >= len(p):
                reason = 'after wear/follow-up'
            elif tag == 'sw091a' and lo <= 6450 and hi >= 6414:
                reason = 'skip'
            elif any(j <= b and k >= a for a, b in faults):
                reason = 'fault'
            elif not np.isfinite(p[j:k+1]).all():
                reason = 'nonfinite'
            else:
                kept.append(c)
                continue
            removed[reason, c.directions[0]] += 1
    print('candidate D', dict(Counter(c.directions[0] for c in cues)), 'excluded by D', dict(removed))
    return kept, records


def features(c, p, fs, offset):
    u = c.t + offset
    depth = lambda d: p[math.floor((u+d)*fs)]
    z = depth(0)
    steps = [z-depth(-d) for d in (1, 5, 10, 20)]
    last = abs(steps[1])
    x = [z, math.log1p(max(z, 0)), int(z < 10), *steps, *map(abs, steps),
         last-abs(steps[2]-steps[1]), sum(abs(depth(i)-depth(i-1)) for i in range(-4, 1)),
         float(c.now.start-c.prev.start), c.count, *map(math.log, c.now.gaps),
         math.log(c.prev.span), c.directions[1]]
    return x, last


def design(cues, records, offset):
    x, b0, y = [], [], []
    for c in cues:
        p, fs = records[c.tag]
        row, last = features(c, p, fs, offset)
        x.append(row)
        b0.append(last)
        u = c.t+offset
        y.append(abs(p[math.floor((u+6)*fs)]-p[math.floor((u+1)*fs)]))
    return np.array(x), np.array(b0), np.array(y)


def held(block, x, b0, y):
    ids, index, sizes = np.unique(block, return_inverse=True, return_counts=True)
    weights = 1/sizes[index]
    result = np.empty_like(y)
    penalty = np.eye(x.shape[1])
    for test in ids:
        train = block != test
        w = weights[train]
        mu = np.average(x[train], axis=0, weights=w)
        sd = np.sqrt(np.average((x[train]-mu)**2, axis=0, weights=w))
        sd[sd < 1e-9] = 1
        z = (x[train]-mu)/sd
        residual = y[train]-b0[train]
        a = np.average(residual, weights=w)
        beta = np.linalg.solve((z.T*w) @ z + penalty, z.T @ (w*(residual-a)))
        result[~train] = np.maximum(0, b0[~train]+a+((x[~train]-mu)/sd) @ beta)
    return result


def losses(b, b0, y, d, a, w):
    return (np.column_stack([b, b*(1+.1*d), b0, b*(1+.1*a), b*(1+.1*w), b*(1-.1*d)]) - y[:, None])**2


def macro(block, values):
    return np.mean([values[block == k].mean(axis=0) for k in np.unique(block)], axis=0)


def rotation(cues, b, y):
    streams = defaultdict(list)
    for i, c in enumerate(cues):
        streams[c.now.stream].append(i)
    loss = np.full(len(cues), np.nan)
    for group in streams.values():
        if len(group) > 1:
            for i in group:
                loss[i] = sum((b[i]*(1+.1*sign(cues[j].prev.ratio-cues[i].now.ratio))-y[i])**2
                              for j in group if j != i)/(len(group)-1)
    return loss


def report(cues, records, scores):
    block = np.array([BLOCK.get(c.tag[2:5], c.tag[2:5]) for c in cues])
    d, a, w = np.array([c.directions for c in cues]).T
    x, b0, y = design(cues, records, 0)
    b = held(block, x, b0, y)
    if scores:
        with scores.open('x', encoding='utf8', newline='') as f:
            tab = csv.writer(f, delimiter='\t')
            tab.writerow('block tag prev line D A W y b0 b'.split())
            for i, c in enumerate(cues):
                tab.writerow([block[i], c.tag, c.prev.line, c.now.line, d[i], a[i], w[i], y[i], b0[i], b[i]])
    loss = losses(b, b0, y, d, a, w)
    gain = loss[:, 0]-loss[:, 1]
    print('MSE history relative persistence absolute span reversed')
    print('all', len(cues), macro(block, loss), 'D', dict(Counter(d.tolist())))
    print('better/tied/worse', (gain > 0).sum(), (gain == 0).sum(), (gain < 0).sum())
    print('date: n D+ D- opposed history relative gain')
    tags = np.array([c.tag for c in cues])
    for tag in TAGS:
        use = tags == tag
        if use.any():
            print(tag, use.sum(), (d[use]>0).sum(), (d[use]<0).sum(), (a[use]*d[use]<0).sum(),
                  *loss[use, :2].mean(axis=0), gain[use].mean())
    gains, supported = [], 0
    for k in sorted(set(block)):
        keep = block != k
        supported += int({-1, 1} <= set(d[~keep]))
        gains.append(gain[~keep].mean())
        pred = held(block[keep], x[keep], b0[keep], y[keep])
        ly = y[keep]
        delta = (pred-ly)**2-(pred*(1+.1*d[keep])-ly)**2
        print('block', k, 'n', (~keep).sum(), 'gain', gains[-1], 'omit/refit', macro(block[keep], delta))
    draws = np.random.default_rng(1846).choice(gains, (20000, len(gains))).mean(axis=1)
    print('both signs', supported, 'macro gain', np.mean(gains), 'bootstrap', np.quantile(draws, [.025, .975]))
    slope = 2*macro(block, b*d*(y-b))
    cost = macro(block, (b*d)**2)
    h = np.clip(slope/(2*cost), 0, 1) if cost else 0
    print('slope, cost, oracle h, gain', slope, cost, h, h*(slope-h*cost))
    separate, last = [], {}
    for c in cues:
        use = c.tag not in last or c.t-last[c.tag] > 26
        separate.append(use)
        if use:
            last[c.tag] = c.t
    for name, use in [('opposed', d*a < 0), ('disjoint', np.array(separate))]:
        print(name, use.sum(), len(set(block[use])), macro(block[use], loss[use]))
    rotated = rotation(cues, b, y)
    use = np.isfinite(rotated)
    print('rotatable', use.sum(), 'real vs rotated', macro(block[use], loss[use, 1]), macro(block[use], rotated[use]))
    for offset in (-1, 1, -21):
        xx, base, outcome = design(cues, records, offset)
        pred = held(block, xx, base, outcome)
        print('offset', offset, macro(block, losses(pred, base, outcome, d, a, w))[:2])
    for i in [gain.argmin(), gain.argmax()]:
        c = cues[i]
        print('extreme', c.tag, c.prev.line, c.now.line, c.t, float(c.prev.ratio), float(c.now.ratio),
              'b, corrected, y, gain', b[i], b[i]*(1+.1*d[i]), y[i], gain[i])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('sensors', type=Path)
    parser.add_argument('--scores', type=Path, help='new private TSV for independent replay')
    args = parser.parse_args()
    if args.scores and args.scores.resolve().is_relative_to(ROOT):
        parser.error('Write the private TSV outside this repository')
    np.set_printoptions(precision=10)
    report(*pressure(args.sensors, candidates(args.source)), args.scores)

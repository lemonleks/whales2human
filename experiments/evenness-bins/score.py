"""T-2033 measurement audit. Keep exactly the same 50 increments per window."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from math import floor
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP))
import paired_evenness as parent


def rows(name, digest):
    path = EXP.parent / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def safeguards(calls):
    wear = rows('experiments/behaviour-labels/deployments.csv',
                'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    bounds = {r['tag'][-4:]: (10*int(r['on_whale_s']), 10*int(r['off_whale_s']))
              for r in wear if r['tag'].startswith('sw15_') and r['off_whale_s']}
    repairs = rows('experiments/s19a-rows/rows.csv',
                   'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494')
    shared = rows('tools/shared-clicks.csv',
                  '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2')
    copies = rows('tools/coda-pairs.csv',
                  '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    flagged = {int(r['line']) for r in repairs}
    marks = {int(r[k]) for r in shared if r['table'] == 'S19A' for k in ('line', 'other_line')}
    wearer = {m.line for group in calls.values() for m in group if m.role == 'A'}
    twins = defaultdict(set)
    for r in copies:
        if r['table'] == 'S19A':
            x, y = int(r['line']), int(r['other_line'])
            twins[x].add(y)
            twins[y].add(x)

    def reasons(tag, line, partner, first, last):
        lo, hi = bounds[tag]
        if first < lo or last >= hi:
            yield 'wear'
        if (tag == '078c' and last >= 163460) or (tag == '091a' and first < 64320 <= last):
            yield 'skip'
        if line in flagged:
            yield 'repair'
        if line in marks:
            yield 'shared'
        if (twins[line] & wearer) - {partner}:
            yield 'credit'
    return reasons


def phases(data, k):
    if k < 50 or k >= len(data):
        return None
    lengths = np.linalg.norm(np.diff(data[k-50:k+1], axis=0), axis=1)
    if not np.isfinite(lengths).all() or not lengths.any():
        return None
    bins = np.stack([np.roll(lengths, -p).reshape(5, 10).sum(1) for p in range(10)])
    return bins.sum(1)**2 / (bins**2).sum(1)


@dataclass
class Case:
    tag: str
    lines: tuple
    slow: bool
    flags: set
    windows: np.ndarray  # earlier A, earlier B, A, B, future B by phase


def roster(directory):
    calls = parent.swing['markers'](directory)
    flags = safeguards(calls)
    result = []
    losses = Counter()
    for x, y, delta in parent.PAIRS:
        data = {k: parent.sensors(directory, k)[0] for k in (x, y)}
        pairs = parent.links(calls[x], calls[y], delta, .5)
        for a, b in ((x, y), (y, x)):
            last = -50
            oriented = [(u, v) if a == x else (v, u) for u, v in pairs]
            for u, v in sorted(oriented, key=lambda z: (floor(10*(z[1].end+1)), z[1].line)):
                if u.role != 'A':
                    continue
                s, t = floor(10*u.end), floor(10*(v.end+1))
                slow = u.gaps[1] > u.gaps[0]
                windows = [phases(data[tag][:k+1], k) for tag, k in
                           [(a, s-50), (b, t-50), (a, s), (b, t)]]
                if any(w is None for w in windows):
                    losses['history', slow] += 1
                    continue
                if t-last < 50:
                    losses['spacing', slow] += 1
                    continue
                last = t
                future = phases(data[b], t+50)
                if future is None:
                    losses['followup', slow] += 1
                    continue
                bad = set(flags(a, u.line, v.line, s-100, s))
                bad.update(flags(b, v.line, u.line, t-100, t+50))
                result.append(Case(b, (u.line, v.line), slow, bad, np.stack(windows+[future])))
    for gate in ('history', 'spacing', 'followup'):
        print('lost regular slow', gate, losses[gate, False], losses[gate, True])
    return result


def errors(a, b, y, slow, previous):
    m = (a+3*b)/4
    step = (5-m)/4
    return np.stack([abs(y-f) for f in (m, m+slow*step, b, m+step, m+previous*step)], axis=-1)


def evaluate(cases, mode='joint'):
    # Cases stay in time order within recipient. All summaries weight dates equally.
    tags = np.array([c.tag for c in cases])
    days = np.array([tag[:3] for tag in tags])
    counts = Counter(days)
    weights = np.array([1/(len(counts)*counts[d]) for d in days])
    groups = [np.flatnonzero(tags == tag) for tag in sorted(set(tags))]
    slow = np.array([c.slow for c in cases])[:, None]
    previous = slow.copy()
    for g in groups:
        previous[g] = np.roll(slow[g], 1, axis=0)
    a0, b0, a, b, y = np.stack([c.windows for c in cases], axis=1)
    if mode == 'history':
        y = y[:, :1]
    if mode == 'target':
        a, b = a[:, :1], b[:, :1]
    e = errors(a, b, y, slow, previous)
    early = errors(a0, b0, b, slow, previous)
    avg = np.einsum('i,ijk->jk', weights, e)
    prior = weights @ (early[:, :, 0]-early[:, :, 1])
    possible = (e[:, :, 0]-e[:, :, 3])*weights[:, None]
    gains = np.zeros((1, 10))
    for g in groups:
        options = np.stack([np.roll(slow[g, 0], k) @ possible[g] for k in range(len(g))])
        gains = (gains[:, None, :] + options).reshape(-1, 10)
    np.testing.assert_allclose(gains[0], avg[:, 0]-avg[:, 1], atol=1e-12)
    combined = np.column_stack((gains, gains.mean(1)))
    tail = (combined >= combined[0]-1e-12).sum(0)
    return e, avg, prior, tail, len(gains)


def show(label, cases):
    if not cases:
        print(label, 'empty')
        return
    e, avg, prior, tail, n = evaluate(cases)
    print(label, 'cases slow rotations', len(cases), sum(c.slow for c in cases), n)
    print('phase history cue B always previous gain earlier_gain tail')
    metrics = np.column_stack((avg, avg[:, 0]-avg[:, 1], prior))
    for p, row in enumerate(np.vstack((metrics, metrics.mean(0)))):
        print(p if p < 10 else 'mean', *(f'{v:.8f}' for v in row), tail[p])
    return e


def main(directory):
    # Same prior burst on both tags. A slow call helps for a steady future only.
    x = np.zeros((51, 3))
    x[1:, 0] = 1
    a = phases(x, 50)
    x[:, 0] = np.arange(51)
    y = phases(x, 50)
    assert np.all(a == 1) and np.all(y == 5)
    assert np.all(errors(a, a, y, True, False)[:, 1] == 3)
    assert np.all(errors(a, a, y, False, False)[:, 1] == 4)
    cases = roster(directory)
    _, _, _, tail, n = evaluate(cases)
    assert (len(cases), sum(c.slow for c in cases), tail[0], n) == (81, 37, 5836, 144144)
    primary = show('full', cases)
    show('screened', [c for c in cases if not c.flags])
    print('panel N mean_history mean_cue gain_min gain_mean gain_max')
    for tag in ('078', '090', '091', '-078', '-090', '-091', '-090b'):
        part = [c for c in cases if c.tag.startswith(tag.lstrip('-')) != tag.startswith('-')]
        avg = evaluate(part)[1]
        gain = avg[:, 0]-avg[:, 1]
        print(tag, len(part), *(f'{v:.8f}' for v in
              (*avg.mean(0)[:2], gain.min(), gain.mean(), gain.max())))
    for mode in ('target', 'history'):
        avg = evaluate(cases, mode)[1]
        print(mode, 'only, gains', *(f'{g:.8f}' for g in avg[:, 0]-avg[:, 1]))
    print('A_line B_line B slow flags gain_by_phase')
    for c, e in zip(cases, primary):
        print(*c.lines, c.tag, int(c.slow), ','.join(sorted(c.flags)) or '-',
              *(f'{g:.8f}' for g in e[:, 0]-e[:, 1]))


if __name__ == '__main__':
    main(Path(sys.argv[1]))

"""Audit T-3946 on archived direction labels. Use --cases for the local ledger."""
import contextlib
import io
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "quiet-baseline"))
from windows import anchors, clock, data, rows, tick, week
sys.path.pop(0)

WEIGHTS = np.array([0.242362, 0.094333])  # published order L, E
RECENT = np.array([0.285818, 0.])


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def supported(target, refs):
    """Monotone chain on integer pairs. Include edges and degenerate hulls."""
    p = tuple(target[:2])
    points = sorted(set(map(tuple, refs[:, :2])))
    if not points or p < points[0] or p > points[-1]:
        return False
    if p in points:
        return True

    def side(seq):
        out = []
        for q in seq:
            while len(out) > 1 and cross(out[-2], out[-1], q) <= 0:
                out.pop()
            out.append(q)
        return out[:-1]

    hull = side(points) + side(reversed(points))
    return all(cross(hull[i-1], q, p) >= 0 for i, q in enumerate(hull))


def forecast(target, refs, weights=WEIGHTS):
    avg = refs.mean(axis=0)
    return avg[2] + weights @ (target[:2] - avg[:2])


def history(cases, year, ledger, extra=None):
    lengths = {r['recording']: int(r['seconds']) for r in rows(year, 'recordings')}
    bouts = defaultdict(list)
    for r in rows(year, 'bouts'):
        bouts[r['recording']].append(tuple(tick(r[k]) for k in ('begin', 'end', 'gap')))
    earlier = []
    pairs = []
    excluded = Counter()
    for c in cases:
        name = c.name
        start = week(name)[1]
        length = lengths[name]
        assert start.date() == (start + timedelta(seconds=length-1)).date()
        if c.state() != 'keep':
            excluded[c.state()] += 1
            continue
        gap, = (g for t, _, g in bouts[name] if t == c.start)
        j, a = clock(c.start, gap)
        # The 60 s guard leaves all target bins complete even in a partial final bin.
        times, _, _ = anchors(c.start, gap, 100*length, bouts[name], length//5)
        assert len(times) == len(c.controls)
        width = a - j + 12
        before = times + width <= j
        refs = c.controls[before]
        if not len(refs):
            excluded['no earlier'] += 1
            continue
        y = c.cue[2]
        inside = supported(c.cue, refs)
        bounds = (refs[:, :2].min(0) <= c.cue[:2]) & (c.cue[:2] <= refs[:, :2].max(0))
        where = 'joint' if inside else 'box only' if bounds.all() else 'outside box'
        f = forecast(c.cue, refs)
        earlier.append((c, where, y, f))

        # The sham's entire span must end before the real history begins.
        # Its references end before *its* history. No search on either Y.
        h = times[before][-1]
        sham = refs[-1]
        common = refs[times[before] + width <= h]
        if extra is not None:
            extra.append((c, where, refs, sham, common))
        if not len(common):
            reason = 'no common'
        elif c.mix:
            reason = 'other bout'
        elif not supported(c.cue, common):
            reason = 'real outside'
        elif not supported(sham, common):
            reason = 'false outside'
        else:
            reason = 'paired'
            pairs.append((c, sham, common, h))
        excluded[reason] += 1
        if ledger:
            # Restrict the local ledger to locators, classifications and derived errors.
            s = [name, c.start, c.listener, where, f'{f-y:.6f}', reason, h]
            if reason == 'paired':
                s.extend(f'{x:.6f}' for x in errors(pairs[-1])[:4])
            else:
                s.extend([''] * 4)
            print(*s, sep=',')
    if not ledger:
        print(year, 'case flow', len(cases), sorted(excluded.items()))
    return earlier, pairs


def errors(pair, weights=WEIGHTS):
    c, sham, common, _ = pair
    targets = np.stack([c.cue, sham])
    b = np.maximum(0, [forecast(x, common, weights) for x in targets])
    y = targets[:, 2]
    loss = (y - b)**2
    reduced = (y - 0.9*b)**2
    real, false = loss - reduced
    return np.array([loss[0], reduced[0], loss[1], reduced[1], real, false, real-false])


def show(label, values):
    print(label, *(f'{v:.6f}' for v in values))


def totals(label, selected):
    if not selected:
        print(label, 0)
        return
    y = sum(r[2] for r in selected)
    f = sum(r[3] for r in selected)
    keys = [r[0] for r in selected]
    print(label, len(keys), 'weeks', len({c.wk for c in keys}),
          'Y', y, f'F {f:.6f} shortfall {f-y:.6f} change {100*(y/f-1):.6f}%')


def report(earlier, pairs):
    print('Earlier-only replay and partition')
    print('files', len({c.name for c, *_ in earlier}),
          'starts', len({(c.name, c.start) for c, *_ in earlier}),
          'dates', len({week(c.name)[1].date() for c, *_ in earlier}))
    for season in (2022, 2024, None):
        selected = [r for r in earlier if season is None or r[0].year == season]
        print(season or 'pooled')
        totals('all', selected)
        for category in ('joint', 'box only', 'outside box'):
            totals(category, [r for r in selected if r[1] == category])
        totals('not joint', [r for r in selected if r[1] != 'joint'])
    print('Real and false MSE (baseline, reduced), then savings (real, false, extra)')
    keys = [p[0] for p in pairs]
    x = np.stack([errors(p) for p in pairs])
    empty = np.array([not (p[0].cue[:2].any() or p[1][:2].any()) for p in pairs])
    print('files', len({c.name for c in keys}), 'starts', len({(c.name, c.start) for c in keys}),
          'both histories empty', empty.sum())
    weeks = np.array([c.wk for c in keys])
    dates = np.array([week(c.name)[1].date() for c in keys])
    print('dates', len(set(dates)), 'weeks', len(set(weeks)))
    by_season = []
    for season in (2022, 2024):
        z = x[[c.year == season for c in keys]]
        by_season.append(z.mean(0))
        show(f'{season} n={len(z)}', z.mean(0))
    show(f'pooled n={len(x)}', x.mean(0))
    show('L alone', np.mean([errors(p, RECENT) for p in pairs], axis=0))
    if not empty.all():
        show(f'nonempty n={(~empty).sum()}', x[~empty].mean(0))
    for i, label in [(4, 'real'), (5, 'false')]:
        print(label, 'win/tie/loss', (x[:, i] > 0).sum(), (x[:, i] == 0).sum(), (x[:, i] < 0).sum())
    order = sorted(range(len(keys)), key=lambda i: (keys[i].name, keys[i].start, float(keys[i].listener)))
    for sign in (1, -1):
        k = next((i for i in order if sign*x[i, 4] > 0), None)
        if k is not None:
            c, sham, common, h = pairs[k]
            print(c.name, c.start/100, c.listener, 'false bin', h)
            b = max(0., forecast(c.cue, common))
            show('Y, B, 0.9 B, saving', [c.cue[2], b, .9*b, x[k, 4]])

    blocks = np.array([[len(x[weeks == w]), *x[weeks == w, 4:].sum(0)] for w in sorted(set(weeks))])
    n = len(blocks)
    idx = np.random.default_rng(394629).integers(n, size=(9999, n))
    draws = blocks[idx].sum(1)
    lo, hi = np.percentile(draws[:, 1:]/draws[:, :1], [2.5, 97.5], axis=0)
    show('95% lower', lo)
    show('95% upper', hi)
    remaining = blocks.sum(0) - blocks
    deleted = remaining[:, 1:]/remaining[:, :1]
    for label, fn in [('min', np.argmin), ('max', np.argmax)]:
        show('delete one week ' + label, deleted[fn(deleted, axis=0), np.arange(3)])
        print('omitted weeks', np.unique(weeks)[fn(deleted, axis=0)])
    busiest = int(blocks[:, 0].argmax())
    start = date(1970, 1, 1) + timedelta(weeks=int(np.unique(weeks)[busiest]))
    show(f'without busiest week {start} (n={int(blocks[busiest, 0])})', deleted[busiest])
    requirements = np.vstack([lo, np.array(by_season)[:, 4:], deleted])[:, [0, 2]]
    if n < 12 or len({c.year for c in keys}) < 2:
        verdict = 'insufficient'
    elif min(x.mean(0)[[4, 6]]) <= 0:
        verdict = 'failed'
    else:
        verdict = 'passed' if (requirements > 0).all() else 'unresolved'
    print('verdict', verdict)
    print('date, cases, mean real saving, mean false saving, mean extra saving')
    for d in sorted(set(dates)):
        z = x[dates == d]
        show(f'{d} {len(z)}', z[:, 4:].mean(0))


def main():
    ledger = sys.argv[1:] == ['--cases']
    with contextlib.redirect_stdout(io.StringIO() if ledger else sys.stdout):
        cases = data()  # hash checks and the original window construction
    assert not {c.wk for c in cases[2023]} & {c.wk for y in (2022, 2024) for c in cases[y]}
    if ledger:
        print('recording,t_cs,bearing,support,shortfall,screen,false_bin,real_loss,real_reduced,false_loss,false_reduced')
    earlier, pairs = [], []
    for y in (2022, 2024):
        a, b = history(cases[y], y, ledger)
        earlier.extend(a)
        pairs.extend(b)
    assert sum(c.state() == 'keep' for y in (2022, 2024) for c in cases[y]) == 906
    assert len(earlier) == 753
    assert abs(100*(sum(r[2] for r in earlier)/sum(r[3] for r in earlier)-1) + 10.22) < .01
    if not ledger:
        report(earlier, pairs)


if __name__ == '__main__':
    main()

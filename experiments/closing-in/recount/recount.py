"""Independent reading of plan-way.md and plan-pauses.md, written by another model from their words. Only the paths were changed since. The remarks at the end of recount.txt are by hand

    python3 recount.py FOLDER     outputs of ../hear.py
"""
from collections import Counter, defaultdict
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'buzz-ends-in-sound'
FOLDER = Path(sys.argv[1])  # outputs of ../hear.py
PLACES = {'Entrance': ('2022', '2023', '2024'),
          '85 km': ('AEON2-507', 'AEON2ECS-507', 'AE22023-705'),
          'Jordan': ('AEON4-504', 'AEON4JOB-929')}
TRAIN = {'AMAR384': 'BLE2018-384', 'AMAR705': 'BLE2019-705',
         'AMAR509': 'SAV2018-509', 'AMAR679': 'SAV2019-679'}
BINS = [25, 30, 33, 36, 39, 42, np.inf]


def exclusions():
    out = set()
    for name in ['series.csv', 'second/series.csv', 'second/recordings.csv']:
        with (OLD / name).open() as f:
            for row in csv.DictReader(f):
                if row.get('searched', 'yes').strip():
                    unit, date = row['recording'].split('T')[0].split('.')
                    if unit in TRAIN:
                        out.add((TRAIN[unit], date))
    return out


def nearest(t, x):
    j = np.searchsorted(t, x).clip(0, len(t)-1)
    return np.where(abs(x - t[j-1]) < abs(x - t[j]), j-1, j)


def anchors(t, u, tol):
    if not len(t):
        return np.empty(0, int)
    i = nearest(t, u)
    return np.unique(i[abs(t[i]-u) <= tol])


def clean(t, u, limit):
    # Compare each delay to the three tracker pulses on either side of its parent.
    # Consider older parents too: the tracker can label the echo itself.
    echo = np.zeros(len(t), bool)
    if len(u) < 4 or not len(t):
        return ~echo
    parent = np.searchsorted(u, t - .0075, side='right') - 1
    live = np.arange(len(t))
    while len(live):
        p = parent[live]
        ok = (p >= 0) & (t[live] - u[p] <= limit)
        live, p = live[ok], p[ok]
        if not len(live):
            break
        delay = t[live] - u[p]
        votes = np.zeros(len(p), np.int8)
        for k in (-3, -2, -1, 1, 2, 3):
            j = p + k
            x = u[j.clip(0, len(u)-1)] + delay
            votes += (j >= 0) & (j < len(u)) & (abs(t[nearest(t, x)] - x) <= .003)
        echo[live] |= votes >= 3
        live = live[votes < 3]
        parent[live] -= 1
    return ~echo


def med(t, db, x, half, n=1):
    # Insert query positions into a centred time window, not a click-count window.
    y = np.r_[t, x]
    order = np.argsort(y)
    s = pd.Series(np.r_[db, np.full(len(x), np.nan)][order],
                  index=pd.to_timedelta(y[order], unit='s'))
    z = s.rolling(f'{half*2}s', center=True, min_periods=n, closed='both').median().to_numpy()
    result = np.empty_like(z)
    result[order] = z
    return result[len(t):]


def rows(t, factor, core):
    if len(t) < 12:
        return []
    gap = np.diff(t)
    similar = np.maximum(gap[:-1], gap[1:]) <= factor * np.minimum(gap[:-1], gap[1:])
    s = np.r_[0, np.cumsum(similar)]
    valid = np.flatnonzero(s[10:] - s[:-10] >= 7)
    if not len(valid):
        return []
    windows = np.lib.stride_tricks.sliding_window_view(gap, 11)[valid]
    valid = valid[(windows.max(axis=1) <= .22) & ((windows <= .15).sum(axis=1) >= 6)]
    if not len(valid):
        return []
    if core:
        starts, ends = valid, valid+11
    else:
        boundaries = np.r_[0, np.flatnonzero(gap > .22)+1, len(t)]
        idx = np.unique(np.searchsorted(boundaries, valid, side='right')-1)
        starts, ends = boundaries[idx], boundaries[idx+1]-1
    cuts = np.flatnonzero(t[starts[1:]]-t[ends[:-1]] >= 2)
    return list(zip(starts[np.r_[0, cuts+1]], ends[np.r_[cuts, len(ends)-1]]))


def interval(t, a, b):
    return slice(np.searchsorted(t, a), np.searchsorted(t, b))


def continuing(u, level, t, db, i, j, count_rate):
    a, b = t[i], t[j]
    pre = interval(u, a-20, a)
    z = u[pre]
    if len(z) < 2 or b <= a+.5:
        return False
    rate = len(z)/20 if count_rate else 1/np.median(np.diff(z))
    strong = db[np.searchsorted(t, a+.5):j+1] >= np.median(level[pre])-6
    return strong.sum() >= .5*rate*(b-a-.5)


def fall(u, level, t, db, i, j, steady, all_clicks):
    k = np.searchsorted(u, t[i])
    if k < 18:
        return None
    gaps = np.diff(u[k-18:k])
    pace = np.median(gaps)
    if gaps.min() < max(.22, pace/steady) or gaps.max() > min(2, pace*steady):
        return None
    ref = np.median(level[k-17:k-8])
    if ref < 36:
        return None
    if all_clicks:
        p = np.searchsorted(t, u[k-17])
        x, y = t[p:j+1], db[p:j+1]
    else:
        x = np.r_[u[k-17:k], t[i:j+1]]
        y = np.r_[level[k-17:k], db[i:j+1]]
    start = np.searchsorted(x, u[k-8])
    for h in np.flatnonzero(y[start:] <= ref-12) + start:
        stop = np.searchsorted(x, x[h]+.7, side='right')
        if stop > h+1 and np.median(y[h+1:stop]) <= ref-12:
            return bool(np.any(y[max(0, h-2):h] > ref-4))
    return False


def same(x, y, need):
    return min(len(x), len(y)) >= need and np.sum(abs(x - y[nearest(y, x)]) <= .003) >= need


def unique_buzzes(events, merge):
    kept = []
    for e in sorted(events, key=lambda a: a['db'], reverse=True):
        x = e['times']
        if merge and any(e['side'] == f['side'] and x[0] <= f['times'][-1] and
                         x[-1] >= f['times'][0] and same(x, f['times'], 6) for f in kept):
            continue
        kept.append(e)
    return kept


def pauses(u, level, t, db, starts, mode):
    if len(u) < 13:
        return []
    x, y = (t, db) if mode == 'beam usual' else (u, level)
    base = med(u, level, x, 20 if mode == '40s usual' else 10)
    m = y > base-8
    x = x[m]
    a = np.flatnonzero((np.diff(x) >= 5) & (np.diff(x) <= 40))
    result = []
    for i in a:
        l, r = x[i:i+2]
        lo = np.searchsorted(x, l-20)
        hi = np.searchsorted(x, r+20, side='right')
        if i-lo+1 < 8 or hi-i-1 < 5:
            continue
        pre = level[interval(u, l-20, l+.00001)]
        if mode == 'two flanks':
            pre = np.r_[pre, level[interval(u, r, r+20)]]
        if len(pre):
            hit = any(l-1 <= s < r for s in starts)
            result.append((np.median(pre), l, r, hit, x[lo:hi]))
    return result


def sample(f, w, t, db, u, level, i, j):
    a = t[i]
    pre = interval(u, a-20, a)
    before = np.median(level[pre]) if len(level[pre]) else np.nan
    prior = np.flatnonzero((t < a) & (t >= a-6))[-14:]
    def pairs(ids):
        return ' '.join(f'{t[k]-a:+.3f}/{db[k]:.1f}' for k in ids)
    return (f'{f.parent.name}/{f.stem} whale {int(w)} t0={a:.3f}s row={t[j]-a:.2f}s n={j-i+1} '
            f'usual={before:.1f} row={np.median(db[i:j+1]):.1f} drop={before-np.median(db[i:j+1]):.1f} dB\n'
            f'  before {pairs(prior)}\n  onset  {pairs(range(i,min(j+1,i+20)))}\n'
            f'  middle {pairs(range(max(i,(i+j)//2-4),min(j+1,(i+j)//2+5)))}')


# Vary one decision at a time; each row of answers is computed independently of other recordings.
VARIANTS = {'base': {}, 'ratio 1.20': {'factor': 1.2}, 'ratio 1.50': {'factor': 1.5},
            'core only': {'core': True}, 'no beam merge': {'merge': False},
            'count pace': {'count_rate': True}, 'narrow steady': {'steady': 1.25},
            'wide steady': {'steady': 2.}, 'all fall clicks': {'all_clicks': True},
            'short loud': {'half': 10}, 'allow edges': {'edges': True},
            'one anchor': {'minimum': 1}, 'beam usual': {}, 'two flanks': {},
            '40s usual': {}, 'JAX/WIL out': {}, 'tight match': {'tol': .003},
            'short echoes': {'limit': .15}}


def analyze(f, z, day, place, variants, counts, samples):
    aims, clicks, heard = z['aims'], z['clicks'], z['heard']
    heard = heard[(heard[:, 2] >= 7) & (heard[:, 4] >= .7)]
    data = {}
    for b, (w, side, l, r) in enumerate(aims):
        if side and not place:
            continue
        t, db = heard[heard[:, 0] == b, 1:3].astype(float).T
        if np.any(np.diff(t) < 0):
            order = np.argsort(t)
            t, db = t[order], db[order]
        data[b] = (t, db)
    special = day[0].startswith(('JAX', 'WIL'))
    for (tol, limit), names in variants.items():
        beams, tracks = {}, {}
        for b, (w, side, l, r) in enumerate(aims):
            if side:
                continue
            t, db = data[b]
            u0 = np.sort(clicks[clicks[:, 0] == w, 1])
            idx = anchors(t, u0, tol)
            ok = clean(t, t[idx], limit)
            a = idx[ok[idx]]
            tracks[w] = t[idx], t[a], db[a]
            beams[b] = t[ok], db[ok]
        for b in data:
            w, side, l, r = aims[b]
            if side:
                t, db = data[b]
                ok = clean(t, tracks[w][0], limit)
                beams[b] = t[ok], db[ok]
        loud_cache, row_cache, pause_cache, event_cache = {}, {}, {}, {}
        for name in names:
            opts = VARIANTS[name]
            if special and name == 'JAX/WIL out':
                continue
            stats = counts[name][(day, place)]
            events = []
            for b, (t, db) in beams.items():
                w, side, l, r = aims[b]
                _, u, level = tracks[w]
                side = int(side != 0)
                if place:
                    key = (w, l, r, opts.get('half', 20), opts.get('minimum', 8), opts.get('edges', False))
                    if key not in loud_cache:
                        grid = np.arange(l+.5, r)
                        loud = med(u, level, grid, key[3], key[4]) >= 36
                        if not key[-1]:
                            loud &= (grid >= u[0]) & (grid <= u[-1]) if len(u) else False
                        loud_cache[key] = loud
                    loud = loud_cache[key]
                    stats[side] += loud.sum()/3600
                rk = b, opts.get('factor', 1.3), opts.get('core', False)
                if rk not in row_cache:
                    row_cache[rk] = rows(t, *rk[1:])
                for i, j in row_cache[rk]:
                    ek = b, i, j, opts.get('count_rate', False), opts.get('steady', 1.5), opts.get('all_clicks', False)
                    if ek not in event_cache:
                        continued = continuing(u, level, t, db, i, j, ek[3])
                        result = None if side or special else fall(u, level, t, db, i, j, *ek[-2:])
                        event_cache[ek] = dict(b=b, i=i, j=j, times=t[i:j+1], db=np.median(db[i:j+1]),
                                               side=side, continued=continued, result=result)
                    e = event_cache[ek]
                    events.append((e, bool(place and 0 <= int(t[i]-l) < len(loud) and loud[int(t[i]-l)])))
            loud_ids = {id(e) for e, is_loud in events if is_loud}
            starts = defaultdict(list)
            for e in unique_buzzes([e for e, _ in events], opts.get('merge', True)):
                b, side = e['b'], e['side']
                if not side:
                    starts[b].append(e['times'][0])
                for case in range(1 if e['continued'] else 2):
                    if id(e) in loud_ids:
                        stats[2+case*2+side] += 1
                    if e['result'] is not None:
                        stats[6+case*2:8+case*2] += [e['result'], 1]
                if name == 'base' and not side and id(e) in loud_ids:
                    w = aims[b, 0]
                    samples.append(sample(f, w, *beams[b], *tracks[w][1:], e['i'], e['j']))
            possible = []
            for b, (t, db) in beams.items():
                w, side = aims[b, :2]
                if side:
                    continue
                mode = name if name in ('beam usual', 'two flanks', '40s usual') else 'base'
                key = b, tuple(starts[b]), mode
                if key not in pause_cache:
                    pause_cache[key] = pauses(*tracks[w][1:], t, db, starts[b], mode)
                possible.extend(pause_cache[key])
            kept = []
            for db, left, right, hit, x in sorted(possible, reverse=True, key=lambda p:p[0]):
                if opts.get('merge', True) and any(min(right, r) > max(left, l) and same(x, y, 4) for l, r, y in kept):
                    continue
                kept.append((left, right, x))
                if db >= 25:
                    idx = np.searchsorted(BINS, db, side='right') - 1
                    stats[10+2*idx:12+2*idx] += [hit, 1]


def metrics(a):
    main, side = a[:, :2].sum(axis=0)
    rates = [(a[:, 2+i].sum()/main - a[:, 3+i].sum()/side) for i in (0, 2)]
    fractions = [(a[a[:, i+1] > 0, i] / a[a[:, i+1] > 0, i+1]).mean() for i in (6, 8)]
    p = a[:, 16:].reshape(-1, 2).sum(axis=0)
    return [*rates, *(100*np.array(fractions)), 100*p[0]/p[1]]


def ci(x, func):
    rng = np.random.default_rng(50173)
    boot = []
    for _ in range(40):
        draws = x[rng.integers(len(x), size=(250, len(x)))].sum(axis=1)
        boot.extend(func(draws))
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    return f'{func(x.sum(axis=0, keepdims=True))[0]:.2f} [{lo:.2f}, {hi:.2f}]'


def percent(x):
    return 100*x[:, 0]/x[:, 1]


def rate(x):
    return x[:, 2]/x[:, 0] - x[:, 3]/x[:, 1]


def report(counts, nfiles, samples):
    lines = []
    out = lines.append
    out(f'{sum(nfiles.values())}/735 recordings on {len(counts["base"])} recorder-days; {dict(nfiles)}')
    out('95% percentile intervals: 10,000 draws of entire recorder-days with replacement, seed 50173.')
    out('Q1: on-axis minus off-axis per loud hour; counts and hours shown on / off.')
    base = counts['base']
    for place in ['Gulf', *PLACES]:
        a = np.array([v for (_, p), v in base.items() if p and (place == 'Gulf' or place == p)])
        for c, label in enumerate(['all', 'no continuation']):
            x = a[a[:, 0] > 0][:, [0, 1, 2+c*2, 3+c*2]]
            h, s, on, off = x.sum(axis=0)
            out(f'{place:9} {label:15} {ci(x, rate)}  {on:.0f}/{h:.3f} h vs {off:.0f}/{s:.3f} h; {len(x)} days')
    a = np.array(list(base.values()))
    out('Q2: % at once, mean of daily fractions; counts are pooled, not the estimand.')
    for c, label in enumerate(['all', 'no continuation']):
        i = 6+c*2
        x = a[a[:, i+1] > 0, i:i+2]
        out(f'{label:15} {ci(np.column_stack((x[:,0]/x[:,1], np.ones(len(x)))), percent)}; '
            f'{int(x[:,0].sum())}/{int(x[:,1].sum())}, {len(x)} days')
    out('Pauses: % with a buzz, pooled over pauses; includes JAX and WIL.')
    for label, x in [('>=36', a[:, 16:].reshape(len(a), -1, 2).sum(axis=1)),
                     *[(f'{lo}-{hi}', a[:, 10+2*i:12+2*i]) for i,(lo,hi) in enumerate(zip(BINS,BINS[1:]))]]:
        x = x[x[:,1] > 0]
        out(f'{label:6} {ci(x, percent)}; {int(x[:,0].sum())}/{int(x[:,1].sum())}, {len(x)} days')
    out('\nDecisions and sensitivity: rates all/filtered, daily % all/filtered, loud pause %. Absolute estimates, not deltas.')
    for name, result in counts.items():
        out(f'{name:17} ' + ' '.join(f'{v:7.2f}' for v in metrics(np.array(list(result.values())))))
    out('Day = recorder + UTC date in recording name. Match tracker pulses to nearest eligible on-axis click within 8 ms (tight: 3).')
    out('Echo delays 7.5–350 ms (short: 150), three votes among preceding/following three matched parents. Test even tracker-listed echoes.')
    out('Gap similarity = larger/smaller <=1.30. Use whole valid rows (core: just qualifying windows), joining gaps <2 s.')
    out('Same buzz = overlap and >=6 coincidences within 3 ms; retain highest median dB, controls separate. Same pause = overlap and >=4 shared flank clicks; retain louder.')
    out('Loud seconds: midpoint between first and last clean anchor, >=8 anchors in +/-20 s (short: +/-10; allow edges: full beam; one anchor: minimum 1).')
    out('Buzz onset determines loudness. Controls use parent loud time and pre-level, with total side beam-hours as denominator.')
    out('Continuation: clicks from +0.5 s through end, >=pre-median minus 6; rate vs half reciprocal median gap in preceding 20 s (alt count/20).')
    out('Steady: 18 consecutive matched clean anchors before onset, each gap 0.22–2 s and within factor 1.5 of median (narrow 1.25, wide 2).')
    out('Use nine before last eight for reference. Scan last eight anchors then all clean row clicks (alt all clean beam clicks throughout).')
    out('First >=12 dB drop with >=1 following click and following median through +0.7 s still down within buzz; at once if either prior two within <4 dB. No fall = no.')
    out('Usual = clean matched anchors > median +/-10 s minus 8 dB (alternatives +/-20 or all clean beam clicks against same anchor baseline).')
    out('Count flanking endpoints in 8 and 5, use median matched levels in 20 s before gap incl. left endpoint (alt both flanks). Buzz starts in [left-1,right).')
    out('\nTen random loud Gulf detections, without replacement, seed 625; relative seconds/dB after echo removal.')
    for i in np.random.default_rng(625).choice(len(samples), 10, replace=False):
        out(samples[i])
    return '\n'.join(lines)+'\n'


def main():
    assert rows(np.arange(12)*.1, 1.3, False) == [(0, 11)]
    assert not rows(np.arange(12)*.16, 1.3, False)
    test = np.arange(10.)
    assert np.array_equal(clean(np.sort(np.r_[test, test+.05]), test, .35), np.tile([True, False], 10))
    files = sorted(FOLDER.glob('*/*.npz'))
    assert len(files) == 735
    excluded = exclusions()
    variants = defaultdict(list)
    counts = {}
    for key, opts in VARIANTS.items():
        variants[opts.get('tol', .008), opts.get('limit', .35)].append(key)
        counts[key] = defaultdict(lambda: np.zeros(22))
    nfiles = Counter()
    samples = []
    for f in files:
        rec = f.parent.name
        day = rec, f.stem.split('.')[1][:8]
        if day in excluded:
            continue
        place = next((p for p, names in PLACES.items() if rec in names), '')
        nfiles[place or 'Outside'] += 1
        with np.load(f) as z:
            analyze(f, z, day, place, variants, counts, samples)
    text = report(counts, nfiles, samples)
    (HERE/'recount.txt').write_text(text)
    print(text)


if __name__ == '__main__':
    main()

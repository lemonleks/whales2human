"""Independent reconstruction from source, without importing score.py."""
import argparse
import csv
import math
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.optimize import root
from scipy.special import expit

# Local time in seconds at a common grid tick = grid - offset/100.
OFFSETS = {'119a': 0, '119b': 187017, '061b': 0, '061c': 383384, '078a': 0,
           '078c': 246684, '090a': 0, '090b': 144972, '091a': 0, '091b': 201147}
STOP = {'119a': 33440, '119b': 31590, '061b': 26800, '078a': 35570, '090b': 32455}
NS = 10**9


def read(d, march_cs):
    records = {('sw' + ('14' if k.startswith('119') else '15') + '_' + k): {}
               for k in OFFSETS}
    with (d/'clall.txt').open() as stream:
        next(stream)
        for line, row in enumerate(stream, 2):
            _, stamp, tag, _ = row.split()
            tag = tag.strip('"')
            if tag in records:
                local = Decimal(stamp)
                lag = OFFSETS[tag[-4:]]
                if tag.endswith('078c') and local >= Decimal('16346.25'):
                    lag += march_cs
                key = round(local*NS) + lag*10**7
                records[tag].setdefault(key, line)
    return {tag[-4:]: marks for tag, marks in records.items()}


def shared(x, y):
    veto = set()
    for i in range(len(x)-4):
        for j in range(bisect_left(y, x[i]-3*NS), min(len(y)-4, bisect_right(y, x[i]+3*NS))):
            lag = [y[j+k]-x[i+k] for k in range(5)]
            if all(abs(r-s) <= 3000000 for r, s in pairwise(lag)):
                end = max(x[i+4], y[j+4])
                veto.update(range(-(-end//NS)+5, end//NS+56))
    return veto


def block(ticks, end):
    gaps = [(ticks[i]-ticks[i-1], ticks[i]) for i in
            range(max(1, bisect_right(ticks, end-10*NS)), bisect_right(ticks, end))]
    kept = [(g, t) for g, t in gaps if 280000000 <= g <= 1500000000]
    if len(kept) >= 6 and kept[-1][1] >= end-2*NS:
        return median(g for g, _ in kept), kept[-1][1]


def turn(a, b):
    return math.remainder(a-b, 360)


def rebuild(d, a, b, marks, holes, early):
    x, y = sorted(marks[a]), sorted(marks[b])
    veto = shared(x, y)
    year = '14' if a[:3] == '119' else '15'
    data = {k: loadmat(d/'S06'/f'sw{year}_{k}prh10.mat', squeeze_me=True,
                       variable_names=['p','head','pitch']) for k in [a, b]}

    def local(k, t):
        cs = 100*t-OFFSETS[k]
        if k in holes and cs >= holes[k][0]:
            cs -= holes[k][1]
        return cs

    def covered(k, t):
        if k not in holes:
            return True
        split, _ = holes[k]
        return 100*t-OFFSETS[k] < split or local(k, t-15)//10 - 9 >= (split+9)//10

    def state(k, t):
        j = local(k, t)//10
        assert 9 <= j < len(data[k]['p'])
        z, h, p = (data[k][field][j-9:j+1] for field in ['p', 'head', 'pitch'])
        return (math.fsum(z)/10, math.degrees(math.atan2(math.fsum(map(math.sin, h)),
                                                        math.fsum(map(math.cos, h)))),
                math.degrees(math.fsum(p)/10))

    if a < b and not holes:
        # Same time on both tags. Check distinct dives independently of clicks.
        start = (OFFSETS[b]+99)//100 + 1
        end = min((OFFSETS[k]+min(len(data[k]['p']), 10*STOP.get(k, 99999))*10)//100
                  for k in [a, b])
        times = np.arange(start, end, 10)
        depth = [data[k]['p'][(100*times-OFFSETS[k])//10] for k in (a,b)]
        print(a, b, 'aligned depth gaps >100 m', (abs(depth[1]-depth[0]) > 100).sum(),
              'of', len(times))

    def stop(k):
        n = min(len(data[k]['p']), 10*STOP.get(k, 99999))
        return OFFSETS[k] + n*10 + holes.get(k, (0, 0))[1]

    for t in range(0, (min(stop(a), stop(b))+99)//100, 10):
        if early and '078c' in (a, b) and (t+10)*100 >= 246684+1634625:
            break
        if t in veto or not (covered(a, t-5) and covered(b, t) and covered(b, t+10)):
            continue
        history = [block(seq, (t-lag)*NS) for seq in (x, y) for lag in (15, 5)]
        if not all(history):
            continue
        both = [state(k, s) for k, s in [(a, t-5), (b, t)]]
        (za, ha, pa), (zb, hb, pb) = both
        gap = abs(turn(ha, hb))
        if min(za, zb)<100 or max(abs(pa),abs(pb))>45 or not 20<=gap<=160:
            continue
        features = [za, zb, abs(za-zb), pa, pb, gap]
        for k, s, (depth, head, _) in zip([a,b], [t-5,t], both):
            for lag in (5,15):
                z, h, _ = state(k, s-lag)
                # Opposite sign and no division by lag vanish on standardization.
                features += [z-depth, math.copysign(1,turn(ha,hb))*turn(h,head)]
        prior = abs(turn(ha,state(b,t-5)[1])) - gap
        features += [prior] + [math.log(history[i][0]) for i in [0,2,3]]
        change = gap-abs(turn(ha, state(b,t+10)[1]))
        lo, hi = sorted([history[1][0], history[3][0]])
        key = (a,b,t,marks[a][history[1][1]],marks[b][history[3][1]])
        yield key, features, int(hi*10 <= lo*11), change


def fit(x, target, day, train, test):
    counts = Counter(day[train])
    wt = np.array([1/counts[k] for k in day[train]])
    wt /= wt.sum()
    centered = x - np.average(x[train], axis=0, weights=wt)
    sd = np.sqrt(np.average(centered[train]**2, axis=0, weights=wt))
    design = np.column_stack([centered/sd, np.ones(len(day))])

    def gradient(coef):
        residual = expit(design[train] @ coef)-target[train]
        return (wt*residual) @ design[train] + .02*np.r_[coef[:-1], 0.]

    result = root(gradient, np.zeros(design.shape[1]), tol=1e-11)
    assert max(abs(result.fun)) < 1e-9
    return expit(design[test] @ result.x)


def main(d, files, clock):
    march_cs = {'9': 900, 'both': 1123, '17': 1700}.get(clock, 0)
    holes = {'091a': (643240, 1123)} if clock else {}
    if march_cs:
        holes['078c'] = (1634625, march_cs)
    marks = read(d, march_cs)
    rows = [r for a in OFFSETS for b in OFFSETS if a != b and a[:3] == b[:3]
            for r in rebuild(d, a, b, marks, holes, clock == 'early')]
    keys, features, flags, change = zip(*rows)
    recorded = {}
    for path in files:
        with open(path, newline='') as stream:
            for row in csv.DictReader(stream):
                key = (row['a'], row['b'], int(row['t']), int(row['line_a']), int(row['line_b']))
                assert key not in recorded
                recorded[key] = row
    assert len(keys) == len(recorded) and set(keys) == set(recorded)
    days = np.array([k[0][:3] for k in keys])
    closer = (np.array(change)>0).astype(float)
    x, m = np.array(features), np.array(flags)
    p, q = np.empty(len(keys)), np.empty(len(keys))
    losses = []
    for day in ('119','061','078','090','091'):
        use = days == day
        train = (~use) & (days != '091')
        p[use] = fit(x, closer, days, train, use)
        q[use] = fit(x, m, days, train, use)
        step = .4*(p[use]-p[use]**2)*(m[use]-q[use])
        resid = p[use]-closer[use]
        losses.append([np.mean(resid**2), np.mean((resid+step)**2)])
    adj = p + .4*p*(1-p)*(m-q)
    for col, values in [('match', m), ('closer', closer), ('change', change),
                        ('p', p), ('q', q), ('updated', adj), ('base_loss', (closer-p)**2),
                        ('cue_loss', (closer-adj)**2)]:
        np.testing.assert_allclose([float(recorded[k][col]) for k in keys],
                                   values, rtol=0, atol=1e-8)
    print('Confirmed', len(keys), 'rows. Development:', np.mean(losses[:4], axis=0),
          'April 1:', np.array(losses[-1]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('files', nargs='+')
    parser.add_argument('--clock', choices=('april', 'early', '9', 'both', '17'))
    args = parser.parse_args()
    main(args.root, args.files, args.clock)

"""Independent raw reconstruction and refit. Does not import the analysis."""
import csv
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        head, *body = csv.reader(f)
    return [dict(zip(head, r, strict=True)) for r in body]


def records(folder):
    for name, base in [('repo', ROOT), ('inputs', folder)]:
        for line in (HERE/f'{name}.sha256').read_text().splitlines():
            pin, rel = line.split()
            assert hashlib.sha256((base/rel).read_bytes()).hexdigest() == pin
    calls = table(folder/'S19A/dswp-2014-2016-retagged-maor-2025.csv')
    faults = table(HERE.parent/'pressure-faults/faults.csv')
    bad = {int(r['line']) for r in table(HERE.parent/'s19a-rows/rows.csv')}
    deploy = table(HERE.parent/'behaviour-labels/deployments.csv')
    ticks = {}
    for tag in 'sw14_119a sw14_119b sw15_061b sw15_078a sw15_078b sw15_078c sw15_085a sw15_090a sw15_090b sw15_100b'.split():
        m = loadmat(folder/f'S06/{tag}prh10.mat', squeeze_me=True, variable_names=['fs', 'p', 'A'])
        assert m['fs'] == 10
        z, a = m['p'].astype(float), m['A'].astype(float)
        span, = [r for r in deploy if r['tag'] == tag]
        lo, hi = [int(span[s+'_whale_s'])*10 for s in ('on', 'off')]
        # All ten conservative cutoffs come before or at the reader's END.
        limits = (ROOT/'tools/s06.py').read_text().split('END = {')[1].split('}')[0]
        bound = re.search(f'"{tag}": (\\d+)', limits)
        assert not bound or hi <= 10*int(bound[1])
        if tag == 'sw15_078c':
            hi = min(hi, 163460)
        for f in faults:
            if f['tag'] == tag:
                left, right = (round(float(f[s])*10) for s in ('start_s', 'end_s'))
                z[max(0, left-10):right+11] = np.nan

        # Bin by first clock tick on or after a mark, independently of eligibility.
        bins = defaultdict(lambda: np.zeros(2, dtype=int))
        for j, row in enumerate(calls, 2):
            if (row['Tag'][2:] != tag[5:] or not row['Focal']
                    or j in bad or float(row['nClicks']) < 3):
                continue
            k = int(np.ceil((float(row['TsTo'])+float(row['Duration']))/10))
            bins[k][int(float(row['Focal']))] += 1

        for k in range(31, (min(hi, len(z))-1)//100-2):
            i = k*100
            if i-3100 < lo or not np.isfinite(z[i-3100:i+301]).all():
                continue
            rev = z[i-1200:i+1][::-1]
            depths = rev[:301:10]
            if min(depths) < 10 or max(depths) > 400 or max(depths)-min(depths) > 2:
                continue
            past = sum(bins[q] for q in range(k-30, k))
            vectors = a[i-99:i+1]
            if not past.any() or not np.isfinite(vectors).all():
                continue
            height = max(rev[:101])-rev[0]
            gap = (vectors[50:]-vectors[:50]).sum(0)/50
            x = [rev[0], *(rev[0]-rev[s] for s in (20, 100, 300, 1200)),
                 sum(abs(x-y) for x, y in zip(depths, depths[1:])), height,
                 height >= .5, min(rev[::10]) < 10, np.sqrt(vectors.var(0).sum()),
                 np.sqrt(gap @ gap), *np.log(1+past), bins[k][1] > 0,
                 bins[k][0] > 0, bins[k-6][0] > 0]
            side = run = 0
            for d in z[i+1:i+301]:
                s = int(d <= z[i]-2)-int(d >= z[i]+2)
                run = run+1 if s and s == side else int(s != 0)
                side = s
                if run == 10:
                    break
            ticks[tag, k] = x, (side if run == 10 else 0)
    return ticks


def balance(tags):
    mass = np.zeros(len(tags))
    for day in np.unique([s[:-1] for s in tags]):
        group = [t for t in set(tags) if t[:-1] == day]
        for tag in group:
            mass[tags == tag] = 1/len(group)/(tags == tag).sum()
    return mass  # total one per date


def solve(x, y, train, tags):
    w = balance(tags[train])
    avg = np.average(x[train], axis=0, weights=w)
    sd = np.sqrt(np.average((x[train]-avg)**2, axis=0, weights=w))
    keep = sd > 1e-12
    v = ((x-avg)[:, keep]/sd[keep]).clip(-4, 4)
    design = np.c_[v, np.ones(len(v))]
    signed = design[train]*(1-2*y[train, None])

    def objective(b):
        a = signed @ b
        penalty = np.r_[b[:-1], 0.]
        return (10*w @ np.logaddexp(0, a)+penalty @ b/2,
                (10*w*expit(a)) @ signed + penalty)

    res = minimize(objective, np.zeros(design.shape[1]), jac=True,
                   method='BFGS', tol=1e-10)
    assert np.max(np.abs(res.jac)) < 1e-6
    return expit(design[~train] @ res.x)


def refit(x, y, tags, dates):
    p = np.empty((len(y), 3))
    for date in np.unique(dates):
        for j, extra in enumerate(([], [14], [15])):
            p[dates == date, j] = solve(x[:, [*range(14), *extra]], y, dates != date, tags)
    return p


def audit(folder, saved):
    ticks = records(folder)
    rows = [r.split() for r in saved.read_text().splitlines() if r.startswith('case sw')]
    assert len(rows) == len(ticks) == 194
    assert set((r[1], int(r[2])) for r in rows) == set(ticks)
    tags = np.array([key[0] for key in ticks])
    dates = np.array([t[:-1] for t in tags])
    x = np.array([a for a, s in ticks.values()], float)
    y = np.array([int(s == 1) for a, s in ticks.values()])
    p = refit(x, y, tags, dates)
    by_key = dict(zip(ticks, p))
    for row in rows:
        key = row[1], int(row[2])
        assert int(row[3]) == ticks[key][0][14] and int(row[4]) == ticks[key][1]
        np.testing.assert_allclose(by_key[key], list(map(float, row[7:10])), atol=2e-7, rtol=0)
    print('Matched tick keys, flags, crossings and B/C/L probabilities within 2e-7')
    print('tag ticks marked rises hits_B hits_C')
    for tag in sorted(set(tags)):
        take = tags == tag
        print(tag, sum(take), int(x[take, 14].sum()), y[take].sum(),
              *((p[take & (y == 1)] >= .5).sum(0)[:2]))
    loss = (p-y[:, None])**2
    print('date ticks B C L')
    for name in [*np.unique(dates), 'all']:
        mask = dates == name if name != 'all' else np.ones(len(y), bool)
        d = np.average(loss[mask], axis=0, weights=balance(tags[mask]))
        print(name, sum(mask), *(f'{v:.6f}' for v in d))

    print('refit omitting date / B C L')
    for date in np.unique(dates):
        use = dates != date
        held = refit(x[use], y[use], tags[use], dates[use])
        d = np.average((held-y[use, None])**2, weights=balance(tags[use]), axis=0)
        print('omit-'+date, *(f'{v:.6f}' for v in d))
    print('mark model hits false_alarms misses correct_negatives')
    for mark in (0, 1):
        use = x[:, 14] == mark
        for j, name in enumerate(('B', 'C', 'L')):
            pos, up = p[use, j] >= .5, y[use] == 1
            print(mark, name, sum(pos & up), sum(pos & ~up), sum(~pos & up), sum(~pos & ~up))


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]))

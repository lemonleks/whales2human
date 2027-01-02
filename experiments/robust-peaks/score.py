"""Prospective paired-group tests. Only aggregated reports leave this folder."""
from itertools import combinations
import json
import sys

from run import GRID, HERE, REF, hashes, panel
import numpy as np

import audit
import verify

CELLS = [m+'/'+f for m in panel.MODES for f in ('W2', 'P5')]
PRIMARY = CELLS[2:6]


def tally(labels, times, true, f):
    first = 2*f
    forms = first+np.arange(2)
    got = labels[:, 2+forms] >= 0
    stamps = times[:, 2+forms].astype(int)
    ideal = true[:, forms]
    dif = np.diff(stamps, axis=2)
    gaps = np.diff(ideal, axis=2)
    hit = labels[:, 2+forms] == forms
    values = {}
    for i, j in combinations(range(4), 2):
        bad = np.sign(dif[:, :, i]-dif[:, :, j]) != np.sign(gaps[:, :, i]-gaps[:, :, j])
        values['s'+str(i+1)+str(j+1)] = (bad & got).sum(1)
        hit &= ~bad
    status = np.where(hit, 'C', np.where(got, 'W', 'R'))
    for a in 'RCW':
        for b in 'RCW':
            values[a+b] = (status[:, 0] == a) & (status[:, 1] == b)
    span = abs(dif.sum(2)-gaps.sum(2)) <= 8
    values.update(pairs=values['CC'], forward=values['CR'], reverse=values['RC'],
                  refused=values['RR'], wrong=(got & ~hit).any(1), right=hit.sum(1),
                  span_ok=(got & span).sum(1), abstain=(~got).sum(1),
                  issued_f=got[:, 0], issued_r=got[:, 1],
                  swap_f=labels[:, 26+first] >= 0, swap_r=labels[:, 27+first] >= 0,
                  background=labels[:, 0] >= 0, edges=labels[:, 1] >= 0)
    for k in range(5):
        values['miss'+str(1+k)] = (labels[:, 6+forms*5+k] >= 0).sum(1)
    return {k: a.astype(int) for k, a in values.items()}


def read(split, names):
    with np.load(HERE/(split+'.npz'), allow_pickle=False) as archive:
        assert archive['modes'].tolist() == list(panel.MODES)
        methods = archive['names'].tolist()
        rows = [methods.index(name) for name in names]
        y, t = archive['y'][rows], archive['t'][rows]
        truth, support = archive['truth'], archive['support']
    n = panel.N[split]
    assert len(truth) == n and support.shape == (n, 2, 4, 4, 5)
    results, raw = {}, {}
    flags = {name: {} for name in (*names, 'common', 'ceiling')}
    for k, name in enumerate(names):
        results[name], raw[name] = {}, {}
        for j in range(4):
            labels, times = y[k, :, j], t[k, :, j]
            cells = verify.cell(labels, times, truth)
            for f, (counts, flags2, failures) in enumerate(cells):
                key = CELLS[j*2+f]
                r = tally(labels, times, truth, f)
                c = {a: int(b.sum()) for a, b in r.items()}
                assert c == counts and np.array_equal(r['CC'], flags2)
                safety, failed = audit.assess(c, n)
                assert sorted(failed) == failures
                results[name][key] = dict(counts=c, failed=failures,
                                          excess_pp=float(max(0, *safety.values())))
                raw[name][key] = r
                flags[name][key] = r['CC']
    for j in range(4):
        alt = verify.oracle(y[1:4, :, j], t[1:4, :, j], truth)
        for f, (joint, either) in enumerate(alt):
            key = CELLS[j*2+f]
            rows = [raw[k][key] for k in ('B', 'R', 'S')]
            both = np.maximum.reduce([r['CC'] for r in rows])
            forward = np.maximum.reduce([r['CC']+r['CR']+r['CW'] for r in rows])
            reverse = np.maximum.reduce([r['CC']+r['RC']+r['WC'] for r in rows])
            assert np.array_equal(joint, both) and np.array_equal(either, forward*reverse)
            assert np.all(joint <= either)
            flags['common'][key] = both
            flags['ceiling'][key] = forward*reverse
    return results, flags, raw, support


def diagnose(flags, support):
    detail = {}
    for j, key in enumerate(CELLS):
        x = support[:, 0, j//2, 2*(j%2):2*(j%2)+2]
        failed = flags['ceiling'][key] == 0
        edge = x[:, :, [0, 4]].min((1, 2))
        middle = x[:, :, 1:4].min((1, 2))
        category = (edge < 4.25).astype(int) + 2*(middle < 4.25)
        tally4 = np.bincount(category[failed], minlength=4)
        counts = [0]*4
        absent = 0
        for group in x[failed].tolist():
            low = [k for row in group for k in range(5) if row[k] < 4.25]
            counts[int(bool({0, 4}.intersection(low)))+2*int(bool({1, 2, 3}.intersection(low)))] += 1
            absent += any(row[k] == 0 for row in group for k in (0, 4))
        assert counts == tally4.tolist() and absent == int((edge[failed] == 0).sum())
        detail[key] = dict(failed=int(failed.sum()), neither=counts[0], edge=counts[1],
                           middle=counts[2], both=counts[3], no_edge_at_search=absent)
    return detail


def select(results, flags, support):
    ranking = {}
    for name in GRID:
        excess = max(v['excess_pp'] for v in results[name].values())
        gain = min(int((flags[name][k]-flags['ceiling'][k]).sum()) for k in PRIMARY)
        failures = sum(len(v['failed']) for v in results[name].values())
        ranking[name] = [excess, -gain, failures, -int(name[1:])]
    winner = min(GRID, key=ranking.get)
    return dict(winner=winner, hashes=hashes(), minimize=ranking,
                diagnosis=diagnose(flags, support), totals=totals(flags), results=results)


def totals(flags):
    return {name: {k: int(v.sum()) for k, v in cells.items()}
            for name, cells in flags.items()}


def draws(n):
    rng = np.random.default_rng(17562401)
    parts = [2*rng.integers(0, n//2, (10000, n//2))+j for j in range(2)]
    idx = verify.samples(n)
    for parity, part in enumerate(parts):
        assert np.array_equal(part, idx[:, parity::2])
    return idx


def weights(idx):
    n = idx.shape[1]
    return np.array([np.bincount(row, minlength=n) for row in idx], dtype=float)


def interval(a, count, n):
    return [100*float(z)/n for z in (a, *np.quantile(count, [.025, .975]))]


def compare(a, b, idx, w):
    n = len(a)
    d = a-b
    lost = int(((a == 0) & (b == 1)).sum())
    gained = int(((a == 1) & (b == 0)).sum())
    values = interval(int(d.sum()), w@d, n)
    np.testing.assert_allclose([lost, gained, *values], verify.paired(a, b, idx),
                               rtol=0, atol=1e-8)
    return dict(lost=lost, gained=gained, pp=values)


def contrast(flags, a, b, idx, w):
    out = {k: compare(flags[a][k], flags[b][k], idx, w) for k in CELLS}
    x, y = [np.column_stack([flags[n][k] for k in PRIMARY]) for n in (a, b)]
    d = x-y
    v = interval(d.sum(0).min(), (w@d).min(1), len(x))
    np.testing.assert_allclose(v, verify.worst(x, y, idx), rtol=0, atol=1e-8)
    out['minimum_pp'] = v
    return out


def rates(raw, flags, w):
    # Pointwise percentages. Include the same group in each paired direction.
    n = w.shape[1]
    columns, keys = [], []
    for name in flags:
        for key in CELLS:
            columns.append(flags[name][key])
            keys.append(name+'/'+key+'/pairs')
            if name in raw:
                r = raw[name][key]
                columns.extend([(r['swap_f']+r['swap_r'])/2, r['abstain']/2,
                                sum(r['miss'+str(i)] for i in range(1, 6))/10,
                                r['wrong'], r['edges'], r['background']])
                keys.extend(name+'/'+key+'/'+x for x in
                            ('swap', 'abstain', 'false', 'wrong', 'edges', 'background'))
                for i in range(1, 6):
                    columns.append(r['miss'+str(i)]/2)
                    keys.append(name+'/'+key+'/miss'+str(i))
    X = np.column_stack(columns)
    limits = np.quantile(w@X, [.025, .975], axis=0)
    return {k: (100*np.array([x, *ci])/n).round(6).tolist()
            for k, x, ci in zip(keys, X.sum(0), limits.T, strict=True)}


def levels(flags, support, winner, idx):
    out = {}
    floor = int(winner[1:])/100
    for p, label in enumerate(('low', 'high')):
        # Each stratum uses its own columns of the original shared draws.
        sub = idx[:, p::2]//2
        w = weights(sub)
        cells = out[label] = {}
        for j, k in enumerate(CELLS):
            a, b = [flags[name][k][p::2] for name in (winner, 'ceiling')]
            rec = cells[k] = compare(a, b, sub, w)
            rec.update(n=len(a), H=int(a.sum()), ceiling=int(b.sum()))
            z = support[p::2, :, j//2, 2*(j%2):2*(j%2)+2]
            ok = z.min((2, 3)) >= [4.25, floor]
            for state, use in [('gain', a>b), ('loss', a<b), ('both', a*b > 0),
                               ('neither', a+b == 0)]:
                count = np.bincount((ok[:, 0]+2*ok[:, 1])[use], minlength=4)
                alt = [0]*4
                for source in z[use].tolist():
                    old, new = (min(v for row in s for v in row) for s in source)
                    alt[int(old >= 4.25)+2*int(new >= floor)] += 1
                assert alt == count.tolist()
                rec[state] = alt
            assert sum(sum(rec[s]) for s in ('gain','loss','both','neither')) == len(a)
    return out


def evaluate(phase, rule):
    winner = rule['winner']
    assert winner in GRID and hashes() == rule['hashes']
    names = REF if phase == 'control' else REF+(winner,)
    if phase == 'ablate':
        names += ('F', 'T', 'M')
    results, flags, raw, support = read('test', names)
    idx = draws(panel.N['test'])
    if phase == 'levels':
        return levels(flags, support, winner, idx)
    w = weights(idx)
    if phase == 'control':
        return dict(totals=totals(flags), results=results, rates=rates(raw, flags, w))
    ctrl = json.loads((HERE/'control.txt').read_text('ascii'))
    assert all(v == totals(flags)[k] for k, v in ctrl['totals'].items())
    assert all(v == results[k] for k, v in ctrl['results'].items())
    new = names[4:]
    rates_new = rates(raw, {k: flags[k] for k in new}, w)
    refs = ('ceiling', 'B', 'D2') if phase == 'test' else ('F','T','M')
    comparisons = {b: contrast(flags, winner, b, idx, w) for b in refs}
    out = dict(winner=winner, totals=totals(flags), results={k: results[k] for k in new},
               rates=rates_new, against=comparisons)
    if phase == 'test':
        minimum, lower, _ = comparisons['ceiling']['minimum_pp']
        out['primary'] = minimum >= 5 and lower > 0
        out['engineering'] = not any(v['failed'] for v in results[winner].values())
    return out


def main(phase):
    assert __debug__
    files = dict(diagnose='diagnostic', select='selection', control='control',
                 test='evaluation', ablate='ablation', levels='levels')
    target = HERE/(files[phase]+'.txt')
    if phase in ('diagnose', 'select'):
        names = REF if phase == 'diagnose' else REF+GRID
        results, flags, raw, support = read('dev', names)
        if phase == 'diagnose':
            report = diagnose(flags, support)
        else:
            report = select(results, flags, support)
            assert report['diagnosis'] == json.loads((HERE/'diagnostic.txt').read_text('ascii'))
    else:
        report = evaluate(phase, json.loads((HERE/'selection.txt').read_text('ascii')))
    with target.open('x', encoding='ascii', newline='\n') as f:
        json.dump(report, f, sort_keys=True, indent=1, allow_nan=False)
        f.write('\n')
    print(target.name, target.stat().st_size, 'bytes')


if __name__ == '__main__':
    main(*sys.argv[1:])

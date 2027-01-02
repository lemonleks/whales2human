"""Paired predeclared comparisons on saved synthetic calls. No model fitting."""
from fractions import Fraction
from itertools import combinations, product
import json
import sys

from run import NAMES, HERE, hashes, panel
import numpy as np
import diagnostics
import recount

CELLS = [m+'/'+f for m in panel.MODES for f in ('W2', 'P5')]
PRIMARY = [CELLS[j] for j in (2, 3, 6, 7)]
FALSE = ['miss'+str(k) for k in range(1, 6)]+['swap','edges','background']


def vectors(labels, times, true, f):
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


def assess(row, n):
    """Derive denominators and outcomes from the nine joint counts."""
    assert min(row.values()) >= 0
    joint = {a+b: row[a+b] for a, b in product('RCW', repeat=2)}
    assert sum(joint.values()) == n
    assert all(row[k] == row[v] for k, v in
               [('pairs', 'CC'), ('forward', 'CR'), ('reverse', 'RC'), ('refused', 'RR')])
    wrong = sum(v for k, v in joint.items() if 'W' in k)
    assert row['wrong'] == wrong
    f, r = (sum(v for k, v in joint.items() if k[i] != 'R') for i in (0, 1))
    issued = f + r
    one = sum(v for k, v in joint.items() if k.count('R') == 1)
    right = sum(v * k.count('C') for k, v in joint.items())
    assert (f, r, 2*n-issued, right) == tuple(row[k] for k in
                                             ('issued_f', 'issued_r', 'abstain', 'right'))
    assert row['span_ok'] <= issued
    assert max(row[k] for k in ('swap_f', 'swap_r', 'background', 'edges')) <= n
    safety = {k: Fraction(100*row[k], n)-1 for k in ('wrong', 'background', 'edges')}
    controls = {'swap': row['swap_f'] + row['swap_r']}
    controls.update({k: row[k] for k in ('miss1', 'miss2', 'miss3', 'miss4', 'miss5')})
    for k, v in controls.items():
        assert v <= 2*n
        safety[k] = Fraction(100*v, 2*n)-2
    failed = {k for k, excess in safety.items() if excess > 0}
    if Fraction(row['CC'], n) < Fraction(9, 10):
        failed.add('pairs')
    if issued == 0 or Fraction(right, issued) < Fraction(99, 100):
        failed.add('accuracy')
    if issued == 0 or Fraction(row['span_ok'], issued) < Fraction(95, 100):
        failed.add('span')
    if Fraction(one, n) > Fraction(5, 100):
        failed.add('unilateral')
    if Fraction(abs(f-r), n) > Fraction(2, 100):
        failed.add('direction')
    return safety, failed


def tally(y, t, truth, f):
    r = vectors(y, t, truth, f)
    return {k: int(v.sum()) for k, v in r.items()}, r['CC']


def samples(n):
    rng = np.random.default_rng(26371401)
    m = n//2
    indices = np.empty((10000, n), int)
    indices[:, ::2] = rng.integers(m, size=(10000, m))*2
    indices[:, 1::2] = rng.integers(m, size=(10000, m))*2+1
    assert np.array_equal(indices, recount.samples(n))
    return indices, np.stack([np.bincount(x, minlength=n) for x in indices]).astype(float)


def tables(y, t, truth, names, w):
    data, stats = {}, {}
    n = len(truth)
    for r, name in enumerate(names):
        data[name], stats[name] = {}, {}
        for j, cell in enumerate(CELLS):
            m, f = divmod(j, 2)
            args = (y[r, :, m], t[r, :, m], truth, f)
            raw = vectors(*args)
            counts = {k: int(v.sum()) for k, v in raw.items()}
            counts2, flags, failed = recount.audit(*args)
            assert counts == counts2 and np.array_equal(flags, raw['CC'])
            assert sorted(assess(counts, n)[1]) == failed
            raw['swap'] = raw['swap_f']+raw['swap_r']
            raw['omissions'] = sum(raw[k] for k in FALSE[:5])
            raw['one'] = raw['CR']+raw['RC']+raw['WR']+raw['RW']
            keys = ['pairs', 'abstain', 'one', 'omissions']+FALSE
            scale = np.array([1, 2, 1, 10]+[2]*6+[1, 1])
            totals = w @ np.column_stack([raw[k] for k in keys])
            lohi = np.percentile(totals, (2.5, 97.5), axis=0)*100/(n*scale)
            stats[name][cell] = dict(counts=counts, failed=failed,
                                     intervals_pp=dict(zip(keys, lohi.T.tolist())))
            data[name][cell] = raw
    return stats, data


def contrast(x, z, idx, w):
    n = len(idx[0])
    cells, increased = {}, {}
    for key in CELLS:
        a, b = x[key], z[key]
        keys = ['pairs']+FALSE
        diff = np.column_stack([a[k]-b[k] for k in keys])
        scale = np.array([1]+[2]*6+[1, 1])
        point = 100*diff.sum(0)/(n*scale)
        limits = 100*np.percentile(w @ diff, (2.5, 97.5), axis=0)/(n*scale)
        lost, gained, *ci = recount.paired(a['CC'], b['CC'], idx)
        assert lost == int((diff[:,0] < 0).sum()) and gained == int((diff[:,0] > 0).sum())
        assert np.allclose(ci, [point[0], *limits[:,0]], rtol=0, atol=1e-9)
        cells[key] = dict(lost=lost, gained=gained,
                          delta_pp={k: [float(point[i]), *limits[:, i].tolist()]
                                    for i, k in enumerate(keys)})
        if key in PRIMARY:
            increased[key] = [k for k in FALSE if a[k].sum() > b[k].sum()]
    a, b = (np.column_stack([table[k]['CC'] for k in PRIMARY]) for table in (x, z))
    minimum = recount.worst(a, b, idx)
    check = (w @ (a-b)).min(1)
    check = np.r_[(a-b).sum(0).min(), np.percentile(check, (2.5, 97.5))]*100/n
    assert np.allclose(minimum, check, rtol=0, atol=1e-9)
    return dict(cells=cells, increased=increased, minimum_pp=minimum,
                passed=minimum[1] > 0 and not any(increased.values()))


def main(task):
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert task in ('dev', 'control', 'primary', 'cost', 'edges', 'drift')
    split = 'dev' if task == 'dev' else 'test'
    n = panel.N[split]
    hashes_now = hashes()
    if task != 'dev':
        assert json.loads((HERE/'dev.txt').read_text('ascii'))['hashes'] == hashes_now
    with np.load(HERE/(split+'.npz'), allow_pickle=False) as archive:
        assert tuple(archive['modes']) == panel.MODES and tuple(archive['names']) == NAMES
        y, t, q, truth = (archive[k] for k in ('y', 't', 'q', 'truth'))
    assert y.shape == q.shape == (5, n, 6, 30)
    assert t.shape == y.shape+(5,) and truth.shape == (n, 4, 5)
    result = dict(task=task, key=panel.KEY[split], n=n, hashes=hashes_now,
                  verified_windows=4*n, check_windows=720)
    if task in ('dev', 'control', 'primary'):
        names = NAMES[:2] if task == 'dev' else NAMES[:1] if task == 'control' else NAMES
        idx, w = samples(n)
        stats, v = tables(y, t, truth, names, w)
        result['tables'] = stats
        if task == 'primary':
            frozen = json.loads((HERE/'control.txt').read_text('ascii'))
            assert frozen['hashes'] == hashes_now and stats['H400'] == frozen['tables']['H400']
        if task != 'control':
            contrasts = diagnostics.CONTRASTS[:1] if task == 'dev' else diagnostics.CONTRASTS
            result['contrasts'] = {names[a]+'-'+names[b]: contrast(v[names[a]], v[names[b]], idx, w)
                                   for a, b in contrasts}
    else:
        frozen = json.loads((HERE/'primary.txt').read_text('ascii'))
        assert frozen['hashes'] == hashes_now
        result['diagnosis'] = getattr(diagnostics, task)(y, t, q, truth)
    serial = json.dumps(result, sort_keys=True, indent=1, allow_nan=False)+'\n'
    file = HERE/(task+'.txt')
    if file.exists():
        assert json.loads(file.read_text('ascii')) == json.loads(serial)
    else:
        with file.open('x', encoding='ascii', newline='\n') as f:
            f.write(serial)
    print(task, n, 'verified', len(serial), 'bytes', flush=True)


if __name__ == '__main__':
    main(sys.argv[1])

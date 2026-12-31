"""Vector scoring of mixture decisions. Reconcile every field before ranking."""
from pathlib import Path
import json
import sys
import compare
import numpy as np
from panels import N, NAMES

HERE = Path(__file__).resolve().parent
HEAD = ('method,mode,family,pairs,forward,reverse,wrong,refused,abstain,'
        'issued_f,issued_r,right,span_ok,swap_f,swap_r,background,edges,'
        'miss1,miss2,miss3,miss4,miss5,lost,gained,RR,RC,RW,CR,CC,CW,'
        'WR,WC,WW,s12,s13,s14,s23,s24,s34')
KEYS = HEAD.split(',')[3:]
CELLS = [(mode, family) for mode in NAMES for family in ('W2', 'P5')]


def save(name, lines):
    (HERE/name).write_bytes(('\n'.join(lines)+'\n').encode('ascii'))


def signs(x):
    a, b = np.triu_indices(4, 1)
    g = np.diff(x, axis=-1)
    return np.sign(g[..., a]-g[..., b])


def span(x):
    return x[..., -1]-x[..., 0]


def score(y, t, truth):
    n = len(y)
    full = y[:, :, 2:6]
    times = t[:, :, 2:6]
    issued = full >= 0
    errors = (signs(times) != signs(truth)) & issued[..., None]
    good = (full == np.arange(4)) & ~errors.any(-1)
    accurate = issued & (np.abs(span(times)-span(truth)) <= 8)
    states = np.where(good, 1, 2*issued).reshape(n, 24, 2)
    joint = states @ np.array([3, 1])
    counts = {key: joint == k for k, key in enumerate(KEYS[-15:-6])}
    counts.update(pairs=counts['CC'], forward=counts['CR'], reverse=counts['RC'],
                  wrong=(states == 2).any(2), refused=counts['RR'],
                  issued_f=states[..., 0] > 0, issued_r=states[..., 1] > 0,
                  background=(y[..., 0] >= 0).repeat(2, 1),
                  edges=(y[..., 1] >= 0).repeat(2, 1),
                  swap_f=(y[..., 26::2] >= 0).reshape(n, 24),
                  swap_r=(y[..., 27::2] >= 0).reshape(n, 24))
    for k, a in [('right', good), ('span_ok', accurate), ('abstain', ~issued)]:
        counts[k] = a.reshape(n, 24, 2).sum(2)
    for k in range(5):
        counts['miss'+str(1+k)] = (y[..., 6+k:26:5] >= 0).reshape(n, 24, 2).sum(2)
    for k, field in enumerate(KEYS[-6:]):
        counts[field] = errors[..., k].reshape(n, 24, 2).sum(2)
    assert np.all(sum(counts[k].astype(int) for k in KEYS[:5]) == 1)
    return counts


def partials(name, y, d, g):
    n = len(y)
    omit = d[..., 6:26].reshape(n, 24, 2, 5)
    partial = (y[..., 2:6] == -2).reshape(n, 24, 2)
    assert np.array_equal(d > 0, y == -2)
    margins = g[..., 6:26].reshape(n, 24, 2, 5)
    for c, (mode, fam) in enumerate(CELLS):
        x = omit[:, c]
        v = margins[:, c][x > 0]
        assert np.all(v >= 0.75)
        out = [name, mode, fam, int(partial[:, c].sum()), int((x > 0).sum()),
               int((x == np.arange(1, 6)).sum()), int(np.isinf(v).sum()),
               float(np.median(v)) if len(v) else 'NA']
        yield ','.join(map(str, out))


def rank(t, n):
    sw = t['swap_f']+t['swap_r']
    high = np.maximum.reduce([sw]+[t[f'miss{k}'] for k in range(1, 6)])
    low = np.maximum.reduce([t[k] for k in ('wrong', 'background', 'edges')])
    # Excess in units of 1/(2*n) percentage points. No rounded comparisons.
    excess = max(0, 100*int(high.max())-4*n, 200*int(low.max())-2*n)
    a, b = t['issued_f'], t['issued_r']
    fails = dict(coverage=100*t['pairs'] < 90*n, wrong=100*t['wrong'] > n,
                 accuracy=(a+b == 0) | (100*t['right'] < 99*(a+b)),
                 duration=(a+b == 0) | (100*t['span_ok'] < 95*(a+b)),
                 one=100*(a+b-2*(t['CC']+t['CW']+t['WC']+t['WW'])) > 5*n,
                 direction=100*abs(a-b) > 2*n,
                 background=100*t['background'] > n, edges=100*t['edges'] > n,
                 swaps=100*sw > 4*n)
    for k in range(1, 6):
        fails[f'miss{k}'] = 100*t[f'miss{k}'] > 4*n
    flags = ['+'.join(k for k in fails if fails[k][c]) or 'pass' for c in range(24)]
    return (excess, -int(t['pairs'].min()), 24-flags.count('pass'), -int(t['pairs'].sum())), flags


def draws(n):
    rng = np.random.Generator(np.random.PCG64(51620311))
    w = np.zeros((10000, n), dtype=float)
    for k in (0, 1):
        ids = rng.integers(0, n//2, (10000, n//2))
        np.add.at(w, (np.arange(10000)[:, None], 2*ids+k), 1)
    assert np.all(w[:, ::2].sum(1) == n/2) and np.all(w.sum(1) == n)
    return w


def intervals(methods, all_counts, n):
    weights = draws(n)
    lines = ['method,mode,family,metric,num,den,pct,lo,hi']
    minima = []
    observed = []
    extrema = []
    strata = []
    for name, a in zip(methods, all_counts):
        p = a['pairs']
        minima.append((weights @ p).min(axis=1))
        observed.append(p.sum(0).min())
        extrema.append((p.sum(0)-p).min(1))
        strata.append([p[k::2].sum(0).min() for k in (0, 1)])
        metrics = dict(pairs=(p, 1), swap=(a['swap_f'].astype(int)+a['swap_r'], 2),
                       false=(sum(a['miss'+str(k)] for k in range(1, 6)), 10),
                       abstain=(a['abstain'], 2), wrong=(a['wrong'], 1),
                       lost=(a['lost'], 1), gained=(a['gained'], 1))
        for k in range(1, 6):
            metrics[f'miss{k}'] = (a[f'miss{k}'], 2)
        for key, (x, unit) in metrics.items():
            den = n*unit
            numer = x.sum(0)
            lo, hi = np.percentile(weights @ x * 100/den, [2.5, 97.5], axis=0)
            for c, (mode, fam) in enumerate(CELLS):
                lines.append(f'{name},{mode},{fam},{key},{numer[c]},{den},'
                             f'{100*numer[c]/den:.6f},{lo[c]:.6f},{hi[c]:.6f}')
    save('test-rates.txt', lines)
    diff = 100*(minima[1]-minima[0])/n
    effect = 100*(observed[1]-observed[0])/n
    lo, hi = np.percentile(diff, [2.5, 97.5])
    np.testing.assert_allclose([effect, lo, hi], np.loadtxt(HERE/'test-limits.txt'), atol=1e-10, rtol=0)
    loo = 100*(extrema[1]-extrema[0])/(n-1)
    return [f'minimum_pairs {methods} {observed[0]} {observed[1]} n={n}',
            f'difference_pp {effect:.8g} low {lo:.8g} high {hi:.8g}',
            f'leave_one_out_pp {loo.min():.8g} {loo.max():.8g}'] + [
            f'level {k} minimum_counts {strata[0][k]} {strata[1][k]} n={n//2} '
            f'difference_pp {200*(strata[1][k]-strata[0][k])/n:.8g}' for k in (0, 1)]

def main(split):
    n = N[split]
    rows = [HEAD]
    partial = ['method,mode,family,partial_complete,partial_omitted,slot_correct,unique,median_margin']
    failure = ['method,mode,family,violations']
    report = ['method excess_pp minimum_pairs failed_cells sum_pairs']
    all_counts = []
    ranks = {}
    with np.load(HERE/(split+'.npz'), allow_pickle=False) as data:
        assert json.loads(str(data['hashes'])) == compare.locks()
        names = data['methods'].tolist()
        assert names == ['D2']+[m+format(f, '.2f') for m, f in compare.setup(split)]
        y, t, d, g, truth = (data[k] for k in ('labels', 'times', 'missing', 'margin', 'truth'))
    assert y.shape == (len(names), n, 12, 30)
    for i, name in enumerate(names):
        a = score(y[i], t[i], truth)
        all_counts.append(a)
        ref = all_counts[0]['pairs']
        a.update(lost=ref & ~a['pairs'], gained=~ref & a['pairs'])
        totals = {k: v.sum(0) for k, v in a.items()}
        for c, (mode, fam) in enumerate(CELLS):
            rows.append(','.join([name, mode, fam]+[str(totals[k][c]) for k in KEYS]))
        partial.extend(partials(name, y[i], d[i], g[i]))
        ranks[name], flags = rank(totals, n)
        for (mode, fam), flag in zip(CELLS, flags):
            failure.append(','.join([name, mode, fam, flag]))
        excess, minimum, failed, total = ranks[name]
        report.append(f'{name} {excess/(2*n):.8f} {-minimum} {failed} {-total}')
    other = (HERE/(split+'-independent.txt')).read_text(encoding='ascii').splitlines()
    assert len(rows) == len(other)
    for x, z in zip(rows, other):
        assert x == z, (x, z)
    save(split+'-counts.txt', rows)
    save(split+'-partials.txt', partial)
    save(split+'-failures.txt', failure)
    if split in ('cal', 'dev'):
        if split == 'cal':
            chosen = [min((s for s in names if s.startswith(m)),
                          key=lambda s: (ranks[s], -float(s[1:]))) for m in 'ABC']
            filename = 'calibration.txt'
        else:
            chosen = [min(names[1:], key=lambda s: (ranks[s], s[0]))]
            filename = 'selection.txt'
        cfg = dict(hashes=compare.locks(), readers=[[s[0], float(s[1:])] for s in chosen])
        dest = HERE/filename
        if dest.exists():
            assert json.loads(dest.read_bytes()) == cfg
        else:
            save(filename, [json.dumps(cfg, indent=2, sort_keys=True)])
        report.append('chosen '+' '.join(chosen))
    if split == 'test':
        report.extend(intervals(names, all_counts, n))
    save(split+'-rank.txt', report)
    print(*report, sep='\n')


if __name__ == '__main__':
    assert __debug__
    main(sys.argv[1])

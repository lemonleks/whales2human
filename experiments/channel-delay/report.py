"""Tally every matched background. Recheck all counts and contrasts before release."""
import csv
from itertools import combinations
from pathlib import Path
import tempfile

import numpy as np
from audit import assess
import recheck
from recount import HEADER
from signals import MODES

FAMILIES = ('W2', 'P5')
N = 400
COMPARISONS = [('R','B'), ('S','B'), ('S','R')]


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


def weights():
    rng = np.random.default_rng(83643201)
    w = np.zeros((10000, N))
    for parity in [0, 1]:
        pick = parity+2*rng.integers(N//2, size=(len(w), N//2))
        np.add.at(w, (np.arange(len(w))[:, None], pick), 1)
        assert np.all(w[:, parity::2].sum(1) == N//2)
    return w


def vector_rates(v):
    yield 'pairs', v['pairs'], 1
    yield 'abstain', v['abstain'], 2
    yield 'swap', v['swap_f']+v['swap_r'], 2
    yield 'false', sum(v['miss'+str(i)] for i in range(1, 6)), 10
    for k in ('miss1','miss2','miss3','miss4','miss5','background','edges','wrong'):
        yield k, v[k], 2 if k.startswith('miss') else 1


def write(path, header, rows):
    with path.open('w', encoding='ascii', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def diagnostics(data):
    for j, mode in enumerate(MODES):
        for f, family in enumerate(FAMILIES):
            d = data['delay'][:, j, 2+2*f:4+2*f]
            true = data['slopes'][:, j, 1:2]
            valid = np.isfinite(d) & np.isfinite(true)
            e = abs(d-true)[valid]
            stats = [round(x, 8) for x in np.percentile(e, [50, 90])] if e.size else ['', '']
            yield [mode, family, 2*N, np.isfinite(d).sum(), len(e), *stats]


def intervals(w, vectors):
    for start in range(0, len(vectors), 64):
        block = np.stack(vectors[start:start+64], axis=1)
        draws = w @ block
        yield from np.quantile(draws, [.025, .975], axis=0, method='linear').T


def analyze(path, destination, prefix):
    with np.load(path, allow_pickle=False) as archive:
        data = dict(archive)
    methods = tuple(data['methods'].tolist())
    assert tuple(data['modes']) == MODES and len(data['truth']) == N
    w = weights()
    counts, changes, change_vectors, rates, rate_vectors, gates = [], [], [], [], [], []
    for j, mode in enumerate(MODES):
        for f, family in enumerate(FAMILIES):
            pairs, ref = {}, {}
            for m, method in enumerate(methods):
                v = tally(data['labels'][m, :, j], data['times'][m, :, j], data['truth'], f)
                key = [method, mode, family]
                pairs[method] = v['pairs']
                change = pairs[method]-pairs['B']
                v.update(lost=change < 0, gained=change > 0)
                c = {k:int(a.sum()) for k, a in v.items()}
                assert set(c) == set(HEADER[3:])
                _, failed = assess(c, N)
                counts.append([*key, *(c[k] for k in HEADER[3:])])
                increases = []
                for metric, a, units in vector_rates(v):
                    if m == 0:
                        ref[metric] = a
                    if metric not in ('pairs','abstain','false') and a.sum() > ref[metric].sum():
                        increases.append(metric)
                    for kind, x in [('rate', a)]+([('vsB', a-ref[metric])] if m else []):
                        rates.append([*key, metric, kind, x.sum(), N*units])
                        rate_vectors.append(100*x/(N*units))
                gates.append([*key, '+'.join(sorted(failed)) or 'pass',
                              '+'.join(increases) or 'none'])
            if len(methods) > 1:
                for method, ref_method in COMPARISONS:
                    delta = pairs[method]-pairs[ref_method]
                    changes.append([method, ref_method, mode, family, (delta < 0).sum(),
                                    (delta > 0).sum(), 100*delta.sum()/N])
                    change_vectors.append(100*delta/N)
    for rows, vectors in [(rates,rate_vectors), (changes,change_vectors)]:
        for row, limits in zip(rows, intervals(w, vectors), strict=True):
            row.extend(round(x, 9) for x in limits)
    def dest(name):
        return destination/(prefix+name+'.txt')
    write(dest('counts'), HEADER, counts)
    write(dest('contrasts'), recheck.CONTRAST_HEADER, changes)
    write(dest('gates'), ['method','mode','family','failed','increased_vs_B'], gates)
    write(dest('rates'), ['method','mode','family','metric','kind','numerator','denominator','lo','hi'], rates)
    assert recheck.verify(path, dest('counts'), dest('contrasts'))
    print('Independent recount OK', len(counts), 'cells and', len(changes), 'paired intervals')
    if len(methods) > 1:
        write(dest('delay'), ['mode','family','complete','scanned','with_rival','median_abs','p90_abs'],
              diagnostics(data))
        contrast = [r for r in changes if r[0] == 'S' and r[2:4] == ['wide16','P5']]
        assert len(contrast) == 2 and [r[1] for r in contrast] == ['B','R']
        passed = contrast[0][6] >= 5 and all(r[7] > 0 for r in contrast)
        passed &= all(r[3:] == ['pass','none'] for r in gates if r[0] == 'S')
        print('Overall pass', passed)


def summarize(root, baseline):
    path = root/'test.npz'
    if baseline:
        with tempfile.TemporaryDirectory(dir=root) as folder:
            with np.load(path, allow_pickle=False) as d:
                sub = Path(folder)/'control.npz'
                np.savez(sub, methods=d['methods'][:1], modes=d['modes'], labels=d['labels'][:1],
                         times=d['times'][:1], truth=d['truth'])
            analyze(sub, root, 'base-')
    else:
        analyze(path, root, '')

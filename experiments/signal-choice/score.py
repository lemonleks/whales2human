"""Evaluate the prespecified choices. All denominators include withheld decisions."""
import sys
import json
from itertools import combinations
from fractions import Fraction
import run
import numpy as np
from run import GRID, HERE
from panel_choice import MODES, N
from audit import assess
import check_choice
from recount import HEADER

FAMILIES = ('W2', 'P5')


def put(name, value):
    data = json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n'
    path = HERE/(name+'.txt')
    if path.exists():
        assert path.read_text('ascii') == data
    else:
        with path.open('x', encoding='ascii', newline='\n') as f:
            f.write(data)


def archive(split):
    d = np.load(HERE/(split+'.npz'), allow_pickle=False)
    assert tuple(d['modes']) == MODES and tuple(d['names']) == ('D2','B','R','S')
    assert d['truth'].shape == (N[split], 18, 4, 5)
    return d


def draws(n):
    rng = np.random.default_rng(96284501)
    w = np.zeros((10000, n))
    for k in range(2):
        pick = k+2*rng.integers(n//2, size=(len(w), n//2))
        np.add.at(w, (np.arange(len(w))[:, None], pick), 1)
        assert np.all(w[:, k::2].sum(1) == n//2)
    return w


def limits(values, denom):
    return [round(float(v), 8) for v in np.percentile(100*values/denom, [2.5, 97.5])]


def diagnostic():
    with archive('dev') as d:
        dt, dr, slopes = d['dt'], d['dr'], d['slopes']
    n = len(dt)
    w = draws(n)
    rows = []
    calls = {}
    for family, start in zip(FAMILIES, (0, 2)):
        for mode, dist in [('equal16', 0.), ('near16', .10), ('wide16', .60)]:
            j = MODES.index(mode)
            assert np.allclose(abs(slopes[:, j, 1]-slopes[:, j, 0]), dist)
            for name, pos in [('complete', [2+start, 3+start]), ('omit4', [9+5*start, 14+5*start])]:
                differences = np.abs(dt[:, j, pos]-dr[:, j, pos])
                valid = np.isfinite(differences)
                wide = (differences >= .35).sum(1)
                # Independent enumeration by row and a separate comparison.
                good = high = 0
                for a, b in zip(dt[:, j], dr[:, j]):
                    for k in pos:
                        if np.isfinite(a[k]) and np.isfinite(b[k]):
                            good += 1
                            high += int(max(a[k],b[k])-min(a[k],b[k]) >= .35)
                assert (good, high) == (valid.sum(), wide.sum())
                calls[family, mode, name] = wide
                rows.append([family,mode,name,2*n,good,high,*limits(w @ wide, 2*n)])
    contrasts = {}
    for family in FAMILIES:
        for alt in ('near16','equal16'):
            gap = calls[family,'wide16','complete']-calls[family,alt,'complete']
            contrasts[family+'-wide16-minus-'+alt] = [float(100*gap.sum()/(2*n)),
                                                       *limits(w @ gap, 2*n)]
    result = dict(header='family mode condition all available called_wide lo_pct hi_pct',
                  rows=rows, contrasts_pp=contrasts,
                  premise=all(v[0]>0 for v in contrasts.values()))
    put('diagnostic', result)
    print(result)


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



def choose_all(method, y, t, dr, dt):
    source = run.choose(method, y[1:], dr, dt)
    independent = np.fromiter((check_choice.choose(method, lab, a, b)
                               for lab, a, b in zip(y[1:].reshape(3,-1).T,
                                                   dr.ravel(), dt.ravel(), strict=True)),
                              dtype=np.int8).reshape(dr.shape)
    np.testing.assert_array_equal(source, independent)
    label = np.where(source < 0, -1, np.where(source == 2, y[3], y[1]))
    stamps = np.where((source < 0)[...,None], -1, np.where((source == 2)[...,None], t[3], t[1]))
    return label, stamps, source


def tables(y, t, truth):
    output = {}
    n = len(truth)
    for j, mode in enumerate(MODES):
        ref = check_choice.recount_cell(y[:, j], t[:, j], truth[:, j])
        for f, family in enumerate(FAMILIES):
            v = tally(y[:, j], t[:, j], truth[:, j], f)
            c = {k:int(a.sum()) for k,a in v.items()}
            assert c == ref[f][0] and np.array_equal(v['pairs'], ref[f][1])
            safety, failed = assess(c, n)
            output[mode+'/'+family] = (c, v, sorted(failed), max(Fraction(0), *safety.values()))
    return output


def summary(table):
    p = [row[0]['pairs'] for row in table.values()]
    return [float(max(row[3] for row in table.values())), -min(p),
            sum(len(row[2]) for row in table.values()), -sum(p)]


def select():
    with archive('dev') as d:
        y,t,truth,dr,dt = (d[k] for k in ('y','t','truth','dr','dt'))
    ranks, cells = {}, {}
    for name in ('D2','B','R','S', *GRID):
        if name in GRID:
            label, stamps, source = choose_all(name, y, t, dr, dt)
        else:
            k = ('D2','B','R','S').index(name)
            label, stamps = y[k], t[k]
        table = tables(label, stamps, truth)
        ranks[name] = summary(table)
        cells[name] = {key:[*[c[k] for k in HEADER[3:] if k not in ('lost','gained')],
                            '+'.join(failed)] for key,(c,v,failed,_) in table.items()}
    winner = min(GRID, key=ranks.get)
    put('selection', dict(winner=winner, ranks=ranks, hashes=run.hashes(),
                          columns=[k for k in HEADER[3:] if k not in ('lost','gained')]+['failed'],
                          cells=cells))
    print(winner, ranks)


def metrics(v):
    yield 'pairs', v['pairs'], 1
    yield 'abstain', v['abstain'], 2
    yield 'swap', v['swap_f']+v['swap_r'], 2
    yield 'false', sum(v['miss'+str(i)] for i in range(1,6)), 10
    for k in ('miss1','miss2','miss3','miss4','miss5','background','edges','wrong'):
        yield k, v[k], 2 if k.startswith('miss') else 1


def intervals(a, w, denom):
    return [int(a.sum()), denom, *limits(w @ a, denom)]


def minimum(a, b, w):
    n = len(a)
    totals = (w @ a).min(1) - (w @ b).min(1)
    rng = np.random.Generator(np.random.PCG64(96284501))
    idx = np.hstack([2*rng.integers(0,n//2,(10000,n//2))+k for k in (0,1)])
    for i in range(0,len(idx),100):
        sel = idx[i:i+100]
        direct = a[sel].sum(1).min(1)-b[sel].sum(1).min(1)
        np.testing.assert_array_equal(totals[i:i+len(sel)], direct)
    return [100*int(a.sum(0).min()-b.sum(0).min())/n, *limits(totals,n)]


def evaluate(candidate):
    rule = json.loads((HERE/'selection.txt').read_text('ascii'))
    assert rule['hashes'] == run.hashes()
    with archive('test') as d:
        y,t,truth = d['y'],d['t'],d['truth']
        if candidate:
            label, stamps, source = choose_all(rule['winner'],y,t,d['dr'],d['dt'])
    n = len(truth)
    w = draws(n)
    base = tables(y[0], t[0], truth)
    if candidate:
        table = tables(label, stamps, truth)
    else:
        table = base
    output = dict(method=rule['winner'] if candidate else 'D2', n=n, cells={})
    for k,(c,v,failed,_) in table.items():
        rates = {metric:intervals(a,w,n*mult) for metric,a,mult in metrics(v)}
        change = v['pairs']-base[k][1]['pairs']
        c = dict(c, lost=int((change < 0).sum()), gained=int((change > 0).sum()))
        cell = dict(counts=c, failed=failed, rates=rates)
        if candidate:
            ci = [100*int(change.sum())/n,*limits(w @ change,n)]
            ref = check_choice.paired(v['pairs'],base[k][1]['pairs'])
            np.testing.assert_allclose([c['lost'],c['gained'],*ci], ref, atol=1e-8, rtol=0)
            cell['delta_pp'] = ci
            j = MODES.index(k.split('/')[0])
            first = 2 if k.endswith('W2') else 4
            z = source[:,j,first:first+2]
            cell['B_S_veto'] = [int((z == r).sum()) for r in (0,2,-1)]
        output['cells'][k] = cell
    counts = {k:c['pairs'] for k,(c,*_) in table.items()}
    output.update(minimum=min(counts.values()), worst=[k for k,v in counts.items()
                  if v == min(counts.values())], passed=sum(not row[2] for row in table.values()))
    if candidate:
        a,b = [np.stack([r[1]['pairs'] for r in tbl.values()],axis=1) for tbl in (table,base)]
        result = minimum(a,b,w)
        output.update(min_delta_pp=result, success=bool(result[0]>=5 and result[1]>0
                      and output['passed']==len(table)))
    put('evaluation' if candidate else 'control',output)
    print({k:v for k,v in output.items() if k != 'cells'})


def ceiling():
    assert not json.loads((HERE/'evaluation.txt').read_text('ascii'))['success']
    with archive('test') as d:
        y,t,truth = d['y'],d['t'],d['truth']
    w = draws(len(truth))
    rows = []
    for j,mode in enumerate(MODES):
        for f,family in enumerate(FAMILIES):
            correct = []
            for k in [1,2,3]:
                v = tally(y[k,:,j],t[k,:,j],truth[:,j],f)
                correct.append(np.stack((v['CC']+v['CR']+v['CW'],
                                         v['CC']+v['RC']+v['WC']),axis=1))
            possible = np.array(correct, dtype=bool)
            common = possible.all(2).any(0)
            separate = possible.any(0).all(1)
            assert np.all(common <= separate)
            # Directly enumerate each of the nine allowed assignments.
            check = np.zeros_like(common)
            single = np.zeros_like(common)
            for a in range(3):
                for b in range(3):
                    ok = possible[a,:,0] & possible[b,:,1]
                    check |= ok
                    if a == b:
                        single |= ok
            assert np.array_equal(check,separate) and np.array_equal(single,common)
            rows.append([mode,family,int(common.sum()),int(separate.sum()),
                         int((separate & ~common).sum()),int((~separate).sum()),
                         *limits(w @ separate.astype(int),len(truth))])
    put('ceiling', dict(header='mode family common separate extra unreachable lo_pct hi_pct',
                        n=len(truth),rows=rows))
    print(rows)


def main(action):
    assert __debug__
    if action == 'diagnostic':
        diagnostic()
    elif action == 'select':
        select()
    elif action == 'control':
        evaluate(False)
    elif action == 'test':
        evaluate(True)
    elif action == 'ceiling':
        ceiling()
    else:
        raise ValueError(action)


if __name__ == '__main__':
    main(sys.argv[1])

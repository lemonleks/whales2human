"""Recompute the detection screen. Reads only cases, predictions and results."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
METHODS = ['transfer','early','late','reverse','plus15','minus15','pace']


def read(file):
    with file.open(newline='') as f:
        return list(csv.DictReader(f))


def load(folder):
    cases = {int(r['case']):r for r in read(folder/'cases.csv')}
    probes = read(folder/'probes.csv')
    table = read(folder/'scores.csv')
    if set(cases)!=set(range(1,41)) or len(probes)!=372:
        raise ValueError('Check roster')
    scores = [dict() for _ in probes]
    for r in table:
        k = int(r['prediction'])-1
        key = r['method']
        if not 0<=k<len(probes) or key in scores[k]:
            raise ValueError('Repeated or invalid decision')
        sample = int(probes[k]['sample'])
        expect = {'early':sample-1920, 'late':sample+1920, 'pace':probes[k]['rhythm']}
        if int(expect.get(key,sample))!=int(r['centre']) or abs(int(r['peak'])-int(r['centre']))>240:
            raise ValueError('Search window')
        values = [float(r[c]) for c in ('ratio','weakest_pair','fourth')]
        if not np.isfinite(values).all() or int(r['clipped']) not in (0,1):
            raise ValueError('Check the waveform measures')
        if any(abs(v-t)<1e-7 for v,t in zip(values,[4,.35,.5])):
            raise ValueError('Recheck threshold at full precision')
        stages = [values[0]>=4,values[1]>=.35,values[2]>=.5,not int(r['clipped'])]
        if int(r['stage'])!=next((i for i,v in enumerate(stages) if not v),4):
            raise ValueError(('Check decision', k+1,key))
        scores[k][key] = r
    for p,row in zip(probes,scores):
        if p['kind'] not in ('gap','visible') or int(p['case']) not in cases:
            raise ValueError(p)
        expected = METHODS if p['kind']=='gap' else METHODS[:-1]
        if set(row)!=set(expected):
            raise ValueError('Missing decision')
    return cases,probes,scores


def margin(rates):
    return float(rates[0]-max(rates[1:]))


def counts(label, indices, scores, names):
    print(label,len(indices),'predictions, passing energy / 3-channel / fourth / clip')
    total = []
    for name in names:
        v = [int(scores[i][name]['stage']) for i in indices]
        print(name,*(sum(x>=k for x in v) for k in range(1,5)))
        total.append(v.count(4))
    return total


def fractions(indices,probes,scores):
    bycase = defaultdict(list)
    for i in indices:
        bycase[int(probes[i]['case'])].append([int(scores[i][m]['stage'])==4 for m in METHODS])
    return {k:np.mean(v,axis=0) for k,v in sorted(bycase.items())}


def describe(what,values):
    if not len(values):
        print(what,'no predictions')
        return None
    rates = np.mean(list(values.values()),axis=0)
    print(what,len(values),'supported gaps, fractions',*(f'{v:.6f}' for v in rates),
          'best',METHODS[1+np.argmax(rates[1:])],'difference',f'{margin(rates):+.6f}')
    return margin(rates)


def report(cases,probes,scores):
    visible = [i for i,r in enumerate(probes) if r['kind']=='visible']
    gaps = [i for i,r in enumerate(probes) if r['kind']=='gap']
    positive = counts('Earlier visible',visible,scores,METHODS[:-1])
    counts('Gap',gaps,scores,METHODS)
    none = [i for i in gaps if probes[i]['listed']=='0']
    disjoint = [i for i in gaps if abs(int(probes[i]['sample'])-int(probes[i]['rhythm']))>480]
    same_peak = [i for i in gaps if scores[i]['transfer']['peak']==scores[i]['pace']['peak']]
    print('transfer and pace chose same peak',len(same_peak),'including',
          sum(scores[i]['transfer']['stage']=='4' for i in same_peak),'hits')
    counts('No 705 mark',none,scores,METHODS)
    counts('Disjoint',disjoint,scores,METHODS)
    v = fractions(gaps,probes,scores)
    print('all 40 gaps, cases with no interior prediction',len(cases)-len(v))
    raw = describe('Primary',v)
    describe('No 705 mark',fractions(none,probes,scores))
    split = describe('Disjoint',fractions(disjoint,probes,scores))
    print('transfer hits in',sum(x[0]>0 for x in v.values()),'gaps')
    omissions = []
    for field in ('file705','day'):
        groups = sorted({cases[k][field] for k in v})
        print(field,'groups',len(groups),'group, predictions, hits by method, difference omitting group')
        for unit in groups:
            ids = [i for i in gaps if cases[int(probes[i]['case'])][field]==unit]
            totals = [sum(scores[i][m]['stage']=='4' for i in ids) for m in METHODS]
            keep = [x for k,x in v.items() if cases[k][field]!=unit]
            adv = margin(np.mean(keep,axis=0)) if keep else float('nan')
            omissions.append(adv)
            print(unit,len(ids),*totals,f'{adv:+.6f}')
    days = sorted({cases[k]['day'] for k in v})
    block = [np.stack([x for k,x in v.items() if cases[k]['day']==d]) for d in days]
    rng = np.random.default_rng(467900)
    draw = rng.integers(len(days),size=(10000,len(days)))
    numer = np.stack([x.sum(axis=0) for x in block])[draw].sum(axis=1)
    denom = np.array(list(map(len,block)))[draw].sum(axis=1)
    samples = (numer[:,0]-numer[:,1:].max(axis=1))/denom
    print('descriptive date range',*(f'{x:+.6f}' for x in np.quantile(samples,[.025,.975])))
    enough = (len(gaps)>=30 and len(v)>=10 and len(days)>=5 and len(visible)>=100
              and positive[0]>=.7*len(visible))
    gain = raw is not None and raw>=.15 and all(x>0 for x in omissions) and (len(disjoint)<10 or split>0)
    print('decision', 'inconclusive' if not enough else 'supported here' if gain else 'gain failed')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?',default=HERE)
    a = parser.parse_args()
    report(*load(a.folder))

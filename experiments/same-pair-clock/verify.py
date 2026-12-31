"""Second roster with T-2331 arrays. Check fractional matching by integer replication."""
import csv
import gzip
import hashlib
import math
import runpy
import sys
import warnings
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np


def pinned(folder):
    expected = [
        ('2017-2018','06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf'),
        ('2018-2019','68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c'),
        ('2019-2020','b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be')]
    for name,pin in expected:
        assert hashlib.sha256((folder/(name+'.csv.gz')).read_bytes()).hexdigest()==pin
    parent = folder/'forecast.py'
    assert hashlib.sha256(parent.read_bytes()).hexdigest()==(
        '92154fd76826ba679e9c58cc663142186eba0516dbc17eb29a71123684961c42')
    base = runpy.run_path(str(parent))
    assert not base['ROUGH'] and not base['PLAIN']
    meta = {}
    crosses = set()
    for name,_ in expected:
        with gzip.open(folder/(name+'.csv.gz'),'rt') as f:
            meta[name] = list(csv.DictReader(f))
        for r in meta[name]:
            st = datetime.strptime(r['recording'].split('.')[1],'%Y%m%dT%H%M%SZ')
            end = st+timedelta(seconds=60*int(r['minute'])+59.999)
            if st.day!=end.day:
                crosses.add(end.date())
    return meta,base,crosses


def grid(rows,base,name,curves,crosses):
    v,bear,_,rec,site = base['table']('depth',name)
    ids = list(dict.fromkeys((r['recording'],int(r['whale'])) for r in rows))
    index = {x:i for i,x in enumerate(ids)}
    if curves:
        for r in rows:
            if r['depth'] and r['site'] in curves and int(r['minute'])<30:
                i = index[r['recording'],int(r['whale'])]
                km = float(r['range'])/1000
                v[i,int(r['minute'])] -= np.dot(curves[r['site']],[1,km,km**2])
    tm = base['stamp'](rec)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Mean of empty slice|All-NaN slice encountered')
        v -= base['usual'](v,tm,rec,site)[:,None]
        angle = np.nanmedian(bear,axis=1)
        whole = np.nanmean(v,axis=1)
    last = base['window'](v,-2,-1)
    next2 = base['window'](v,1,2)
    for i,(record,focal) in enumerate(ids):
        if not math.isfinite(whole[i]):
            continue
        good = (site==site[i]) & (abs(base['turn'](angle-angle[i]))>=15) & np.isfinite(whole)
        hours = whole[good & base['earlier'](tm[i]-tm)]
        if not len(hours):
            continue
        block = datetime.strptime(record.split('.')[1][:8],'%Y%m%d').date()
        while block in crosses:
            block -= timedelta(days=1)
        for m in np.flatnonzero(np.isfinite(last[i]) & np.isfinite(next2[i])):
            for j in np.flatnonzero(good & (rec==record) & np.isfinite(last[:,m])):
                mask = np.isfinite(np.r_[np.nan,np.nan,v[j]])
                matches = [last[j,k] for k in range(m-1)
                           if np.array_equal(mask[k:k+2],mask[m:m+2])]
                yield (name,record,focal,int(m),ids[j][1]),(
                    block.isoformat(),last[i,m],next2[i,m],last[j,m],hours,matches)


def denominator(entries):
    counts = Counter(k[:4] for k in entries)
    n = Counter(k[1] for k in counts)
    return {k:n[k[1]]*counts[k[:4]] for k in entries}


def equation(entries,den,selector):
    x,y = [],[]
    for k,item in entries.items():
        values = selector(item)
        norm = math.sqrt(den[k]*len(values))
        x.extend(v/norm for v in values)
        y.extend([item[2]/norm]*len(values))
    return np.linalg.lstsq(np.array(x)[:,None],np.array(y),rcond=None)[0][0]


def check_bounds(test,b,h,den):
    groups = defaultdict(list)
    for k in test:
        groups[k[1],k[2],k[4]].append(k)
    total = np.zeros(6)
    max_size = 0
    for keys in groups.values():
        u = math.lcm(*(den[k] for k in keys))
        reps = [u//den[k] for k in keys]
        x = np.repeat([test[k][3]*b for k in keys],reps)
        y = np.repeat([test[k][2] for k in keys],reps)
        sx,sy = np.sort(x),np.sort(y)
        max_size = max(max_size,len(x))
        # Averaging the scalar products over every cyclic shift of
        # replicated x pairs each replica once with every replica of y.
        total += np.array([y@y,(y-x)@(y-x),
                           sum(n*np.mean((test[k][2]-h*test[k][4])**2) for k,n in zip(keys,reps)),
                           y@y+x@x-2*x.sum()*y.mean(),
                           ((sx[::-1]-sy)**2).sum(),((sx-sy)**2).sum()])/u
    print('replicated maximum size',max_size,'C H I minimum maximum',
          *(f'{100*(1-v/total[0]):.8f}' for v in total[1:]))
    return total


def main(folder,trace,parts):
    meta,base,crosses = pinned(folder)
    curves = {}
    for site in ('ble','sav','wil'):
        g = [r for r in meta['2018-2019'] if r['site']==site and r['depth']]
        d = np.array([float(r['range'])/1000 for r in g])
        curves[site] = np.linalg.lstsq(np.column_stack([d**0,d,d**2]),
                                       [float(r['depth']) for r in g],rcond=None)[0]
    with trace.open() as f:
        expected = list(csv.reader(f,delimiter='\t'))
    with parts.open() as f:
        blocks = list(csv.DictReader(f,delimiter='\t'))
    for tag,c in [('A',{}),('B',curves)]:
        cases = dict(pair for name,rows in meta.items() for pair in grid(rows,base,name,c,crosses))
        den = denominator(cases)
        n = 0
        for line in expected:
            if line[0]!=tag:
                continue
            k = (*line[1:3],*map(int,line[3:6]))
            block,p,y,x,old,prior = cases[k]
            assert block==line[6]
            wanted = [1/den[k],p,y,x,len(old),old.sum(),old@old,len(prior)]
            if prior:
                wanted.extend([prior[0],prior[-1]])
            np.testing.assert_allclose(list(map(float,line[7:])),wanted,rtol=2e-10,atol=2e-8)
            n += 1
        assert n==len(cases)
        train,test = [{k:v for k,v in cases.items() if (k[0]=='2018-2019')==dev} for dev in [True,False]]
        b,h = (equation(train,den,fn) for fn in (lambda v:[v[3]],lambda v:v[4]))
        print(tag,'all matched rows',n,'fit and test',len(train),len(test),'slopes',f'{b:.10f}',f'{h:.10f}')
        for panel in ('all','long'):
            moments = defaultdict(list)
            for k in test:
                moments[k[1],k[2],k[4]].append(k[3])
            valid = {j for j,t in moments.items() if len(t)>=3 and max(t)-min(t)>=4}
            sub = {k:v for k,v in test.items() if panel=='all' or (k[1],k[2],k[4]) in valid}
            out = check_bounds(sub,b,h,den)
            truth = [sum(float(r[key]) for r in blocks if r['variant']==tag and r['sample']==panel)
                     for key in ('D','lossC','lossH','lossI','lossMax','lossMin')]
            np.testing.assert_allclose(out,truth,atol=2e-6,rtol=2e-11)
        train,test = [{k:v for k,v in z.items() if v[-1]} for z in (train,test)]
        den = denominator({**train,**test})
        for i in [0,-1]:
            slope = [equation(train,den,fn) for fn in (lambda v:[v[3]],lambda v:[v[-1][i]])]
            loss = lambda j: sum((v[2]-slope[j]*(v[-1][i] if j else v[3]))**2/den[k] for k,v in test.items())
            d = sum(v[2]**2/den[k] for k,v in test.items())
            print('previous',i,len(test),'gain',f'{100*(loss(1)-loss(0))/d:.8f}')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

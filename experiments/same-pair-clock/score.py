"""Frozen slopes. Exchange each A's minute only within its ordered B,A pair."""
import csv
import itertools
import math
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

import numpy as np

R = runpy.run_path(str(Path(__file__).with_name('roster.py')))
TRAIN = R['TRAIN']
METRICS = 'C H I L T M min max before move'.split()


def slope(rows,values):
    return math.fsum(r.weight*r.y*fmean(values(r)) for r in rows)/math.fsum(
        r.weight*fmean(x*x for x in values(r)) for r in rows)


def bins(rows):
    by = defaultdict(list)
    for r in rows:
        by[r.rec,r.target,r.a].append(r)
    return by


def extreme(y,p,w,reverse):
    """Integrate squared loss between equal or opposite weighted quantiles."""
    x = sorted(zip(y,w))
    z = sorted(zip(p,w), reverse=reverse)
    i = j = 0
    a,b = x[0][1],z[0][1]
    result = mass = 0.
    while i<len(x) and j<len(z):
        d = min(a,b)
        result += d*(x[i][0]-z[j][0])**2
        mass += d
        a -= d
        b -= d
        if a==0:
            i += 1
            if i<len(x):
                a = x[i][1]
        if b==0:
            j += 1
            if j<len(z):
                b = z[j][1]
    assert abs(mass-sum(w))<1e-10
    return result


def group(g,b,h):
    w = np.array([r.weight for r in g])
    y = np.array([r.y for r in g])
    p = np.array([r.p for r in g])
    v = np.array([r.x*b for r in g])
    t = np.array([r.minute for r in g])
    f = w/w.sum()
    obs = w @ (y-v)**2
    hour = sum(r.weight*fmean((r.y-h*x)**2 for _,_,x in r.hour) for r in g)
    joint = w[:,None]*f[None,:]
    free = np.sum(joint*(y[:,None]-v[None,:])**2)
    lo,hi = (extreme(y,v,w,d) for d in (True,False))
    before = 2*(w*(v-f@v)) @ p
    move = 2*(w*(v-f@v)) @ (y-p)
    assert abs(before+move-(free-obs))<1e-6
    assert hi-1e-6 <= min(free,obs) and max(free,obs) <= lo+1e-6
    return np.array([w @ (y*y),obs,hour,free,lo,hi,before,move,
                     w.sum(),np.trace(joint),joint[np.abs(t[:,None]-t[None,:])>=2].sum()])


def stats(v):
    D,x,h,i,lo,hi,p,m = v[..., :8].T
    return 100*np.stack([D-x,D-h,D-i,h-x,i-x,(h+x)/2-i,D-lo,D-hi,p,m],axis=-1)/np.asarray(D)[...,None]


def describe(kind, rows, b,h, version, path):
    groups = bins(rows)
    out = defaultdict(lambda:np.zeros(11))
    details = []
    once = 0.
    for key,g in sorted(groups.items()):
        r = g[0]
        v = group(g,b,h)
        out[r.block,r.season,r.rec] += v
        details.append((v[3]-v[1],key,len(g),r.block))
        if len(g)==1:
            once += v[8]
    blocks = sorted({k[0] for k in out})
    nrec = Counter(k[0] for k in out)
    table = np.array([sum(v for k,v in out.items() if k[0]==d) for d in blocks])
    allv = table.sum(axis=0)
    def line(label,v):
        print(label,*(f'{x:.8f}' for x in v))
    print('panel',version,kind,'targets',len({(r.rec,r.target,r.minute) for r in rows}),
          'tracks',len({(r.rec,r.target) for r in rows}),'rows',len(rows),'ordered',len(groups),
          'single',sum(len(g)==1 for g in groups.values()),'rec',len(out),'blocks',len(blocks))
    line('weight-single-same-far',np.array([once,*allv[9:]])/allv[8])
    print('metrics',*METRICS)
    line('observed',stats(allv))
    rng = np.random.default_rng(4486)
    boot = table[rng.integers(len(blocks),size=(20000,len(blocks)))].sum(axis=1)
    draws = stats(boot)
    line('p025',np.percentile(draws,2.5,axis=0))
    line('p975',np.percentile(draws,97.5,axis=0))
    omit = stats(allv-table)
    line('drop-min',omit.min(axis=0))
    line('drop-max',omit.max(axis=0))
    line('equal-blocks',stats(sum(v/nrec[d] for d,v in zip(blocks,table))))
    for name in sorted({k[1] for k in out}):
        line(name,stats(sum(v for k,v in out.items() if k[1]==name)))
    print('timing-positive-blocks',int((stats(table)[:,4]>1e-10).sum()),'of',len(table))
    for value,(rec,target,a),n,day in [min(details),max(details)]:
        print('T-example',rec,target,a,n,day,f'{100*value/allv[0]:.9f}')
    for day,part in zip(blocks,table):
        path.writerow([version,kind,day,nrec[day],*(f'{x:.12f}' for x in part)])
    if kind=='all':
        baseline = (19.5,12.5) if version=='A' else (15.5,11.)
        assert tuple(round(float(x),1) for x in stats(allv)[:2])==baseline
        ok = lambda v: bool(v[3]>0 and v[5]>0)
        print('majority',ok(stats(allv)), 'stable',ok(omit.min(axis=0)) and ok(np.percentile(draws,2.5,axis=0)))


def previous(train,test,index):
    a,b= [R['rebalance']([r for r in s if r.earlier]) for s in (train,test)]
    now = slope(a,lambda r:[r.x])
    then = slope(a,lambda r:[r.earlier[index][1]])
    out = defaultdict(lambda:np.zeros(3))
    for r in b:
        older = r.earlier[index][1]
        out[r.block] += r.weight*np.array([r.y**2,(r.y-now*r.x)**2,(r.y-then*older)**2])
    v = np.stack([out[d] for d in sorted(out)])
    base,x,h = v.sum(axis=0)
    bench = v[np.random.default_rng(4486).integers(len(v),size=(20000,len(v)))].sum(axis=1)
    span = np.percentile(100*(bench[:,2]-bench[:,1])/bench[:,0],[2.5,97.5])
    print('earlier-only',index,'fit',len(a),'test',len(b),'targets',
          len({(r.rec,r.target,r.minute) for r in b}), 'recordings',len({r.rec for r in b}),
          'blocks',len(out),'slopes-C-old-gaps',
          *(f'{x:.8f}' for x in [now,then,100*(1-x/base),100*(1-h/base),100*(h-x)/base,*span]))


def main(folder,trace,parts):
    data,curve,block = R['tables'](folder)
    with trace.open('w',newline='') as f, parts.open('w',newline='') as fp:
        detail = csv.writer(f,delimiter='\t',lineterminator='\n')
        path = csv.writer(fp,delimiter='\t',lineterminator='\n')
        path.writerow('variant sample block rec D lossC lossH lossI lossMax lossMin pre move weight same far'.split())
        for version,curves in [('A',{}),('B',curve)]:
            pools = [[],[]]
            for name in data:
                rows,report = R['cases'](data,name,curves,block)
                pools[int(name!=TRAIN)].extend(rows)
                if version=='A':
                    print('coverage',name,sorted(report.items()))
                for r in rows:
                    detail.writerow([version,r.season,r.rec,r.target,r.minute,r.a,r.block,r.weight,
                                     r.p,r.y,r.x,len(r.hour),sum(x for _,_,x in r.hour),
                                     sum(x*x for _,_,x in r.hour),len(r.earlier),
                                     *([r.earlier[k][1] for k in (0,-1)] if r.earlier else [])])
            train,test = pools
            assert [len({(r.rec,r.target,r.minute) for r in z}) for z in pools]==[698,1551]
            b,h = slope(train,lambda r:[r.x]),slope(train,lambda r:[x for _,_,x in r.hour])
            print('slopes',version,f'{b:.10f}',f'{h:.10f}')
            describe('all',test,b,h,version,path)
            long = [r for g in bins(test).values() if len(g)>=3 and
                    max(i.minute for i in g)-min(i.minute for i in g)>=4 for r in g]
            describe('long',long,b,h,version,path)
            for k in (0,-1):
                previous(train,test,k)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

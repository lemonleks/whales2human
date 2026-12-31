"""Summarize all fitted delays and check the exact edges by a separate Python score."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import PAIR,load
from forecast import build,evaluate,summarize
from sensitivity import envelope


def intervals(d,mask):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
    return [(int(d[i]),int(d[j-1])) for i,j in edges]


def stats(d,x,cut=1.):
    chosen=intervals(d,x>=cut)
    best=max(chosen,key=lambda z:z[1]-z[0],default=None)
    return dict(low=float(x.min()),high=float(x.max()),best=int(d[x.argmax()]),
                worst=int(d[x.argmin()]),positive=int(sum(x>1e-10)),
                n=int(sum(x>=cut)),longest=0 if best is None else best[1]-best[0]+1,
                ranges=chosen)


def scan(data):
    d=data['d'].astype(int)
    assert (d==np.arange(30000,90000)).all()
    assert all(np.isfinite(data[k]).all() for k in data.dtype.names)
    q=data['pct']
    metrics={name:data[name] for name in ('pct','maxpct','brier','poolB')}
    metrics['oracle_robust']=np.min([data['drop'+k]for k in PAIR],axis=0)
    metrics['omit_fixed']=np.min([100*(4*data['G']-data[f'g{i}'])/
                 (4*data['C']-data[f'c{i}'])for i in range(4)],axis=0)
    assert min(metrics['maxpct']-q)>-1e-9
    out={k:stats(d,v,0.005 if k in ('brier','poolB') else 1.)for k,v in metrics.items()}
    out['least_distance_to_gate']=float(min(abs(q-1)))
    out['support']=[int(data['n'].min()),int(data['n'].max())]
    out['near_one']={str(u):int(sum(q>=u))for u in [.99999,1,1.00001]}
    return out


def recheck(root,file,data,out):
    tags=load(file,root)
    keep={30000,89999,30555,53133,*range(30000,90000,1000)}
    for k in ('pct','maxpct','oracle_robust','omit_fixed','brier','poolB'):
        v=out[k]
        keep.update([v['best'],v['worst']])
        for lo,hi in v['ranges']:
            keep.update([lo-1,lo,hi,hi+1])
    passes=[]
    mx=0
    for idx,row in enumerate(data):
        d=int(row['d'])
        if d not in keep and row['pct']<.99999999:
            continue
        p=build(tags,d,rotate=True)
        result=evaluate(p)
        v=summarize(result,detail=True)
        assert v['pooled']['n']==row['n'] and v['pooled']['positive']==row['y']
        err=[abs(v['equal'][k]-row[k]) for k in ('pct','G','C')]
        for i,(k,fold) in enumerate(v['folds'].items()):
            assert row[f'n{i}']==fold['n'] and row[f'y{i}']==fold['positive']
            assert row[f'r{i}']==fold['repeat']
            err.extend([abs(row[f'c{i}']-fold['C']),abs(row[f'g{i}']-fold['G'])])
        if d in keep:
            for k in [None,*PAIR]:
                env=envelope({i:z for i,z in result.items() if z['pair']!=k})
                err.append(abs(env['upper_pct']-row['maxpct' if k is None else 'drop'+k]))
                if k is None:err.append(abs(env['Brier_saving']-row['brier']))
        assert max(err)<1e-8,(d,max(err))
        mx=max(mx,*err)
        if all(b for k,b in v['gates'].items() if k!='stricter'):
            passes.append(d)
    answer=dict(explicit_python=len(set(data['d'][data['pct']>=.99999999])|{j for j in keep if 30000<=j<90000}),
                oracle_checked=sorted(j for j in keep if 30000<=j<90000),
                max_difference=mx,all_gates=len(passes),passed_ranges=intervals(data['d'],np.isin(data['d'],passes)))
    out['checks']=answer


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('grid',type=Path)
    cli.add_argument('--check',nargs=2,metavar=('ROOT','MTAB'))
    args=cli.parse_args()
    data=np.genfromtxt(args.grid,names=True,delimiter=',')
    result=scan(data)
    if args.check:recheck(*args.check,data,result)
    print(json.dumps(result,indent=1,allow_nan=False))

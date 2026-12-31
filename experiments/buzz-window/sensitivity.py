"""Predeclared grid, clock and deletion tests. All score weights treat folds equally."""
import argparse
from collections import Counter
from math import fsum
import json
from pathlib import Path
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import PAIR, TAGS, load
from forecast import build, evaluate, summarize, ll, logistic, K


def envelope(scores):
    """Supporting tangent certificate on [0, infinity), for this prediction vector."""
    v=list(scores.values())
    sizes=Counter(r["pair"] for r in v)
    w=np.array([1./(len(sizes)*sizes[r['pair']]) for r in v])
    y,x,q,z,C=[np.array([r[k] for r in v]) for k in ('y','x','q','eta','C')]
    a=x-q
    def slope(k):
        return fsum(w*a*(y-logistic(z+k*a)))
    def gain(k):
        return fsum(w*(C-ll(y,z+k*a)))
    left=0.
    right=1.
    if slope(0)<=0.:
        right=0.
        upper=0.
    else:
        while slope(right)>0:
            right*=2
            assert right<1e6
        for _ in range(36):
            mid=(left+right)*.5
            if slope(mid)>0:
                left=mid
            else:
                right=mid
        assert slope(left)>=0 and slope(right)<=0
        upper=gain(left)+slope(left)*(right-left)
    opt=(left+right)*.5
    lower=gain(opt)
    assert -1e-12<=upper-lower<=1e-11
    assert gain(K)<=upper+1e-12
    normal=fsum(w*C)
    b0=(logistic(z)-y)**2
    b1=(logistic(z+K*a)-y)**2
    return dict(zero_slope=slope(0),w=opt,lower=lower,upper=upper,
                upper_pct=100*upper/normal,C=normal,Brier0=fsum(w*b0),
                Brier1=fsum(w*b1),Brier_saving=fsum(w*(b0-b1)))


def stability(p,ref=None):
    s=evaluate(p)
    z=summarize(s,True)
    ans=dict(count=z['pooled']['n'],positives=z['pooled']['positive'],
             g=z['equal']['G'],pct=z['equal']['pct'],D=z['equal']['D'],
             folds=[v['G'] for v in z['folds'].values()],
             min_omit=min(v['G'] for v in z['omit'].values()),
             pass_parent=all(v for k,v in z['gates'].items() if k!='stricter'),
             max_pct=envelope(s)['upper_pct'],helped=z['pooled']['helped'])
    if ref is not None:
        common=s.keys()&ref.keys()
        ans.update(common=len(common),changed=sum(s[k]['x']!=ref[k]['x'] for k in common))
    return ans


def shifts(tags,nominal):
    right=[p[-1] for p in PAIR.values()]
    clocksets={f'all_{u}':dict.fromkeys(right,u*1000) for u in (-15,-5,-1,0,1,5,15)}
    for tag,x in [('259b',6000),('241b',5000)]:
        for eps in [-100,-1,0,1,100]:
            clocksets[f'{tag}_{x+eps}']={tag:x+eps}
    clocksets['pings']={'245a':-2400,'255c':12300}
    return {name:{label:stability(build(tags,age,clock),nominal[label])
                  for label,age in [('N',None),('R',30000)]}
            for name,clock in clocksets.items()}


def loss_info(scores):
    ids=sorted(scores)
    sizes=Counter(scores[k]['pair'] for k in ids)
    w={k:1/(len(sizes)*sizes[scores[k]['pair']]) for k in ids}
    y=lambda k:scores[k]['G']
    mult={k:y(k)*w[k] for k in ids}
    leave={}
    for a in sizes:
        keep={k:r for k,r in scores.items() if r['pair']!=a}
        leave[a]=envelope(keep)
    actual=fsum(mult.values())
    fold={a:fmean([y(k) for k in ids if scores[k]['pair']==a])for a in sizes}
    omit={k:actual+(fold[scores[k]['pair']]-y(k))/(len(sizes)*(sizes[scores[k]['pair']]-1))
          for k in ids}
    return dict(envelope=envelope(scores),omit_oracle=leave,
                contribution={f'x{u}y{v}':fsum(mult[k] for k in ids
                        if scores[k]['x']==u and scores[k]['y']==v)
                              for u in (0,1) for v in (0,1)},
                omit_one=[min(omit.values()),max(omit.values())],
                omit_changes=sum(1 for v in omit.values() if v*actual<0))


def fmean(x):
    return fsum(x)/len(x)


def run(tags):
    p=build(tags)
    r=build(tags,30_000)
    n,a=evaluate(p),evaluate(r)
    common=set(n)&set(a)
    counts=Counter()
    for g in PAIR:
        sub=build(tags,pairs=[g],rotate=False)
        sub2=build(tags,30000,pairs=[g],rotate=False)
        assert sub.candidates==sub2.candidates
        counts[g]=len(sub.candidates)
    def diluted(s):
        return fmean([fsum(v['G'] for v in s.values() if v['pair']==g)/counts[g] for g in PAIR])
    out=dict(ages={z.a:z.lag for z in p.rows},all_candidates=dict(counts),
             diluted={'native':diluted(n),'aligned':diluted(a)},
             native=loss_info(n),aligned=loss_info(a),
             common_native=loss_info(evaluate(p,subset=common,rotation=False)),
             common_aligned=loss_info(evaluate(r,subset=common,rotation=False)),
             clocks=shifts(tags,{'N':n,'R':a}))
    # Vary just one direction. 259a gives an 84 s lag, 259b gives 36 s.
    assert out['ages']['259a']==84 and out['ages']['259b']==36
    out['ages_curve']={u:stability(build(tags,u*1000),n)for u in range(30,90)}
    single={}
    for tag in ['259a','259b']:
        d={}
        for age in range(int(out['ages'][tag]),29,-1):
            policy={x:None for x in TAGS}
            policy[tag]=age*1000
            test=build(tags,policy)
            s=evaluate(test)
            z=stability(test,n)
            if age==out['ages'][tag]:
                assert z['changed']==0 and abs(z['g']-out['clocks']['all_0']['N']['g'])<1e-12
            d[age]=z
        single[tag]=d
    out['single_direction']=single
    out['both259']=stability(build(tags,{x:30000 if x.startswith('259') else None
                                         for x in TAGS}),n)
    out['advance259a']={i:{model:stability(build(tags,age,{'259a':i*1000}),nom)
                         for model,age,nom in [('N',None,n),('R',30000,a)]}
                        for i in range(151)}
    return out


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('file',type=Path)
    a=cli.parse_args()
    print(json.dumps(run(load(a.file,a.root)),indent=1,sort_keys=True,allow_nan=False))

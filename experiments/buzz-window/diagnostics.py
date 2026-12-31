"""Attribution checks, hidden lag and date transfer diagnostics."""
import json
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import M,load
from forecast import build,evaluate,summarize,ll,K
from transport import early,EARLY,testset,train_test
from sensitivity import envelope
from inspect_grid import stats


def blind(row):
    return replace(row,features=row.features[:-1]+(0,))


def edge(tags,left,right):
    p=build(tags,left,rotate=False)
    r=build(tags,right,rotate=False)
    v=evaluate(p,rotation=False)
    w=evaluate(r,rotation=False)
    prev={a.key:a for a in p.rows}
    post={a.key:a for a in r.rows}
    keep=sorted(v.keys()&w.keys())
    for k in keep:assert v[k]['y']==w[k]['y']
    changed=[k for k in keep if v[k]['x']!=w[k]['x']]
    counts=Counter(x['pair'] for x in v.values())
    gain=lambda ar:summarize(ar)['equal']['G']
    swap=sum((z['F']-ll(z['y'],z['eta']+K*(w[k]['x']-z['q'])))/(4*counts[z['pair']])
             for k in changed for z in (v[k],))
    answer=dict(before=len(v),after=len(w),lost=len(v)-len(keep),added=len(w)-len(keep),
                changed=len(changed),flipped_returns=sum(v[k]['y'] for k in changed),
                any_of_five_changes=sum(prev[k].flags!=post[k].flags for k in keep),
                y_collision=sum(v[k]['y']!=w[k]['y'] for k in keep),
                actual_change=gain(w)-gain(v),x_only=float(swap))
    if (left,right)==(80458,80459):
        assert changed==[44140] and answer['any_of_five_changes']==1
        a=post[44140]
        assert a.a=='259a' and a.b=='259b' and not prev[44140].x and a.x
        assert a.u-M in tags[a.a].buzz
        answer.update(old_pct=summarize(v)['equal']['pct'],new_pct=summarize(w)['equal']['pct'],
                      before_gain=v[44140]['G'],after_gain=w[44140]['G'])
    return answer


def score_without_lag(tags,oldtags,age):
    p=build(tags,age)
    z=replace(p,rows=[blind(r)for r in p.rows])
    a=evaluate(z)
    v=summarize(a,True)
    t=[(x,z.y[x.key])for x in z.rows]
    earlier=[(blind(row),y)for row,y in testset(EARLY,oldtags,age)[0]]
    return dict(n=len(a),cv=v['equal'],gates=v['gates'],
                early=train_test(t,earlier)['equal'],late=train_test(earlier,t)['equal'],
                early_rows=len(earlier),opt_cv=envelope(a)['upper_pct'])


def source_check(tags,age):
    p=build(tags,age,rotate=False)
    counts=Counter()
    for r in p.rows:
        t=tags[r.b].start(r.i)
        if any(u<r.u-M<v for u,v in tags[r.b].rc):
            counts['rc']+=1
            counts['rc_return']+=p.y[r.key]
            counts['rc_return_repeat']+=p.y[r.key]*r.x
        counts['repeat_return']+=r.x*p.y[r.key]
        counts['positive']+=p.y[r.key]
        counts['n']+=1
        assert r.u<=t-30000
    return dict(counts)


def run(root,late,earlier,folder):
    tags=load(late,root)
    archive=early(earlier,root)[0]
    values=np.genfromtxt(folder/'blind.csv',names=True,delimiter=',')
    normal=np.genfromtxt(folder/'cross.csv',names=True,delimiter=',')
    assert np.array_equal(values['d'],np.arange(30000,90000))
    for k in ('early_n','early_y','late_n','late_y'):
        assert np.array_equal(values[k],normal[k])
    check={}
    for age in (None,30000,61900,63668,80459,80488,81459,89999):
        v=score_without_lag(tags,archive,age)
        check[str(age)]=v
        if age is None:continue
        row=values[age-30000]
        for key in ('cv','early','late'):
            assert abs(v[key]['pct']-row[key+'_pct'])<1e-8
    common=build(tags,rotate=False).y.keys()&build(tags,30000,rotate=False).y.keys()
    same={}
    for age in (None,30000):
        p=build(tags,age,rotate=False)
        s=evaluate(replace(p,rows=[blind(r)for r in p.rows]),rotation=False,subset=common)
        same[str(age)]=summarize(s)['equal']
    return dict(hidden_lag=check,hidden_common=same,
                scores={k:stats(values['d'],values[k])for k in
                      ('early_pct','early_oracle','late_pct','cv_pct','shared2','shared3')},
                jumps={f'{j-1}:{j}':edge(tags,j-1,j)for j in (80459,80729,80859,81179)},
                aligned_change=edge(tags,None,30000),
                counts={str(t):source_check(tags,t)for t in (None,30000,80488)},
                sensitivity2017=stats(normal['d'],normal['only2017']))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('root','late','early','folder'):ap.add_argument(k,type=Path)
    print(json.dumps(run(*vars(ap.parse_args()).values()),allow_nan=False,indent=1))

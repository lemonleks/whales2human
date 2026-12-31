"""How much can the published update change with both fitted logits and rows frozen?

For each donor keep a native minute as a single common decision variable. State
1 means some onset in the first piece, 2 means some onset in the second piece.
An aligned window reads the second piece of one minute and first of the next.
"""
from collections import Counter,defaultdict
from itertools import product
from math import fsum
from pathlib import Path
import sys, argparse, json

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import load,PAIR,M
from forecast import build,evaluate,ll,K


def options(n,cut,binary=False):
    if n==0:return (0,)
    assert 0<=cut<M
    if not cut:return (2,)
    if binary:return (1,2,3)
    # The model does not attempt to infer a minimum interval between onsets.
    # Distinct native timestamps are on a 1 ms grid and can occupy the split pieces.
    states=[]
    if n<=cut:states.append(1)
    if n<=M-cut:states.append(2)
    if 2<=n<=M:states.append(3)
    return tuple(states)


def flag(left,right):
    return int(bool((left&2) or (right&1)))


def chain(states,edges):
    # Forward recurrence for extremal additive scores.
    first,*rest=states
    best={z:(0.,0.)for z in first}
    for opts,cost in zip(rest,edges,strict=True):
        best={b:(min(lo+cost[flag(a,b)] for a,(lo,hi) in best.items()),
                 max(hi+cost[flag(a,b)] for a,(lo,hi) in best.items()))for b in opts}
    return min(v[0]for v in best.values()),max(v[1]for v in best.values())


def brute(states,edges):
    vals=[]
    for choice in product(*states):
        vals.append(fsum(e[flag(a,b)] for e,a,b in zip(edges,choice,choice[1:])))
    return min(vals),max(vals)


def frontier(tags,panel,scores,binary):
    sums=Counter(row.pair for row in panel.rows)
    parts=defaultdict(dict)
    for row in panel.rows:
        s=scores[row.key]
        weight=1/(4*sums[row.pair])
        cost=tuple(weight*(s['C']-float(ll(s['y'],s['eta']+K*(x-s['q']))))for x in (0,1))
        parts[row.a][row.e-1]=(cost,row.x,row.lag)
    total=np.zeros(4)
    separate=np.zeros(2)
    run_checks=0
    for a,values in parts.items():
        tag=tags[a]
        shift=int(1000*next(iter(values.values()))[2])-30_000
        assert all(int(lag*1000)-30_000==shift for _,_,lag in values.values())
        for j in sorted(values):
            if j-1 in values:continue
            k=j
            while k in values:k+=1
            # The last vertex corresponds to the partial A minute at issue.
            states=[]
            for i in range(j,k+1):
                t=tag.start(i)
                n=tag.counts(t,t+M)
                assert tag.usable(i) and bool(n)==bool(tag.marks[i])
                states.append(options(n,shift,binary))
            edges=[values[i][0] for i in range(j,k)]
            flips=[(values[i][1],1-values[i][1])for i in range(j,k)]
            limits=chain(states,edges)
            changes=chain(states,flips)
            total+=(*limits,*changes)
            if np.prod([len(s) for s in states],dtype=float)<=100000:
                np.testing.assert_allclose(limits,brute(states,edges),atol=1e-12,rtol=0)
                assert changes==brute(states,flips)
                run_checks+=1
            for l,h,f in zip(states,states[1:],edges):
                c=[f[flag(i,g)]for i,g in product(l,h)]
                separate+=[min(c),max(c)]
    return dict(gain=total[:2].tolist(),n_flips=total[2:].tolist(),
                separate=separate.tolist(),exhaustive_runs=run_checks)


def timing(tags):
    p=build(tags,rotate=False)
    s=evaluate(p,rotation=False)
    counts=Counter(r.pair for r in p.rows)
    edges=defaultdict(list)
    gains=defaultdict(list)
    changes=defaultdict(list)
    for r in p.rows:
        B,A=tags[r.b],tags[r.a]
        t=B.start(r.i)
        z=s[r.key]
        c=counts[r.pair]*4
        b=[(z['C']-float(ll(z['y'],z['eta']+K*(x-z['q']))))/c for x in (0,1)]
        assert abs(b[r.x]*c-z['G'])<=1e-12
        opposite=int(round((120-r.lag)*1000))
        for name,d in [('native',round(1000*r.lag)),('swapped',opposite),('aligned',30000)]:
            x=int(A.counts(t-d-M,t-d)>0)
            gains[name].append(b[x])
            changes[name].append(int(x!=r.x))
        # d < t-onset <= d+60000. Intervals overlap if A buzzed repeatedly.
        runs=[]
        for onset in reversed(A.buzz):
            lo=max(30_000,t-onset-M);hi=min(90_000,t-onset)
            if lo>=hi:continue
            if runs and lo<=runs[-1][1]:
                runs[-1][1]=max(runs[-1][1],hi)
            else:runs.append([lo,hi])
        edges[30000].append((b[0],r.x))
        for lo,hi in runs:
            delta=b[1]-b[0]
            edges[lo].append((delta,1-2*r.x))
            edges[hi].append((-delta,2*r.x-1))
    all_d=[]
    g=0;n=0
    for d in sorted(set(edges)|{90000}):
        if all_d:all_d[-1].append(d)
        if d==90000:break
        g+=fsum(v for v,f in edges[d]);n+=sum(f for v,f in edges[d])
        all_d.append([d,g,n])
    C=fsum(v['C']/counts[v['pair']]/4 for v in s.values())
    assert changes['native']==[0]*len(p.rows)
    assert abs(all_d[0][1]-fsum(gains['aligned']))<1e-12 and sum(changes['aligned'])==all_d[0][2]
    by_age=dict(intervals=len(all_d),min_pct=min(g for d,g,n,t in all_d)*100/C,
                max_pct=max(g for d,g,n,t in all_d)*100/C,
                duration_above_1pct=sum(t-d for d,g,n,t in all_d if g>=C/100))
    return dict(C=C,by_age=by_age,
                fixed={k:dict(G=fsum(v),pct=100*fsum(v)/C,flips=sum(changes[k])) for k,v in gains.items()},
                by_count=frontier(tags,p,s,False),by_binary=frontier(tags,p,s,True))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('file',type=Path)
    a=ap.parse_args()
    print(json.dumps(timing(load(a.file,a.root)),indent=1,sort_keys=True,allow_nan=False))

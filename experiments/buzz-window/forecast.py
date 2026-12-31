"""Forecast with transmitter-native or listener-relative timing; same source and guard."""
from collections import Counter
from dataclasses import dataclass
from itertools import groupby, product
from math import log
from statistics import fmean

import numpy as np

from inputs import M, PAIR, regular_summary

K = log(1.5)


@dataclass(frozen=True)
class Query:
    pair: str
    key: int  # unique B source-table row name
    a: str
    b: str
    i: int
    e: int   # end boundary index in A
    a_id: int
    lag: float
    u: int   # end of sound window in A's local UTC
    features: tuple
    flags: tuple
    rc: tuple
    rotation: tuple = ()

    @property
    def x(self):
        return self.flags[-1]

    def design(self, flags=None):
        flags = self.flags if flags is None else flags
        return self.features + tuple(flags[:-1]) + self.rc


@dataclass
class Panel:
    rows: list
    y: dict
    stats: dict
    candidates: set


def direction(pair, A, B, age=None, shifts=None, rc_end='pre', cover=True):
    """Rows keyed by source B. Separate eligibility and retrospective scoring."""
    delta = (shifts or {}).get(B.name,0) - (shifts or {}).get(A.name,0)
    counts=Counter()
    ready=[]
    assert age is None or age>=30_000
    for i in range(len(B.ids)):
        t=B.start(i)
        if i not in B.movements:
            counts['B history']+=1
        elif B.z[i]<20:
            counts['shallow']+=1
        elif any(B.marks[i-3:i]):
            counts['B gap']+=1
        else:
            e=(t+delta-30_000-A.t0)//M
            if e not in A.movements:
                counts['A history']+=1
                continue
            lag=t+delta-A.start(e)
            assert 30_000<=lag<90_000
            u=A.start(e) if age is None else t+delta-age
            # Only externally defined baseline/recording coverage for partial bins.
            lo=(u-5*M-A.t0)//M
            hi=(u-1-A.t0)//M
            if age is not None and cover and (
                    lo<0 or hi>=len(A.ids) or not all(A.base[lo:hi+1])):
                counts['A partial']+=1
                continue
            flags=tuple(A.marks[e-5:e]) if age is None else A.flags(u)
            assert len(flags)==5 and set(flags)<={0,1}
            history=(*B.movements[i],*B.marks[i-5:i-3],*A.movements[e],
                     abs(B.z[i]-A.z[e]),lag/1000)
            cutoff=u-M-delta if rc_end=='pre' else t
            rc=regular_summary(B.rc,cutoff) if rc_end!='none' else ()
            ready.append(Query(pair,B.ids[i],A.name,B.name,i,e,A.ids[e-1],lag/1000,
                               u,history,flags,rc))
    return ready,counts


def rotated(rows, gates, c):
    """One common assignment per sound bin. B labels and movement stay fixed."""
    from dataclasses import replace
    bank,owner={},{}
    for _,block in groupby(enumerate(rows),key=lambda a:a[1].i-a[0]):
        run=[r for _,r in block]
        begin=run[0].i
        seq=tuple(r.x for r in run)
        c['runs']+=1
        c['mixed']+=int(len(set(seq))>1)
        options=[]
        for j in range(len(seq)):
            proposal=seq[j:]+seq[:j]
            replace_at=dict(enumerate(proposal,start=begin))
            touched=range(begin+1,begin+len(seq)+2)
            if all(any(replace_at.get(k,bit) for k,bit in
                       zip((m-2,m-1),gates[m][-3:-1]))==any(gates[m][-3:-1])
                   for m in touched if m in gates):
                options.append(replace_at)
            else:
                c['rejected']+=1
        assert options
        bank[begin]=options
        for r in run:
            owner[r.i]=begin
    for m in gates:
        assert len({owner[k] for k in (m-2,m-1) if k in owner})<=1
    for row in rows:
        indexes=range(row.i-4,row.i+1)
        keys=sorted({owner[k] for k in indexes if k in owner})
        possible=[]
        for combination in product(*(bank[k] for k in keys)):
            changes={}
            for option in combination:
                changes.update(option)
            v=tuple(changes.get(pos,bit) for pos,bit in zip(indexes,row.flags,strict=True))
            assert any(v[-3:-1])
            possible.append(v)
        assert possible[0]==row.flags
        yield replace(row,rotation=tuple(possible))


def build(tags,age=None,shifts=None,rc_end='pre',cover=True,rotate=True,pairs=None):
    out=[]
    y={}
    stats=Counter()
    gradeable=set()
    for pair in pairs or PAIR:
        left,right=PAIR[pair]
        for a,b in [(left,right),(right,left)]:
            B=tags[b]
            use_age=age[a] if isinstance(age,dict) else age
            ready,c=direction(pair,tags[a],B,use_age,shifts,rc_end,cover)
            rows=[]
            gates={}
            for r in ready:
                issued=any(r.flags[-3:-1])
                observed=B.usable(r.i)
                if observed:
                    gates[r.i]=r.flags
                    gradeable.add(r.key)
                if not issued:
                    c['no recent A']+=1
                    continue
                if not observed:
                    c['unscored '+str(r.x)]+=1
                    continue
                assert r.key not in y
                y[r.key]=B.marks[r.i]
                rows.append(r)
                c['scored']+=1
            assert sum(c.values())==len(B.ids)
            out.extend(rotated(rows,gates,c) if rotate else rows)
            stats.update(c)
    assert len(out)==len(y)
    return Panel(out,y,dict(stats),gradeable)


def logistic(z):
    return np.exp(-np.logaddexp(0.,-z))


def ll(y,z):
    return np.logaddexp(0.,(1-2*y)*z)


def fit(X,y):
    center=X.mean(0)
    sd=X.std(0)
    sd[sd<1e-10]=1
    A=np.column_stack((np.ones(len(X)),(X-center)/sd))
    penalty=np.diag([0.]+[10.]*X.shape[1])
    w=np.zeros(A.shape[1])
    for i in range(80):
        prob=logistic(np.einsum('ij,j->i',A,w))
        gradient=np.einsum('ij,i->j',A,prob-y)+penalty.diagonal()*w
        H=np.einsum('ij,ik,i->jk',A,A,prob*(1-prob))+penalty
        step=np.linalg.solve(H,gradient)
        w-=step
        if np.max(np.abs(step))<1e-11:
            assert np.max(np.abs(np.einsum('ij,i->j',A,logistic(np.einsum('ij,j->i',A,w))-y)+penalty.diagonal()*w))<1e-7
            return lambda T: w[0]+np.einsum('ij,j->i',(T-center)/sd,w[1:])
    raise ArithmeticError('ridge failed')


def evaluate(p, exclude=(), subset=None, rotation=True):
    rows={k:[] for k in PAIR if k not in exclude}
    for r in p.rows:
        if r.pair not in exclude and (subset is None or r.key in subset):
            rows[r.pair].append(r)
    out={}
    for pair,test in rows.items():
        train=[x for k in rows if k!=pair for x in rows[k]]
        z=np.asarray([r.design() for r in train],float)
        base=fit(z,np.asarray([p.y[r.key] for r in train]))
        cue=fit(z,np.asarray([r.x for r in train]))
        assert len(test)
        cases=[(r,v) for r in test for v in (r.rotation if rotation else (r.flags,))]
        T=np.asarray([r.design(v) for r,v in cases],float)
        y=np.array([p.y[r.key] for r,v in cases])
        x=np.array([v[-1] for r,v in cases])
        eta=base(T)
        q=logistic(cue(T))
        c=ll(y,eta)
        f=ll(y,eta + K*(x-q))
        assert np.isfinite(c+f).all()
        start=0
        for row in test:
            stop=start+(len(row.rotation) if rotation else 1)
            moved=float(np.mean((c-f)[start:stop])) if rotation else None
            g=float(c[start]-f[start])
            out[row.key]=dict(pair=pair,x=row.x,y=p.y[row.key],a=row.a,
                         b=row.b,lag=row.lag,eta=float(eta[start]),q=float(q[start]),
                         C=float(c[start]),F=float(f[start]),G=g,
                         moved=moved,D=g-moved if rotation else None)
            start=stop
        assert start==len(cases)
    return out


def means(rows):
    rows=list(rows)
    if not rows:
        return dict(n=0)
    ans=dict(n=len(rows),positive=sum(r['y'] for r in rows),repeat=sum(r['x'] for r in rows),
             both=sum(r['x']*r['y'] for r in rows),
             helped=sum(r['G']>1e-10 for r in rows),hurt=sum(r['G']< -1e-10 for r in rows))
    for k in ('C','F','G','moved','D'):
        if rows[0][k] is not None:
            ans[k]=fmean(r[k] for r in rows)
    ans['pct']=100*ans['G']/ans['C']
    return ans


def summarize(scores, detail=False):
    groups=sorted(set(s['pair'] for s in scores.values()))
    folds={k:means(r for r in scores.values() if r['pair']==k) for k in groups}
    pooled=means(scores.values())
    metrics=[k for k in ('C','F','G','moved','D') if k in pooled]
    def equal(sub):
        v={m:fmean(folds[k][m] for k in sub) for m in metrics}
        v['pct']=100*v['G']/v['C']
        return v
    out=dict(folds=folds,pooled=pooled,equal=equal(groups))
    out['omit']={j:equal([k for k in groups if k!=j]) for j in groups}
    if detail:
        all_draws=[equal(s) for s in product(groups, repeat=len(groups))]
        out['interval']={k:np.quantile([z[k] for z in all_draws],[.025,.975]).tolist()
                         for k in out['equal']}
        bad=min(scores,key=lambda key:scores[key]['G'])
        out['worst']=dict(row=int(bad),**scores[bad])
        if 'D' in metrics:
            out['gates']=dict(percent=out['equal']['pct']>=1-1e-10,
                       without259=out['omit']['259']['G']>1e-10,
                       timing=sum(s['D']>1e-10 for s in folds.values())>=3,
                       timing_omits=all(s['D']>1e-10 for s in out['omit'].values()),
                       stricter=all(s['G']>1e-10 for s in out['omit'].values()),
                       support=all(0<s['repeat']<s['n'] and s['positive']>0
                                   for s in folds.values()))
    return out

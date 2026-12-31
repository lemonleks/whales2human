"""After-score check of old vs recent windows. See challenge.md."""
from collections import defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np

S = runpy.run_path(str(Path(__file__).with_name('score.py')))
R = S['R']
LABELS = 'gap prior movement reassigned alignment earlier-extra current-extra both-extra'.split()
COLS = (list(range(7)),list(range(8)),list(range(7))+[8],list(range(9)))


class Panel:
    def __init__(self,rows,raw,k):
        self.rows = R['rebalance']([r for r in rows if r.earlier])
        def cell(r):
            m = r.minute
            t,o = r.earlier[k]
            def past(track,t):
                values = [raw[r.rec,track,j] for j in (t-2,t-1) if (r.rec,track,j) in raw]
                return np.mean(values,axis=0)
            z,rate = past(r.target,m)
            z /= 500
            oldrate = past(r.a,t)[1]
            return [1,r.p,rate,z,min(z,.6),z**2,z*rate,o,r.x,r.y,r.weight,m-t,oldrate]
        data = np.array([cell(r) for r in self.rows])
        assert np.isfinite(data).all()
        self.X = data[:,:9]
        self.p,self.o,self.x,self.y,self.w,self.lag,self.ar = data[:,[1,7,8,9,10,11,12]].T
        self.names,self.day = np.unique([r.block for r in self.rows],return_inverse=True)
        self.season = np.array([r.season for r in self.rows])
        self.by = defaultdict(list)
        for i,r in enumerate(self.rows):
            self.by[r.rec,r.target,r.a].append(i)
        self.bar = np.zeros(len(data))
        self.old = np.zeros(len(data))
        for idx in self.by.values():
            self.bar[idx] = np.average(self.y[idx],weights=self.w[idx])
            self.old[idx] = np.average(self.p[idx],weights=self.w[idx])

    def predict(self,wt):
        a,b = (wt@(u*self.y)/(wt@(u*u)) for u in (self.x,self.o))
        return a[:,None],b[:,None]


def refit(train,test,train_w,test_w):
    """Fixed references, curves and support. Multiplicity follows calendar blocks."""
    ranks = np.zeros(4,dtype=int)
    parts = []
    for i in range(0,len(train_w),250):
        u,w = train_w[i:i+250], test_w[i:i+250]
        b,h = train.predict(u)
        f,g = b*test.x,h*test.o
        base = w@(test.y**2)
        def diff(y):
            return 100*np.sum(w*(2*y-f-g)*(f-g),axis=1)/base
        gap,prior,free = map(diff,[test.y,test.p,test.bar])
        errors = []
        for j,cols in enumerate(COLS):
            A,B = train.X[:,cols],test.X[:,cols]
            coef = []
            for root in np.sqrt(u):
                beta,_,rank,_ = np.linalg.lstsq(A*root[:,None],train.y*root,rcond=None)
                ranks[j] += int(rank!=len(cols))
                coef.append(beta)
            resid = np.asarray(coef)@B.T-test.y
            errors.append(np.sum(resid**2*w,axis=1))
        gains = [100*(1-e/errors[0]) for e in errors[1:]]
        parts.append(np.stack([gap,prior,gap-prior,free,gap-free,*gains],axis=1))
        if len(train_w)==1:
            rmse = np.sqrt(np.array(errors).ravel()/w.sum())
            print('history-rmse',*(f'{x:.6f}' for x in rmse))
    return np.concatenate(parts),ranks


def challenge(train,test):
    ow = train.w[None,:]
    b,h = train.predict(ow)
    b,h = float(b.item()),float(h.item())
    f,g = b*test.x,h*test.o
    w,p,y = test.w,test.p,test.y
    d = w@(y*y)
    def benefit(new,old,z):
        return 100*(w@((old-z)**2-(new-z)**2))/d
    gap = benefit(f,g,y)
    prior = benefit(f,g,p)
    assert abs(gap-prior-200*(w@((f-g)*(y-p)))/d)<1e-8
    # Treat f-g as a single prediction to sort against Y, retaining
    # the different quadratic term for each of the two guesses.
    change = f-g
    const = float(w@(g*g-f*f+y*y+change*change))
    limits = []
    for rev in (True,False):
        cost = sum(S['extreme'](y[ix],change[ix],w[ix],rev) for ix in test.by.values())
        limits.append(100*(const-cost)/d)
    prior0 = benefit(f,g,test.old)
    free = benefit(f,g,test.bar)
    assert limits[0]-1e-8<=min(gap,free)<=max(gap,free)<=limits[1]+1e-8
    fmt = lambda *xs:' '.join(f'{x:.8f}' for x in xs)
    print('lag closer-to-P',fmt(np.average(test.lag,weights=w),
          np.average(abs(test.x-p)<abs(test.o-p),weights=w)))
    print('joint-reassignment lower mean upper',fmt(limits[0],free,limits[1]))
    print('reassigned prior change',fmt(prior0,free-prior0))
    print('fixed-slope and old-projected gaps',fmt(benefit(f,b*test.o,y),
          benefit(f,b*(test.o+60*test.lag*test.ar),y)))
    print('columns',*LABELS)
    score,rank = refit(train,test,ow,w[None,:])
    assert not rank.any()
    np.testing.assert_allclose(score[0,:4],[gap,prior,gap-prior,free],atol=1e-8)
    print('original',fmt(*score[0]))
    for season in sorted(set(test.season)):
        vals,_ = refit(train,test,ow,(w*(test.season==season))[None,:])
        print(season,fmt(*vals[0]))
    def counts(rng,g,n):
        nday = len(g.names)
        index = rng.integers(nday,size=(n,nday))
        return np.array([np.bincount(v,minlength=nday) for v in index])
    # The fixed fit only requires the block cross-products and losses.
    values = []
    for cols in COLS:
        root = np.sqrt(train.w)
        coef = np.linalg.lstsq(train.X[:,cols]*root[:,None],train.y*root,rcond=None)[0]
        values.append((test.y-test.X[:,cols]@coef)**2)
    fields = [y*y,*[(f-g)*(2*t-f-g) for t in (y,p,test.bar)],*values]
    blocks = np.stack([np.bincount(test.day,weights=w*z) for z in fields],axis=1)
    draws = counts(np.random.default_rng(4486),test,20000)@blocks
    D,L,P,Q,E,V,U,Z = draws.T
    stat = 100*np.stack([L/D,P/D,(L-P)/D,Q/D,(L-Q)/D,1-V/E,1-U/E,1-Z/E],axis=1)
    rng = np.random.default_rng(2104486)
    train_w = counts(rng,train,10000)[:,train.day]*train.w
    test_w = counts(rng,test,10000)[:,test.day]*test.w
    other,ranks = refit(train,test,train_w,test_w)
    print('rank failures',*ranks)
    for name,matrix in [('fixed',stat),('retrained',other)]:
        assert np.isfinite(matrix).all()
        for q in (2.5,97.5):
            print(name,q,fmt(*np.percentile(matrix,q,axis=0)))


def main(folder):
    data,curve,block = R['tables'](folder)
    raw = {(r['recording'],int(r['whale']),int(r['minute'])):(float(r['depth']),float(r['rate']))
           for rows in data.values() for r in rows if r['depth']}
    for version,curves in [('A',{}),('B',curve)]:
        groups = [[],[]]
        for name in data:
            rows,_ = R['cases'](data,name,curves,block)
            groups[int(name!=R['TRAIN'])].extend(rows)
        for k in (0,-1):
            train,test = [Panel(x,raw,k) for x in groups]
            assert (len(train.rows),len(test.rows))==(303,1266)
            print('variant',version,k,'train and test blocks',len(train.names),len(test.names))
            challenge(train,test)


if __name__=='__main__':
    main(Path(sys.argv[1]))

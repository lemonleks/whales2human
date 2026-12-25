"""atlantic_sides.py SpermWhale_5minBin.csv: after review, not planned. Each Atlantic recorder in the windows of the Gulf, dawn against each side alone. A hole needs both below zero"""
import sys,numpy as np,atlantic as A
WIN=((-2.2,-1.4),(-.7,-.1),(.7,1.5)); rng=np.random.default_rng(27); h,M=A.read(sys.argv[1]); T={k:M[:,j] for j,k in enumerate(h)}
def one(ks,n=4000):
    X=[]
    for k in ks:
        y=T[k]; w,b=A.hours(len(y),k); nb=b.max()+1; ok=np.isfinite(y); X.append(np.array([[np.bincount(b[m],(y[m]>=20)*1.,nb),np.bincount(b[m],minlength=nb)] for m in (ok&(w>=l)&(w<u) for l,u in WIN)]))
    def f(W):
        o=np.zeros((3,)+W[0].shape[1:])
        for q,w in zip(X,W): c=q@w; o+=c[:,0]/np.maximum(c[:,1],1)*c[1,1]
        return o
    o=f([np.ones((q.shape[2],1)) for q in X])[:,0]; B=f([np.array([np.bincount(rng.integers(0,q.shape[2],q.shape[2]),minlength=q.shape[2]) for _ in range(n)]).T.astype(float) for q in X])
    g=lambda v:(v[1]/((v[0]+v[2])/2)-1,v[1]/v[0]-1,v[1]/v[2]-1); return [(100*a,*100*np.percentile(b,[2.5,97.5])) for a,b in zip(g(o),g(B))]
for nm,ks in [('%s, %d m'%(k,A.P[k][2]),[k]) for k in sorted(A.P,key=lambda k:A.P[k][2])]+[('all eleven',list(A.P))]:
    print('%-14s'%nm,' | '.join('%s %+.0f%% (%+.0f to %+.0f)'%(s,*v) for s,v in zip(('both sides','before','after'),one(ks))))
print('course by quarter hours from -2.5, share of bins with whales')
for ks in (['BC'],['BC','WC','NFC'],[k for k in A.P if k not in ('BC','WC','NFC')]):
    v=[]
    for c in np.arange(-2.5,2.6,.25): v.append(np.mean([np.nanmean(np.where(np.isfinite(T[k]),(T[k]>=20)*1.,np.nan)[abs(A.hours(len(T[k]),k)[0]-c)<=.125]) for k in ks]))
    print('+'.join(ks) if len(ks)<5 else 'the other eight',' '.join('%+.2f:%.3f'%z for z in zip(np.arange(-2.5,2.6,.25),v)))

"""Which trains make a pair. All constants of plan.md"""
import numpy as np
SHARE,LEAST=10.0,8                       # s heard together, clicks of each in that time
def copy(t1,t2,lag=4.0,drift=.006,near=.012,part=.5):  # part is the limit for a copy, used by the caller
    """largest share of the clicks of the sparser train that the other repeats at one lag (or the same lag backwards) that may drift"""
    a,b=max(t1[0],t2[0]),min(t1[-1],t2[-1]); p=t1[(t1>=a)&(t1<=b)]; q=t2[(t2>=a-lag)&(t2<=b+lag)]
    if len(p)>((t2>=a)&(t2<=b)).sum(): p,q=t2[(t2>=a)&(t2<=b)],t1[(t1>=a-lag)&(t1<=b+lag)]
    d=q[None,:]-p[:,None]; c=(p-p.mean())[:,None]; w=near; best=0.; n=len(p); who=np.repeat(np.arange(n),len(q)).reshape(d.shape)
    for v in np.linspace(-drift,drift,13):
        for s in (1,-1):
            e=d-v*c; ok=np.abs(e)<=lag; x=e[ok]; y=who[ok]; x,y=(x,y) if s==1 else (np.abs(x),y)
            o=np.argsort(x); x,y=x[o],y[o]; j=np.searchsorted(x,x+2*w,'right')
            k=np.argsort(-(j-np.arange(len(x))))[:12]
            for i in k: best=max(best,len(set(y[i:j[i]]))/n)
    return best
def at_once(t1,t2):
    a,b=max(t1[0],t2[0]),min(t1[-1],t2[-1])
    return b-a>=SHARE and ((t1>=a)&(t1<=b)).sum()>=LEAST and ((t2>=a)&(t2<=b)).sum()>=LEAST

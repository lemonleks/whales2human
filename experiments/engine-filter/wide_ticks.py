"""The mend for ticks of the recorder that are wider than no_ticks.py expects: about 5 ms, with several tops. no_ticks.py takes the middle of such a tick and leaves its edges. Here the minute is folded on the known clock, and every place of the beat that holds far more sounds than the others goes. Import it, then use ticks(t, s) in the place of no_ticks.ticks."""
import numpy as np, no_ticks as n
BIN,OVER,MOST=.0005,3.,.4
def fine(t,v): V=v+np.arange(-15,16)*.0002; a=np.array([abs(np.exp(2j*np.pi*q*t).mean()) for q in V]); return V[a.argmax()]
def places(t,v):
    """Which of these sounds stand at places of the beat with far more sounds than elsewhere."""
    P=1/v; m=max(int(round(P/BIN)),8); b=((t%P)/P*m).astype(int)%m; h=np.bincount(b,minlength=m).astype(float); w=(np.roll(h,1)+h+np.roll(h,-1)); g=np.median(w); hot=w>=np.maximum(OVER*g,g+4*np.sqrt(g+1)); hot&=h>0
    if hot.sum()>MOST*m: keep=np.argsort(-w)[:int(MOST*m)]; q=np.zeros(m,bool); q[keep]=True; hot&=q
    return hot[b]
MOSTLY,SHORT=2/3,.008                 # of the faint sounds stand in the tick; the tick is short, s
def short(t,v): h=places(t,v); return h.mean()>=MOSTLY and len(set((((t[h]*v)%1)/BIN/v).astype(int)))*BIN<=SHORT
def ticks(t,s):
    out,C=OLD(t,s)
    if not C: return out,C
    V=[]; I=[np.flatnonzero((t>=a)&(t<a+n.BLOCK)&(s<n.FAINT)) for a in np.arange(0,t.max(),n.BLOCK)]
    for _,v,*_ in sorted(C,key=lambda c:-c[2]): V+=[v]*all(abs(v-u)>.1 for u in V)
    for v in V:
        wide=False                                   # is a good part of the tick left at this clock, somewhere in this stretch of sound?
        for i in I:
            l=i[~out[i]]
            if len(l)<30 or wide: continue
            q=fine(t[i],v); c=abs(np.exp(2j*np.pi*q*t[l]).mean()); wide=c>=n.STRONG and c*c*len(l)>=n.SURE and short(t[i],q)
        if not wide: continue
        for i in I:
            if len(i)<30: continue
            q=fine(t[i],v); c=abs(np.exp(2j*np.pi*q*t[i]).mean())
            if c>=n.STRONG and c*c*len(i)>=n.KNOWN: out[i[places(t[i],q)]]=True
    return out,C
OLD=n.ticks

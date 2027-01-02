"""Second reading of the ESRF recordings: clicks, chains, pulse spacing. Own rules, see plan.md. python3 -I safe, no other program imported."""
import io, numpy as np, soundfile as sf
from numba import njit
from scipy import fft as F
from scipy.ndimage import median_filter, maximum_filter1d, uniform_filter1d
THR=12.0
FS=250000; HALF=125000
def band(x):
    """3 to 30 kHz, Butterworth of order 4 forwards and backwards (its power response), at 125 kHz"""
    n=len(x)//20000*20000; X=F.rfft(x[:n].astype(np.float32),workers=1)
    f=np.arange(n//4+1,dtype=np.float32)*(FS/n)                                       # up to 62.5 kHz
    with np.errstate(divide='ignore',over='ignore'):
        h=1/(1+(3000/np.maximum(f,1e-3))**8)/(1+(f/30000)**8)
    return F.irfft(X[:n//4+1]*h.astype(np.float32),n//2,workers=1)*0.5
def clicks(y,thr=THR):
    b=25; n=len(y)//b*b; e=(y[:n]*y[:n]).reshape(-1,b).mean(1); e=np.convolve(e,np.ones(5)/5,'same')    # 0.2 ms bins
    m=5000; k=max(1,len(e)//m); nb=np.array([np.median(e[i*m:(i+1)*m]) for i in range(k)])+1e-30
    nb=np.repeat(nb,m); nb=np.concatenate([nb,np.full(max(0,len(e)-len(nb)),nb[-1])])[:len(e)]
    s=10*np.log10(e/nb+1e-9); q=np.flatnonzero((s>=thr)&(e>=maximum_filter1d(e,151)))
    if len(q): q=q[np.r_[True,np.diff(q)>75]]
    return q,s[q],float(10*np.log10(np.median(nb)))
TOL=0.10; STEPS=4
@njit(cache=True)
def _run(t,a,rate,used,i,j,sign,buf,lev):
    """go on from click j (after i) in direction sign; buf gets the clicks after j. A click that falls near the expected time by
    chance is worth little: each link scores -ln(chance of a click that near) - 1. The chain ends where its score was highest"""
    n=len(t); k=0; g=np.zeros(3); ng=1; g[0]=abs(t[j]-t[i]); last=j; sc=0.0; top=0.0; kt=0; hole=0
    while k<len(buf):
        m=np.median(g[:min(ng,3)]); hit=-1; step=1
        while step<=STEPS:
            want=t[last]+sign*m*step; p=np.searchsorted(t,want); best=TOL*m
            q=p-1
            while q>=0 and want-t[q]<=best:
                if not used[q] and abs(a[q]-lev)<=8 and q!=last: best=want-t[q]; hit=q; break
                q-=1
            q=p
            while q<n and t[q]-want<=best:
                if not used[q] and abs(a[q]-lev)<=8 and q!=last: best=t[q]-want; hit=q; break
                q+=1
            if hit>=0: break
            step+=1
        if hit<0: break
        sc+=-np.log(1-np.exp(-2*rate[hit]*max(best,0.002)))-1-1.0*(step-1)
        buf[k]=hit; k+=1; g[ng%3]=abs(t[hit]-t[last])/step; ng+=1; last=hit
        if sc>top: top=sc; kt=k
        if sc<top-6: break
    return kt,top
@njit(cache=True)
def best_chain(t,a,used):
    n=len(t); out=np.zeros(0,np.int64); f=np.zeros(600,np.int64); b=np.zeros(600,np.int64); top=-1.0
    rate=np.zeros(n); u=np.cumsum(np.where(used,0,1))
    for i in range(n):
        lo=np.searchsorted(t,t[i]-5); hi=np.searchsorted(t,t[i]+5)-1; rate[i]=max(1,u[hi]-(u[lo-1] if lo>0 else 0))/(min(t[i]+5,t[n-1])-max(t[i]-5,t[0])+.1)
    for i in range(n):
        if used[i]: continue
        for j in range(i+1,n):
            d=t[j]-t[i]
            if d>2.2: break
            if d<0.30 or used[j] or abs(a[i]-a[j])>8: continue
            lev=(a[i]+a[j])/2; kf,s1=_run(t,a,rate,used,i,j,1,f,lev)
            if kf<3: continue
            kb,s2=_run(t,a,rate,used,j,i,-1,b,lev)
            if s1+s2>top: top=s1+s2; out=np.concatenate((b[:kb][::-1].copy(),np.array([i,j]),f[:kf].copy()))
    return out,top
PRE,POST=125,1375                                                                     # 1 ms before, 11 ms after, at 125 kHz
WIN=np.ones(PRE+POST,np.float32); WIN[:62]=np.hanning(124)[:62]; WIN[-62:]=np.hanning(124)[62:]
NF=8192; _f=np.fft.rfftfreq(NF,1/HALF); CAL=int(0.0100*HALF)+1; L0,L1=int(.0018*HALF),int(.0095*HALF); LAG=np.arange(L0,L1)/HALF*1e3
def windows(y,q):
    c=q*25+12; out=[]
    for u in c:
        lo=max(0,u-125); u=lo+int(np.argmax(np.abs(y[lo:u+126])))
        if u<PRE or u+POST>len(y): continue
        out.append(y[u-PRE:u+POST])
    return np.array(out,np.float32).reshape(-1,PRE+POST)*WIN
def echoes(Z,power,lo,hi):
    """envelope of the transformed, whitened spectrum of every click, lags 0 to 10 ms. power 0.5: amplitude; 0: logarithm (cepstrum)"""
    K=(_f>=lo)&(_f<=hi); P=np.abs(F.rfft(Z,NF,axis=1))**2; S=uniform_filter1d(P,131,axis=1,mode='nearest')+1e-20   # 2 kHz
    D=(np.log(P/S+1e-3) if power==0 else (P/S)**power)[:,K]; D=(D-D.mean(1,keepdims=True))*np.hanning(K.sum())
    G=np.zeros((len(Z),NF//2+1),np.complex64); G[:,K]=D
    A=F.irfft(G,NF,axis=1)[:,:CAL]; B=F.irfft(-1j*G,NF,axis=1)[:,:CAL]; return np.sqrt(A*A+B*B)
_h=np.hanning(11)[1:-1]; _h=_h/_h.sum()
def norm(m):
    z=np.convolve(m,_h,'same')[L0:L1]; z=z-median_filter(z,187); return z/(1.4826*np.median(np.abs(z-np.median(z)))+1e-12)   # 1.5 ms
def peak(a,b):
    """spacing ms, height, second height, clear; of two normed means"""
    z=np.minimum(a,b); k=int(np.argmax(z)); sec=float(z[np.abs(np.arange(len(z))-k)>25].max()); v=float(LAG[k])
    return v,float(z[k]),sec,bool(z[k]>4 and z[k]>1.2*sec and 2.2<=v<=9.0 and abs(LAG[np.argmax(a)]-LAG[np.argmax(b)])<=0.1)
def spacing(C):
    """odd against even clicks; then the same inside each half of the train in time"""
    h=len(C)//2; m=[norm(C[::2].mean(0)),norm(C[1::2].mean(0))]
    return peak(*m),[peak(norm(c[::2].mean(0)),norm(c[1::2].mean(0))) for c in (C[:h],C[h:])],m
def chains(q,s):
    """steps 2 and 3 of plan.md: trains from clicks (bins of 0.2 ms, dB above the noise)"""
    t=q*2e-4+1e-4; out=[]; used=np.zeros(len(q),np.bool_); s=s.astype(np.float64)
    if len(q)<14 or len(q)>4000: return out
    for _ in range(8):
        c,top=best_chain(t,s,used)
        if len(c)<14: break
        used[c]=True; g=np.diff(t[c]); med=np.median(g); one=g[g<1.5*med]; pace=float(np.median(one))
        jit=float(np.median(np.abs(np.diff(np.log(one))))) if len(one)>3 else 9.
        out.append(dict(c=c,top=float(top),t=t[c],a=s[c].astype(np.float32),pace=pace,jit=jit,double=float((g>=1.5*med).mean()),counts=len(c)>=25 and jit<0.045 and pace<1.2))
    return out
def read(x):
    y=band(x); q,s,noise=clicks(y); out=dict(seconds=len(x)/FS,n=len(q),noise=noise,q=q.astype(np.int32),s=s.astype(np.float32),trains=chains(q,s))
    for r in out['trains']:
        c=r.pop('c')
        if r['counts']:
            Z=windows(y,q[c])
            if len(Z)>=14:
                r['r1'],r['r1h'],m=spacing(echoes(Z,.5,4000,24000)); r['r2']=spacing(echoes(Z,0,3000,30000))[0]; r['prof']=np.stack(m).astype(np.float16)
                S=(np.abs(F.rfft(Z,NF,axis=1))**2).mean(0); r['centre']=float((S*_f).sum()/S.sum())
    return out
def decode(b): return sf.read(io.BytesIO(b),dtype='float32')[0]

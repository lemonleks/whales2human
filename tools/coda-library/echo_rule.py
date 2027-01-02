"""echo_rule.py: which clicks of a group are echoes of an earlier click? One rule (PLAN.md, "Echoes counted as clicks") for every program"""
import numpy as np
from scipy import signal
MOVES=(0,30,45,-30,-45)
def level(x,fs,lo=2000,hi=20000):
    y=signal.sosfilt(signal.butter(4,[lo,min(hi,.45*fs)],'band',fs=fs,output='sos'),x);h=fs//1000;m=len(y)//h;r=fs/h/1000;d=20*np.log10(np.abs(y[:m*h]).reshape(m,h).max(1)+1e-12);return d-np.median(d),signal.find_peaks(d-np.median(d),height=12,distance=30)[0],r
def flags(d,pk,u):
    m=len(d);at=lambda p,w=4:d[max(0,p-w):p+w+1].max() if p+w>=0 and p-w<m else -99;L=np.array([at(k) for k in u]);out={s:[] for s in MOVES}
    def local(p):return 0<=p-9 and p+25<m and at(p,8)>=8 and at(p,8)>=np.median(d[max(0,p-60):p+60])+6
    for I in range(len(u)):
        for B in range(I+1,len(u)):
            D=int(u[B]-u[I])
            if not 46<=D<=700 or L[B]>L[I]-3:continue
            ref=np.array([k for k in np.union1d(pk[d[pk]>=L[I]-6],[u[c] for c in range(len(u)) if c!=B and L[c]>=L[I]-6]) if min(abs(k-u[I]),abs(k-u[B]))>12 and u[0]-2000<=k<=u[-1]+2000],int);ref=ref[np.r_[True,np.diff(ref)>12]] if len(ref) else ref
            for s in out:
                q=[k for k in ref if 9<=k-D-s and k+D+s+25<m]
                if len(q)<2:continue
                a=[local(k+D+s) for k in q]
                if sum(a)>=2 and np.mean(a)>=.6 and np.mean([local(k-D-s) for k in q])<=.3:out[s].append((B,D))
    return out

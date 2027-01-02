"""Trains, pairs and likeness of plan.md. Used by gates.py and score.py"""
import glob,os,pickle,re
from datetime import datetime
from itertools import combinations
from pathlib import Path
import numpy as np
from rules import at_once,copy
H=Path(__file__).resolve().parent; SCAN=Path(os.environ.get('SCAN',H/'scan'))
NEAR,DAYS,COPY,ALIKE,BEAT,MOST,FIRM,LONG=(0.5,3.1),(24.,72.),0.5,0.35,1.2,600,2.0,35
def hour(path):
    m=re.search(r'stn(\d+)/.*/(AMAR\d+)\.\d+\.(\d{8}T\d{6})Z',path); return f'{m[2]}_stn{m[1]}',(datetime.strptime(m[3],'%Y%m%dT%H%M%S')-datetime(2015,1,1)).total_seconds()/3600
class Trains:
    """every counted train of the given files: recorder, hour, log pace, spacing (nan if not clear)"""
    def __init__(s,files):
        s.files=sorted(files,key=lambda o:o['path'].split('/')[-1]); s.row=[]; rec=[];s.h=[];s.pace=[];s.sp=[];s.sp2=[];s.file=[]
        for k,o in enumerate(s.files):
            r,h=hour(o['path'])
            for t in o['trains']:
                if not t['counts']: continue
                s.row.append(t); rec.append(r); s.h.append(h); s.pace.append(t['pace']); s.file.append(k)
                ok='r1' in t; s.sp.append(t['r1'][0] if ok and t['r1'][3] else np.nan); s.sp2.append(t['r2'][0] if ok and t['r2'][3] else np.nan)
        s.names,s.rec=np.unique(rec,return_inverse=True); s.h,s.sp,s.sp2,s.pace=map(lambda v:np.array(v,float),(s.h,s.sp,s.sp2,s.pace)); s.file=np.array(s.file)
        s.y=np.log(s.pace); s.week=s.rec*1000+(s.h//168).astype(int); s.clear=~np.isnan(s.sp); s.beat=np.array([v for o in s.files for t,v in zip(o['trains'],o['beat']) if t['counts']]); s.sure=s.beat>=BEAT; s.firm=(s.beat>=FIRM)&np.array([len(t['t'])>=LONG for t in s.row])
    def less(s,y,use=None):
        """less the mean of the deployment over the trains of `use`"""
        use=np.ones(len(y),bool) if use is None else use; return y-(np.bincount(s.rec[use],y[use],len(s.names))/np.maximum(1,np.bincount(s.rec[use],minlength=len(s.names))))[s.rec]
    def apart(s,lags,use):
        """pairs (earlier, later) of one deployment in different files; lower bound included, upper excluded"""
        I,J=[],[]
        for r in range(len(s.names)):
            o=np.flatnonzero((s.rec==r)&use); o=o[np.argsort(s.h[o],kind='stable')]; h=s.h[o]
            a,b=np.searchsorted(h,h+lags[0]),np.searchsorted(h,h+lags[1])
            for k in range(len(o)): I+=[o[k]]*(b[k]-a[k]); J+=list(o[a[k]:b[k]])
        return np.array(I,int),np.array(J,int)
    def copies(s,i,j,c):
        """a pair is a copy from a share of 0.5, or from 0.35 if the paces are within 3%"""
        return (c>=COPY)|((c>=ALIKE)&(np.abs(s.y[i]-s.y[j])<=np.log(1.03)))
    def once(s):
        """pairs of firm trains heard at once in one file, and the share of clicks one repeats of the other"""
        by={}
        for k,f in enumerate(s.file):
            if s.firm[k]: by.setdefault(f,[]).append(k)
        I,J,C=[],[],[]
        for v in by.values():
            for a,b in combinations(v,2):
                t1,t2=s.row[a]['t'].astype(float),s.row[b]['t'].astype(float)
                if at_once(t1,t2): I.append(a);J.append(b);C.append(copy(t1,t2))
        return np.array(I,int),np.array(J,int),np.array(C)
    def third(s,x,y,apart=1.0,same=.15):
        """T2: y of each pair of T1 whose spacings are `apart` or more, with each later or earlier clear train that reads like its companion x and not like y"""
        P={}
        for r in range(len(s.names)):
            o=np.flatnonzero((s.rec==r)&s.clear&s.sure); P[r]=o[np.argsort(s.h[o],kind='stable')]
        out=set()
        for a,b in list(zip(x,y))+list(zip(y,x)):
            if not(s.clear[a] and s.clear[b]) or abs(s.sp[a]-s.sp[b])<apart: continue
            o=P[s.rec[a]]; d=np.abs(s.h[o]-s.h[a]); o=o[(d>=NEAR[0])&(d<NEAR[1])&(np.abs(s.sp[o]-s.sp[a])<=same)&(np.abs(s.sp[o]-s.sp[b])>=apart)]
            out|={(b,int(c)) for c in o}
        out=sorted(out); return np.array([p[0] for p in out],int),np.array([p[1] for p in out],int)
    def otherday(s,first,use):
        """each distinct train of `first` with every train of `use` 24 to 72 h away, earlier or later, at the same clock hour within 90 minutes"""
        I,J=[],[]
        for a in np.unique(first):
            d=np.abs(s.h-s.h[a]); o=np.flatnonzero(use&(s.rec==s.rec[a])&(d>=DAYS[0])&(d<DAYS[1])&(np.abs((d+12)%24-12)<=1.5)); I+=[a]*len(o); J+=list(o)
        return np.array(I,int),np.array(J,int)
def draws(m,reps=4000,seed=0):
    r=np.random.default_rng(seed); return np.array([np.bincount(r.integers(m,size=m),minlength=m) for _ in range(reps)],float)
def parts(z,i,j,unit,m):
    c=np.bincount(np.r_[i,j],minlength=len(z)); w=1/np.sqrt(c[i]*c[j]); return np.bincount(unit,w*z[i]*z[j],m),np.bincount(unit,w*(z[i]**2+z[j]**2)/2,m),np.bincount(unit,w,m)
def like(T,z,p,q=None,unit=None,reps=4000,off=None):
    """likeness of the pairs p (less that of q, less `off`: a value and its draws): value, 95% interval, pairs, trains, weeks, equal weeks, draws' standard error"""
    u=T.week if unit is None else unit; e=lambda p:np.where(T.h[p[0]]<=T.h[p[1]],p[0],p[1]); ids=np.unique(np.r_[u[e(p)],u[e(q)] if q else []].astype(int)); m=len(ids); D=draws(m,reps)
    def f(p):
        a,b,w=parts(z,p[0],p[1],np.searchsorted(ids,u[e(p)]),m);
        with np.errstate(invalid='ignore',divide='ignore'): return a.sum()/b.sum(),(D@a)/(D@b),w
    v,V,w=f(p)
    if q: a,A,_=f(q); v,V=v-a,V-A
    if off is not None: v,V=v-off[0],V-off[1][:len(V)]
    V=V[np.isfinite(V)]; return dict(v=v,lo=np.percentile(V,2.5),hi=np.percentile(V,97.5),pairs=len(p[0]),trains=len(set(p[0])|set(p[1])),weeks=int((w>0).sum()),worth=w.sum()**2/(w**2).sum(),se=V.std())
def verdict(row,r):
    """the sentences of plan.md as code. r: (the row, the row less its control)"""
    if row[0]=='R': a,b=r; return 'no vote' if a['worth']<15 else 'yes' if a['lo']>0 and b['lo']>0 else 'no' if a['hi']<.08 else 'undecided'
    a,b=r[:2]; raw=r[-1] if len(r)>2 else a; return 'no vote' if a['worth']<15 else 'yes' if a['lo']>.05 and b['lo']>.05 else 'no' if raw['hi']<.10 else 'undecided'
def beat(q,s,seconds,seed,n=5):
    """best score of a chain out of shuffled clicks: each click moved by up to 3 s at random, five times"""
    import reader
    r=np.random.default_rng(seed); top=0.; end=int(seconds*5000); a=s.astype(np.float64); no=np.zeros(len(q),np.bool_)
    if not 14<=len(q)<=4000: return np.inf
    for _ in range(n):
        x=np.abs(q+np.round(r.uniform(-15000,15000,len(q))).astype(int)); x=np.where(x>end,2*end-x,x); k=np.argsort(x,kind='stable'); top=max(top,reader.best_chain(x[k]*2e-4+1e-4,a[k],no)[1])
    return top
def sure(o):
    """for each train of a recording of 600 clicks or fewer its score over the best of the shuffled clicks, else 0"""
    import reader,zlib
    if len(o['q'])>MOST or not any(t['counts'] for t in o['trains']): return [0.]*len(o['trains'])
    C=reader.chains(o['q'],o['s']); assert [c['pace'] for c in C]==[t['pace'] for t in o['trains']]
    b=max(1e-9,beat(o['q'],o['s'],o['seconds'],zlib.crc32(o['path'].split('/')[-1].encode()))); return [c['top']/b if c['counts'] else 0. for c in C]
def load(part='table'):
    """recordings of the scan. How far a train beats shuffled clicks is found once for each piece of the scan and kept beside it"""
    out=[]; files=sorted(SCAN.glob('*.pkl')); Q=None
    for f in files:
        L=pickle.load(open(f,'rb')); keep=f.with_suffix('.beat')
        if not keep.exists():
            from concurrent.futures import ProcessPoolExecutor
            Q=Q or ProcessPoolExecutor(4); keep.write_bytes(pickle.dumps(list(Q.map(sure,L,chunksize=5))))
        for o,v in zip(L,pickle.loads(keep.read_bytes())):
            o['beat']=v
            if o['part']==part: out.append(o)
    return out

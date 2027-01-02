"""python3 tables.py check     R, RS, T1 and the made-up company again, from the committed tables alone (numpy, no scan, no other program of ours; F and T2 are not recounted)
python3 tables.py sample    24 recordings fetched from NOAA again, SHA-256 compared, read again and compared with trains.csv.gz (200 MB)
python3 tables.py write     makes the tables out of the scan (after gates.py company)

trains.csv.gz    every counted train. recording: row of recordings.csv.gz, the first is 0. in_recording: all clicks of the recording. level: median of its clicks, dB over the noise.
                 spacing: ms, empty if not clear. score: its chain over the best of five shuffles, 0 if the recording has more than 600 clicks and was not tried.
                 class: crowded (more than 600 clicks), chance (score below 1.2), sure, firm (score 2.0 or more and 35 clicks or more; these are sure too).
                 Set before rounding: one train prints 2 and is sure.
overlaps.csv.gz  every pair of firm trains that share 10 s. a, b: rows of trains.csv.gz. copy: share of clicks one repeats of the other. use: kept, copy (share 0.5 or more), copy-pace (0.35 or more and paces within 3%).
sums.csv.gz      every made-up sum: number, trains (rows of trains.csv.gz), whether it had 600 clicks or fewer and was read.
sum-pairs.csv.gz every pair of firm trains found at once in a sum: paces, use (kept, copy), one: 1 if both come mostly from one recording.
sample.csv       the 24 recordings, why they were drawn, their SHA-256."""
import base64,csv,gzip,hashlib,re,sys
from datetime import datetime
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent; say=lambda *a:print(*a,flush=True)
def rows(n): return list(csv.DictReader(gzip.open(H/n,'rt')))
def put(n,head,R):
    with gzip.GzipFile(H/n,'wb',mtime=0) as z: z.write((head+'\n'+''.join(','.join(map(str,r))+'\n' for r in R)).encode())
    say(n,len(R),'rows',(H/n).stat().st_size,'bytes')
def draws(m,seed):
    r=np.random.default_rng(seed); return np.array([np.bincount(r.integers(m,size=m),minlength=m) for _ in range(4000)],float)
class Table:
    def __init__(s):
        P=[r['path'] for r in rows('recordings.csv.gz')]; R=rows('trains.csv.gz'); s.rec=np.array([int(r['recording']) for r in R]); dep=[];h=[]
        for k in s.rec: m=re.search(r'stn(\d+)/.*/(AMAR\d+)\.\d+\.(\d{8}T\d{6})Z',P[k]); dep.append(f'{m[2]}_stn{m[1]}'); h.append((datetime.strptime(m[3],'%Y%m%dT%H%M%S')-datetime(2015,1,1)).total_seconds()/3600)
        s.names,s.dep=np.unique(dep,return_inverse=True); s.h=np.array(h); s.y=np.log([float(r['pace']) for r in R]); s.sp=np.array([float(r['spacing'] or 'nan') for r in R]); s.busy=np.array([int(r['in_recording']) for r in R]); s.level=np.array([float(r['level']) for r in R]); c=np.array([r['class'] for r in R]); s.firm=c=='firm'; s.sure=s.firm|(c=='sure'); s.clear=~np.isnan(s.sp); s.week=s.dep*1000+(s.h//168).astype(int)
    def centred(s,use): n=len(s.names); return np.where(use,s.y-(np.bincount(s.dep[use],s.y[use],n)/np.maximum(1,np.bincount(s.dep[use],minlength=n)))[s.dep],np.nan)
    def apart(s,lo,hi,use,differ):
        A,B=[],[]
        for d in range(len(s.names)):
            o=np.flatnonzero((s.dep==d)&use); o=o[np.argsort(s.h[o],kind='stable')]
            for k in o:
                u=o[np.searchsorted(s.h[o],s.h[k]+lo):np.searchsorted(s.h[o],s.h[k]+hi)]; u=u[abs(s.sp[u]-s.sp[k])>=differ]; A.append(np.full(len(u),k)); B.append(u)
        return np.concatenate(A),np.concatenate(B)
    def otherday(s,T,use):
        A,B=[],[]
        for k in np.unique(T): d=abs(s.h-s.h[k]); u=np.flatnonzero(use&(s.dep==s.dep[k])&(d>=24)&(d<72)&(abs((d+12)%24-12)<=1.5)); A.append(np.full(len(u),k)); B.append(u)
        return np.concatenate(A),np.concatenate(B)
def like(T,z,p,q=None,off=None):
    """value and 95% interval by weeks of the earlier train; less q, less off"""
    wk=lambda p:T.week[np.where(T.h[p[0]]<=T.h[p[1]],p[0],p[1])]; ids=np.unique(np.concatenate([wk(x) for x in (p,q) if x is not None])); D=draws(len(ids),0)
    def one(p):
        n=np.bincount(np.concatenate(p),minlength=len(z)); w=1/np.sqrt(n[p[0]]*n[p[1]]); k=np.searchsorted(ids,wk(p)); a,b=np.bincount(k,w*z[p[0]]*z[p[1]],len(ids)),np.bincount(k,w*(z[p[0]]**2+z[p[1]]**2)/2,len(ids))
        with np.errstate(all='ignore'): return a.sum()/b.sum(),(D@a)/(D@b)
    v,V=one(p)
    if q is not None: a,A=one(q); v,V=v-a,V-A
    if off is not None: v,V=v-off[0],V-off[1]
    V=V[np.isfinite(V)]; return f'{v:+.3f} ({np.percentile(V,2.5):+.3f} to {np.percentile(V,97.5):+.3f}), {len(p[0])} pairs'
def company(T):
    """the made-up sums, paces less the mean of the firm trains (planned) and less their own mean (after the score). Returns what was taken off T1"""
    S=rows('sums.csv.gz'); Q=rows('sum-pairs.csv.gz'); n=len(T.names); firm=np.bincount(T.dep[T.firm],T.y[T.firm],n)/np.bincount(T.dep[T.firm],minlength=n); out=[]; tr={int(r['sum']):[int(x) for x in r['trains'].split()] for r in S}; lone=np.array(sorted({t for x in tr.values() for t in x}))
    sm=lambda a,b:(a*b).sum()/((a*a+b*b)/2).sum()
    for size in (2,3):
        K=[r for r in Q if len(tr[int(r['sum'])])==size]; kept=[r for r in K if r['use']=='kept']; f=np.array([tr[int(r['sum'])][0] for r in kept]); d,g=T.dep[f],np.unique(T.week[f],return_inverse=True)[1]; y=np.log([[float(r['pace_a']),float(r['pace_b'])] for r in kept]); one=np.array([r['one']=='1' for r in kept]); D=draws(g.max()+1,size); A=np.array([(x[i],x[j]) for k,x in tr.items() if len(x)==size and read_(S,k) for i in range(size) for j in range(i)])
        say(f'made-up sums of {size}: {len(kept)} pairs kept, {len(K)-len(kept)} copies, both from one recording {one.mean():.1%}')
        for name,mean,own in (('less the mean of the firm trains, as planned',firm,firm),('less their own means, after the score',np.bincount(d,y.sum(1),n)/np.maximum(1,2*np.bincount(d,minlength=n)),np.bincount(T.dep[LONE(T)],T.y[LONE(T)],n)/np.maximum(1,np.bincount(T.dep[LONE(T)],minlength=n)))):
            z=y-mean[d][:,None]; a,b=np.bincount(g,z[:,0]*z[:,1]),np.bincount(g,(z**2).sum(1)/2); V=(D@a)/(D@b); v=a.sum()/b.sum(); u=T.y-own[T.dep]; say(f'   {name}: {v:+.3f} ({np.percentile(V,2.5):+.3f} to {np.percentile(V,97.5):+.3f}); the same trains read alone {sm(u[A[:,0]],u[A[:,1]]):+.3f}; from two recordings {sm(*z[~one].T):+.3f}, from one {sm(*z[one].T):+.3f}')
            if mean is firm: out.append((v,V))
    return max(out,key=lambda x:x[0])
_R={}
def read_(S,k):
    if not _R: _R.update({int(r['sum']):r['read']=='1' for r in S})
    return _R[k]
def LONE(T):
    """sure trains that are the only counted train of their recording"""
    return np.flatnonzero(T.sure&(np.bincount(T.rec)[T.rec]==1))
def check():
    T=Table(); say(len(T.y),'trains',T.clear.sum(),'clear',T.sure.sum(),'sure',(T.clear&T.sure).sum(),'both',T.firm.sum(),'firm')
    for name,use in (('R ',T.clear),('RS',T.clear&T.sure)):
        z=T.centred(use); p,q=T.apart(.5,3.1,use,.15),T.apart(24,72,use,.15); say(name,like(T,z,p),'| less 24 to 72 h:',like(T,z,p,q))
    for n in (600,300): u=T.clear&(T.busy<=n); say(f'   R, recordings of up to {n} clicks (split of @cheack, after the score)',like(T,T.centred(u),T.apart(.5,3.1,u,.15)))
    own=company(T); O=rows('overlaps.csv.gz'); say(len(O),'overlaps of firm trains:',{u:sum(r['use']==u for r in O) for u in ('kept','copy','copy-pace')})
    p=tuple(np.array([int(r[c]) for r in O if r['use']=='kept']) for c in 'ab'); z=T.centred(T.firm); q=T.otherday(np.concatenate(p),T.firm)
    say('T1 nothing taken off',like(T,z,p)); say(f'T1 less {own[0]:+.3f}',like(T,z,p,off=own)); say('T1 less the control',like(T,z,p,q,own)); say('T1 less the control, nothing else taken off',like(T,z,p,q)); big=abs(T.level[p[0]]-T.level[p[1]])>7; b=tuple(x[big] for x in p); say('   of these more than 7 dB apart',like(T,z,b,T.otherday(np.concatenate(b),T.firm)))
def write():
    import pickle,pairs as P
    T=P.Trains(P.load()); no={r['path']:k for k,r in enumerate(rows('recordings.csv.gz'))}; f=lambda v,n:f'{v:.{n}f}'.rstrip('0').rstrip('.')
    cl=['crowded' if len(T.files[k]['q'])>P.MOST else 'firm' if a else 'sure' if b else 'chance' for k,a,b in zip(T.file,T.firm,T.sure)]
    put('trains.csv.gz','recording,start,end,clicks,pace,level,spacing,in_recording,score,class',[(no[T.files[T.file[k]]['path']],f(r['t'][0],2),f(r['t'][-1],2),len(r['t']),f(r['pace'],6),f(np.median(r['a']),1),'' if np.isnan(T.sp[k]) else f(T.sp[k],3),len(T.files[T.file[k]]['q']),f(T.beat[k],4),cl[k]) for k,r in enumerate(T.row)])
    i,j,c=T.once(); k=T.copies(i,j,c); put('overlaps.csv.gz','a,b,copy,use',[(a,b,f(x,4),'kept' if not y else 'copy' if x>=P.COPY else 'copy-pace') for a,b,x,y in zip(i,j,c,k)])
    S=pickle.loads((P.SCAN/'company.sums').read_bytes()); put('sums.csv.gz','sum,trains,read',[(n,' '.join(map(str,x)),int(o is not None)) for n,(_,x,o) in enumerate(S)]); put('sum-pairs.csv.gz','sum,pace_a,pace_b,use,one',[(n,f(a,6),f(b,6),'copy' if q else 'kept',int(s)) for n,(_,x,o) in enumerate(S) for q,a,b,s in (o or [])])
    # the sample: recordings of the table by what became of them, drawn with seed 0
    R=[r['path'] for r in rows('recordings.csv.gz') if r['part']=='table']; C={}; K=set(); X=set()
    for a,y in zip(i,k): (X if y else K).add(T.files[T.file[a]]['path'])
    for n,t in zip(cl,T.file): C.setdefault(T.files[t]['path'],set()).add(n)
    G=(('overlap kept',K-X,6),('overlap left out as a copy',X-K,6),('more than 600 clicks',{p for p in C if 'crowded' in C[p]},4),('only chance trains',{p for p in C if C[p]=={'chance'}},4),('no train',set(R)-set(C),4)); r=np.random.default_rng(0); out=[]
    for why,s,n in G: out+=[(p,why,hashlib.sha256(fetch(p)).hexdigest()) for p in sorted(r.choice(sorted(s),n,replace=False))]
    (H/'sample.csv').write_text('path,why,sha256\n'+''.join(','.join(x)+'\n' for x in out))
def fetch(p):
    import urllib.request
    return urllib.request.urlopen('https://storage.googleapis.com/noaa-passive-bioacoustic/'+p,timeout=180).read()
def sample():
    import reader,pairs as P
    L=rows('recordings.csv.gz'); no={r['path']:k for k,r in enumerate(L)}; W={}; bad=0
    for r in rows('trains.csv.gz'): W.setdefault(int(r['recording']),[]).append((int(r['clicks']),round(float(r['pace']),6),round(float(r['score']),4)))
    for s in csv.DictReader(open(H/'sample.csv')):
        b=fetch(s['path']); sha=hashlib.sha256(b).hexdigest()==s['sha256']; md=base64.b64encode(hashlib.md5(b).digest()).decode()==L[no[s['path']]]['md5']; o=reader.read(reader.decode(b)); o['path']=s['path']; v=P.sure(o)
        got=[(len(t['t']),round(float(t['pace']),6),round(float(x),4)) for t,x in zip(o['trains'],v) if t['counts']]; ok=sha and md and got==W.get(no[s['path']],[]); bad+=not ok; say(s['path'].split('/')[-1],s['why'],'| SHA-256',sha,'MD5',md,'| trains',len(got),'same' if ok else ('DIFFERENT',got,W.get(no[s['path']])))
    say('all the same' if not bad else f'{bad} DIFFER')
if __name__=='__main__': {'check':check,'write':write,'sample':sample}[sys.argv[1]]()

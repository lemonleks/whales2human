"""python3 gates.py counts | company | copies | power : gates G2 to G7 of plan.md. No real pair's paces are compared here"""
import csv,gzip,pickle,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pairs as P, reader
from rules import at_once,copy
TABLE=P.H.parent/'pace-hours-canada/clear-trains.csv.gz'
say=lambda *a:print(*a,flush=True)
def counts():
    n=len(list(csv.DictReader(gzip.open(P.H/'recordings.csv.gz','rt')))); A,B=P.load(),P.load('other'); say(f'G2: {len(A)+len(B)} of {n} files read, MD5 right (the reader stops otherwise)')
    T=P.Trains(A); O=P.Trains(B); say(f'{len(T.y)} counted trains in {len(set(T.file))} of {len(A)} files of the table, {T.clear.sum()} with a clear spacing, {T.sure.sum()} sure, {(T.sure&T.clear).sum()} both, {T.firm.sum()} firm; in the 1000 others {len(O.y)} in {len(set(O.file))} files, {O.clear.sum()} clear')
    by={}
    for r in csv.DictReader(gzip.open(TABLE,'rt')): by.setdefault(r['file'],[]).append(r)
    K=sorted(by); K=[K[i] for i in np.random.default_rng(0).permutation(len(K))[:500]]; F={o['path'].split('/')[-1]:o for o in A}; c=np.zeros(6)
    for f in K:
        for r in by[f]:
            best=9.; sp=None
            for t in F[f]['trains']:
                if not t['counts']: continue
                s,e=float(r['start']),float(r['end']); a,b=t['t'][0],t['t'][-1]
                if min(e,b)-max(s,a)>=min(e-s,b-a)/2:
                    d=abs(np.log(t['pace']/float(r['pace'])))
                    if d<best: best=d; sp=t.get('r1')
            c[0]+=1; c[1]+=best<np.log(1.08); c[2]+=best<np.log(1.03)
            if best<np.log(1.08) and sp and sp[3]: c[3]+=1; c[4]+=abs(sp[0]-float(r['spacing']))<=.15
    say(f'G3: of {c[0]:.0f} trains of the table in 500 files {c[1]/c[0]:.1%} found with a pace within 8% ({c[2]/c[0]:.1%} within 3%); {c[3]:.0f} clear in both, spacing within 0.15 ms in {c[4]/max(1,c[3]):.1%}:', 'passed' if c[1]/c[0]>=.7 else 'FAILED')
    h=np.array([[t['r1h'][0][0],t['r1h'][1][0]] for t,k in zip(T.row,T.clear) if k and t['r1h'][0][3] and t['r1h'][1][3]]); ok=(abs(h[:,0]-h[:,1])<=.15).mean()
    i,j,c=T.once(); k=~T.copies(i,j,c); say(f'pairs at once: {len(i)}, copies {(~k).sum()}, T1 {k.sum()} in {len(set(T.file[i[k]]))} files and {len(set(T.week[i[k]]))} weeks')
    b=k&T.clear[i]&T.clear[j]; d=abs(T.sp[i]-T.sp[j])[b]; near=(d<=.15).mean()
    say(f'G4: halves of a clear train within 0.15 ms: {ok:.1%} of {len(h)}; pairs of T1 clear in both {b.sum()}, within 0.15 ms of each other {near:.1%}, 1 ms or more {(d>=1).sum()}:','passed' if ok>=.8 and near<=.25 else 'FAILED')
    r=np.random.default_rng(0); q=np.flatnonzero(T.clear); a=r.choice(q,200000); e=r.choice(q,200000); m=(T.rec[a]==T.rec[e])&(abs(T.h[a]-T.h[e])>240); say(f'   clear trains of one deployment more than 10 days apart read within 0.15 ms in {(abs(T.sp[a]-T.sp[e])[m]<=.15).mean():.1%}; copies clear in both: {(abs(T.sp[i]-T.sp[j])[~k&T.clear[i]&T.clear[j]]<=.15).mean():.1%} within 0.15 ms')
    y,x=T.third(i[k],j[k]); u=np.bincount(np.searchsorted(np.unique(T.week[y]),T.week[y])) if len(y) else [0]; say(f'T2: {len(y)} pairs, {len(set(y))} trains Y, {len(u)} weeks, heaviest {max(u)/max(1,len(y)):.0%}; by deployment',{str(n):int((T.rec[y]==a).sum()) for a,n in enumerate(T.names)})
_F=None
def _sum(ix):
    """recordings laid over each other and read again: the pairs of T1, whichever recording their clicks come from"""
    fs=[_F[i] for i in ix]; q=np.concatenate([o['q'] for o in fs]); s=np.concatenate([o['s'] for o in fs]); w=np.repeat(np.arange(len(fs)),[len(o['q']) for o in fs]); o=np.argsort(-s,kind='stable'); keep=np.zeros(len(q),bool); got=np.zeros(int(q.max())+200,bool)
    for k in o:
        if not got[max(0,q[k]-75):q[k]+76].any(): got[q[k]]=True; keep[k]=True
    k=np.flatnonzero(keep); k=k[np.argsort(q[k])]; q,s,w=q[k],s[k],w[k]
    if len(q)>P.MOST: return None
    C=reader.chains(q,s); b=P.beat(q,s,max(o['seconds'] for o in fs),ix[0]+1); R=[t for t in C if t['counts'] and t['top']>=P.FIRM*b and len(t['c'])>=P.LONG]; out=[]
    for x in range(len(R)):
        for y in range(x):
            a,e=R[x],R[y]
            if at_once(a['t'],e['t']):
                c=copy(a['t'],e['t']); z=abs(np.log(a['pace']/e['pace'])); m=[np.bincount(w[t['c']],minlength=len(fs)).argmax() for t in (a,e)]; out.append((c>=P.COPY or (c>=P.ALIKE and z<=np.log(1.03)),a['pace'],e['pace'],m[0]==m[1]))
    return out
def simple(a,b,w=1.): return (w*a*b).sum()/(w*(a*a+b*b)/2).sum()
def company():
    """likeness that our program gives by itself to recordings that have nothing to do with each other. Kept in company.npz for the score"""
    global _F
    T=P.Trains(P.load()); u=T.firm; off=np.bincount(T.rec[u],T.y[u],len(T.names))/np.maximum(1,np.bincount(T.rec[u],minlength=len(T.names))); n=np.bincount(T.file); _F=T.files; r=np.random.default_rng(0)
    nq=np.array([len(o['q']) for o in T.files]); ids=np.array([k for k in np.flatnonzero(n==1)]); first=np.full(len(T.files),-1); first[T.file]=np.arange(len(T.file)); ids=ids[T.sure[first[ids]]]; rec=T.rec[first[ids]]; h=T.h[first[ids]]; y=T.y[first[ids]]-off[rec]; out={}
    import multiprocessing as mp; sums=[]
    for size in (2,3):
        J=[];A=[]; lim=640/size
        while len(J)<12000:
            a=r.integers(len(ids)); ix=[a]
            while len(ix)<size:
                ok=(rec==rec[a])&(nq[ids]<=640-nq[ids[ix]].sum())
                for b in ix: ok&=abs(h-h[b])>=240
                ok=np.flatnonzero(ok)
                if not len(ok): break
                ix.append(r.choice(ok))
            if len(ix)==size: J.append([int(ids[b]) for b in ix]); A.append(ix)
        with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as Q: O=list(Q.map(_sum,J,chunksize=20))
        sums+=[(size,[int(first[ids[b]]) for b in ix],o) for ix,o in zip(A,O)]; (P.SCAN/'company.sums').write_bytes(pickle.dumps(sums))   # for tables.py
        X=np.array([(*p,off[rec[a[0]]],rec[a[0]]*1000+h[a[0]]//168) for o,a in zip(O,A) if o for p in o],float); c=X[:,0].mean(); X=X[X[:,0]==0]; z=np.log(X[:,1:3])-X[:,4:5]; g=np.unique(X[:,5],return_inverse=True)[1]; m=g.max()+1; D=P.draws(m,4000,size)
        ab,sq=np.bincount(g,z[:,0]*z[:,1],m),np.bincount(g,(z**2).sum(1)/2,m); V=(D@ab)/(D@sq); v=ab.sum()/sq.sum(); al=[(y[a[i]],y[a[j]]) for a,o in zip(A,O) if o is not None for i in range(size) for j in range(i)]; al=np.array(al); same=X[:,3]==1
        say(f'G5: 12000 sums of {size} recordings with one train each, {sum(o is not None for o in O)} of 600 clicks or fewer: {len(z)} pairs by the rules of T1, {c:.1%} more called copies; likeness {v:+.3f} ({np.percentile(V,2.5):+.3f} to {np.percentile(V,97.5):+.3f}), the trains read alone {(al0:=simple(al[:,0],al[:,1])):+.3f}, difference {v-al0:+.3f}; both trains mostly from one recording {same.mean():.1%} of the pairs, their likeness {simple(*z[same].T):+.3f}; paces within 3% {(abs(z[:,0]-z[:,1])<.03).mean():.1%}:','passed' if abs(v-al0)<=.03 else 'FAILED'); out[size]=(v,V)
        # found by the reviewer after the score: lone trains are slower than firm ones, so the mean of the firm trains is the wrong one for both numbers
        R=X[:,5]//1000; u=np.bincount(R.astype(int),weights=z.sum(1),minlength=len(T.names))/np.maximum(1,2*np.bincount(R.astype(int),minlength=len(T.names))); zz=z-u[R.astype(int)][:,None]
        ab,sq=np.bincount(g,zz[:,0]*zz[:,1],m),np.bincount(g,(zz**2).sum(1)/2,m); VV=(D@ab)/(D@sq); vv=ab.sum()/sq.sum(); yo=y-(np.bincount(rec,y,len(T.names))/np.maximum(1,np.bincount(rec,minlength=len(T.names))))[rec]; ao=np.array([(yo[a[i]],yo[a[j]]) for a,o in zip(A,O) if o is not None for i in range(size) for j in range(i)]); ao=simple(ao[:,0],ao[:,1])
        say(f'   AFTER THE SCORE, each set on its own means of deployments: made-up pairs {vv:+.3f} ({np.percentile(VV,2.5):+.3f} to {np.percentile(VV,97.5):+.3f}), the trains read alone {ao:+.3f}, difference {vv-ao:+.3f}; pairs of two recordings {simple(*zz[~same].T):+.3f}, both from one {simple(*zz[same].T):+.3f}:','within 0.03' if abs(vv-ao)<=.03 else 'ABOVE 0.03')
    k=max(out,key=lambda k:out[k][0]); np.savez(P.SCAN/'company.npz',v=out[k][0],V=out[k][1]); say(f'   taken off T1: {out[k][0]:+.3f}, sums of {k}')
def shuffled():
    """sure trains out of shuffled clicks"""
    A=P.load(); k=np.random.default_rng(0).permutation(len(A))[:2000]
    with ProcessPoolExecutor(4) as Q: O=np.array(list(Q.map(_shuffle,[A[i] for i in k],chunksize=20)))
    n=O.sum(0); say(f'G8: 2000 recordings, those of 600 clicks or fewer, real: counted {n[0]}, sure {n[1]}; clicks moved by up to 3 s: counted {n[2]}, sure {n[3]}, {n[3]/n[1]:.1%} of the real:','passed' if n[3]<=.02*n[1] else 'FAILED')
def _shuffle(o):
    import zlib; s=zlib.crc32(o['path'].encode()); r=np.random.default_rng(s); x=np.abs(o['q']+np.round(r.uniform(-15000,15000,len(o['q']))).astype(int)); k=np.argsort(x,kind='stable'); C=reader.chains(x[k],o['s'][k]) if len(x)<=P.MOST else []; b=P.beat(x[k],o['s'][k],o['seconds'],s+1) if any(c['counts'] for c in C) else 0
    return sum(t['counts'] for t in o['trains'])*(len(x)<=P.MOST),int((np.array(o['beat'])>=P.BEAT).sum()),sum(c['counts'] for c in C),sum(c['counts'] and c['top']>=P.BEAT*b for c in C)
def copies():
    T=P.Trains(P.load()); T.row=[t for t,v in zip(T.row,T.firm) if v]; T.file=T.file[T.firm]; r=np.random.default_rng(0); e=[];u=[]
    while len(e)<3000:
        a=T.row[r.integers(len(T.row))]['t'].astype(float); b=a+r.uniform(.03,2.7)+r.uniform(-.004,.004)*(a-a.mean())+r.normal(size=len(a))*.001; b=b[r.random(len(b))>.25]; a=a[r.random(len(a))>.15]
        if at_once(a,b): e.append(copy(a,b))
    while len(u)<3000:
        i,j=r.integers(len(T.row),size=2); a,b=T.row[i]['t'].astype(float),T.row[j]['t'].astype(float)
        if T.file[i]!=T.file[j] and at_once(a,b): u.append(copy(a,b))
    e,u=np.array(e),np.array(u); a,b=(e>=P.COPY).mean(),(u>=P.COPY).mean(); say(f'G6: made-up echoes called copies {a:.1%}, unrelated trains {b:.1%}:','passed' if a>=.95 and b<=.08 else 'FAILED', '| at 0.4',f'{(u>=.4).mean():.1%}','at 0.6',f'{(e>=.6).mean():.1%} {(u>=.6).mean():.1%}')
def power(worlds=1000):
    T=P.Trains(P.load()); i,j,c=T.once(); k=~T.copies(i,j,c); i,j=i[k],j[k]; y,x=T.third(i,j); r=np.random.default_rng(3); z=T.less(T.y,T.firm); own=np.load(P.SCAN/'company.npz')['V'][:500]; own=own-own.mean()
    fi=np.unique(T.rec*1e6+T.h,return_inverse=True)[1]; nf=fi.max()+1; fr=np.zeros(nf,int);fh=np.zeros(nf); fr[fi]=T.rec;fh[fi]=T.h; gap=np.r_[1e9,np.diff(fh)]; gap[np.r_[True,np.diff(fr)!=0]]=1e9
    def ou(hours):
        """a level shared by a deployment that fades in so many hours"""
        ph=np.exp(-gap/hours); e=r.normal(size=nf)*np.sqrt(1-ph**2); o=np.empty(nf); v=0.
        for a in range(nf): v=ph[a]*v+e[a]; o[a]=v
        return o[fi]
    for name,(a,b) in (('T1',(i,j)),):
        if len(a)<20: say('G7',name,len(a),'pairs: FAILED'); continue
        use=T.firm if name=='T1' else T.sure&T.clear; oa,ob=T.otherday(np.r_[a,b],use); ids=np.unique(np.r_[T.week[np.where(T.h[a]<=T.h[b],a,b)],T.week[np.where(T.h[oa]<=T.h[ob],oa,ob)]]); m=len(ids); D=P.draws(m,500,2)
        def prep(a,b): n=np.bincount(np.r_[a,b],minlength=len(z)); return np.searchsorted(ids,T.week[np.where(T.h[a]<=T.h[b],a,b)]),1/np.sqrt(n[a]*n[b])
        u,w=prep(a,b); ou_,ow=prep(oa,ob); W=np.bincount(u,w,m); say(f'G7 {name}: {len(a)} pairs, {(W>0).sum()} weeks worth {W.sum()**2/(W**2).sum():.0f} equal weeks; control of other days {len(oa)} pairs'); fade=(w*np.exp(-abs(T.h[a]-T.h[b])/4)).sum()/w.sum()
        S=np.array([r.choice(ok,worlds) if len(ok) else np.full(worlds,n) for n in b for ok in [np.flatnonzero(use&(T.rec==T.rec[n])&(abs(T.h-T.h[n])>=240)&(abs((T.h-T.h[n]+12)%24-12)<=1.5))]])
        def test(p,q,u,w): A,B=np.bincount(u,w*p*q,m),np.bincount(u,w*(p*p+q*q)/2,m); return A.sum()/B.sum(),(D@A)/(D@B)-own
        for lab,kind,rho in (('normal paces, no link',1,0),('normal paces, no link but a level that fades in ten days, +0.20',4,.2),('normal paces, +0.20 within hours',1,.2),('normal paces, +0.20 on average, in half of the deployments',3,.4),('real paces, strangers (control not used)',2,0),('real paces, +0.20 (control not used)',2,.2)):
            O=[]
            for n in range(worlds):
                if kind==2: p=z[a]; q=np.where(r.random(len(b))<rho,p,z[S[:,n]]); v,V=test(p,q,u,w); V=V[np.isfinite(V)]; d=1.
                else:
                    g=min(1,rho/(1 if kind==4 else fade))*np.ones(len(z))
                    if kind==3: g=g*(r.permutation(len(T.names))<len(T.names)/2)[T.rec]
                    x=np.sqrt(g)*(ou(240 if kind==4 else 4) if rho else 0)+np.sqrt(1-g)*r.normal(size=len(z)); x=T.less(x,use); v,V=test(x[a],x[b],u,w); _,C=test(x[oa],x[ob],ou_,ow); d=np.nanpercentile(V-C,2.5)
                lo,hi=np.nanpercentile(V,[2.5,97.5]); O.append((v,np.nanstd(V),lo>.05 and d>.05,not(lo>.05 and d>.05) and hi<.10))
            O=np.array(O,float); f=O.mean(0); null=rho==0 or kind==4; say(f'   {lab}: mean {f[0]:+.3f}, error {f[1]:.3f}, yes {f[2]:.1%}, no {f[3]:.1%}:','passed' if (f[2]<=.05 if null else f[2]>=.8) else 'FAILED')
if __name__=='__main__': {'counts':counts,'company':company,'copies':copies,'shuffled':shuffled,'power':power}[sys.argv[1]]()

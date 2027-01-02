"""Recovered independent verifier: first-world replay and full accounting.
The original review was executed from stdin before the ephemeral checkout loss;
this file transcribes its algorithm for reproducibility, not a preregistration.
"""
import numpy as np, math, hashlib, csv, bisect, itertools
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

R=Path(__file__).resolve().parent
ROOT=R.parents[1]
for l in (R/'upstream.sha256').read_text().splitlines():
    h,p=l.split(); assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
print('all pinned source hashes pass')
N=100
CASES=[(0,3.2,0,0),(1,1.4,0,0),(2,3.2,0,0)]+[(10+i*8+j*4+k,w,q,d) for i,w in enumerate((1.4,3.2)) for j,q in enumerate((.25,.5)) for k,d in enumerate((.3,.6,1,1.5))]
D=.18; STEP=10.; P=4.2

def interval(t,role,glo=None,w=0,margin=0):
    f=1-role[0]
    if role[0]!=role[-1]: return f,0.,0.
    candidates=[(-1e100,1e100)]
    for i in range(len(t)-1):
        coeff=int(role[i+1]==f)-int(role[i]==f)
        if coeff:
            a=(D-(t[i+1]-t[i]))/coeff; b=(STEP-(t[i+1]-t[i]))/coeff
            candidates.append((min(a,b),max(a,b)))
    if glo is not None:
        candidates += [(float(glo[i]-margin-t[i]),float(glo[i]+w+margin-t[i])) for i in range(len(t)) if role[i]==f]
    l,h=max(x[0] for x in candidates),min(x[1] for x in candidates)
    assert l<1e-8 and h>-1e-8
    return f,l,h

def shift(t,role,rng,n=99,glo=None,w=0,margin=0,production=False):
    f,l,h=interval(t,role,glo,w,margin)
    if h-l<=1e-9:return np.tile(t,(n,1))
    if production:
        s=rng.uniform(l,h,(max(4*n,64),1)).ravel()
        u=t[None,:]+s[:,None]*(role[None,:]==f)
        d=np.diff(u,axis=1); good=np.all((d-D>=-1e-9)&(d<=10+1e-9),axis=1)
        assert good.sum()>=n
        return u[good][:n]
    return t[None,:]+rng.uniform(min(l,0.),max(h,0.),n)[:,None]*(role[None,:]==f)

def make(case):
    c,w,q,d=case
    streams=[np.random.default_rng(np.random.SeedSequence((20270102,c,0,s))) for s in range(6)]
    raw=[]; rejects=0; op=ch=ac=asc=0
    for g in range(14):
        for b in range(2):
            t=[]; roles=[]
            for k in range(8):
                while True:
                    a,bv=streams[0].uniform(size=2)*w
                    if abs(a-bv)>=D:break
                    rejects+=1
                p=sorted([(a+k*P,0),(bv+k*P,1)])
                t.extend([x[0] for x in p]); roles.extend([x[1] for x in p])
            t=np.array(t); offset=t[0]; t-=offset; roles=np.array(roles); gates=np.repeat(np.arange(8)*P-offset,2)
            if q:
                for i in range(1,len(t)-1,2):
                    if roles[i-1]!=0 or roles[i]!=1:continue
                    op+=1
                    if streams[1].random()>=q:continue
                    ch+=1; x=t[i-1]+D+d*math.exp(.1*streams[1].standard_normal())
                    if gates[i]<=x<=gates[i]+w and x>=t[i-1]+D and x+D<=t[i+1] and x-t[i-1]<=STEP and t[i+1]-x<=STEP:
                        t[i]=x;ac+=1;asc+=i-1>=2
            if c==0:t=shift(t,roles,streams[2],n=1,production=True)[0]
            raw.append((g,t,roles,gates))
    ret={}
    for mid,m in enumerate(['global','matched','widened']):
        if c==0 and mid>0:continue
        rows=[];cross=set();vari=set()
        for g,t,roles,gates in raw:
            f,l,h=interval(t,roles)
            for j in range(2,len(t)-1):
                if roles[j]==roles[j+1]:continue
                base=t[j+1]-t[j]-D; coeff=int(roles[j+1]==f)-int(roles[j]==f)
                limits=sorted((base+coeff*l,base+coeff*h))
                if limits[0]<2.5<=limits[1]:cross.add(g)
            l2,h2=(l,h) if mid==0 else interval(t,roles,gates,w,.35 if mid==2 else 0)[1:]
            idx=[j for j in range(2,len(t)-1) if roles[j]!=roles[j+1]]
            if idx and h2-l2>1e-9:vari.add(g)
            refs=shift(t,roles,streams[mid+3],production=mid==0,glo=None if mid==0 else gates,w=w,margin=.35 if mid==2 else 0)
            allrows=np.vstack([t,refs]); row=np.maximum(np.diff(allrows,axis=1)-D,0)[:,idx].tolist()
            if not rows:rows=row
            else:
                for dest,part in zip(rows,row):dest.extend(part)
        ncol=len(rows[0]); pool=sorted(itertools.chain.from_iterable(rows)); short=[]; peaks=[]
        for row in rows:
            x=sorted(row); short.append(bisect.bisect_left(x,2.5)); peak=0
            for j,t0 in enumerate(x):
                peak=max(peak,bisect.bisect_left(pool,t0)-N*j,N*(j+1)-bisect.bisect_right(pool,t0))
            peaks.append(peak)
        deficit=sum(short)-N*short[0]; nh=sum(x>=peaks[0] for x in peaks[1:]); sh=sum(x>=deficit for x in peaks[1:]); s=int(deficit>0 and sh<=4)
        ret[(c,m)]={'scan':int(nh<=4),'scan_hits':nh,'short':s,'short_guarded':int(s and len(cross)>=6),'short_hits':sh,'peak':peaks[0]/100,'deficit':deficit/100,'observed_short':short[0],'mean_short':sum(short)/100,'scored_switches':ncol,'informative_groups':len(cross),'varying_groups':len(vari),'overlap_redraws':rejects,'opportunities':op,'chosen':ch,'accepted':ac,'accepted_scored':asc}
    return ret

computed={}
for case in CASES:computed.update(make(case))
print('independent first-world calculations completed',len(computed))
with open(R/'worlds.csv') as f:raw=list(csv.DictReader(f))
first={(int(r['cell']),r['method']):r for r in raw if r['world']=='0'}
errs=[]
for key,v in computed.items():
    for k,x in v.items():
        y=float(first[key][k])
        if abs(y-x)>1e-8:errs.append((key,k,x,y))
print('comparisons',len(computed)*len(next(iter(computed.values()))),'mismatch',len(errs))
assert not errs, errs[:50]
print('all rows',len(raw))
z=NormalDist().inv_cdf(.995); by=defaultdict(list)
for r in raw:by[int(r['cell']),r['method']].append(r)
assert len(by)==55
for (c,m),rs in sorted(by.items()):
    n=1000 if c<3 else 400
    assert len(rs)==n and {int(r['world']) for r in rs}==set(range(n)); assert sum(int(r['integer_first_world_check']) for r in rs)==1
    for r in rs:
        assert int(r['scan'])==int(int(r['scan_hits'])<=4)
        assert int(r['short'])==int(float(r['deficit'])>0 and int(r['short_hits'])<=4)
        assert int(r['short_guarded'])==int(int(r['short']) and int(r['informative_groups'])>=6)
        assert int(r['accepted_scored'])<=int(r['accepted'])<=int(r['chosen'])<=int(r['opportunities'])
        assert int(r['scored_switches'])>0
    if c<3 or c==23:
        k=sum(int(r['scan']) for r in rs);p=k/n;den=1+z*z/n;cen=(p+z*z/(2*n))/den;rad=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
        a=sum(int(r['accepted']) for r in rs);ch=sum(int(r['chosen']) for r in rs)
        print(c,m,k,n,'rate',p,'99%',(max(0,cen-rad),min(1,cen+rad)),'accepted/chosen',a/ch if ch else None)
print('all row keys, thresholds, guards and count constraints correct')

with open(R/'summary.csv') as f:summaries=list(csv.DictReader(f))
g0={(int(q['cell']),int(q['world'])):q for q in raw if q['method']=='global'}
errs=[];count=0
for h in summaries:
    c,m=int(h['cell']),h['method'];a=by[c,m];n=len(a)
    E={'worlds':n};ksum=lambda k:sum(float(q[k]) for q in a)
    for k in ['scan','short','short_guarded','opportunities','chosen','accepted','accepted_scored','overlap_redraws']:E[k]=ksum(k)
    for t,k in [('less6_informative','informative_groups'),('less6_varying','varying_groups')]:E[t]=sum(int(q[k])<6 for q in a)
    for t,k in [('mean_informative','informative_groups'),('mean_varying','varying_groups'),('mean_switches','scored_switches'),('mean_peak','peak'),('mean_deficit','deficit')]:E[t]=ksum(k)/n
    E['moved_chosen']=E['accepted']/E['chosen'] if E['chosen'] else ''
    E['moved_all_scored']=E['accepted_scored']/ksum('scored_switches')
    gt=mt=0
    for q in a:
        x=bool(int(g0[c,int(q['world'])]['scan']));y=bool(int(q['scan']));gt+=x and not y;mt+=y and not x
    E['global_only']=gt;E['method_only']=mt
    E['paired_p']=min(1.,sum(math.comb(gt+mt,i) for i in range(min(gt,mt)+1))*2/(2**(gt+mt))) if gt+mt else 1.
    for k in ['scan','short','short_guarded']:
        t=E[k]/n;den=1+z*z/n;cen=(t+z*z/(2*n))/den;radius=z*math.sqrt(t*(1-t)/n+z*z/(4*n*n))/den
        E[k+'_rate']=t;E[k+'_lo99']=max(0.,cen-radius);E[k+'_hi99']=min(1.,cen+radius)
    for k,e in E.items():
        count+=1
        if e=='':
            if h[k]!='':errs.append((c,m,k,e,h[k]))
        elif abs(float(h[k])-e)>1e-10*max(1,abs(e)):errs.append((c,m,k,e,h[k]))
print('summary measurements',count,'mismatches',len(errs));assert not errs,errs[:10]
invariants=['width','share','delay','observed_short','scored_switches','informative_groups','overlap_redraws','opportunities','chosen','accepted','accepted_scored','integer_first_world_check']
for q in raw:
    g=g0[int(q['cell']),int(q['world'])]
    for k in invariants:assert abs(float(q[k])-float(g[k]))<1e-9,(q['cell'],q['world'],q['method'],k)
print('paired invariants verified',len(raw)*len(invariants))

"""Attacks on T-2770 with the reviewer's own program: limits, edges, narrow bumps. usage: python -I limits.py aowl_20250916.txt"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import recount as rc, numpy as np
from recount import *
s=load(sys.argv[1]); daily={**s['Maury'],**s['CoML']}; tw={v:d for v,d in s['Townsend'].items() if v not in daily}
TD=table(daily); TT=table(tw,True)
jd=[jd0(T[:,1])-T[:,2]/360 for T in(TD,TT)]; tru=[elong(j)/360 for j in jd]
S=grid(); cov=lambda F:F.T@F/len(F); L0=stats.chi2.ppf(.95,4); rng=np.random.default_rng(5)
def false(T,j,ys,sp,offs,**k):
    out=[]
    for s_,o in zip(sp,offs):
        P=365.2425/s_; rc.length.scale=29.530588/P; out.append([r[0] for r in fit(T,j/P+o,ys,**k)])
    rc.length.scale=1.; return np.array(out)
b=fit(TD,tru[0],[TD[:,3]])[0][0]
print('A. limit with other false-month draws (random start phases)')
allF=[]
for t in range(4):
    F=false(TD,jd[0],[TD[:,3]],S,rng.random(600))[:,0]; V=cov(F); allF.append(F)
    print('  draw',t,'limit %.1f%%'%(100*limit(b,V,L0)),'Q %.2f'%(b@np.linalg.solve(V,b)),flush=True)
# fixed phase origin so that neighbours are comparable: effective number of months
F=false(TD,jd[0],[TD[:,3]],S,np.zeros(600))[:,0]; V=cov(np.concatenate(allF))
iu=np.linalg.cholesky(np.linalg.inv(V)); 
Qf=np.einsum('ij,jk,ik->i',F,np.linalg.inv(V),F); q=Qf-Qf.mean(); ac=[1]+[(q[k:]*q[:-k]).sum()/(q*q).sum() for k in range(1,40)]
tau=1+2*sum(a for a in ac[1:] if a>0.05); neff=600/tau; print('B. pooled limit %.1f%%; autocorrelation of Q lag1..5'%(100*limit(b,V,L0)),np.round(ac[1:6],2),'effective months ~%.0f'%neff)
for n in(60,100,200): h=4*n/(n-3)*stats.f.ppf(.95,4,n-3); print('   Hotelling limit with',n,'months %.1f%%'%(100*limit(b,V,h)))
# voyage-cluster sandwich
bb,I,G=fit(TD,tru[0],[TD[:,3]],detail=True)[0]; J=np.linalg.inv(I); v=TD[:,0].astype(int)
for nm,g in(('voyage',v),('date',TD[:,1].astype(int))):
    k=np.unique(g,return_inverse=True)[1]; sc=np.stack([np.bincount(k,G[:,j]) for j in range(4)],1); Vv=J@(sc.T@sc)@J
    print('   limit with',nm,'as unit %.1f%%'%(100*limit(b,Vv,L0)),'Q %.2f'%(bb@np.linalg.solve(Vv,bb)),flush=True)
print('C. catch charts: mean of false-month coefficients (should be 0)')
def charts(T,j,tr,nm):
    f=false(T,j,[T[:,3]],S,rng.random(600))[:,0]; bt=fit(T,tr,[T[:,3]])[0][0]; Vt=cov(f); w=np.linalg.solve(Vt,b); m=f.mean(0)
    Vc=np.cov(f.T); z0=w@bt/np.sqrt(w@Vt@w); z1=w@(bt-m)/np.sqrt(w@Vc@w)
    print('  ',nm,'mean',np.round(m,4),'sd',np.round(f.std(0),4),'b',np.round(bt,4),'step2 p %.3f, mean removed %.3f'%(stats.norm.sf(z0),stats.norm.sf(z1)),flush=True)
charts(TT,jd[1],tru[1],'all days')
e=np.r_[True,TT[1:,0]!=TT[:-1,0]]; e|=np.r_[TT[1:,0]!=TT[:-1,0],True]; k=~e
charts(TT[k],jd[1][k],tru[1][k],'without first and last catch day')
print('D. narrow bins'); 
for nb in(10,15,30):
    des=lambda u,nb=nb:(np.minimum((u*nb).astype(int),nb-1)[:,None]==np.arange(1,nb)).astype(float)
    bt=fit(TD,tru[0],[TD[:,3]],design=des)[0][0]; f=false(TD,jd[0],[TD[:,3]],S[::2],rng.random(300),design=des)[:,0]; Vb=cov(f)
    full=np.vstack([np.zeros(nb-1),np.eye(nb-1)]); pd=(full[:,None]-full[None]).reshape(-1,nb-1); se=np.sqrt(np.einsum('ij,jk,ik->i',pd,Vb,pd))
    mx=np.max(abs(f@pd.T)/np.where(se>0,se,np.inf),1); c=np.quantile(mx,.95); est=pd@bt
    print(f'   {nb} bins: seen range {100*(est.max()):.1f}%, p of largest pair {(mx>=np.max(abs(est)/np.where(se>0,se,np.inf))).mean():.3f}, largest pair difference allowed {100*(abs(est)+c*se).max():.1f}%',flush=True)
print('E. planted bump around the full moon, sperm whales only, 200 trials: share with step 1 p<.05, and share with NO (limit<20%)')
Vi=np.linalg.inv(V); y=TD[:,3]
for days,up in((3,.2),(3,.3),(3,.5),(5,.2),(5,.3)):
    a=n=0
    for t in range(200):
        P=365.2425/rng.choice(S); rc.length.scale=29.530588/P; o=rng.random(); u=(jd[0]/P+o)%1
        inb=abs(u-.5)<days/2/29.53; keep=inb|(rng.random(len(y))<1/(1+up)); yy=y*keep
        r=fit(TD,jd[0]/P+o,[yy])[0]; sc=13783/r[1]; Q=r[0]@Vi@r[0]/sc
        if stats.chi2.sf(Q,4)<.05: a+=1
        elif limit(r[0],V*sc,L0)<.2: n+=1
    rc.length.scale=1.; print(f'   {days} days, {100*up:.0f}% more: found {a/2:.1f}%, wrong NO {n/2:.1f}%',flush=True)

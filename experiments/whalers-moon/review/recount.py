"""Independent recount for T-2770, written by the reviewer from plan.md alone.
usage: python -I recount.py aowl_20250916.txt"""
import sys, datetime as D
import numpy as np
from scipy import stats
R=np.pi/180
BAL={'Right','Whale','Finback','Humpback','Bowhead','Gray','Blue'}
def elong(jd):
    # moon longitude, 14 largest terms of Meeus ch. 47, minus sun longitude (ch. 25); degrees, continuous
    T=(jd-2451545.0)/36525
    Lp=218.3164477+481267.88123421*T; Do=(297.8501921+445267.1114034*T)*R
    M=(357.5291092+35999.0502909*T)*R; Mp=(134.9633964+477198.8675055*T)*R; F=(93.2720950+483202.0175233*T)*R
    dl=(6.288774*np.sin(Mp)+1.274027*np.sin(2*Do-Mp)+.658314*np.sin(2*Do)+.213618*np.sin(2*Mp)-.185116*np.sin(M)
        -.114332*np.sin(2*F)+.058793*np.sin(2*Do-2*Mp)+.057066*np.sin(2*Do-M-Mp)+.053322*np.sin(2*Do+Mp)
        +.045758*np.sin(2*Do-M)-.040923*np.sin(M-Mp)-.034720*np.sin(Do)-.030383*np.sin(M+Mp)+.015327*np.sin(2*Do-2*F))
    Ls=280.46646+36000.76983*T+1.914602*np.sin(M)+.019993*np.sin(2*M)
    return Lp+dl-Ls
def jd0(o): return o+1721424.5      # date.toordinal() -> JD at 0h
def load(fn):
    src={}
    for i,l in enumerate(open(fn,encoding='utf8')):
        if i==0: continue
        f=l.rstrip('\n').split('\t'); s=f[12]
        if s not in('Maury','CoML','Townsend'): continue
        try: o=D.date(int(f[6]),int(f[5]),int(f[4])).toordinal()
        except ValueError: src.setdefault('bad',[]).append((s,f[1])); continue
        d=src.setdefault(s,{}).setdefault(f[1],{}); e=d.setdefault(o,[None,0,0,0])
        try: e[0]=float(f[3])
        except ValueError: pass
        if f[7] in('Sight','Strike'):
            if f[8]=='Sperm':
                e[1]=1
                if f[7]=='Strike': e[3]=1
            if f[8] in BAL: e[2]=1
    return src
def table(voy,fill=False):
    out=[]; 
    for k,(v,d) in enumerate(sorted(voy.items())):
        days=sorted(d); lon=next((d[o][0] for o in days if d[o][0] is not None),0.)
        if fill:
            c=[o for o in days if d[o][1] or d[o][2]]
            if not c: continue
            rng=range(c[0],c[-1]+1)
        else: rng=days
        for o in rng:
            e=d.get(o,(None,0,0,0))
            if e[0] is not None: lon=e[0]
            out.append((k,o,lon,e[1],e[2],e[3]))
    return np.array(out,float)
def fit(T,cyc,ys,H=2,design=None,detail=False):
    """cyc = phase in turns (continuous). ys: columns of 0/1. returns b for each y"""
    c=np.floor(cyc).astype(np.int64); g=T[:,0].astype(np.int64)*100000+(c-c.min())
    # voyage-months are contiguous in the sorted table
    st=np.r_[True,g[1:]!=g[:-1]]; gi=np.cumsum(st)-1; n=np.bincount(gi).astype(float)
    a=2*np.pi*cyc
    X=np.stack([f(h*a) for h in range(1,H+1) for f in(np.cos,np.sin)],1) if design is None else design(cyc-c)
    # length of the month in whole days on this ship: take the days between its two new moons
    L=length(T,cyc,st,gi)
    mx=np.stack([np.bincount(gi,X[:,j]) for j in range(X.shape[1])],1)/n[:,None]
    Z=X-mx[gi]; res=[]
    for y in ys:
        k=np.bincount(gi,y); ok=(n>=L/2)&(k>0); w=ok[gi]
        r=(k/n)[gi]*w
        U=(Z*(y*w)[:,None]).sum(0); I=(Z*r[:,None]).T@Z
        b=np.linalg.solve(I,U)
        res.append((b,int((y*w).sum()),int(ok.sum()),I) if not detail else (b,I,Z*((y*w-r)[:,None])))
    return res
def length(T,cyc,st,gi): return 29.530588/length.scale
length.scale=1.
def grid():
    s=np.linspace(365.2425/38.9,365.2425/23.7,20001); Y=365.2425
    ok=np.ones(len(s),bool)
    for c,w in((Y/29.530588,.15),(12,.1),(Y/27.321662,.1),(Y/27.55455,.1)): ok&=abs(s-c)>=w
    s=s[ok]; return s[np.linspace(0,len(s)-1,600).round().astype(int)]
A=2*np.pi*np.arange(120)/120; C=np.stack([np.cos(A),np.sin(A),np.cos(2*A),np.sin(2*A)],1)
PD=(C[:,None]-C[None]).reshape(-1,4)
def swing(b): v=C@b; return v.max()-v.min()
def limit(b,V,crit): return (abs(PD@b)+np.sqrt(crit*np.einsum('ij,jk,ik->i',PD,V,PD))).max()
def rep(nm,b,V,F,n,m):
    Q=b@np.linalg.solve(V,b); QF=np.einsum('ij,jk,ik->i',F,np.linalg.inv(V),F)
    p=max(stats.chi2.sf(Q,4),(1+(QF>=Q).sum())/(1+len(F)))
    print(f"{nm:26s} days {n:6d} months {m:6d} b {np.round(b,4)} sd {np.round(np.sqrt(np.diag(V)),4)} Q {Q:.2f} p {p:.4f} swing {100*swing(b):.1f}% limit {100*limit(b,V,stats.chi2.ppf(.95,4)):.1f}%")
if __name__=='__main__':
    s=load(sys.argv[1]); print('bad dates',{k:sum(x[0]==k for x in s['bad']) for k in('Maury','CoML','Townsend')})
    both=set(s['Maury'])&set(s['CoML']); daily={**s['Maury'],**s['CoML']}
    tw={v:d for v,d in s['Townsend'].items() if v not in daily}
    print('voyages both',len(both),'daily',len(daily),'townsend',len(s['Townsend']),'kept',len(tw))
    TD=table(daily); TT=table(tw,True)
    print('daily ship-days',len(TD),'sperm',int(TD[:,3].sum()),'baleen',int(TD[:,4].sum()),'struck',int(TD[:,5].sum()))
    print('charts ship-days',len(TT),'sperm',int(TT[:,3].sum()),'baleen',int(TT[:,4].sum()))
    jd=[jd0(T[:,1])-T[:,2]/360 for T in(TD,TT)]; tru=[elong(j)/360 for j in jd]
    BD=fit(TD,tru[0],[TD[:,3],TD[:,4],TD[:,5]]); BT=fit(TT,tru[1],[TT[:,3]])
    FD=[];FT=[]
    for sp in grid():
        P=365.2425/sp; length.scale=29.530588/P
        FD.append([r[0] for r in fit(TD,jd[0]/P,[TD[:,3],TD[:,4],TD[:,5]])]); FT.append(fit(TT,jd[1]/P,[TT[:,3]])[0][0])
    length.scale=1.
    FD=np.array(FD);FT=np.array(FT); cov=lambda F:F.T@F/len(F)
    Vs,Vb,Vk,Vt=cov(FD[:,0]),cov(FD[:,1]),cov(FD[:,2]),cov(FT); Vd=cov(FD[:,0]-FD[:,1])

    rep('daily sperm',BD[0][0],Vs,FD[:,0],*BD[0][1:3]); rep('daily baleen',BD[1][0],Vb,FD[:,1],*BD[1][1:3])
    rep('daily sperm struck',BD[2][0],Vk,FD[:,2],*BD[2][1:3]); rep('charts sperm',BT[0][0],Vt,FT,*BT[0][1:3])
    bs,bb,bt=BD[0][0],BD[1][0],BT[0][0]
    def proj(b,V,F,M):
        w=np.linalg.solve(M,bs); z=b@w/np.sqrt(w@V@w); return z,stats.norm.sf(z),((F@w)>=b@w).mean()
    for nm,M in(('V charts',Vt),('V daily',Vs)): print('step 2 with',nm,'z %.2f p %.4f false share %.4f'%proj(bt,Vt,FT,M))
    for nm,M in(('V diff',Vd),('V daily',Vs)): print('step 3 with',nm,'z %.2f p %.4f false share %.4f'%proj(bs-bb,Vd,FD[:,0]-FD[:,1],M))
    v1,v2=Vs[2,2],Vt[2,2]; w=v2/(v1+v2); b3=w*bs[2]+(1-w)*bt[2]; f=w*FD[:,0,2]+(1-w)*FT[:,2]; sd=np.sqrt((f**2).mean())
    print(f"claim of 1959: b3 {b3:.4f} sd {sd:.4f} upper {b3+1.645*sd:.4f}")
    W=np.linalg.inv(np.linalg.inv(Vs)+np.linalg.inv(Vt)); G=W@np.linalg.inv(Vs); bj=G@bs+(np.eye(4)-G)@bt; Fj=FD[:,0]@G.T+FT@(np.eye(4)-G).T
    rep('joined',bj,cov(Fj),Fj,0,0)

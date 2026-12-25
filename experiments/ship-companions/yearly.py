"""Chosen AFTER the score: made-up tables in which company changes from year to year, as the real one does more than the planned tables.
usage: yearly.py global.csv company            how well a list of usual companions foretells company in ONE haul of a year not used (nothing about the next haul)
       yearly.py global.csv worlds N SEED       the two ratios when a share of the friendships is dealt anew each year"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from companions import *
from after import company_heldout
def shipdays(d,Y,g):
    day=d['day']; m=day.max()+1; G=Y.shape[1]; YD=np.zeros((m,G)); np.maximum.at(YD,day,Y*1.); yd=np.zeros(m,int); yd[day]=d['yr']; t=np.zeros(m); t[day]=d['T']/8766
    q=1-np.exp(np.array([np.bincount(day,np.log(1-g[:,j]),m) for j in range(G)])).T; return YD,np.minimum(q*YD.sum(0)/q.sum(0),1),yd,t
def world(d,g,Ry,rng,f,bring,shape,sd,out,back,loose,own,newm,solo,add,join,dep,det):
    """as world() in companions.py, with one table of company for each year (Ry, by year)"""
    N,G=d['Y'].shape; yrs=sorted(Ry); iy=np.searchsorted(yrs,d['yr']); Rs=np.stack([Ry[y] for y in yrs]); Us=Rs>=LIM; Js=1-np.exp(-bring*np.maximum(Rs-1,0)**shape); Js[:,np.arange(G),np.arange(G)]=0
    q=logit(g)+1.7; ga=np.log(np.clip(d['gap'],.5,24)/8); nb=d['blk'].max()+1; Y=np.zeros((N,G),bool); z=rng.standard_normal((nb,G))[d['blk']]; w=own*rng.standard_normal((nb,G))[d['blk']]
    A=Us+np.eye(G); w=w+loose*np.einsum('ij,ijk->ik',z,A[iy])/np.sqrt((A**2).sum(1))[iy]-(own**2+loose**2)/4; sh=(-.3*min(bring,3)*np.maximum(Rs-1,0).sum(2)+add)[iy]
    pini=expit(-1.61+1.06*q+w+sh); parr=expit(-2.94+.73*q+.4*ga[:,None]+w+sh); pbase=expit(-2.94+.73*q+.4*ga[:,None]); pdep=expit(-2.8+dep-.41*q+1.46*ga[:,None]); ld=3+det+1.29*np.log(d['n']/40)[:,None]+.3*d['lg']
    def bring_in(on,pres,par,J):
        for a in np.flatnonzero(on):
            for b in np.flatnonzero((rng.random(G)<J[a])&~pres): pres[b]=True; par[b]=par[a]
    pp=np.zeros(G,bool)
    for i in range(N):
        s=d['step'][i]; J=Js[iy[i]]; U=Us[iy[i]]
        for _ in range(300):
            if not s: vis=sd*rng.standard_normal(G)+.35*sd; far=rng.random(G)<out; pres=rng.random(G)<pini[i]; par=np.arange(G); bring_in(pres.copy(),pres,par,J)
            else:
                far=np.where(pf,rng.random(G)<1-back,rng.random(G)<back*out/(1-out)); par=pq.copy(); go=rng.random(G)<pdep[i]; pres=pp&~(go if solo else go[par]); on=(rng.random(G)<parr[i])&~pp; pres|=on; par[on]=np.flatnonzero(on); bring_in(on,pres,par,J)
                if f>1:
                    fr=U&Y[i-1]
                    for b in np.flatnonzero((rng.random(G)<(f-1)*pbase[i])&~pp&~pres&fr.any(1)): pres[b]=True; par[b]=par[rng.choice(np.flatnonzero(fr[b]))] if join else b
            y=pres&~far&(rng.random(G)<expit(ld[i]-.71*(min(pres.sum()-1,4)-1)+vis-newm*(pres&~pp if s else pres)))
            if y.any(): break
        else: y=pres.copy(); y[rng.integers(G)]=True; pres=pres|y
        pp,pq,pf=pres,par,far; Y[i]=y
    return Y
def deal(Rm,yrs,m,rng):
    """each year a share m of the pairs swap their company at random"""
    G=len(Rm); a,b=np.triu_indices(G,1); o={}
    for y in yrs: v=Rm[a,b].copy(); k=np.flatnonzero(rng.random(len(v))<m); v[k]=v[rng.permutation(k)]; M=np.zeros((G,G)); M[a,b]=v; o[y]=M+M.T
    return o
if __name__=='__main__':
    d=load(sys.argv[1]); Y=d['Y']; g=usual(d,Y); R=company(d,Y,g); Rm=np.mean([R[y] for y in R],0); real=feat(d,Y,Rm)
    if sys.argv[2]=='company':
        YD,q,yd,t=shipdays(d,Y,g); print('list from other years, planned: together in the scored year, times chance',round(company_heldout(d,Y,g,R),2))
        for y0 in(.7,1.5,3,99):
            for L in(1.5,2.):
                o=e=0; npair=[]
                for b in range(len(t)):      # list for each ship-day, from all days more than 15 days away, near years weighing more
                    w=np.exp(-((t-t[b])/y0)**2/2)*(abs(t-t[b])>15/365.25); r=((YD*w[:,None]).T@YD+2)/((q*w[:,None]).T@q+2); np.fill_diagonal(r,0); U=r>=L; o+=YD[b]@U@YD[b]; e+=q[b]@U@q[b]; npair.append(U.sum()/2)
                print(f'years weighed with sd {y0}, limit {L}: {o/e:.2f}, pairs {np.mean(npair):.0f}, met together {o/2:.0f} times',flush=True)
    if sys.argv[2]=='worlds':
        n,rng=int(sys.argv[3]),np.random.default_rng(int(sys.argv[4]))
        for m in(0,.4,.7):
            for f in(1.,2.,3.):
                o=[]
                while len(o)<n:
                    p=draw(rng,f); p['bring']=rng.uniform(1,7); y=world(d,g,deal(Rm,sorted(R),m,rng),rng,**p); gg=usual(d,y); a=[clogit(d,rows(d,y,R,l),gg) for l in(1.,.15)]; F=feat(d,y,Rm); o.append([company_heldout(d,y,gg,R),a[0][0],a[1][0],F[0],F[2],a[0][1]])
                o=np.array(o); h=lambda k:np.percentile(o[:,k],[2.5,5,50,95,97.5])
                print(f'dealt anew {m}, following {f:.0f}: company in the scored year {h(0)[[0,2,4]].round(2)} | ratio all rows {np.exp(h(1)).round(2)} | sure absences {np.exp(h(2)).round(2)} | at or below the real 1.00: {np.mean(o[:,1]<=0.0):.2f}, sure at or below .74: {np.mean(o[:,2]<=math.log(.74)):.2f}, both {np.mean((o[:,1]<=0.0)&(o[:,2]<=math.log(.74))):.2f} | hauls with one family {h(3)[2]:.0f}, 3+ {h(4)[2]:.0f}',flush=True)

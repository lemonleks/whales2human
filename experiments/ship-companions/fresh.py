"""Chosen AFTER the score: the haul just after a companion has FOUND the ship. usage: fresh.py global.csv [DIR]"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from companions import *
from after import fitx
def terms(d,Y,R,lim):
    """companion new at the last haul (not seen at this ship in the 24 h before that haul) / there for longer / B itself at this ship 1 to 10 days before / first step of a visit (no whales at this ship for 72 h)"""
    r=rows(d,Y,R,lim); i,B=r[:,0],r[:,1]; N,G=Y.shape; new=np.zeros((N,G)); U={y:(R[y]>=LIM).astype(float) for y in R}; V=np.zeros((N,G),bool)
    for h in range(N): V[h]=Y[d['prev'][h]].any(0) if d['prev'][h] else False
    for y in R: k=d['yr']==y; new[k]=((Y[k]&~V[k]).astype(float)@U[y].T)>0
    fr=(r[:,3]==1)&(new[i-1,B]>0); old=(r[:,3]==1)&~fr; back=np.zeros(len(r)); T,v=d['T'],d['v']
    for h in np.unique(i): w=(v==v[h])&(T<T[h]-24)&(T>=T[h]-240); k=i==h; back[k]=Y[w][:,B[k]].any(0) if w.any() else 0
    j=np.r_[1e9,np.where(d['v'][1:]==d['v'][:-1],np.diff(T),1e9)]; first=j[i-1]>=72
    return r,fr,old,back,first
def run(d,Y,R,lim):
    g=usual(d,Y); r,fr,old,back,first=terms(d,Y,R,lim); i,B,y=r[:,0],r[:,1],r[:,2]; b=d['blk'][i]; base=[logit(g[i,B]),d['lg'][B],r[:,4]]; o={}
    f=lambda cols,k:fitx(np.stack([c[k] for c in cols],1),i[k],y[k],b[k]); c=lambda m:f'{y[m].sum()}/{m.sum()}'
    t,s=f([fr,old]+base,y>=0); o['companion new at the last haul']=(t[0],s[0],c(fr)); o['companion there for longer']=(t[1],s[1],c(old))
    t,s=f([fr,old,back]+base,y>=0); o['new, B itself there 1 to 10 days before counted']=(t[0],s[0],c(fr)); o['   that term: B there 1 to 10 days before']=(t[2],s[2],c(back>0))
    t,s=f([r[:,3]]+base,first); o['second haul of a visit only']=(t[0],s[0],c(first&(r[:,3]==1))+' against '+c(first&(r[:,3]==0)))
    return o
if __name__=='__main__':
    d=load(sys.argv[1]); Y=d['Y']; g=usual(d,Y); R=company(d,Y,g)
    for nm,l in(('all rows',1.),('sure absences',.15)):
        print(nm)
        for k,(b,s,c) in run(d,Y,R,l).items(): print(f'   {k:50s} {c:28s} ratio {math.exp(b):.2f} ({math.exp(b-1.96*s):.2f} to {math.exp(b+1.96*s):.2f})')
    if len(sys.argv)>2:
        Rm=np.mean([R[y] for y in R],0); r=Reader(dict(np.load(sys.argv[2]+'/train.npz')),feat(d,Y,Rm))
        for k in('one','two','three'):
            z=np.load(f'{sys.argv[2]}/{k}.npz'); q=[run(d,np.unpackbits(z['Y'][i])[:Y.size].reshape(Y.shape).astype(bool),R,1.) for i in np.flatnonzero(r.ok(z['F']))[:60]]
            print('made-up',k,'2.5/50/97.5%:',', '.join(f'{n.strip()} {np.exp(np.percentile([x[n][0] for x in q],[2.5,50,97.5])).round(2)}' for n in q[0]),flush=True)

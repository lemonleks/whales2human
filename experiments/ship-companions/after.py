"""Checks chosen AFTER the score. usage: after.py global.csv DIR [tables per bank]"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from companions import *
def company_heldout(d,Y,g,R):
    """ship-days: pairs that are usual by the OTHER years, seen together in the scored year over the number due"""
    day=d['day']; m=day.max()+1; G=Y.shape[1]; YD=np.zeros((m,G)); np.maximum.at(YD,day,Y*1.); yd=np.zeros(m,int); yd[day]=d['yr']
    q=1-np.exp(np.array([np.bincount(day,np.log(1-g[:,j]),m) for j in range(G)])).T; q=np.minimum(q*YD.sum(0)/q.sum(0),1); o=e=0
    for y in R: k=yd==y; U=R[y]>=LIM; o+=((YD[k].T@YD[k])*U).sum(); e+=((q[k].T@q[k])*U).sum()
    return o/e
def fitx(X,i,y,b):
    s=np.unique(i,return_inverse=True)[1]; k=np.bincount(s,y); q=((k>0)&(k<np.bincount(s)))[s]; X,y,b=X[q].astype(float),y[q],b[q]; s=np.unique(s[q],return_inverse=True)[1]; k=np.bincount(s,y); p=X.shape[1]; th=np.zeros(p)
    for _ in range(40):
        w=np.exp(X@th); w/=np.bincount(s,w)[s]; Z=X-np.stack([np.bincount(s,w*x) for x in X.T],1)[s]; H=(Z*(w*k[s])[:,None]).T@Z+.1*np.eye(p); dl=np.linalg.solve(H,(Z*y[:,None]).sum(0)-.1*th); th+=np.clip(dl,-1,1)
        if abs(dl).max()<1e-8: break
    V=np.linalg.inv(H); u=np.unique(b,return_inverse=True)[1]; M=np.zeros((u.max()+1,p)); np.add.at(M,u,Z*(y-w*k[s])[:,None]); c=len(M); return th,np.sqrt(np.diag(V@(M.T@M)@V)*c/(c-1))
def look(d,Y,R,Rm,lim=1.):
    g=usual(d,Y); r=rows(d,Y,R,lim); i,B,y=r[:,0],r[:,1],r[:,2]; K=np.zeros(Y.shape,bool)
    for yy in R: k=d['yr']==yy; K[k]=Y[k].astype(float)@(R[yy]>=LIM).T.astype(float)>0
    new=np.zeros(len(r)); 
    for yy in R:
        k=d['yr'][i]==yy; U=(R[yy]>=LIM).astype(float); fresh=np.zeros((len(Y),Y.shape[1])); 
        ii=np.unique(i[k]); 
        for h in ii: fresh[h]=Y[h]&~Y[d['prev'][h]].any(0)
        new[k]=(fresh[i[k]]@U)[np.arange(k.sum()),B[k]]>0
    base=np.stack([r[:,3],logit(g[i,B]),d['lg'][B],r[:,4]],1); b=d['blk'][i]
    a,sa=fitx(base,i,y,b); c,sc=fitx(np.column_stack([base,new]),i,y,b)
    # plain counts by what the companions did
    t=[(int(y[m].sum()),int(m.sum())) for m in((r[:,3]==0)&(new==0),(r[:,3]==1)&(new==0),(r[:,3]==0)&(new==1),(r[:,3]==1)&(new==1))]
    # one of two steady companions unseen for one haul
    st=np.flatnonzero(d['step'][1:-1]&d['step'][2:])+1; miss=[0,0]
    for h in st:
        U=R[d['yr'][h]]>=LIM; bth=Y[h-1]&Y[h+1]; ok=bth&((U@(Y[h-1]&Y[h]&Y[h+1]).astype(float))>0); miss[0]+=(ok&~Y[h]).sum(); miss[1]+=ok.sum()
    return dict(held=company_heldout(d,Y,g,R),plain=(a[0],sa[0]),withnew=(c[0],sc[0]),new=(c[4],sc[4]),counts=t,miss=miss)
def show(nm,q):
    E=math.exp; print(f"{nm}: usual pairs together in the scored year, times chance {q['held']:.2f} | ratio, companion there {E(q['plain'][0]):.2f} ({E(q['plain'][0]-1.96*q['plain'][1]):.2f} to {E(q['plain'][0]+1.96*q['plain'][1]):.2f}); once 'a companion comes in this very haul' is counted {E(q['withnew'][0]):.2f} ({E(q['withnew'][0]-1.96*q['withnew'][1]):.2f} to {E(q['withnew'][0]+1.96*q['withnew'][1]):.2f}); that term itself {E(q['new'][0]):.1f} ({E(q['new'][0]-1.96*q['new'][1]):.1f} to {E(q['new'][0]+1.96*q['new'][1]):.1f}) | turned up: no companion {q['counts'][0]}, there already {q['counts'][1]}, comes now {q['counts'][2]}, both {q['counts'][3]} | missed beside a steady companion {q['miss'][0]} of {q['miss'][1]}",flush=True)
if __name__=='__main__':
    d=load(sys.argv[1]); Y=d['Y']; g=usual(d,Y); R=company(d,Y,g); Rm=np.mean([R[y] for y in R],0); real=feat(d,Y,Rm); n=int(sys.argv[3]) if len(sys.argv)>3 else 100
    show('REAL, all rows',look(d,Y,R,Rm)); show('REAL, sure absences',look(d,Y,R,Rm,.15)); r=Reader(dict(np.load(sys.argv[2]+'/train.npz')),real)
    for k in('one','two','three'):
        z=np.load(f'{sys.argv[2]}/{k}.npz'); ix=np.flatnonzero(r.ok(z['F']))[:n]; q=[look(d,np.unpackbits(z['Y'][i])[:Y.size].reshape(Y.shape).astype(bool),R,Rm) for i in ix]; f=lambda v:np.percentile(v,[2.5,50,97.5]).round(2)
        print(k,len(q),'held-out company',f([x['held'] for x in q]),'| ratio',np.exp(f([x['plain'][0] for x in q])).round(2),'| with the coming-now term',np.exp(f([x['withnew'][0] for x in q])).round(2),'| that term',np.exp(f([x['new'][0] for x in q])).round(1),'| missed beside a steady companion',f([x['miss'][0]/x['miss'][1] for x in q]),flush=True)

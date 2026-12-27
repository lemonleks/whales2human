from blind import *
from count import tracks

def triples(z,deep=False):
    ang,use=direction(z,deep); t=z['t']; v=z['delay'][:,1]; db=z['snr']; use &= db>7
    # Find the first plausible neighbour either side, with similar delay and level.
    seq=np.flatnonzero(use); idx=np.arange(len(seq)); nbr=[]
    for sign in (-1,1):
        found=np.full(len(seq),-1)
        for step in range(1,42):
            more=idx[(found<0)&(idx+sign*step>=0)&(idx+sign*step<len(seq))]
            a=seq[more]; b=seq[more+sign*step]; dt=abs(t[a]-t[b]); done=dt>1.95
            ok=(dt>.215)&~done&(abs(angle_delta(ang[a]-ang[b]))<2.1)&(abs(v[a]-v[b])<.32)&(abs(db[a]-db[b])<6.5)
            found[more[ok]]=b[ok]; found[more[done]]=len(z['t'])
            if not len(more): break
        nbr.append(found)
    ii,jj=nbr; ok=(ii>=0)&(jj>=0)&(ii<len(t))&(jj<len(t)); a,b,c=ii[ok],seq[ok],jj[ok]
    dt=(t[c]-t[a])/2; reg=abs(t[c]+t[a]-2*t[b])/dt
    good=(reg<.105)&(dt>.23)&(dt<1.8)
    return a[good],b[good],c[good],dt[good],reg[good]

def vote(arr):
    means=arr.mean(axis=0).astype(float); scores=[]
    for j,u in enumerate(means):
        w=u-gaussian_filter1d(u,7)
        if j in (0,2): w=gaussian_filter1d(abs(w),.75)
        else: w=gaussian_filter1d(w,1.05)
        scores.append((w-np.median(w))/max(w.std(),1e-10))
    s=np.array(scores); vote=s[2]*.55+s[0]*.45+s[1]+s[3]+s[4]*.35
    return vote

def ipi(evidence,tt):
    mid=(tt[0]+tt[-1])/2; full=vote(evidence); early=vote(evidence[tt<=mid]); late=vote(evidence[tt>mid])
    def peak(s):
        k=np.argmax(s[8:169])+8; x,y,z=s[k-1:k+2]; return round((24+k+np.clip(.5*(x-z)/min(-1.e-10,x+z-2*y),-.5,.5))/16,3)
    joint=full+.5*np.minimum(early,late)
    return peak(joint),peak(early),peak(late),round(joint[8:169].max(),2)

def refine(ids=range(1,41),prefix=''):
    with open(prefix+'refined.csv','w') as f:
        out=csv.writer(f); out.writerow('id track angle n db begin end interval q25 q75 pulses first second score'.split())
        for i in ids:
            z=dict(np.load(f'{i:02}.npz')); ang,use=direction(z); t=z['t']; db=z['snr']; a,b,c,dt,reg=triples(z); store={}
            # Split the localised triplets at valleys in the bearing histogram.
            hh=np.bincount(np.rint(ang[b]*2).astype(int)%720,minlength=720).astype(float); s=gaussian_filter1d(hh,1.3,mode='wrap')
            pp=find_peaks(np.tile(s,3),height=1.45,distance=4,prominence=.65)[0]; pp=(pp[(pp>=720)&(pp<1440)]-720)/2
            if len(pp):
                delta=abs(angle_delta(ang[b,None]-pp)); nearest=delta.argmin(axis=1)
                for j,p in enumerate(pp):
                    sel=(nearest==j)&(delta[:,j]<3.2)
                    if sel.sum()<8: continue
                    theta=angle_delta(p+np.median(angle_delta(ang[b[sel]]-p)))
                    tr=np.unique(np.r_[a[sel],b[sel],c[sel]]); stat=np.round(np.percentile(dt[sel],[50,25,75]),4)
                    vert=np.median(z['delay'][b[sel],1]); ii=np.where(use&(abs(angle_delta(ang-theta))<1.9)&(abs(z['delay'][:,1]-vert)<.45))[0]
                    if len(ii)<10: ii=tr
                    store[str(j)]=tr; store['wide'+str(j)]=ii; store['triple'+str(j)]=np.stack([a[sel],b[sel],c[sel]],axis=1)
                    out.writerow([i,j,round(theta,2),sel.sum(),round(np.median(db[b[sel]]),1),round(t[tr[0]]),round(t[tr[-1]]),*stat,*ipi(z['evidence'][ii],t[ii])])
            np.savez(f'refine{i:02}.npz',**store)

if __name__=='__main__': refine()

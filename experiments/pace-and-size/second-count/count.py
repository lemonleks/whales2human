import numpy as np
import scipy.signal as sig
from scipy.ndimage import gaussian_filter1d
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
import csv
from pathlib import Path

def angle_delta(x): return (x+180)%360-180

def direction(z,deep=False):
    # Four arrivals inferred from the six pairwise measurements. Phones 1 & 3
    # have a short horizontal baseline; the other two give near-orthogonal axes.
    a,b,c,d,e,f=z['delay'].T
    m=np.array([-a-b-c,a-d-e,b+d-f,c+e+f])/4
    err=np.max(abs((m[[1,2,3,2,3,3]]-m[[0,0,0,1,1,2]])-z['delay'].T),axis=0)
    x=m[2]-m[1]; y=m[2]-m[3]
    use=(err<.85)&(z['coh'].mean(axis=1)>.25)
    if deep:
        use&=np.abs(np.sqrt(x*x+y*y+b*b)-5.2)<1.4
    else:
        use&=(np.abs(b)<2.6)&(np.abs(np.hypot(x,y)-5.2)<1.4)
    return np.rad2deg(np.arctan2(y,x)),use

def tracks(t,angle,use):
    # Find modes of arrival in 20 s strips and link across time. Reject
    # isolated coincidences, but permit motion and gaps in a train.
    bins=(t//20).astype(int); centers=[]; assigned=np.full(len(t),-1)
    for block in np.unique(bins):
        idx=np.where(use&(bins==block))[0]; az=angle[idx]
        hist=np.bincount(np.rint(az).astype(int)%360,minlength=360).astype(float)
        mass=gaussian_filter1d(hist,2.4,mode='wrap')
        peaks=sig.find_peaks(np.tile(mass,3),height=.67,distance=8)[0]
        peaks=peaks[(peaks>=360)&(peaks<720)]-360
        if len(peaks)==0: continue
        delta=abs(angle_delta(az[:,None]-peaks)); nearest=delta.argmin(axis=1)
        for j,p in enumerate(peaks):
            good=idx[(nearest==j)&(delta[:,j]<=6)]
            if len(good)<4: continue
            assigned[good]=len(centers); centers.append((block,p+np.median(angle_delta(angle[good]-p))))
    if not centers: return
    blocks,az=np.array(centers).T
    dist=abs(angle_delta(az[:,None]-az)); dt=abs(blocks[:,None]-blocks)
    links=((dt==1)&(dist<6))|((dt<=4)&(dist<3))|((dt>4)&(dist<1.6))
    n,label=connected_components(coo_matrix(links),directed=False)
    for j in range(n):
        ii=np.flatnonzero((assigned>=0)&(label[assigned]==j))
        if len(ii)>=16: yield ii

def pace(t):
    dt=np.diff(t); close=(abs(np.diff(dt))<.1*dt[1:])&(dt[1:]>=.21)&(dt[1:]<1.85)
    link=np.r_[close,False]|np.r_[False,close]
    if link.sum()<10: return
    p=np.median(dt[link]); tight=abs(dt-p)<p*.15
    if tight.sum()<12: return
    return p,tight,np.r_[tight,False]|np.r_[False,tight]

def spacing(data):
    # Strong signed quefrency peak across clicks. Estimate broad background
    # with a running Gaussian so early, fine-scale peaks remain comparable.
    means=data.mean(axis=0).astype(float); scores=[]
    for j,u in enumerate(means):
        w=u-gaussian_filter1d(u,6)
        if j in (0,2): w=abs(w)
        else: w=gaussian_filter1d(w,1)
        scores.append((w-np.median(w))/max(w.std(),1e-10))
    s=np.array(scores); vote=s[2]+s[0]*.5+s[1]+s[3]+s[4]*.6
    k=np.argmax(vote[8:169])+8
    x,y,z=vote[k-1:k+2]; est=(24+k+.5*(x-z)/min(-1.e-10,x+z-2*y))/16
    return est,vote[k],(s[:,8:169].argmax(axis=1)+32)/16

def measure(i):
    z=dict(np.load(f'{i:02}.npz')); t=z['t']; snr=z['snr']; az,use=direction(z)
    out=[]; keep={}
    for ii in tracks(t,az,use):
        # Prefer the stronger arrival if a click has several arrivals.
        take=np.ones(len(ii),bool); tt=t[ii]
        for k in np.argsort(-snr[ii]):
            if take[k]:
                take[np.searchsorted(tt,tt[k]-.18):np.searchsorted(tt,tt[k]+.18)]=False; take[k]=True
        ii=ii[take]; measured=pace(t[ii])
        if not measured: continue
        p,tight,click=measured; chosen=ii[click]
        theta=np.rad2deg(np.angle(np.mean(np.exp(1j*np.deg2rad(az[chosen])))))
        half=(t[chosen[0]]+t[chosen[-1]])/2; ipi,score,individual=spacing(z['evidence'][chosen]); first=spacing(z['evidence'][chosen[t[chosen]<=half]])[0]; second=spacing(z['evidence'][chosen[t[chosen]>half]])[0]
        track=len(out)+1; keep[str(track)]=ii; keep['sel'+str(track)]=chosen
        out.append([i,track,round(theta,1),len(ii),tight.sum(),round(np.median(snr[chosen]),1),round(t[chosen][0]),round(t[chosen][-1]),round(p,4),round(ipi,3),round(first,3),round(second,3),round(score,1),*np.round(individual,3)])
    np.savez(f'track{i:02}.npz',**keep)
    return out

if __name__=='__main__':
    with open('tracks.csv','w') as f:
        out=csv.writer(f); out.writerow('id track angle n steady db start stop interval pulses first second score ac absac cep abscep env'.split())
        for i in range(1,41):
            if not Path(f'{i:02}.npz').exists(): print('No file',i); continue
            run=measure(i); out.writerows(run)
            if not run: print('No track',i)

from refine import *

def read_peaks(d,tt):
    mid=(tt[0]+tt[-1])/2; early=vote(d[tt<=mid]); late=vote(d[tt>mid]); full=vote(d); h=full+.5*np.minimum(early,late)
    def peak(s):
        k=np.argmax(s[8:169])+8; x,y,z=s[k-1:k+2]; return round((24+k+np.clip(.5*(x-z)/min(-1.e-10,x+z-2*y),-.5,.5))/16,3) if 8<k<168 else (24+k)/16
    k0=np.argmax(h[8:169])+8; other=h.copy(); other[k0-5:k0+6]=-100; alt=peak(other)
    return dict(pulses=peak(h),first=peak(early),second=peak(late),score=round(h[k0],1),alt=alt,alt_score=round(other[8:169].max(),1))

def freeze(ids=range(1,41),prefix=''):
    fields='id track angle n db begin end interval q25 q75 pulses first second score alt alt_score steady vertical'.split()
    all_tracks=[]
    with open(prefix+'refined.csv') as f: candidates=list(csv.DictReader(f))
    for i in ids:
        y=np.load(f'refine{i:02}.npz'); z=dict(np.load(f'{i:02}.npz')); t=z['t']; db=z['snr']; v=z['delay'][:,1]; ang,use=direction(z); saves={}
        for r in candidates:
            if int(r['id'])!=i: continue
            k=r['track']; tri=y['triple'+k]; a,b,c=tri.T; dt=(t[c]-t[a])/2
            # Allow for two tracks crossing at one azimuth: take the vertical
            # delay of the better-heard arrivals, judge all neighbours against it.
            bright=db[b]>=np.median(db[b]); vert=np.median(v[b[bright]])
            good=(abs(v[b]-vert)<.45)&(db[b]>=np.median(db[b])-3)
            if good.sum()<5: good=(abs(v[b]-vert)<.45)
            if good.sum()<4: continue
            vangle=np.rad2deg(np.angle(np.exp(1j*np.deg2rad(ang[b[good]])).mean()))
            ii=np.flatnonzero(use&(abs(angle_delta(ang-float(r['angle'])))<1.9)&(abs(v-vert)<.45))
            if len(ii)<10: ii=np.unique(tri[good])
            weight=10**(np.minimum(22,db[b[good]])/40); idx=np.argsort(dt[good]); pace=dt[good][idx[np.searchsorted(np.cumsum(weight[idx]),weight.sum()/2)]]
            row={**r,'angle':round(vangle,2),'interval':round(pace,4),**read_peaks(z['evidence'][ii],t[ii]),'steady':int(good.sum()),'vertical':round(vert,3)}
            all_tracks.append(row); saves[k]=ii; saves['triple'+k]=tri[good]
        np.savez(f'final{i:02}.npz',**saves)
    with open(prefix+'all.csv','w') as f:
        out=csv.DictWriter(f,fieldnames=fields); out.writeheader(); out.writerows(all_tracks)
    if prefix: return all_tracks
    with open('blind.csv','w') as f:
        out=csv.DictWriter(f,fieldnames=['recorder','recording','bearing','departure']+fields); out.writeheader()
        for r in draw:
            dist=lambda y: abs(angle_delta(y['angle']-bearing(r)))
            chosen=min((y for y in all_tracks if y['id']==r['id'] and y['steady']>=15),key=dist)
            out.writerow({**r,**chosen,'departure':round(dist(chosen),2)})
if __name__=='__main__': freeze()

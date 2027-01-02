"""Within-group variation in a common passband. No species decision."""
import numpy as np
from scipy.signal import butter,sosfiltfilt


def measure(x,sr,times):
    if sr<10000 or len(times)<3 or len(x)<.05*sr:
        return
    y=sosfiltfilt(butter(4,[1000,4500],fs=sr,btype='bandpass',output='sos'),x)
    # Locate energy maxima locally. Compare the same 6 ms window on each channel.
    h=round(.003*sr)
    f=np.fft.rfftfreq(2*h,1/sr)
    band=np.searchsorted(np.arange(1000,4501,500),np.round(f,4),side='right')-1
    def energy(k):
        spec=abs(np.fft.rfft(y[k-h:k+h]*np.hanning(2*h)))**2
        return np.array([spec[band==i].sum() for i in range(7)])
    rows=[]
    for i,t in enumerate(times):
        p=round(t*sr)
        if p<2*h or p+2*h>=len(x):continue
        k=p-h+abs(y[p-h:p+h+1]).argmax()
        if np.max(abs(x[k-h:k+h]))>=.999:continue
        if any(abs(k/sr-u)<.006 for j,u in enumerate(times) if j!=i):continue
        sides=[k+round(j*.01*sr) for j in range(-5,6) if j]
        ref=[energy(v) for v in sides if h<=v<=len(y)-h and min(abs(v/sr-u) for u in times)>.006]
        if len(ref)<4:continue
        noise=np.median(ref,axis=0)
        value=energy(k)
        snr=10*np.log10((value.sum()+1e-18)/(noise.sum()+1e-18))
        if snr<12:continue
        clean=np.maximum(value-noise,0)
        rows.append((i,10*np.log10(clean.sum()),clean/clean.sum()))
    if len(rows)<3:return
    power=np.array([v for _,v,_ in rows])
    mix=np.array([v for _,_,v in rows])
    spread=abs(mix[:,None]-mix).sum(2)[np.triu_indices(len(mix),1)]/2
    return dict(level=round(float(np.ptp(power)),1),shift=round(float(100*np.median(spread)),1),
                clicks=[dict(i=i,db=round(float(db-max(power)),1),bands=np.round(b,4).tolist()) for i,db,b in rows])

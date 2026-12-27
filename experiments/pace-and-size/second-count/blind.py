from fetch import draw
import numpy as np, csv
from count import angle_delta, direction, spacing
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d

def bearing(r):
    theta=float(r['bearing'])
    return angle_delta(90-theta if r['recorder']=='AEON4-504' else theta)

def matches():
    with open('tracks.csv') as f: tracks=list(csv.DictReader(f))
    for r in draw:
        d=lambda y: abs(angle_delta(float(y['angle'])-bearing(r)))
        rows=[y for y in tracks if y['id']==r['id']]
        k=min(rows,key=d)
        yield {**r,**k,'departure':round(d(k),1)}

if __name__=='__main__':
    with open('initial.csv','w') as f:
        writer=csv.DictWriter(f, fieldnames=list(next(matches()))); writer.writeheader(); writer.writerows(matches())
    for row in matches():
        i=int(row['id']); z=dict(np.load(f'{i:02}.npz')); t=z['t']; snr=z['snr']; ang,use=direction(z)
        theta=bearing(row); az=abs(angle_delta(ang-theta)); print('%2d'%i,theta, row['departure'],row['interval'],row['pulses'],end=' | ')
        for deg in [3,6]:
            ii=np.flatnonzero(use&(az<deg)); near=ii[snr[ii]>np.median(snr[ii])-2]
            dt=np.diff(t[near]); h=gaussian_filter1d(np.histogram(dt,bins=np.arange(0,2,.005))[0].astype(float),3)
            peaks=find_peaks(h,distance=11)[0]; peaks=peaks[peaks>35]; pp=peaks[np.argsort(-h[peaks])[:3]]
            print(len(near),round(np.median(snr[ii]),1),' '.join(f'{(p+.5)*.005:.3f}:{h[p]:.1f}' for p in pp),end=' | ')
        print(' '.join(f'{spacing(z["evidence"][ii[snr[ii]>np.percentile(snr[ii],cut)]])[0]:.2f}' for cut in (0,40,70)))

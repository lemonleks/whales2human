from adeon_match import load
from refine import triples, direction,angle_delta
from freeze import read_peaks
import csv,numpy as np

# Leave the unaltered shallow-array run available in second-shallow.csv.
# Where no cluster was inside two degrees, re-gate around the given bearing,
# allowing steep arrivals and separating vertical modes before measuring.
rows=load('second-shallow.csv')
for row in rows:
    row['regated']=int(float(row['departure'])>2)
    if not row['regated']: continue
    i=int(row['id']); target=float(row['bearing']); z=dict(np.load(f'{i}.npz')); t=z['t']; db=z['snr']; v=z['delay'][:,1]; ang,use=direction(z,deep=True); a,b,c,dt,reg=triples(z,deep=True)
    # Find the best-supported vertical delay among loud, steady triplets at
    # this azimuth. Neither pulse spacing nor the actual pace chooses a mode.
    near=abs(angle_delta(ang-target))<1.9; idx=b[near[b]]; bright=idx[db[idx]>=np.median(db[idx])]; vv=v[bright]
    core=vv[np.argmax((abs(vv[:,None]-vv)<.225).sum(axis=1))]; vert=np.median(vv[abs(vv-core)<.225])
    good=near[b]&(abs(v[b]-vert)<.45)&(db[b]>=np.median(db[idx])-3); ii=np.where(near&use&(abs(v-vert)<.45))[0]
    assert good.sum()>=15 and len(ii)>=10
    weight=10**(np.minimum(22,db[b[good]])/40); idx=np.argsort(dt[good]); pace=dt[good][idx[np.searchsorted(np.cumsum(weight[idx]),weight.sum()/2)]]
    p=read_peaks(z['evidence'][ii],t[ii]); single=read_peaks(z['direct'][ii],t[ii]); theta=np.rad2deg(np.angle(np.exp(1j*np.deg2rad(ang[b[good]])).mean()))
    row.update(**p,interval=round(pace,4),single_pulses=single['pulses'],single_alt=single['alt'],single_first=single['first'],single_second=single['second'],halves_agree=int(abs(p['first']-p['second'])<=.2000001),departure=round(abs(angle_delta(theta-target)),2),matched_bearing=round(theta,2),steady=good.sum(),pulse_clicks=len(ii),track='bearing')
    np.savez(f'focused{i}.npz',bearing=ii,triplebearing=np.stack([a[good],b[good],c[good]],axis=1))
    print(i,len(ii),good.sum(),round(vert,2),round(theta,2))
with open('second-result.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

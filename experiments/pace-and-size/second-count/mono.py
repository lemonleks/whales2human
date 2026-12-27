import numpy as np
import csv
from freeze import read_peaks

def loud_train(t,db):
    # Use channel 1 alone. Strongest local arrival first: do not count
    # reflected copies of a click as extra pulses in the train.
    candidates=np.where(db>=7)[0]; tm=t[candidates]; live=np.ones(len(tm),bool)
    for i in np.argsort(-db[candidates]):
        if live[i]:
            live[np.searchsorted(tm,tm[i]-.215):np.searchsorted(tm,tm[i]+.215)]=False; live[i]=True
    keep=candidates[live]
    best=None; best_score=-np.inf
    # Raising the level floor separates a loud train from a quieter one.
    # Score by sustained received amplitude, not by a known pace or spacing.
    for floor in range(7,round(max(db[keep])),2):
        ids=keep[db[keep]>=floor]
        if len(ids)<4: break
        gaps=np.diff(t[ids]); middle=(gaps[1:]+gaps[:-1])/2
        same=(abs(np.diff(gaps))<.105*middle)&(middle>.23)&(middle<1.8)
        near=abs(np.diff(db[ids]))<6.5; same&=near[:-1]&near[1:]
        edges=np.diff(np.r_[False,same,False].astype(int))
        for start,end in zip(np.flatnonzero(edges>0),np.flatnonzero(edges<0)):
            sub=ids[start:end+2]
            if len(sub)<5: continue
            score=np.median(db[sub])+12*np.log10(len(sub))
            if len(sub)<10: score-=30
            if score>best_score: best=sub; best_score=score
    return best

def measure_mono(i):
    with np.load(f'{i:02}.npz') as z:
        t,db=z['t1'],z['snr1']; ids=loud_train(t,db)
        if ids is None: return dict(mono_n=0)
        tt=t[ids]; assert min(np.diff(tt))>=.215-1e-8
        res=read_peaks(z['mono'][ids],tt)
        np.save(f'mono{i:02}.npy',ids)
        return dict(mono_n=len(ids),mono_db=round(np.median(db[ids]),2),mono_begin=tt[0],mono_end=tt[-1],mono_interval=round(np.median(np.diff(tt)),4),**{'mono_'+k:v for k,v in res.items()})

if __name__=='__main__':
    cache={}
    with open('second-draw.csv') as f: rows=list(csv.DictReader(f))
    with open('second-mono.csv','w') as f:
        for r in rows:
            i=int(r['id']); key=r['recorder'],r['recording']
            if key not in cache: cache[key]=measure_mono(i)
            row={'id':i,**cache[key]}
            if i==41: w=csv.DictWriter(f,fieldnames=row.keys()); w.writeheader()
            w.writerow(row)

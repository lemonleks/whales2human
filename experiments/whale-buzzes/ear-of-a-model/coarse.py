"""Can a rule that sees no rhythm pass the rule of plan.md? It can: python3 coarse.py FOLDER > coarse.txt, FOLDER with the sounds that ear.py has made. It reads no answer of a model

By our adviser, GPT-6.3 Astra, 27 December 2026. In each quarter of a second it sees only how many samples and milliseconds are above some loudness, not their order. It is trained on the other places, and it was
tried in several forms: it shows what is possible, not what the models do"""
import csv
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SOUNDS, W = Path(sys.argv[1]), Path(__file__).resolve().parent.parent
with (W/'buzzes.csv').open() as f:
    rows = {r['buzz']: r for r in csv.DictReader(f)}
with (W/'ear-of-a-model/moments.csv').open() as f:
    m = [r for r in csv.DictReader(f) if not r['pilot'] and r['stands'] == 'yes' and rows[r['buzz']]['both_say_buzz']=='yes']
flag = np.array([r['kind']=='row' for r in m])
assert flag.sum()==778 and (~flag).sum()==777
dates = np.array([rows[r['buzz']]['place'] + rows[r['buzz']]['start_utc'][:10] for r in m])
marks = np.array([float(r['mark_s']) for r in m])
last = marks + np.array([float(r['lasts_s']) for r in m])

def histogram(a):
    # Absolutely invariant to any reordering of the 250 one-ms blocks in each quarter-second.
    a = np.abs(a).reshape(48,4000)
    q = (a**2).reshape(48,250,16).mean(2)
    h = a.reshape(48,250,16).max(2)
    cols = [np.log1p((a > v).sum(1)) for v in (.15,.2,.3,.4)]
    cols += [np.log1p((q > v**2).sum(1)) for v in (.08,.10,.12,.15,.2,.3)]
    cols += [np.log1p((h > v).sum(1)) for v in (.2,.25,.3,.4)]
    return np.stack(cols + [np.log(q.mean(1)),np.log(q.max(1))],1)

def features(moment):
    x,fs = sf.read(SOUNDS/f'{moment}.flac', dtype='float32')
    assert fs==16000 and abs(len(x)-192000)<100
    a=np.zeros(192000,'f'); a[:len(x)]=x[:192000]
    return histogram(a)

def sh(v,mask):
    _,k=np.unique(dates[mask],return_inverse=True)
    n=k.max()+1
    w=np.random.default_rng(1).multinomial(n,np.full(n,1/n),4000)
    r=w@np.bincount(k,weights=v[mask])/(w@np.bincount(k))
    return '%.1f (%.1f to %.1f)'%tuple(100*np.r_[v[mask].mean(),np.percentile(r,[2.5,97.5])])

def sham(K,folds):
    # Mean histogram over windows 3 to 1.5 s, 1.5 to .5, .5 to 0 s either side of a proposed start.
    X=np.pad(K,((0,0),(12,12),(0,0)),mode='edge')
    c=np.pad(X.cumsum(1),((0,0),(1,0),(0,0)))
    win=np.arange(4,45); t=win/4
    f=np.concatenate([(c[:,win+hi+12]-c[:,win+lo+12])/(hi-lo) for lo,hi in [(-12,-6),(-6,-2),(-2,0),(0,2),(2,6),(6,12)]],2)
    target=(abs(t[None,:]-marks[:,None])<=.5)&flag[:,None]
    pred=np.zeros_like(target,float)
    for i in np.unique(folds):
        tr=folds!=i
        x=f[tr].reshape(-1,f.shape[2]); y=target[tr].ravel()
        mean=x.mean(0); sd=x.std(0); x=(x-mean)/sd
        coef=np.linalg.solve(x.T@x+np.eye(x.shape[-1])*len(x)*.02,x.T@y)
        pred[~tr]=(f[~tr]-mean)/sd@coef
    start=t[pred.argmax(1)]; best=pred.max(1)
    hit=(start<=last+.5)&(start+1.5>=marks-.5)
    named=abs(start-marks)<=1
    chance=((abs(start[:,None]-marks[flag])<=1).sum(1)-named)/777
    for v in [-np.inf,0,.1,.15]:
        yes=best>=v
        print('Cut',v,'flagged hits',sum((yes&hit)[flag]),sh(yes&hit,flag),'control hits',sum((yes&hit)[~flag]),sh(yes&hit,~flag),'onset',sum((yes&named)[flag]),sh(yes&named,flag),'marks of others',round(100*(yes*chance)[flag].mean(),1),'onset lift',sh(yes*(named-chance),flag))

if __name__=='__main__':
    K=np.array([features(r['moment']) for r in m]); assert np.isfinite(K).all()
    print('Five date-place folds')
    sham(K,np.unique(dates,return_inverse=True)[1]%5)
    print('Blake vs elsewhere')
    sham(K,np.array([d.startswith('Blake') for d in dates]))

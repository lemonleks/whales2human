"""Apply the date-frozen policy to older deployments. Three encounter units."""
from collections import Counter,defaultdict
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import warnings

import numpy as np
import rdata
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forecast import build,direction,fit,ll,K,logistic
from inputs import PAIR,SOUND,Tag,M,check,load
from sensitivity import envelope

EARLY={'199':('199a','199b','199c'),'182':('182a','182b'),'186':('186a','186b')}
REF='966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'


def early(file,root):
    with Path(file).open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==REF
    check(root/SOUND,SOUND)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore','Missing constructor for R class "POSIX')
        t=rdata.read_rda(file)['mtab']
    pulses,reg=defaultdict(set),defaultdict(list)
    with gzip.open(root/SOUND,'rt') as f:
        for v in csv.DictReader(f):
            if v['ind'][:5] not in ('sw05_','sw17_'):continue
            s=round(float(v['GMTtime'])*1000)
            if v['label']=='BUZZ':pulses[v['ind']].add(s)
            elif v['label']=='RC':
                reg[v['ind']].append((s,s+round(float(v['duration'])*1000)))
    tags={};qa={}
    for k in sum(EARLY.values(),()):
        id_=('sw05_' if k[:3]=='199' else 'sw17_')+k
        tab=t[t.Tag_ID==id_].sort_values('Start_UTC')
        times=tab.Start_UTC.to_numpy(float)
        clock=np.rint(times*10).astype('int64')*100
        assert np.all(np.diff(clock)==M) and abs(times*1000-clock).max()<.01
        flags=tab.nBUZZ.to_numpy(float,na_value=np.nan)
        mark=np.where(np.isfinite(flags),flags>0,-1).astype(int)
        tag=Tag(k,int(clock[0]),tab.index.to_numpy(int).tolist(),
                tab.depth_first.to_numpy(float,na_value=np.nan).tolist(),
                tab.fl_rate.to_numpy(float,na_value=np.nan).tolist(),
                mark.tolist(),(tab.Session=='Baseline').fillna(False).to_numpy(bool).tolist(),
                sorted(pulses[id_]),sorted(reg[id_]))
        tags[k]=tag
        valid=[i for i in range(len(tag.ids)) if tag.usable(i)]
        wrong=[i for i in valid if tag.marks[i]!=int(tag.counts(tag.start(i),tag.start(i+1))>0)]
        qa[k]=dict(valid=len(valid),disagree=len(wrong))
        # With zero disagreements for all 7 tags, the second consistency mask is identical.
        assert valid and not wrong
    return tags,qa


def testset(groups,tags,age):
    candidates=defaultdict(list)
    for label,group in groups.items():
        for b in group:
            for a in group:
                if a==b:continue
                for r in direction(label,tags[a],tags[b],age=age)[0]:
                    if any(r.flags[-3:-1]):
                        candidates[b,r.i].append(r)
    chosen=[];removed=Counter()
    for (b,i),rows in candidates.items():
        r=min(rows,key=lambda r:(r.lag,r.a))
        if not tags[b].usable(i):
            removed['unscored']+=1
            continue
        removed['other_sources']+=len(rows)-1
        chosen.append((r,tags[b].marks[i]))
    return chosen,dict(removed)


def train_test(train,test,coef=K):
    x=np.array([r.design() for r,y in train],float)
    tx=np.array([r.design() for r,y in test],float)
    eta=fit(x,np.array([y for r,y in train]))(tx)
    q=logistic(fit(x,np.array([r.x for r,y in train]))(tx))
    rflags=np.array([r.x for r,y in test])
    y=np.array([y for r,y in test])
    base=ll(y,eta)
    z=eta+coef*(rflags-q)
    gain=base-ll(y,z)
    brier=(logistic(eta)-y)**2-(logistic(z)-y)**2
    by=defaultdict(list)
    for j,(row,v) in enumerate(test):
        by[row.pair].append(j)
    out={}
    for g,idx in by.items():
        out[g]=dict(n=len(idx),n_pos=int(y[idx].sum()),x=int(rflags[idx].sum()),
                    C=float(base[idx].mean()),G=float(gain[idx].mean()),
                    B=float(brier[idx].mean()))
    def average(keys):
        a={z:float(np.mean([out[k][z] for k in keys])) for z in ('C','G','B')}
        a['pct']=a['G']*100/a['C']
        return a
    return dict(holdout=out,equal=average(out),n=len(y),train=len(train),
                weight=coef,omit={k:average([j for j in out if j!=k]) for k in out},
                pooled=float(gain.mean()))


def run(root,sw,old):
    oldtags,qa=early(old,root)
    late=load(sw,root)
    key=lambda r:(r.b,r.i,r.a)
    data={};same=[];out=dict(early_matches=qa)
    for name,d,w in [('native',None,1.2049784289702075),('aligned',30000,0.0),
                     ('selected',80488,None)]:
        a,c=testset(EARLY,oldtags,d)
        t,f=testset(PAIR,late,d)
        assert len({r.key for r,y in a})==len(a)
        if d is None:
            assert dict(Counter(r.pair for r,y in a))=={'199':361,'182':49,'186':84}
        from forecast import evaluate
        v=evaluate(build(late,d,rotate=False),rotation=False)
        assert {r.key for r,y in t}==v.keys()
        w0=envelope(v)['w']
        assert w is None or abs(w0-w)<1e-8
        same.append({key(r) for r,y in a})
        data[name]=(a,t)
        out[name]=dict(exclusions=c,trained2019=train_test(t,a),oracle2019=train_test(t,a,w0),
                       trained_early=train_test(a,t),
                       only2017=train_test(t,[(r,y)for r,y in a if r.pair!='199']))
    common=set.intersection(*same)
    for name,(a,t) in data.items():
        out[name]['common']=train_test(t,[(r,y)for r,y in a if key(r) in common])
    return out


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ['root','file','early']:cli.add_argument(k,type=Path)
    v=cli.parse_args()
    print(json.dumps(run(v.root,v.file,v.early),indent=1,sort_keys=True,allow_nan=False))

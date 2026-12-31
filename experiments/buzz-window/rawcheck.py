"""Read primitive vectors directly from three pinned archives, with an independent fit.

No imports from the main study. The mtab and OSF audit locators extend the
data layout checks of #3375 (Waland2) and #3847 (codeproger). Never deserialize R code.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import Counter,defaultdict
from pathlib import Path
import re
import struct

import numpy as np
from scipy.special import expit

OLD=(('199a','199b','199c'),('182a','182b'),('186a','186b'))
NEW=(('241a','241b'),('244a','245a'),('255b','255c'),('259a','259b'))
NAMES=sum(OLD+NEW,())
M=60000
PINS=('aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
      '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb',
      '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9')


def verify(p,k):
    with Path(p).open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==PINS[k]


def strings(b,offset,n):
    for i in range(n):
        flag,length=struct.unpack_from('>Ii',b,offset)
        assert (flag&255)==9 and -1<=length<=65535
        offset+=8
        yield b[offset:offset+max(0,length)].decode('latin1')
        offset+=max(0,length)


def sound(path):
    verify(path,2)
    with gzip.open(path,'rb') as f:
        offset=527381899
        f.seek(offset)
        data=f.read(8_299_781)
    n=53567
    names=re.findall(rb'sw\d\d_\d\d\d[abcd]',data[16+n*4:527596981-offset])
    assert len(set(names))==len(names)==44
    ids=struct.unpack_from('>53567i',data,16)
    t=struct.unpack_from('>53567d',data,528025533-offset)
    duration=struct.unpack_from('>53567d',data,528454153-offset)
    label=strings(data,528882697-offset,n)
    ans=defaultdict(list)
    for i,x,d,y in zip(ids,t,duration,label,strict=True):
        full=names[i-1].decode()
        if full[-4:] in NAMES and y in ('BUZZ','RC'):
            assert math.isfinite(x+d)
            ans[full].append((round(x*1000),round(d*1000),y))
    return ans


def archives(sw,early,osf):
    events=sound(osf)
    out={}
    for i,path in enumerate((sw,early)):
        verify(path,i)
        with gzip.open(path,'rb') as f:
            data=f.read()
        n=(17710,26165)[i]
        def vec(pos,kind='d'):
            return struct.unpack_from('>'+str(n)+kind,data,pos)
        if not i:
            names=re.findall(rb'sw19_\d\d\d[a-d]',data[212724:213047])
            assert len(names)==len(set(names))==17
            tags=[names[c-1].decode() for c in vec(141854,'i')]
            ok=vec(2551523,'i')
            ts=vec(64)
            depth,stroke,mark=vec(1275856),vec(921495),vec(779807)
            rid=vec(2480639,'i')
        else:
            tags=list(strings(data,218226,n))
            ok=[k=='Baseline' for k in strings(data,2337663,n)]
            ts=vec(8822)
            depth,stroke,mark=vec(872367),vec(2128335),vec(1919007)
            rid=vec(6426602,'i')
        for name in sum((OLD if i else NEW),()):
            who=('sw05_' if name.startswith('199') else 'sw17_' if i else 'sw19_')+name
            idx=[j for j,k in enumerate(tags) if k==who]
            assert idx and all(round((ts[b]-ts[a])*1000)==M for a,b in zip(idx,idx[1:]))
            origin=round(1000*ts[idx[0]])
            raw=sorted(events[who])
            pulse=sorted(set(t for t,d,k in raw if k=='BUZZ'))
            rc=sorted((t,t+d) for t,d,k in raw if k=='RC')
            hist=np.zeros(len(idx),dtype=int)
            for t in pulse:
                j=(t-origin)//M
                if 0<=j<len(idx):hist[j]+=1
            defined=np.isfinite([mark[j] for j in idx])
            base=np.array([ok[j]==1 for j in idx])
            known=base & defined
            filled=(hist>0).astype(int)
            mismatch=[j for pos,j in enumerate(idx)
                      if defined[pos] and (mark[j]>0)!=bool(filled[pos])]
            assert len(mismatch)=={'244a':140,'255b':117}.get(name,0)
            assert all(mark[j]==0 for j in mismatch)
            assert all(abs(round(ts[j]*1000)-(origin+pos*M))==0 for pos,j in enumerate(idx))
            out[name]=dict(t=origin,z=np.array([depth[j]for j in idx]),
                           f=np.array([stroke[j]for j in idx]),
                           flag=filled,known=known,base=base,ids=[rid[j]for j in idx],
                           buzz=np.array(pulse,dtype=np.int64),rc=rc)
    return out


def prep(tables,groups):
    """Find native endpoints independently, iterating over A first."""
    keys=sum(groups,())
    available=defaultdict(dict)
    for name in keys:
        q=tables[name]
        for j in range(5,len(q['z'])):
            depth=q['z'][j-5:j+1]
            stroke=q['f'][j-5:j]
            if not q['known'][j-5:j].all() or not np.isfinite(depth).all() or not np.isfinite(stroke).all():
                continue
            v=np.diff(depth)
            available[name][j]=[depth[-1],math.log1p(max(0.,depth[-1])),v[-1],abs(v[-1]),
                                v.sum(),np.abs(v).sum(),stroke[-1],stroke.mean()]
    records=[]
    for group,names in enumerate(groups):
        for a in names:
            for b in names:
                if a==b:
                    continue
                A=tables[a]; B=tables[b]
                for e,am in available[a].items():
                    end=A['t']+e*M
                    i=math.ceil((end+30000-B['t'])/M)
                    if i not in available[b] or not B['known'][i] or B['z'][i]<20 or any(B['flag'][i-3:i]):
                        continue
                    t=B['t']+i*M
                    lag=t-end
                    assert 30000<=lag<90000
                    features=available[b][i]+B['flag'][i-5:i-3].tolist()+am+[abs(B['z'][i]-A['z'][e]),lag/1000]
                    rc=[(k-t,u-t)for k,u in B['rc'] if k<t-90000 and (k>=t-330000 or u>t-330000)]
                    bz=[int(k)-t for k in A['buzz'][(A['buzz']>=t-390000)&(A['buzz']<t-30000)]]
                    # Only the baseline schedule applies to a partial extra minute.
                    # A whole-minute mark there could include events after the cutoff.
                    ok0=bool(e>=6 and A['base'][e-6])
                    ok1=bool(A['base'][e])
                    records.append((group,b,i,lag,a,int(B['flag'][i]),B['ids'][i],features,
                                    bz,rc,ok0,ok1))
    return sorted(records,key=lambda r:r[:5])


def panel(data,d,drop=()):
    """Bins in event time. Durations via a sweep of all clipped endpoints."""
    result=[]
    last=None
    for group,b,i,lag,a,y,rid,h,buzz,rc,ok0,ok1 in data:
        if (b,i)==last or rid in drop:continue
        age=lag if d is None else d
        if age>lag and not ok0 or age<lag and not ok1:continue
        counts=[0]*5
        for t in buzz:
            ix=(t+age+5*M)//M
            if 0<=ix<5:counts[int(ix)]+=1
        if not counts[2]+counts[3]:continue
        last=(b,i)
        start=-age-4*M;cut=-age-M
        before={l for l,u in rc if start<=l<cut}
        crossing=Counter()
        for left,right in rc:
            lo,hi=max(left,start),min(cut,right)
            if lo<hi:
                crossing[lo]+=1;crossing[hi]-=1
        length=n=0;prior=start
        for t in sorted(crossing):
            if n>0:length+=t-prior
            prior=t;n+=crossing[t]
        assert n==0
        extra=[len(before),(cut-max(before,default=start))/1000,length/1000]
        z=h+[int(k>0)for k in counts[:4]]+extra
        result.append([group,rid,int(counts[-1]>0),y,*z])
    return np.array(result,float)


def irls(train,test,k):
    """Solve a penalized least-squares problem at every step using augmented SVD."""
    x=train[:,4:]
    z=test[:,4:]
    y=train[:,k]
    scale=x.std(axis=0)
    scale[scale<1e-10]=1
    center=x.mean(axis=0)
    m=np.column_stack((np.ones(len(x)),(x-center)/scale))
    query=np.column_stack((np.ones(len(z)),(z-center)/scale))
    prior=np.sqrt(10)*np.eye(m.shape[1])[1:]
    w=np.zeros(m.shape[1]);w[0]=math.log(float(y.mean()/(1-y.mean())))
    for _ in range(50):
        cur=np.einsum('ij,j->i',m,w)
        p=expit(cur)
        wgt=np.sqrt(p*(1-p))
        response=wgt*cur+(y-p)/wgt
        new=np.linalg.lstsq(np.vstack((wgt[:,None]*m,prior)),np.r_[response,np.zeros(len(prior))],rcond=1e-13)[0]
        if max(abs(w-new))<2e-11:
            return np.einsum('ij,j->i',query,new)
        w=new
    raise ArithmeticError('fit')


def predictions(test,train=None):
    z=np.empty(len(test))
    q=np.empty(len(test))
    if train is not None:
        z[:]=irls(train,test,3)
        q[:]=expit(irls(train,test,2))
    else:
        for j in sorted(set(test[:,0])):
            held=test[:,0]==j
            z[held]=irls(test[~held],test[held],3)
            q[held]=expit(irls(test[~held],test[held],2))
    return z,q


def logloss(y,x):
    return np.logaddexp(0,(1-2*y)*x)


def measure(test,z,q,omit=None):
    use=test[:,0]!=omit if omit is not None else np.ones(len(test),bool)
    h=test[use,0].astype(int);b=test[use,2]-q[use];y=test[use,3];a=z[use]
    wt=1/np.bincount(h)[h]
    wt/=wt.sum()
    base=logloss(y,a)
    def rate(w):
        return (wt*(base-logloss(y,a+w*b))).sum()/np.sum(wt*base)*100
    def deriv(w):
        return np.sum(wt*b*(y-expit(a+w*b)))
    left=0.;right=1.
    if deriv(0)>0:
        while deriv(right)>0:
            right*=2
            assert right<2048
        for _ in range(36):
            mid=(left+right)/2
            if deriv(mid)>0:left=mid
            else:right=mid
    else:right=0.
    return (float(rate(math.log(1.5))),float(rate((left+right)/2)),float(deriv(0)))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser()
    ap.add_argument('late',type=Path);ap.add_argument('early',type=Path)
    ap.add_argument('osf',type=Path)
    args=ap.parse_args()
    tables=archives(args.late,args.early,args.osf)
    p,q=prep(tables,NEW),prep(tables,OLD)
    print('candidate rows',len(p),len(q))
    for d in (None,30000,80458,80459,80488,81178,81179,61900,63668,81459):
        a,b=panel(p,d),panel(q,d)
        print(d,len(a),len(b),measure(a,*predictions(a)),measure(b,*predictions(b,a)),
              measure(a,*predictions(a,b)))

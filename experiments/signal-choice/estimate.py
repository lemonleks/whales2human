"""P2 D2. Only input arrays and fixed calibration. No simulator or schedule metadata."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import maximum_filter1d

T0=np.arange(620,851)
BEAMS=np.array([0.,-.15,.15,-.30,.30])
W=2*np.pi*3400/16000
A=W*BEAMS[:,None]*(np.arange(4)-1.5)
C,S=np.cos(A),np.sin(A)/(2*np.sin(W))
D=np.array([[560,1280,2160],[1040,1920,2640],[672,1440,2272],[928,1760,2528]])
U=np.arange(-7,8)
P=np.exp(-.5*(U/3.5)**2)*np.cos(W*U+.012*U**2)
DELTA=np.arange(-20,21)
LENGTH=4080

def corr(x):
    return np.stack([np.correlate(row,P,'valid') for row in x])

def endpoints(raw):
    # Compute channel transformations on the prefix and both endpoint regions.
    def pieces(left,right):
        for k in range(4):
            x=raw[:,k,left+k:right+k].astype(float)
            plus=raw[:,k,left+k+1:right+k+1].astype(float)
            prev=(raw[:,k,left+k-1:right+k-1].astype(float) if left+k>0 else
                  np.pad(x[:,:-1],((0,0),(1,0))))
            yield x,plus-prev
    def rotate(lo,hi):
        return sum(C[None,:,k,None]*x[:,None,:]+S[None,:,k,None]*d[:,None,:]
                   for k,(x,d) in enumerate(pieces(lo,hi)))/2
    rms=np.sqrt((rotate(0,512)**2).mean(-1))
    assert np.isfinite(rms).all() and (rms>0).all()
    def scan(lo,hi):
        signal=rotate(lo-7,hi+8)
        return corr(signal.reshape(-1,signal.shape[-1])).reshape(len(raw),5,-1)
    return scan(620,850),scan(3692,4050),rms

def choose(left,right,rms):
    n=len(left)
    row=np.arange(n)
    # For start 620+i, feasible last indices are i..min(i+256,358).
    # All intervals contain 230. Scan maxima in both directions from 230.
    lo=np.maximum.accumulate(right[:,:,230::-1],axis=2)[:,:,::-1]
    hi=np.maximum.accumulate(right[:,:,230:],axis=2)[:,:,np.minimum(np.arange(231)+26,128)]
    m=((left+np.maximum(lo,hi))/rms[:,:,None]).reshape(n,-1)
    j=m.argmax(1)
    b,s0=np.divmod(j,231)
    tie=(m==m[row,j,None]).sum(1)!=1
    end=(left[row,b,s0,None]+right[row,b])/rms[row,b,None]
    e=np.arange(359)
    end[(e<s0[:,None])|(e>s0[:,None]+256)]=-np.inf
    q=end.argmax(1)
    assert np.array_equal(end[row,q],m[row,j])
    tie|=(end==end[row,q,None]).sum(1)!=1
    span=q-s0+3072
    fixed=((left+right[:,:,128:])/rms[:,:,None]).max(2).argmax(1)
    return fixed,b,span,tie

def beam(raw,pick):
    y=np.zeros((len(raw),LENGTH))
    for k in range(4):
        v=raw[:,k].astype(float)
        prev=v[:,k-1:k-1+LENGTH] if k else np.pad(v[:,:LENGTH-1],((0,0),(1,0)))
        y+=C[pick,k,None]*v[:,k:k+LENGTH]+S[pick,k,None]*(v[:,k+1:k+1+LENGTH]-prev)
    return y/2

@lru_cache(maxsize=257)
def graph(span):
    # Union by smaller component id with path compression, no sparse package.
    assert 3072<=span<=3328
    offsets=np.rint(D*int(span)/3200).astype(int)
    a,b=[(v.reshape(-1,1)+np.arange(584,907)).ravel() for v in (offsets[::2],offsets[1::2])]
    root=np.arange(LENGTH)
    while True:
        u,v=root[a],root[b]
        if np.array_equal(u,v):
            break
        np.minimum.at(root,np.maximum(u,v),np.minimum(u,v))
        while not np.array_equal(root,root[root]):
            root=root[root]
    _,g,size=np.unique(root,return_inverse=True,return_counts=True)
    assert np.array_equal(g[a],g[b])
    assert np.min(np.diff(np.sort(np.r_[0,offsets.ravel(),span])))>40
    support=size[g]
    norm=np.sqrt(np.correlate(1/support,P**2,'valid'))
    return offsets,g,support,norm

def read_at(raw,cuts,slopes,spans,tie):
    gate_cut,high,low=cuts
    n=len(raw)
    ids=np.arange(n)
    y=beam(raw,slopes)
    norm0=np.sqrt((y[:,:512]**2).mean(1))
    norm=norm0*np.linalg.norm(P)
    r=corr(y)
    last=T0+spans[:,None]
    end=r[:,T0-7]+r[ids[:,None],np.minimum(last,4050)-7]
    end[last>4050]=-np.inf
    top=np.sort(np.argsort(-end,kind='stable')[:,:3],axis=1)
    starts=T0[top]
    assert (starts+spans[:,None]<=4050).all()
    offsets=np.empty((n,4,3),int)
    projected=np.empty_like(r)
    for i,span in enumerate(spans):
        d,g,count,den=graph(int(span))
        offsets[i]=d
        projected[i]=np.correlate(np.bincount(g,weights=y[i])[g]/count,P,'valid')/den
    centers=starts[:,:,None,None]+offsets[:,None,:,:]-7
    ix=ids[:,None,None,None]
    gates=maximum_filter1d(projected,41,axis=-1)[ix,centers[:,:,::2]]
    screen=gates.sum(-1).max((1,2))/norm0
    assert np.isfinite(screen).all()
    gate=screen>gate_cut
    over=maximum_filter1d(r,41,axis=-1)[ix,centers]
    best=over.max(axis=2)
    raw_objective=end[ids[:,None],top]+best.sum(axis=2)
    j=raw_objective.argmax(axis=1)
    start=starts[ids,j]
    winners=over[ids,j].argmax(axis=1)
    label=np.where((winners==winners[:,:1]).all(1),winners[:,0],-1)
    amplitudes=best[ids,j]
    ranked=np.sort(amplitudes,axis=1)/norm[:,None]
    q=np.clip((ranked[:,1]+ranked[:,2])/4,low,high)
    labels=np.full((n,2),-1,dtype=np.int8)
    keep=(label>=0)&(ranked[:,0]>q)&gate
    labels[keep,0]=label[keep]
    stamps=np.full((n,5),-1,dtype=np.int16)
    counts=np.zeros(n,dtype=np.int16)
    why=np.select([~gate,label<0,~keep],[1,2,3],0).astype(np.int8)
    for i in np.flatnonzero(keep):
        s=start[i]
        a=label[i]
        targets=s+offsets[i,a]
        vals=r[i,targets[:,None]-7+DELTA]
        peaks=targets+DELTA[vals.argmax(1)]
        stamps[i]=[s,*peaks,s+spans[i]]
        tied=(tie[i] or (raw_objective[i]==raw_objective[i,j[i]]).sum()!=1
              or ((over[i,j[i]]==amplitudes[i]).sum(0)>1).any()
              or ((vals==amplitudes[i,:,None]).sum(1)>1).any())
        mid=s+np.r_[0,offsets[i].ravel(),spans[i]]
        pos=mid[:,None]-7+DELTA
        assert pos.min()>=0 and pos.max()<r.shape[1]
        local=maximum_filter1d(r[i],33,mode='nearest')
        mask=(r[i]==local)&(r[i]/norm[i]>q[i])
        candidates=[(v+DELTA)[has] for v,has in zip(mid,mask[pos])]
        count=0
        # Direct enumeration. A candidate may never fill two positions.
        for first in candidates[0]:
            for last_peak in candidates[-1]:
                for k in range(1,13,3):
                    for left in candidates[k]:
                        for middle in candidates[k+1]:
                            for right in candidates[k+2]:
                                count+=len({first,left,middle,right,last_peak})==5
        counts[i]=count
        why[i]=4 if tied else 5 if count>1 else 6 if count==0 else 7 if not mask[peaks-7].all() else 0
        if not why[i]:
            labels[i,1]=a
    assert np.array_equal(why==0,labels[:,1]>=0)
    return dict(gate=gate,label=labels,time=stamps,num=counts,why=why)

def read(raw,cuts):
    assert raw.ndim==3 and raw.shape[1:]==(4,4096)
    fixed,dynamic,span,tie=choose(*endpoints(raw))
    standard=read_at(raw,cuts,fixed,np.full(len(raw),3200),np.zeros(len(raw),bool))
    adapted=read_at(raw,cuts,dynamic,span,tie)
    adapted.update(span=span,beam=dynamic,tie=tie)
    return standard,adapted

"""Offline, single-recording encounter analysis. No scanner or review access."""
import json
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d
import soundfile as sf
import coda_context as ck

SR=48000

def tracks(w,b,duration):
    out=[]
    for mid in np.arange(30,duration-14,30):
        i,j=np.searchsorted(w,[mid-30,mid+30])
        times=w[i:j];levels=b[i:j]
        if len(times)>3200:
            keep=np.sort(np.argsort(-levels)[:3200]);times=times[keep];levels=levels[keep]
        # No catalogue input. The context fit masks a small central interval.
        tr=ck.track(times,levels,np.array([mid]),mid)
        if not tr:continue
        for key in ['hits','shifted','linked']:tr.pop(key)
        tr['mid']=int(mid)
        out.append(tr)
    return out


def detect(t,db,features,ipi):
    """Propose complete short runs from the waveform alone, before label matching."""
    feats=[(f[:88],f[88:]) for f in features]
    proposals={}
    for i,start in enumerate(t):
        # Same-sounding neighbours. Use an anchor inside the train, not just the first peak.
        a,b=np.searchsorted(t,[start-2,start+2])
        k=[]
        for j in range(a,b):
            if abs(db[i]-db[j])>10:continue
            if ipi[i] and ipi[j] and abs(ipi[i]-ipi[j])>.15:continue
            w,d=ck.compare(feats[i],feats[j])
            if w>=.68 and d<=5.5:k.append(j)
        if len(k)<4 or i not in k:continue
        pos=k.index(i)
        lo=hi=pos
        while lo and t[k[lo]]-t[k[lo-1]]<=.35:lo-=1
        while hi+1<len(k) and t[k[hi+1]]-t[k[hi]]<=.35:hi+=1
        ids=k[lo:hi+1]
        if not 4<=len(ids)<=10:continue
        gaps=np.diff(t[ids])
        med=np.median(gaps)
        if min(gaps)<.045 or not .06<=med<=.25 or max(gaps)>2.6*min(gaps):continue
        # Ongoing rhythm, either steady or alternating, is ambiguous.
        if np.std(gaps)/med<.065:continue
        if len(gaps)>=4 and max(abs(gaps[2:]-gaps[:-2]))<.006:continue
        if lo and t[ids[0]]-t[k[lo-1]]<max(.4,1.6*med):continue
        if hi+1<len(k) and t[k[hi+1]]-t[ids[-1]]<max(.4,1.6*med):continue
        w,d=ck.within([feats[j] for j in ids])
        if w>=.75 and d<=4:
            proposals[tuple(ids)]=dict(ids=ids,w=round(float(w),3),db=round(float(d),2))
    accepted=[];taken=set()
    for g in sorted(proposals.values(),key=lambda g:(-len(g['ids']),-g['w'],g['ids'][0])):
        if not set(g['ids'])&taken:
            accepted.append(g);taken.update(g['ids'])
    return sorted(accepted,key=lambda g:g['ids'][0])


def associate(groups,t,features,ipi):
    """Complete-link grouping. Singleton and conflicting trains remain unassigned."""
    feats=[(x[:88],x[88:]) for x in features]
    for g in groups:
        ids=g['ids']
        p=ipi[ids];p=p[p>0]
        g.update(times=np.round(t[ids],6).tolist(),votes=len(p),pulse=None)
        if len(p)>=2 and np.ptp(p)<=.12:g['pulse']=round(float(np.median(p)),3)
    links={}
    for j,b in enumerate(groups):
        for i,a in enumerate(groups[:j]):
            if b['times'][0]-a['times'][0]>30 or a.get('echo') or b.get('echo'):continue
            w,d=ck.between([feats[k] for k in a['ids']],[feats[k] for k in b['ids']])
            if a['pulse'] and b['pulse'] and abs(a['pulse']-b['pulse'])>.12:continue
            if (w>=.8 and d<=4) or (a['pulse'] and b['pulse'] and w>=.63 and d<=4.5):
                links[i,j]=float(w-d*.025)
    clusters=[[i] for i in range(len(groups))]
    while True:
        choices=[]
        for j,b in enumerate(clusters):
            for i,a in enumerate(clusters[:j]):
                score=min(links.get(tuple(sorted((x,y))),-1) for x in a for y in b)
                if score>=0:choices.append((score,i,j))
        if not choices:break
        _,i,j=max(choices)
        clusters[i]+=clusters.pop(j)
    count=0
    for c in clusters:
        if len(c)<2:continue
        count+=1
        for i in c:
            groups[i]['voice']=chr(64+count)
            groups[i]['lowest']=round(min(float(ck.between([feats[k] for k in groups[i]['ids']],
                [feats[k] for k in groups[j]['ids']])[0]) for j in c if j!=i),2)


def echo_check(groups,t,db,w,b,lines):
    """Flag coherent copies. Associate a track only with measured direct members."""
    for g in groups:
        times=t[g['ids']]
        # Look for a preceding louder copy of at least 60% of the train.
        deltas=[]
        for k,ts in zip(g['ids'],times):
            l,r=np.searchsorted(w,[ts-1.8,ts-.016])
            mask=(b[l:r]>db[k]+2)&(abs(w[l:r,None]-times).min(axis=1)>.006)
            deltas.append(ts-w[l:r][mask])
        offsets=np.concatenate(deltas)
        if len(offsets):
            hits=sum(np.searchsorted(-d,-offsets+.00125)>np.searchsorted(-d,-offsets-.00125) for d in deltas)
            if hits.max()>=max(3,.6*len(times)):
                g['echo']=round(float(offsets[hits.argmax()]*1000),2)
        # The discovery fit samples only one loud anchor per 200 ms. Refit
        # outside the candidate, then test all its clicks against the weak peaks.
        for i,line in enumerate(lines):
            p=np.array(line['points'])
            tx=p[:,0]+line['mid']
            keep=(tx<times[0]-.2)|(tx>times[-1]+.2)
            if sum(keep)<8 or sum(tx<times[0]-.2)<3 or sum(tx>times[-1]+.2)<3:continue
            slope,intercept=np.polyfit(p[keep,0],p[keep,1],1)
            delay=intercept+slope*(times-line['mid'])
            def check(shift):
                n=0
                for k,dest in zip(g['ids'],times+(delay+shift)/1000):
                    l,r=np.searchsorted(w,[dest-.00125,dest+.00125])
                    if min(abs(times-dest))>.006 and any(b[l:r]<db[k]-2):n+=1
                return n
            n=check(0)
            if n>=max(3,.6*len(times)) and n>max(check(dt) for dt in [-45,-30,30,45]):
                g.update(track=i,support=n)
                break

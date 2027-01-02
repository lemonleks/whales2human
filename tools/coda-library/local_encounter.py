"""Per-entry analysis for library recordings without an offline encounter."""
from functools import lru_cache
import math
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d
import coda_context as ck
import encounter as ec
import short_echo
import sound_groups


@lru_cache(maxsize=24)
def analyze(path,channel,mid,mtime,left,right,marks,known=()):
    # Scope in file seconds, always read just one channel in bounded blocks.
    with sf.SoundFile(path) as f:
        sr=f.samplerate
        start=max(0,round(max(left,mid-30)*sr))
        stop=min(len(f),round(min(right,mid+30)*sr))
        if stop<=start or not 0<=channel<f.channels:return [],[],[],[],[],{}
        f.seek(start)
        x=np.empty(stop-start,dtype='f4')
        for i in range(0,len(x),sr):
            a=f.read(min(sr,len(x)-i),dtype='float32',always_2d=True)
            x[i:i+len(a)]=a[:,channel]
    narrow=sr<40000
    if narrow:
        # Keep narrowband arrivals at native resolution. Do not infer IPI or
        # use the full-band caller classifier on the decimated Pacific files.
        rate=sr
        filt=signal.butter(4,[min(1800,sr*.25),sr*.46],fs=sr,btype='bandpass',output='sos')
    else:
        rate=ec.SR
        if sr!=rate:
            g=math.gcd(rate,sr)
            x=signal.resample_poly(x,rate//g,sr//g)
        filt=ck.FILT
    short=[] if narrow else short_echo.screen(x,start/sr,[
        dict(uid=k,times=list(map(float,ts.split()))) for k,ts in marks if ts.strip()])
    y=signal.sosfilt(filt,x)
    amp=abs(y)
    floor=max(1.e-8,float(np.median(amp[::11])))
    sounds=sound_groups.matches(y,rate,start/sr,[(k,t) for k,t in marks if k not in known],floor)
    ix=np.flatnonzero((amp==maximum_filter1d(amp,round(.006*rate)|1))&(amp>=floor*10**.9))
    if len(ix)>3200:ix=np.sort(ix[np.argsort(-amp[ix])[:3200]])
    weak=start/sr+ix/rate
    levels=20*np.log10(amp[ix]/floor)
    scope=[start/sr,stop/sr]
    ridge=ck.track(weak,levels,np.array([mid]),mid) if len(ix)>=8 else None
    if ridge:
        for key in ('hits','shifted','linked'):ridge.pop(key,None)
        ridge['mid']=mid
    lines=[ridge] if ridge else []
    peaks=signal.find_peaks(amp,distance=round(.035*rate),height=floor*10**1.25)[0]
    if len(peaks)>900:peaks=np.sort(peaks[np.argsort(-amp[peaks])[:900]])
    t=start/sr+peaks/rate
    db=20*np.log10(amp[peaks]/floor)
    if narrow or len(peaks)<4:return np.c_[t,db,np.zeros_like(t)].tolist(),[],lines,scope,short,sounds
    good=(peaks>=240)&(peaks+240<len(y))
    peaks,t,db=peaks[good],t[good],db[good]
    features=[];ipi=[];valid=[]
    for i,k in enumerate(peaks):
        f=ck.feature(y,k)
        if f is None:continue
        valid.append(i)
        features.append(np.r_[f[0],f[1]])
        ipi.append(ck.repeats(y,k/rate) or 0.)
    t,db=t[valid],db[valid]
    features=np.array(features,dtype='f4')
    ipi=np.array(ipi)
    groups=ec.detect(t,db,features,ipi)
    ec.echo_check(groups,t,db,weak,levels,lines)
    ec.associate(groups,t,features,ipi)
    for q in groups:q.pop('ids')
    return np.round(np.c_[t,db,ipi],6).tolist(),groups,lines,scope,short,sounds


def build(uid,rows,files,keys,at=None,breaks=(),channel=None):
    row=rows[uid]
    path=files.get(uid)
    if channel is None:channel=int(row['channel'])
    marks=np.fromstring(row['click_times_s'],sep=' ')
    mid=float((marks[0]+marks[-1])/2) if at is None else float(at)
    altered='altered copy' in row['note']
    sr=0;duration=0;peaks=[];groups=[];lines=[];scope=[];short=[];sounds={}
    if path:
        with sf.SoundFile(path) as f:
            sr=f.samplerate;duration=len(f)/sr
        if not 0<=mid<=duration:raise ValueError('outside sound')
        if not altered:
            left=max((p for p,gap in breaks if p<=mid),default=0)
            right=min((p for p,gap in breaks if p>mid),default=duration)
            mtime=path.stat().st_mtime_ns
            marks=tuple((k,rows[k]['click_times_s']) for k in keys
                        if files.get(k)==path and 'altered copy' not in rows[k]['note']
                        and abs(float(rows[k]['start_s'])-mid)<=31)
            peaks,detected,lines,scope,short,sounds=analyze(path,channel,mid,mtime,left,right,marks,tuple(k for k,t in marks if sound_groups.source(rows[k])))
            groups=[dict(g) for g in detected]
    for key in keys:
        r=rows[key]
        times=np.fromstring(r['click_times_s'],sep=' ')
        if not len(times):continue
        if key!=uid and path and (files.get(key)!=path or times[0]<0 or times[-1]>=duration):continue
        match=next((g for g in groups if 'uid' not in g and len(g['times'])==len(times) and np.max(abs(times-g['times']))<=.006),None)
        if match is None:
            match=dict(times=times.tolist(),catalogue=True)
            groups.append(match)
        if not match.get('echo'):match.update(sounds.get(key,{}))
        match.update(callerName=sound_groups.source(r),uid=key,trust=r['trust'],caller=r.get('caller_label',''))
    groups.sort(key=lambda g:g['times'][0])
    if not path:duration=max(1,max(g['times'][-1] for g in groups)+1)
    return dict(name=row['recording'],duration=duration,sr=sr,channel=channel,altered=altered,
                local=True,short=short,groups=groups,peaks=peaks,lines=lines,scope=scope,reason='' if path else row['reason'])

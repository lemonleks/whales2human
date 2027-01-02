"""Separate the delayed copy of a call from pulses within each click."""
import os
import subprocess
import tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal

KIT = os.environ.get('ECHO_KIT')


def delay(x, sr, t):
    """Echo kit call search. Per-call screening only, no catalogue-wide inference."""
    if not KIT:return dict(reason="Optional echo kit unavailable.")
    if len(t)<3 or t[0]<.05 or t[-1]+.146>len(x)/sr:
        return dict(reason='Too little context to compare delays.')
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'clip.wav'
        sf.write(wav,x,sr,subtype='PCM_24')
        try:
            p=subprocess.run([str(KIT),'call',str(wav),'from=40','upto=701',
                              'steady=1','draws=1000',f'hi={min(20000,.45*sr)}'],
                             input='call '+' '.join(map(str,t))+'\n',text=True,
                             env=dict(os.environ,RAYON_NUM_THREADS='1'),
                             capture_output=True,check=True,timeout=6)
            row=next(s for s in p.stdout.splitlines() if s.startswith('call '))
            prob,lag,strength,limit,click=map(float,row.split()[1:])
        except (OSError,subprocess.SubprocessError,StopIteration,ValueError):
            return dict(reason='Echo search unavailable.')
    if not np.isfinite([prob,lag,strength,limit,click]).all() or click<8:
        return dict(reason='Click levels too low for alignment.')
    # A marked click cannot also provide evidence for the predicted copy.
    predicted=t+lag/1000
    valid=(predicted+.002<len(x)/sr)&(abs(predicted[:,None]-t).min(axis=1)>.006)
    y=abs(signal.sosfilt(signal.butter(4,[2000,min(20000,.45*sr)],fs=sr,btype='band',output='sos'),x))
    support=[]
    for i in np.flatnonzero(valid):
        k=round(predicted[i]*sr)
        peak=y[k-round(.002*sr):k+round(.002*sr)].max(initial=0)
        local=np.median(y[max(0,k-round(.04*sr)):k+round(.04*sr)])
        if peak>max(1e-10,local*5):
            support.append(int(i))
    passed=lag>=46 and prob<=.01 and strength>limit and len(support)>=max(3,.6*len(t))
    return dict(ms=int(lag),p=prob,support=support,passed=bool(passed))


def head(x,sr,t,r):
    """Adapt film/size.py to aligned per-click envelopes with independent votes."""
    if sr<40000:
        return dict(reason='Insufficient bandwidth for the 3–18 kHz pulse check.')
    sos=signal.butter(4,[3000,min(20000,.45*sr)],fs=sr,btype='band',output='sos')
    curves=[]
    grid=np.arange(-1,30,.025)
    for j,at in enumerate(t):
        if j+1<len(t) and t[j+1]-at<.035:continue
        a=round((at-.015)*sr)
        if a<0:continue
        clip=x[a:a+round(.055*sr)]
        if len(clip)<round(.055*sr):continue
        env=abs(signal.hilbert(signal.sosfiltfilt(sos,clip)))
        i=round(.010*sr)+np.argmax(env[round(.010*sr):round(.020*sr)])
        if env[i]<=max(1e-9,8*np.median(env[:round(.008*sr)])):continue
        curve=np.interp(i+grid*sr/1000,np.arange(len(env)),env)/env[i]
        curves.append(20*np.log10(curve+1e-4))
    if len(curves)<3:
        return dict(reason='Fewer than three clear clicks with complete pulse windows.')
    # Median dB envelope and a 0.1 ms smoothing window, independent of sample rate.
    def smooth(c):
        return np.convolve(c,np.ones(5)/5,mode='same')
    m=smooth(np.median(curves,axis=0))
    zero=grid[np.argmax(np.where(abs(grid)<.5,m,-np.inf))]
    ms=grid-zero
    out=dict(n=len(curves),curve=np.round(np.interp(np.arange(0,29,.05),ms,m),1).tolist())
    ix=signal.find_peaks(m,prominence=4)[0]
    peaks=ms[ix]
    choices=ix[(peaks>=2.5)&(peaks<=9)]
    if not len(choices):
        return dict(out,reason='No distinct second pulse.')
    ipi=ms[choices[np.argmax(m[choices])]]
    def near(v,d):
        return bool(np.any(abs(v-d)<=.15))
    votes=0
    for c in curves:
        individual=ms[signal.find_peaks(smooth(c),prominence=4)[0]]
        votes+=near(individual,ipi) and near(individual,2*ipi)
    out.update(ipi=round(float(ipi),3),votes=votes)
    if r['place']!='Dominica' and r['recorder']!='watkins':
        return dict(out,reason='Seabed reflections can mimic a head pulse here.')
    if r['trust']=='weak' or 'mixed' in r['note'].lower():
        return dict(out,reason='Weak or mixed call. Caller unresolved.')
    if not (near(peaks,2*ipi) and near(peaks,3*ipi)):
        return dict(out,reason='No consistent pulse train at twice and three times the interval.')
    if near(peaks,1.63*ipi) and near(peaks,2.63*ipi):
        return dict(out,reason='A shifted spacing fits too.')
    if votes<max(3,.6*len(curves)):
        return dict(out,reason='Too few clicks agree on pulse spacing.')
    if ipi>8:
        return dict(out,reason='Outside the length range used here.')
    length=4.833+1.453*ipi-.001*ipi**2 if ipi<4 else 5.736+1.258*ipi
    return dict(out,length=round(float(length),1),model='Gordon' if ipi<4 else 'Growcott')

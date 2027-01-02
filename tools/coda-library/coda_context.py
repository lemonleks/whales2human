"""Bounded per-excerpt analysis. No catalogue writes or attribution of nearby clicks."""
from functools import lru_cache
import math
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d

SR=48000
SLOPES=np.arange(-25,26)*.1  # ms/s
FILT=signal.butter(4,[3000,18000],fs=SR,btype='bandpass',output='sos').astype('f4')


def line(u,lag):
    """Strongest excess over nearby lag bins. One narrow ridge, with search on controls too."""
    best=(0.,0.,0.)
    for slope in SLOPES:
        b=np.floor(lag-slope*u).astype(int)
        hist=np.bincount(b[(b>=16)&(b<1801)],minlength=1802)
        twins=hist[:-1]+hist[1:]
        bg=(np.convolve(twins,np.ones(61),'same')-np.convolve(twins,np.ones(7),'same'))/54
        bg=np.maximum(bg,.25)
        score=np.where((twins>=8)&(twins>bg),twins*np.log(np.maximum(twins,1)/bg)-twins+bg,0)
        j=score.argmax()
        if score[j]>best[0]:best=(float(score[j]),float(slope),float(j+1))
    return best


def track(t,db,marks,center):
    # Limit crowding in the fit. Never train on the marked group or its immediate tail.
    anchors=np.flatnonzero((db>=22)&((t<marks[0]-.2)|(t>marks[-1]+.2)))
    order=anchors[np.argsort(-db[anchors])]
    _,first=np.unique(np.floor(t[order]*5),return_index=True)
    anchors=np.sort(order[first])
    I,J=[],[]
    for i in anchors:
        l,r=np.searchsorted(t,[t[i]+.016,t[i]+1.8])
        j=np.arange(l,r)
        j=j[(db[j]<db[i]-2)&((t[j]<marks[0]-.015)|(t[j]>marks[-1]+.015))]
        I.extend([i]*len(j));J.extend(j)
    if len(I)<8 or len(I)>35000:return
    I,J=np.array(I),np.array(J)
    u=t[I]-center
    lag=(t[J]-t[I])*1000
    score,slope,at=line(u,lag)
    if score<12:return
    rng=np.random.default_rng(725)
    controls=[line(u,lag+rng.uniform(-20,20,len(t))[I])[0] for _ in range(8)]
    if score<=max(controls)+3:return
    for _ in range(3):
        delta=abs(lag-at-slope*u)
        # Each anchor contributes at most one arrival.
        ix=np.argsort(delta)
        ix=ix[delta[ix]<=1.25]
        keep=ix[np.unique(I[ix],return_index=True)[1]]
        if len(keep)<8:return
        slope,at=np.polyfit(u[keep],lag[keep],1)
    x=u[keep]
    if (sum(x<0)<3 or sum(x>0)<3 or x.max()-x.min()<8 or
        abs(slope)>2.6 or not 16<=at<=1800):return
    # Repeating trains can give a strong ridge of their own.
    next_t=t[J[keep]]+lag[keep]/1000
    chain=np.searchsorted(t,next_t-.0015)<np.searchsorted(t,next_t+.0015)
    if chain.mean()>.35:return
    def matches(offset):
        accepted=[]
        for k,m in enumerate(marks):
            dest=m+(at+slope*(m-center)+offset)*.001
            if min(abs(marks-dest))<.006:continue
            direct=np.argmin(abs(t-m))
            echo=np.argmin(abs(t-dest))
            if abs(t[direct]-m)<.003 and abs(t[echo]-dest)<=.00125 and db[echo]<db[direct]-2:
                accepted.append(k)
        return accepted
    hits=matches(0)
    shifted=[len(matches(s)) for s in [-45,-30,30,45]]
    linked=len(hits)>=max(3,.6*len(marks)) and len(hits)>max(shifted)
    return dict(ms=round(float(at),3),slope=round(float(slope),4),
                residual=round(float(np.sqrt(np.mean((lag[keep]-at-slope*x)**2))),3),
                points=np.round(np.c_[x,lag[keep]],4).tolist(),hits=hits,
                shifted=shifted,linked=bool(linked),score=round(score,1),control=round(max(controls),1))


def repeats(y,at):
    """Look for three distinct, decaying copies of the click waveform."""
    k=round(at*SR)
    if k<110 or k+1450>len(y):return
    k+=int(np.argmax(abs(y[k-72:k+73])))-72
    w=y[k-12:k+24].astype(float)
    x=y[k-12:k+24+48*26].astype(float)
    e=np.sqrt(np.maximum(1.e-20,np.convolve(x*x,np.ones(len(w)),'valid')))
    if e[0]<1.e-8:return
    c=np.abs(np.correlate(x,w,'valid'))/(e*e[0])
    ix=signal.find_peaks(c,height=.6,distance=6)[0]
    ix=ix[(e[ix]>.035*e[0])&(e[ix]<1.1*e[0])]
    best=0
    result=None
    for j in ix[(ix>=120)&(ix<=384)]:
        lags=[j]
        for multiple in [2,3]:
            near=ix[abs(ix-multiple*j)<=7]
            if len(near):lags.append(near[np.argmax(c[near])])
        if len(lags)!=3:continue
        levels=e[lags]/e[0]
        if levels[2]>=levels[0] or max(levels[1:])>levels[0]*1.3:continue
        score=c[lags].mean()*min(1,levels.min()/.08)
        if score>max(.7,best):
            best=score
            result=round(float(np.median(np.array(lags)/[1,2,3]))/48,3)
    return result


def analyze(y,marks,geometry):
    center=float(np.mean(marks[[0,-1]]))
    amp=abs(y)
    noise=max(float(np.median(amp[::11])),1.e-8)
    # Suppress secondary pulses inside 35 ms when selecting direct events.
    ix=np.flatnonzero((amp==maximum_filter1d(amp,289))&(amp>=noise*10**(18/20)))
    db=20*np.log10(amp[ix]/noise)
    if len(ix)>3200:
        keep=np.sort(np.argsort(-db)[:3200]);ix,db=ix[keep],db[keep]
    t=ix/SR
    ridge=track(t,db,marks,center) if geometry else None
    peaks=signal.find_peaks(amp,distance=1680,height=noise*10**(25/20))[0]
    peaks=peaks[(peaks/SR<marks[0]-.035)|(peaks/SR>marks[-1]+.035)]
    # Use a bounded set of the loudest transients for full multipulse analysis.
    selected=set(peaks[np.argsort(-amp[peaks])[:240]].tolist())
    events=[[round(float(p/SR-center),5),round(float(20*np.log10(amp[p]/noise)),1),
             repeats(y,p/SR) if p in selected else None] for p in peaks]
    # Keep measured pulse envelopes only for events with waveform support.
    # The median stack below is independent of the marked-call envelope.
    stacks=[]
    for p,event in zip(peaks,events):
        if event[2] is not None and p>=96 and p+1440<=len(y):
            trace=abs(signal.hilbert(y[p-96:p+1440]))[96:96+1392]
            stacks.append((event[2],trace/max(float(trace[:24].max()),1.e-9)))
    return dict(stacks=stacks,before=int(sum(peaks/SR<marks[0])),after=int(sum(peaks/SR>marks[-1])),
                span=[-center,len(y)/SR-center],events=events,checked=len(selected),
                marked=[repeats(y,m) for m in marks],track=ridge)


@lru_cache(maxsize=24)
def context(path,channel,times,geometry,mtime,nearby=()):
    marks=np.fromstring(times,sep=' ')
    if not len(marks) or marks[-1]-marks[0]>15:return
    with sf.SoundFile(path) as f:
        sr=f.samplerate
        if not 40000<=sr<=200000 or f.channels>8:return
        start=max(0,int((marks[0]-30)*sr))
        n=min(f.frames-start,int((marks[-1]+30)*sr)-start)
        f.seek(start)
        # Read only one second of multichannel audio at a time.
        y=np.empty(math.ceil(n*SR/sr),dtype='f4')
        g=math.gcd(sr,SR)
        for i in range(0,n,sr):
            block=f.read(min(sr,n-i),always_2d=True,dtype='float32')[:,channel]
            if sr!=SR:block=signal.resample_poly(block,SR//g,sr//g)
            j=i//sr*SR
            y[j:j+len(block)]=block
    y=signal.sosfilt(FILT,y)
    data=analyze(y,marks-start/sr,geometry)
    data['voices']=voices(y,marks-start/sr,data['events'],nearby,data['track'])
    return data


def length_check(ipi):
    # Use the viewer calibration and show the consequence of changing IPI alone.
    def length(v):
        return 4.833+1.453*v-.001*v*v if v<4 else 5.736+1.258*v
    values=[length(ipi-.15),length(ipi+.15)]
    if ipi-.15<4<=ipi+.15:values.extend([length(3.99999),length(4)])
    return dict(m=round(length(ipi),1),bounds=[round(min(values),1),round(max(values),1)])


def summarize(data,head):
    if not data:return
    out=dict(data)
    stacks=out.pop('stacks',[])
    ipi=head.get('ipi')
    if ipi and 2.5<=ipi<=8:
        out['sensitivity']=length_check(ipi)
        out['agree']=sum(v is not None and abs(v-ipi)<=.15 for v in data['marked'])
    # Independent events must span several seconds. No caller inference.
    vals=np.array([(t,p) for t,_,p in data['events'] if p is not None])
    if len(vals)>=5:
        peak=max(vals[:,1],key=lambda p:sum(abs(vals[:,1]-p)<=.06))
        group=vals[abs(vals[:,1]-peak)<=.06]
        if len(group)>=5 and np.ptp(group[:,0])>=3 and len(set(np.floor(group[:,0])))>=3:
            mid=float(np.median(group[:,1]))
            out['cluster']=dict(ipi=mid,n=len(group),first=float(group[0,0]),last=float(group[-1,0]),
                                spread=[float(group[:,1].min()),float(group[:,1].max())],**length_check(mid))
            chosen=[curve for ip,curve in stacks if abs(ip-peak)<=.06]
            if len(chosen)>=5:
                env=np.median(chosen,axis=0)
                out['cluster']['curve']=np.round(20*np.log10(env+1.e-6),1).tolist()
    return out
def feature(y,p):
    """Peak-centred waveform and level-independent 2–20 kHz band powers."""
    if p<240 or p+240>=len(y):return
    k=p-72+int(abs(y[p-72:p+73]).argmax())
    x=y[k-96:k+96].astype(float)
    energy=abs(np.fft.rfft(x*np.hanning(192)))**2
    bands=10*np.log10(energy[8:80].reshape(12,6).sum(axis=1)+1.e-16)
    wave=x[52:140]
    norm=np.linalg.norm(wave)
    if norm<1.e-9:return
    return wave/norm,bands-bands.mean()


def compare(a,b):
    # The maximum over +/- 7 samples allows a small timing error.
    w=float(np.correlate(a[0],b[0],'full')[80:95].max())
    return w,float(np.sqrt(np.mean((a[1]-b[1])**2)))


def within(group):
    return np.median([compare(x,y) for j,x in enumerate(group) for y in group[:j]],axis=0)


def between(a,b):
    return np.median([compare(x,y) for x in a for y in b],axis=0)


def voices(y,marks,events,nearby,ridge):
    """Compare catalogue trains and unmarked runs, without editing either list."""
    center=(marks[0]+marks[-1])/2
    def features(times):
        return [w for t in times if (w:=feature(y,round((center+t)*SR))) is not None]
    ref=features(marks-center)
    if len(ref)<3:return
    ref=ref[:24]
    baseline=within(ref)
    out=[]
    covered=set()
    def score(times,uid,indices,source):
        if len(times)<3:return
        g=features(times[:24])
        if len(g)<3:return
        internal=within(g)
        w,db=between(ref,g)
        # A repeated timing pattern close to the call may just be a delayed copy.
        offsets=(np.array(times)[:,None]-(marks-center)).ravel()
        echo=False
        for dt in offsets[(abs(offsets)>.015)&(abs(offsets)<1.8)]:
            if np.sum(abs(offsets-dt)<.002)>=max(3,.6*min(len(times),len(marks))):
                echo=True
                break
        coherent=min(baseline[0],internal[0])>=.75 and max(baseline[1],internal[1])<=4
        if echo:verdict='possible echo'
        elif not coherent:verdict='uncertain'
        elif w>=.80 and db<=4:verdict='similar sound'
        elif w<=.70 and db>=5:verdict='different sound'
        else:verdict='uncertain'
        out.append(dict(uid=uid,start=round(float(times[0]),4),end=round(float(times[-1]),4),
                        count=len(g),indices=indices,source=source,verdict=verdict,
                        similarity=round(float(w),3),difference=round(float(db),2),
                        within=round(float(internal[0]),3)))
    for uid,ts in nearby:
        indices=[i for i,e in enumerate(events) if min(abs(e[0]-np.array(ts)))<.006]
        covered.update(indices)
        score(ts,uid,indices,'catalogue')
    # Separate returning pulse patterns from other peaks. Neither proves identity.
    for side in (-1,1):
        for kind in ('pulse series','echo pairs','other peaks'):
            run=[]
            def submit():
                score([events[i][0] for i in run],None,run.copy(),kind)
            for i,(t,db,pulse) in enumerate(events):
                if t*side<=0 or i in covered:continue
                if pulse:source='pulse series'
                elif ridge and any(abs(t-a)<.004 for a,b in ridge['points']):source='echo pairs'
                elif db>=30:source='other peaks'
                else:continue
                if source!=kind:continue
                if run and (t-events[run[-1]][0]>.95 or t-events[run[0]][0]>5 or len(run)>=24):
                    submit()
                    run=[]
                run.append(i)
            submit()
    return dict(reference=round(float(baseline[0]),3),groups=sorted(out,key=lambda r:r['start']))

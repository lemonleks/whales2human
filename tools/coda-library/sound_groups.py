"""Exploratory within-window sound matches, never individual IDs or reviews."""
import numpy as np
import coda_context as ck


def source(row):
    if row.get('trust') != 'labelled':
        return ''
    role = row.get('caller_label')
    name = row.get('whale','').strip()
    if role == 'other':
        return 'Non-wearer'
    if name.upper() not in ('','UNID','UNKNOWN','0','?'):
        return name
    return 'Tag wearer' if role == 'focal' else ''


def narrow_feature(y,p):
    """10 kHz only. Four level-independent bands and a 3 ms waveform."""
    if p<50 or p+50>=len(y):
        return
    k=p-15+int(abs(y[p-15:p+16]).argmax())
    power=abs(np.fft.rfft(y[k-32:k+32]*np.hanning(64)))**2
    bands=10*np.log10(power[12:28].reshape(4,4).sum(axis=1)+1e-16)
    wave=np.interp(np.linspace(0,29,88),np.arange(30),y[k-15:k+15])
    norm=np.linalg.norm(wave)
    if norm>1e-9:
        return wave/norm,bands-bands.mean()


def matches(y, rate, start, marks, floor):
    if rate not in (10000,ck.SR):
        return {}
    trains = {}
    for key, times in sorted(marks):
        ts = np.fromstring(times, sep=' ')
        if len(ts)<3 or len(ts)>24:
            continue
        features = []
        for p in np.rint((ts-start)*rate).astype(int):
            f = narrow_feature(y,p) if rate==10000 else ck.feature(y,p)
            if f is not None and np.max(abs(y[p-round(.0015*rate):p+round(.0015*rate)+1])) >= 8*floor:
                features.append(f)
        if len(features)<max(3,.7*len(ts)):
            continue
        w,d = ck.within(features)
        if w>=(.85 if rate==10000 else .72) and d<=5:
            trains[key] = ts, features
    edges = {}
    for a,(t,x) in trains.items():
        for b,(u,z) in trains.items():
            if a>=b or abs(t[0]-u[0])>30 or min(t[-1],u[-1])>=max(t[0],u[0]):
                continue
            if abs(t[0]-u[0])<=.71 and len(t)==len(u) and np.ptp(t-u)<=.004:
                continue
            w,d = ck.between(x,z)
            if rate==10000 and (w<.9 or d>3):
                continue
            if (w>=.80 and d<=4) or (w>=.90 and d<=6):
                edges[a,b] = edges[b,a] = (float(w),float(d))
    members = {k:{k} for k in trains}
    for a,b in sorted(edges,key=lambda pair:(-edges[pair][0],edges[pair][1],pair)):
        if all((i,j) in edges for i in members[a] for j in members[b]):
            merged = members[a] | members[b]
            for k in merged:
                members[k] = merged
    result = {}
    for key in sorted(trains,key=lambda k:trains[k][0][0]):
        group = members[key]
        if key in result or len(group)<2:
            continue
        scores = [edges[i,j] for i in group for j in group if i<j]
        label = 1+len({r['soundGroup'] for r in result.values()})
        for k in group:
            result[k] = dict(soundGroup=label, matchFloor=round(min(w for w,d in scores),3),
                             bandSpread=round(max(d for w,d in scores),2))
    return result

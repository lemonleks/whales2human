"""Exploratory short multipath screen. No identities, positions or review writes."""
import numpy as np
from scipy import signal

RATE = 48000
FILTER = signal.butter(3, [3000, 18000], fs=RATE, btype='bandpass', output='sos').astype('f4')


def match(y, i, noise):
    # Independent, non-overlapping 375 us templates. Keep polarity.
    b = y[i-7:i-7+18+768]
    if len(b) != 786:
        return
    a = b[:18]
    energy = np.sqrt(np.convolve(b*b, np.ones(18), 'valid'))
    if energy[0] < 25*noise:
        return
    r = np.correlate(b, a, 'valid') / np.maximum(energy*energy[0], 1e-22)
    ratio = energy/energy[0]
    js = signal.find_peaks(-r, height=.80)[0]
    js = js[(js >= 18) & (ratio[js] > .075) & (ratio[js] < .95) & (energy[js] > 10*noise)]
    for j in js:
        # Reject negative sidelobes of a stronger positive repeat, and trains
        # with a second copy near twice the lag (possible internal pulses).
        if np.max(r[j-5:j+6]) >= -r[j]:
            continue
        if 2*j+5<len(r):
            sl = slice(2*j-5,2*j+6)
            if np.any((abs(r[sl])>.7)&(ratio[sl]>.05)):
                continue
        return int(j),round(float(r[j]),3)


def screen(x, start, groups):
    results = _scan(x, start, groups, FILTER)
    if not results:
        return []
    # Recheck only hits. Alternate bands cannot introduce new candidates.
    candidates = {q['uid']:q for q in results}
    subset = [g for g in groups if g.get('uid') in candidates]
    for q in results:
        q['bands'] = 1
    for band in ([2500,16000], [3500,19000], [4000,16000]):
        filt = signal.butter(3,band,fs=RATE,btype='bandpass',output='sos').astype('f4')
        for alt in _scan(x, start, subset, filt):
            q = candidates[alt['uid']]
            # Same group and at least three corresponding clicks within two samples.
            hits = sum(any(abs(t-u)<.00025 and abs(i-j)<=2 for u,j,_ in alt['points'])
                       for t,i,_ in q['points'])
            if hits>=3:
                q['bands'] += 1
    return results


def _scan(x, start, groups, filt):
    y = signal.sosfilt(filt,x)
    noise = max(float(np.median(abs(y[::11]))),1e-10)
    results = []
    # Same search on strongest transients 25 ms before and after each mark.
    for g in groups:
        times = g['times']
        if len(times)<4 or times[0]<start or times[-1]>start+len(y)/RATE:
            continue
        trials = []
        for shift in (0,-1200,1200):
            hits = {}
            for t in times:
                m = round((t-start)*RATE)+shift
                if m<250 or m+1030>len(y):
                    continue
                i = m-240+int(np.argmax(abs(y[m-240:m+240])))
                hit = match(y,i,noise)
                if hit:
                    hits[i] = hit
            points = [[round(start+i/RATE,6),j,c] for i,(j,c) in sorted(hits.items())]
            # Limit variation within one group. Do not stitch across silent gaps.
            trials.append(max(([p for p in points if abs(p[1]-j)<=2]
                               for _,j,_ in points),key=len,default=[]))
        best = trials[0]
        controls = [len(t) for t in trials[1:]]
        if len(best)<max(4,.75*len(times),max(controls)+2):
            continue
        if best[-1][0]-best[0][0]<.15:
            continue
        results.append(dict(uid=g.get('uid'),points=best,total=len(times),controls=controls))
    return results

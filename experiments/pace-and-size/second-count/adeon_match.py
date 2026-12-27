from adeon_fetch import second
from freeze import read_peaks,angle_delta
import numpy as np, csv
from itertools import product

def load(name):
    with open(name) as f: return list(csv.DictReader(f))

def departure(row,track,sign,rot):
    return abs(angle_delta(sign*float(track['angle'])+rot-float(row['bearing'])))

def match():
    tracks=load('second-all.csv'); mono={r['id']:r for r in load('second-mono.csv')}
    groups={r['id']:[q for q in tracks if q['id']==r['id'] and int(q['steady'])>=15] for r in second}
    axes={}
    for recorder in sorted(set(r['recorder'] for r in second)):
        rows=[r for r in second if r['recorder']==recorder]
        scores=[]
        for sign,rot in product([1,-1],[0,90,180,270]):
            errors=[min((departure(r,q,sign,rot) for q in groups[r['id']]),default=180) for r in rows]
            scores.append((round(sum(min(e,10) for e in errors),2),sign,rot,np.round(errors,1).tolist()))
        best,runner=sorted(scores)[:2]; axes[recorder]=best[1:3];print(recorder,best,'next',runner)
    results=[]
    for r in second:
        i=r['id']; sign,rot=axes[r['recorder']]; options=sorted(groups[i],key=lambda q:departure(r,q,sign,rot))
        fmt=' '.join(f"{angle_delta(sign*float(q['angle'])+rot):.1f}°({q['steady']})" for q in options[:3]); print(i,r['bearing'],fmt)
        if not options: continue
        best=options[0]; diff=round(departure(r,best,sign,rot),2)
        with np.load(f'final{i}.npz') as sel, np.load(f'{i}.npz') as z:
            ii=sel[best['track']]; direct=read_peaks(z['direct'][ii],z['t'][ii])
        results.append({**r,'interval':best['interval'],'pulses':best['pulses'],'alt':best['alt'],'first':best['first'],'second':best['second'],'halves_agree':int(abs(float(best['first'])-float(best['second']))<=.2000001),'single_pulses':direct['pulses'],'single_alt':direct['alt'],'single_first':direct['first'],'single_second':direct['second'],**mono[i],'matched_bearing':round(angle_delta(sign*float(best['angle'])+rot),2),'departure':diff,'steady':best['steady'],'track':best['track'],'score':best['score'],'alt_score':best['alt_score'],'pulse_clicks':len(ii)})
    return results
if __name__=='__main__':
    results=match()
    assert len(results)==40 and all(int(q['mono_n'])>=5 for q in results)
    with open('second-result.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=results[0].keys()); w.writeheader(); w.writerows(results)

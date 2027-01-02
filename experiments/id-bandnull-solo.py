"""One-second sole candidates in the four optical S130 scenes."""
import csv
import hashlib
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys


def number(r,k):
    return D(r[k].strip() or 'NaN')


def coords(r,prefix):
    return tuple(number(r,prefix+'_'+axis+'_fov') for axis in 'xy')


def dist(x,y):
    return sum((F(a)-F(b))**2 for a,b in zip(x,y))


def weights(scores,k):
    if not k:
        return [F(0)]*len(scores)
    cutoff = sorted(scores)[k-1]
    part = F(k-sum(v<cutoff for v in scores),scores.count(cutoff))
    w = [part if v==cutoff else F(v<cutoff) for v in scores]
    assert sum(w)==k
    return w


def audit(rows):
    counts = Counter(t for t,*_ in rows)
    keep = sorted(x for x in rows if counts[x[0]]==1)
    summary = dict(qualified=len(rows),duplicate=len(rows)-len(keep),no_direction=0,
                   zero=0,both=0,direction_hits=0,one=0,present=0,absent=0)
    history,solo = {},[]
    for t,name,ref,ac in keep:
        active = {k:(t-u,v) for k,(u,v) in history.items() if 0<t-u<=1}
        if not all(x.is_finite() for x in ac):
            summary['no_direction']+=1
        elif len(active)==2:
            summary['both']+=1
            d = {k:dist(ac,v) for k,(_,v) in active.items()}
            summary['direction_hits']+=d[name]<max(d.values())
        elif active:
            k,(age,v) = next(iter(active.items()))
            summary['one']+=1
            summary['present' if name==k else 'absent']+=1
            solo.append((name==k,dist(ac,v),age))
        else:
            summary['zero']+=1
        history[name] = t,ref
    assert sum(summary[k] for k in ('duplicate','no_direction','zero','one','both'))==len(rows)
    return summary,solo


def evaluate(rows):
    labels,distance,age = zip(*rows)
    k = len(labels)//2
    assert k and 0<sum(labels)<len(labels)
    result = dict(issued=k,random_hits=F(k*sum(labels),len(labels)))
    selection = []
    for key,scores in [('distance',distance),('age',age)]:
        w = weights(scores,k)
        selection.append(w)
        pos = [s for s,y in zip(scores,labels) if y]
        neg = [s for s,y in zip(scores,labels) if not y]
        auc = F(sum(2*(p<n)+(p==n) for p in pos for n in neg),2*len(pos)*len(neg))
        hits = sum(a*y for a,y in zip(w,labels))
        result[key+'_auc'] = auc
        result[key+'_hits'] = hits
        result[key+'_false'] = k-hits
        result[key+'_refused_present'] = len(pos)-hits
        result[key+'_refused_absent'] = len(neg)-(k-hits)
    common = [min(a,b) for a,b in zip(*selection)]
    result['common_mass'] = sum(common)
    result['common_hits'] = sum(a*y for a,y in zip(common,labels))
    result['auc_delta'] = result['distance_auc']-result['age_auc']
    result['precision_delta'] = (result['distance_hits']-result['age_hits'])/k
    return result


raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d'
scenes = {k:[] for k in ['081356/scene3','081356/scene4','085452/scene8','085452/scene9']}
for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
    key = r['session_id']+'/'+r['scene_id']
    name = r['final_ID'].strip()
    if key not in scenes or name not in ('Ali','Daren'):
        continue
    if number(r,'focal')!=1 or number(r,'optical_subset')!=1:
        continue
    t = number(r,'T_H0_loc')
    ref = coords(r,'ref_anat')
    if all(v.is_finite() for v in (t,*ref)):
        scenes[key].append((t,name,ref,coords(r,'acoustic')))
summary,solo = {},{}
for k,v in scenes.items():
    summary[k],solo[k] = audit(v)
assert [sum(s[col] for s in summary.values()) for col in ('qualified','both','direction_hits')]==[471,275,174]
both = [k for k,v in summary.items() if v['present'] and v['absent']]
if len(both)>=2:
    for k in both:
        summary[k].update(evaluate(solo[k]))
    for omit in [None]+both:
        subset = [summary[k] for k in both if k!=omit]
        summary['equal' if omit is None else 'omit_'+omit] = {
            k:mean(s[k] for s in subset) for k in ('distance_auc','age_auc','auc_delta','precision_delta')}
columns = list(dict.fromkeys(k for row in summary.values() for k in row))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=['scene']+columns,lineterminator='\n')
    w.writeheader()
    for scene,values in summary.items():
        w.writerow(dict(scene=scene,**{k:round(float(v),9) if isinstance(v,F) else v for k,v in values.items()}))

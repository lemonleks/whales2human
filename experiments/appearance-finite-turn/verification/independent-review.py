"""Independent read-only recount from producer scene traces. Does not import scoring or tracking code."""
import csv, json, statistics, math, sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import product
root=Path(sys.argv[1])
sc=[json.loads(line) for line in (root/'scenes.jsonl').open()]
rows={r['id']:r for r in csv.DictReader((root/'pairs.csv').open())}
key=lambda s: (s['context'],s['seed'],s['t0'])
nulls={key(s):s for s in sc if s['kind']=='null'}
assert len(nulls)==40 and len(sc)==440 and len(rows)==400
assert len({s['id'] for s in sc})==440
expected={(ctx,seed,t,k,sgn) for ctx in ('clean','noisy','gap','nearby') for seed in range(1 if ctx=='clean' else 3) for t in (180,195,210,225) for k in ('null','20','30','60','120','ramp') for sgn in ((0,) if k=='null' else (-1,1))}
assert {(s['context'],s['seed'],s['t0'],s['kind'],s['sign']) for s in sc}==expected
for s in sc:
    assert s['d_n']==sum(s['retained'].values())
    assert all(v==s['retained'][k]+s['dropped'][k]+s['collision'][k] for k,v in s['scheduled'].items())
    assert all(v['n']==sum(v['overlaps'].values()) for v in s['tracks'])

def metric(a,b): return (a-b+180)%360-180
def compare(name,x,row):
    assert abs(x-float(row[name]))<1e-8,(name,x,row[name],row['id'])
def match(s):
    out={}
    for source,count in s['retained'].items():
        candidates=[(v['overlaps'][source],v) for v in s['tracks']]
        best=max(o for o,v in candidates)
        bestlist=[v for o,v in candidates if o==best]
        if len(bestlist)==1 and 2*best>=max(count,bestlist[0]['n']) and best>0:
            out[source]=bestlist[0]
            m=s['matches'][source]
            assert m['idx']==bestlist[0]['idx'] and m['status']=='matched'
        else:
            assert s['matches'][source]['status']!='matched'
    assert len({v['idx'] for v in out.values()})==len(out)
    return out
M={s['id']:match(s) for s in sc}
def track(s,k):return M[s['id']][k]
def points(v,stage):
    if stage=='minutes': return {int(t):r[0] for t,r in v[stage].items() if r[1]>0}
    return {int(t):r for t,r in v[stage].items()}
def slope(t,y):
    mx=statistics.mean(t); my=statistics.mean(y)
    return 60*sum((x-mx)*(z-my) for x,z in zip(t,y))/sum((x-mx)**2 for x in t)
clean=defaultdict(list);hits=Counter();full=Counter(); missing=Counter(); conf=Counter()
de=defaultdict(float); pe=defaultdict(float); re=defaultdict(float); cleanround=Counter(); other={}
for s in sc:
    if 'N' not in M[s['id']] or 'R' not in M[s['id']]:missing[s['context']]+=1
    if 'C' in s['retained'] and 'C' not in M[s['id']]:conf[s['kind'],s['sign']]+=1
    if s['kind']=='null':continue
    a=nulls[key(s)]
    r=rows[s['id']]
    t0=s['t0']; sign=s['sign']; kind=s['kind']; fit=min(s['fit'],a['fit'])
    assert fit>=70 and not missing
    n0,n1=track(a,'N'),track(s,'N')
    m=int(n1['first']//60); mid=60*m+30
    assert n1['first']==n0['first']>=90
    n=points(n1,'minutes')[mid]; cn=points(n0,'minutes')[mid]
    rt=track(s,'R'); crt=track(a,'R')
    ys=[abs(metric(n,points(rt,'minutes')[mid+j])) for j in [-120,-60,0,60,120]]
    yb=[abs(metric(cn,points(crt,'minutes')[mid+j])) for j in [-120,-60,0,60,120]]
    assert min(min(ys),min(yb))>=8 and max(max(ys),max(yb))<=172 and min(ys[2],yb[2])>=15 and 540>=60*(m+3)
    q=[sign*(b-z) for z,b in zip(ys,yb)]
    O=q[1]-2*q[2]+q[3]; S=q[4]-q[3]-q[1]+q[0]
    compare('original_signed',O,r); compare('separated_signed',S,r)
    for stage,h in [('knots',30),('minutes',60)]:
        preds=points(rt,stage); baseline=points(crt,stage)
        times=[t for t in range(30,540,h) if t0-30<=t<=t0+180]
        both=[t for t in times if t in preds and t in baseline]
        compare(stage+'_common',len(both),r); compare(stage+'_expected',len(times),r)
        if both==times:full[s['context'],stage]+=1
        val={t:sign*metric(preds[t],baseline[t]) for t in both}
        mx=max(val.values())
        compare(stage+'_peak',mx,r)
        if kind!='ramp':
            D=int(kind); A=2.; p=t0+D/2
            ideal=lambda t: A*max(0.,1-2*abs(t-p)/D)
            median=lambda t: A*max(0.,1-max(30,2*abs(t-p))/D)
            compare(stage+'_ideal_common',max(ideal(t) for t in both),r)
            detected=int(mx>=1)
            assert detected==int(r[stage+'_half_hit'])
            hits[s['context'],kind,stage]+=detected
            clean[s['context'],kind,t0,stage].append(mx)
            if s['context']=='clean':
                pe[stage]=max(pe[stage],max(abs(z-median(t)) for t,z in val.items()))
                if stage=='knots':
                    clicks=s['clean_R_times']
                    dscore={t:statistics.median(ideal(x) for x in clicks if t-30<=x<t+30) for t in both}
                    de[stage]=max(de[stage],max(abs(z-dscore[t]) for t,z in val.items()))
                if t0==195 and kind=='30' and stage=='minutes':
                    assert ideal(210)==2. and val[210]==0.
        elif s['context']=='clean':
            coords=[t for t in both if t0+60<=t<=t0+180]
            recovery=slope(coords,[val[t] for t in coords])
            compare(stage+'_ramp_slope',recovery,r)
            re[stage]=max(re[stage],abs(recovery-2))
            assert abs(float(r['separated_signed'])-float(r['separated_ideal']))<=0.25
print('MATCH STATUS AND COVERAGE',dict(missing),dict(full),'C failures:',dict(conf))
print('HALF HITS (knots/minutes)')
for ctx in ['clean','noisy','gap','nearby']:
    print(ctx,[(d,hits[ctx,d,'knots'],hits[ctx,d,'minutes']) for d in ['20','30','60','120']])
print('CLEAN PEAKS by t0=180,195,210,225 (range over 2 signs; output minutes / unrounded knots)')
for d in ['20','30','60','120']:
    print(d,[[[round(min(clean['clean',d,t,g]),4),round(max(clean['clean',d,t,g]),4)] for g in ['minutes','knots']] for t in [180,195,210,225]])
print('worst finite clean deviation ideal-continuous',dict(pe),'vs discrete scalar median',dict(de),'persistent slopes worst error',dict(re)); print('400 of 400 row-pair scores verified')

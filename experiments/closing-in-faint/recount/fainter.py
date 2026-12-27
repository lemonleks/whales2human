"""The questions of ../plan-fainter.md counted again from its words and the tables alone, by GPT-6.3 Astra, which had seen neither the first program nor its result

    python3 fainter.py > fainter.txt"""

from collections import Counter, defaultdict
import csv
import gzip
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
from bisect import bisect_right, bisect_left
import numpy as np

D = Path(__file__).resolve().parents[1]
M = D.parent/'whale-minutes'
A, B, C = D.parent/'closing-in', D, D/'fainter'
ids = ['BLE2018-384','BLE2019-705']
levels = (3,6,9,12)

def rows(path):
    with (gzip.open(path, 'rt') if path.suffix=='.gz' else path.open()) as f:
        for r in csv.DictReader(f):
            if path.name=='look-rest.csv' or r.get('recorder', ids[0]) in ids:
                yield r

def controls():
    groups = defaultdict(list)
    for r in rows(C/'look-rest.csv'):
        groups[r['here'] or r['kind']].append(r['one']==r['two']=='B')
    hits = {k:sum(v) for k,v in groups.items()}
    print('Reader checks before counting (joint B):',', '.join(f'{k}: {hits[k]}/{len(v)}' for k,v in groups.items()))
    assert [len(groups[k]) for k in ('again, both said B','again, neither said B','none','faint','aside','found')]==[30,30,40,40,60,800]
    assert hits['again, both said B']>=28 and hits['again, neither said B']<=3 and hits['none']==0 and hits['faint']<=2
    print('Pass by comparison: repeat positives >=28 and repeat negatives becoming joint B <=3 are at least as good as the passing example in plan.md; loud empty =0 and faint empty <=2/40. The referenced plan-look-rest thresholds are outside the permitted material, not independently verified. Aside is descriptive (4/60 vs 8/60 in the last prior lot in buzzes.md).')
controls()

def key(r):return r['recorder'],r['recording']
def stamp(s):return datetime.strptime(s,'%Y%m%dT%H%M%SZ')
copy = {}
for r in rows(C/'copies.csv'):
    rec = r['recorder'],r['recording'].split('.')[1]
    db=int(r['db_taken'])
    name=(stamp(rec[1])+timedelta(seconds=db)).strftime('%Y%m%dT%H%M%SZ')
    copy[rec[0],name]=rec,db
assert len(copy)==1052
tracks={}
for folder in A,B,C:
    tracks[folder]=defaultdict(list)
    for r in rows(folder/'tracks.csv'):tracks[folder][key(r)].append(r)
first,second=set(tracks[A]),set(tracks[B])
assert first.isdisjoint(second) and first=={rec for rec,db in copy.values()}
other={(r['recorder'],r['day'])for r in rows(M/'days.csv') if r['kind']=='other'}
start={x:stamp(x[1]) for x in first|second}
end={};excluded=set(); wh={}; loud={}; raw=defaultdict(list)
for i in ids:
    for r in rows(M/'recordings'/(i+'.csv.gz')):
        x=i,r['recording']
        if x not in start:continue
        end[x]=start[x]+timedelta(seconds=float(r['seconds']))
        if float(r['fit'])<70 or (i,x[1][:8]) in other:excluded.add(x)
    for r in rows(M/'whales'/(i+'.csv.gz')):
        x=i,r['recording']
        if x not in start:continue
        wh[x,r['whale']]=r['bearing']
        if x in first:
            assert (x,r['bearing']) not in loud
            loud[x,r['bearing']]=float(r['loud'])
    for r in rows(M/'minutes'/(i+'.csv.gz')):
        x=i,r['recording']
        if x in start and int(r['clicks']):
            b=wh[x,r['whale']]
            raw[x].append((b,int(r['minute']),float(r['loud']),b,False))
overlap={x for x in second if any(x[0]!=y[0] and start[x]<end[y] and start[y]<end[x] for y in first)}
assert len(overlap)==16
T=defaultdict(list)
for x,v in raw.items():
    if x in first:
        for b,m,l,_,_ in v:T[x,b].append(l)
med={k:median(v)for k,v in T.items()}
for r in rows(C/'minutes.csv.gz'):
    if not int(r['clicks']): continue
    x=key(r); t=tracks[C][x][int(r['whale'])]
    assert t['bearing']==r['bearing']
    raw[x].append((r['bearing'],int(r['minute']),float(r['loud']),r['original'],bool(t['same_whale_as'])))

sounds=defaultdict(list); bycopy=defaultdict(list)
for folder in A,B,C:
    links={}
    def root(n):
        while n in links:n=links[n]
        return n
    data=list(rows(folder/'buzzes.csv'))
    for r in data:
        i,s,tm,b=r['buzz'].split('_');x=(i,s)
        assert x in tracks[folder]
        r.update(x=x,t=round(float(tm)*100),rounded=round(float(r['second_in_recording'])*100),side=int(r['side_deg']),beam=float(b),both=r['both_say_buzz']=='yes',canonical=r['same_whale_as'] or r['whale'])
        for n in r['same_sound'].split():
            p,q=root(n),root(r['buzz'])
            if p!=q: links[p]=q
        if folder==C:bycopy[copy[x]].append(r)
    groups=defaultdict(list)
    for r in data:
        if r['both'] and r['canonical']:groups[root(r['buzz'])].append(r)
    for v in groups.values():sounds[v[0]['x']].append(v)
echo_map={(x,t['bearing']):t['same_whale_as'] for x in first for t in tracks[A][x] if t['same_whale_as']}
def canonical(x,b):return echo_map.get((x,b),b)
votes=defaultdict(Counter)
for x,(orig,db) in copy.items():
    for b,m,l,o,e in raw.get(x,()):
        if not e and o:votes[x,b][canonical(orig,o)]+=1
assert sum(r['both']for v in bycopy.values() for r in v)==392

def assemble(mode='base'):
    table=Counter(); sources=[];linked=defaultdict(list);sizes=Counter();ambiguity=Counter()
    for x,v in raw.items():
        orig,db=copy.get(x,(x,0)); day=orig[1][:8]
        if orig in excluded and not (mode=='all' or mode=='all copies' and db):continue
        if orig in overlap and mode!='overlap':continue
        group=db or ('first' if orig in first else 'second')
        minute=defaultdict(list)
        for b,m,l,o,echo in v:
            if mode=='collapse bearings' and not db and minute[b,m]:continue
            if echo and mode!='echoes':
                if mode!='bearing join' or not any(t['bearing']==b and not t['same_whale_as']for t in tracks[C][x]):continue
            if mode=='map original':o=canonical(orig,o)
            if mode=='modal original' and db and votes[x,b]:o=votes[x,b].most_common(1)[0][0]
            high=(med if mode=='median minutes' else loud).get((orig,o),-np.inf)>=25
            if mode=='all linked' and db:high=(orig,o) in loud
            k=day,ids.index(x[0]),group,high,l
            table[k,0]+=1;sizes[group,0]+=1
            minute[b,m].append(k)
            if db and o:linked[orig,db,o,m].append(l)
        for cluster in sounds[x]:
            eligible=[]
            for r in cluster:
                m=r['rounded' if mode=='rounded' else 't']//6000
                b=r['canonical']
                if mode=='no remap' and r['same_whale_as']:continue
                if minute[b,m]:eligible.append((r,minute[b,m],m))
            if not eligible:continue
            if len(eligible)>1:ambiguity[group,'rows']+=1
            if mode=='last':r,ks,m=eligible[-1]
            elif mode=='prefer direct':r,ks,m=min(eligible,key=lambda a:bool(a[0]['same_whale_as']))
            else:r,ks,m=eligible[0]
            if len(ks)>1:ambiguity[group,'whales']+=1
            k=ks[-1 if mode=='last' else 0];table[k,1]+=1;sizes[group,1]+=1
            if group=='first': sources.append((r,m,k[-1],[a[0] for a in eligible]))
    return table,sources,linked,sizes,ambiguity
base,sources,linked,sizes,amb=assemble()
print('Exclusions: other/poor fit',len(excluded),'first recordings; simultaneous second recordings',len(overlap))
print('Before class cuts: group, minutes, buzzes',[(g,sizes[g,0],sizes[g,1]) for g in ['first','second',*levels]])
print('Multiple eligible rows/whales:',dict(amb))
print('First sample loud tracks missing a minute-link:',len(set(loud)-set(med)),'unmapped clicking minutes by reduction:',Counter(copy[x][1] for x in copy for _,_,_,o,e in raw.get(x,[]) if not e and (copy[x][0],o) not in loud))
print('Clicking copy minutes by original label:',
      Counter('absent' if not o else 'main' if (x,o) in loud else 'echo' if (x,o) in echo_map else 'unknown'
              for c,(x,db) in copy.items() for b,m,l,o,e in raw.get(c,()) if not e))
assert len(sources)==316
edges=(15,18,21,24,27)
def verdict(lo,hi):
    return ' + '.join(s for flag,s in [(lo>.5 and hi<2,'hearing enough'),(hi<1,'less'),(lo>1,'more')] if flag) or 'open'

def estimate(a):
    # Rows are the sample and resamples. Columns are recorder × loudness.
    h,g,y,z=a.transpose(2,0,1)
    common=(h>0)&(g>0)
    h,g,y,z=[v*common for v in (h,g,y,z)]
    den=np.where(common,h+g,1)
    mh=(y*g/den).sum(1)/(z*h/den).sum(1)
    # Conditional Poisson likelihood given the total number of events per class.
    low=np.zeros(len(y)); high=np.ones(len(y))
    for _ in range(38):
        p=(low+high)/2
        up=((y+z)*p[:,None]*h/np.where(common,p[:,None]*h+(1-p[:,None])*g,1)).sum(1)<y.sum(1)
        low=np.where(up,p,low);high=np.where(up,high,p)
    ml=p/(1-p)
    ml[y.sum(1)==0]=0;ml[z.sum(1)==0]=np.inf
    assert not np.isnan(mh).any()
    return np.array([h[0],g[0],y[0],z[0]]).T,ml,mh

def ratio(table,strict=False,dbs=(6,12),bounds='lower',seed=20261227,show=False,all_dates=False):
    tall=defaultdict(lambda:np.zeros((10,4)))
    for ((day,i,g,high,l),event),n in table.items():
        real=g in ('first','second')
        if (not real and g not in dbs) or (strict and (g=='first' or not real and not high)):continue
        if all_dates:_=tall[day]
        j=bisect_right(edges,l) if bounds=='lower' else max(1,bisect_left(edges,l)) if l>=15 else 0
        if j<5:tall[day][i*5+j,2*event+int(not real)]+=n
    n=len(tall);arr=np.stack([tall[d] for d in sorted(tall)])
    w=np.random.default_rng(seed).multinomial(n,np.full(n,1/n),size=2000)
    a=np.vstack((np.ones(n),w))@arr.reshape(n,-1)
    classes,ml,mh=estimate(a.reshape(-1,10,4))
    h,g,y,z=classes.sum(0)
    text=f'{n} dates real {y:.0f}/{h/60:.3f}h copies {z:.0f}/{g/60:.3f}h'
    judgments=[]
    for title,v in [('ML',ml),('MH',mh)]:
        lo,hi=np.quantile(v[1:],[.025,.975])
        j=verdict(lo,hi) if min(y,z)>=20 else 'under 20'
        judgments.append(j)
        note=j if not strict and len(dbs)==2 else f'(rule only: {j})'
        text+=f' | {title} {v[0]:.4f} [{lo:.4f}, {hi:.4f}] {note}'
    print(text)
    if show:
        print('Recorder, dB, real buzzes/hours, copy buzzes/hours, real:copy rate ratio')
        for i,(h,g,y,z) in enumerate(classes):
            ratio=f'{y*g/(z*h):.3f}' if z else ('infinite' if y else 'undefined')
            print(ids[i//5],['<15','15-<18','18-<21','21-<24','24-<27'][i%5],f'{y:.0f}/{h/60:.3f} {z:.0f}/{g/60:.3f} {ratio}')
    return judgments

print('Main: both real sets vs 6 and 12 pooled. Real/copy incidence ratio: conditional Poisson ML primary, Mantel-Haenszel (MH) beside it.')
print('Resample N recording-start UTC dates N times with replacement per draw, keeping both recorders and all copy levels together; N = dates with eligible minutes. 2,000 draws seed 20261227, NumPy PCG64 multinomial, percentile endpoints linear. Require both exposures per class in each draw. Apply 20-event limit to matched sample, not resamples.')
primary=ratio(base,show=True)
print('#5: second only vs copies linked in that minute to original track loud >=25. Descriptive only, as are all single-level comparisons.')
ratio(base,True,show=True)
for db in (6,12):
    for strict in (False,True):
        print('Reduction',db,'#5' if strict else 'both real',end=': ');ratio(base,strict,(db,))
print('Sensitivity, one change at a time. Within each pair first main then #5. Primary: retain whale IDs, exclude duplicate/echo tracks by copy index; accept buzzes on them remapped to the parent. Use start in buzz name to 0.01 s, first eligible both-B row per connected same_sound group, first matching clicking whale if tied. Use original track loud, no echo remapping of original field.')
print('Each clicking whale-minute contributes 1/60 hour, including partial minutes. Real tracks joined by whale number, then whole-track bearing; copies by track row number within recording (all bearings checked). Collapse bearings retains first real row for an identical bearing and minute; bearing join retains copy echoes when the rounded bearing also names a main track. Rounded uses second_in_recording to 0.1 s. Last uses last eligible row and last matching whale; prefer direct favors non-echo rows.')
print('#5 alternatives: map original folds original echo labels onto the main track; modal original assigns one mapped main track per copy bearing by most linked minutes (first tie); median minutes uses the median of minute loudnesses, not all clicks; all linked removes the 25 dB cut as a diagnostic only.')
print('Exclude other-animal days and fit <70 for originals and corresponding copies, second recordings overlapping any first at the other recorder. Alternatives include those days for copies alone, then both; or ignore overlap. Echo and no-remap tests deliberately depart from one-whale counting.')
alts=[]
def pair(name,t,**kw):
    print(name,end=': ');j=ratio(t,**kw)
    if j!=primary:alts.append((name,j))
    print('  #5',end=': ');ratio(t,True,**kw)
pair('Upper edges inclusive except <15; includes 27',base,bounds='upper')
pair('All eligible dates before loudness cut',base,all_dates=True)
pair('Seed 42',base,seed=42)
for mode in ('rounded','last','prefer direct','all copies','all','overlap','collapse bearings','bearing join','echoes','no remap','map original','modal original','median minutes','all linked'):
    t,ss,ll,_,_=assemble(mode)
    if mode=='map original':link2=ll
    if mode=='last':last=ss
    print(mode,'first N',len(ss),end='; ')
    if t==base:print('same as primary for main and #5')
    else:pair(mode,t)
print('Primary verdict changes in alternate calculations:',alts or 'none')

def recovered(source,db,mode):
    a,m,l,eligible=source
    candidates=bycopy[a['x'],db]
    tt='rounded' if mode=='rounded' else 't'
    side='beam' if mode=='beam' else 'side'
    def matches(r,q):
        diff=abs((r[side]-q[side]+180)%360-180)
        delta=abs(r[tt]-q[tt])
        return delta<300 and diff<6 if mode=='strict' else delta<=300 and diff<=6
    anchors=eligible if mode=='any eligible' else [a]
    found=[q for q in candidates if any(matches(r,q) for r in anchors)]
    if mode=='assigned':found=[q for q in found if q['canonical']]
    return bool(found),any(q['both'] for q in found)

print('#1: Recovery among 316 original sounds. At least one copy rule row in the same source recording within 3.00 s and 6 circular degrees inclusive (side_deg, not beam); both = at least one such joint-B row. The copy need not itself have an assigned whale. No greedy pairing.')
print('Alternates: strict < rather than <= both limits; rounded to tenths; beam bearing from name instead of side of sound; last or any eligible original row of a sound; require an assigned copy whale (assigned).')
for db in levels:
    counts=Counter()
    for src in sources:
        a,m,l,_=src
        rule,both=recovered(src,db,'base')
        counts['rule']+=rule;counts['both']+=both
    print(f'{db} dB: rule {counts["rule"]}/316 ({counts["rule"]/3.16:.2f}%), both {counts["both"]}/316 ({counts["both"]/3.16:.2f}%)')
    for mode in ('strict','rounded','beam','last','any eligible','assigned'):
        paired=[recovered(s,db,mode) for s in (last if mode=='last' else sources)]
        print(' ',mode,'rule/both',*map(sum,zip(*paired)))
    print('  By dB class: original count/rule/both. Measured = loudness in original event minute of non-echo copy whale linked to original bearing; loudest if multiple. Missing retained. Alternative: original minute loudness minus attenuation, even when no track survives.')
    for label in ('measured','quietest','remap echoes','predicted'):
        bins=defaultdict(lambda:np.zeros(3,dtype=int))
        for src in sources:
            a,m,l,_=src
            linked_levels=(link2 if label=='remap echoes' else linked)[a['x'],db,a['canonical'],m]
            value=l-db if label=='predicted' else (min if label=='quietest' else max)(linked_levels,default=None)
            j=bisect_right(edges,value) if value is not None else 6
            bins[j]+=(1,*recovered(src,db,'base'))
        assert sum(bins.values()).tolist()==[316,counts['rule'],counts['both']]
        print(' ',label,' '.join(k+':'+ '/'.join(map(str,bins[j])) for j,k in enumerate(['<15','15-<18','18-<21','21-<24','24-<27','>=27','missing'])))

"""The two questions of ../plan.md counted again from its words and the tables alone, by GPT-6.3 Astra, which had seen neither the first program nor its result

    python3 recount.py > recount.txt"""

from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from math import hypot, sin, cos, radians, atan2, asin, degrees
import csv
import gzip
import numpy as np

root = Path(__file__).resolve().parents[2]
wm = root / 'whale-minutes'
units = ['BLE2018-384','BLE2019-705']

def rows(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt') as f:
        yield from csv.DictReader(f)

def tables(name):
    for r in units:
        for a in rows(wm/name/(r+'.csv.gz')):
            yield (r,a['recording']),a

coords = {a['recorder']:tuple(float(a[k]) for k in ('latitude','longitude','depth_m')) for a in rows(wm/'recorders.csv') if a['recorder'] in units}
other = {(a['recorder'],a['day']) for a in rows(wm/'days.csv') if a['kind']=='other'}
tracks = defaultdict(dict)
labels = {}
accepted = {}
for new, name in enumerate(['closing-in','closing-in-faint']):
    for a in rows(root/name/'tracks.csv'):
        key = a['recorder'],a['recording']
        if key[0] in units:
            assert labels.setdefault(key,new)==new
            t = a['bearing'],a['clicks']
            assert t not in tracks[key]
            tracks[key][t]=a
    for a in rows(root/name/'buzzes.csv'):
        if a['recorder'] in units and a['both_say_buzz']=='yes':
            key=tuple(a['buzz'].split('_')[:2])
            assert labels[key]==new
            accepted[a['buzz']]=a

start = {k:datetime.strptime(k[1],'%Y%m%dT%H%M%SZ') for k in labels}
rec = {k:a for k,a in tables('recordings') if k in labels}
end = {k:start[k]+timedelta(seconds=float(a['seconds'])) for k,a in rec.items()}
old = {k for k in labels if not labels[k]}
faint = labels.keys()-old
simultaneous = {k for k in faint if any(k[0]!=j[0] and start[k]<end[j] and start[j]<end[k] for j in old)}
valid = {k for k in labels if (k[0],k[1][:8]) not in other and float(rec[k]['fit'])>=70} - simultaneous
print('First, faint, excluded overlaps, retained faint:',len(old),len(faint),len(simultaneous),len(valid & faint))
print('Overlaps:', ' '.join('_'.join(k) for k in sorted(simultaneous)))
assert len(faint)==1327 and len(simultaneous)==16

whales={}
by_side=defaultdict(list)
max_loud=defaultdict(float)
for k,a in tables('whales'):
    if k not in valid: continue
    t=tracks[k][a['bearing'],a['clicks']]
    max_loud[k]=max(max_loud[k],float(a['loud']))
    if t['same_whale_as']: continue
    w=k,a['whale']
    whales[w]=a
    by_side[k,a['bearing']].append(w)
assert {k for k in valid if max_loud[k]<25} == valid & faint
minutes=defaultdict(dict)
for k,a in tables('minutes'):
    w=k,a['whale']
    if w in whales and int(a['clicks']):
        minutes[w][int(a['minute'])]=a
assert whales.keys()==minutes.keys()
for new in (0,1):
    ws=[w for w in whales if labels[w[0]]==new]
    print('Set, dates, whales, clicking hours, deep track hours, deep minute hours:',new,len({k[1][:8] for k,n in ws}),len(ws),sum(len(minutes[w]) for w in ws)/60,sum(len(minutes[w]) for w in ws if float(whales[w]['depth'] or 0)>=600)/60,sum(float(m['depth'] or 0)>=600 for w in ws for m in minutes[w].values())/60)

# same_sound can point either way, can have several IDs, and need not point to a B/B row.
links=defaultdict(set)
for i,a in accepted.items():
    for j in a['same_sound'].split():
        links[i].add(j);links[j].add(i)
visited=set();sounds=[]
for i in accepted:
    if i in visited: continue
    group=set();todo=[i]
    while todo:
        j=todo.pop()
        if j not in group:
            group.add(j);todo.extend(links[j])
    visited.update(group)
    sounds.append([accepted[j] for j in sorted(group) if j in accepted])

def candidates(a,source='whale'):
    k=tuple(a['buzz'].split('_')[:2])
    side=a['same_whale_as'] or a['whale']
    if source=='beam' or (source=='fallback' and not side):
        beam=str(float(a['buzz'].split('_')[-1]))
        side=next((x['same_whale_as'] or beam for x in tracks[k].values() if x['bearing']==beam),None)
    return by_side[k,side]

for new in (0,1):
    details=Counter()
    for group in sounds:
        k=tuple(group[0]['buzz'].split('_')[:2])
        if labels[k]!=new or k not in valid: continue
        choices=[(w,int(float(a['second_in_recording'])//60)) for a in group for w in candidates(a)]
        details[len(group),any(a['whale'] for a in group),len(set(w for w,m in choices)),any(m in minutes[w] for w,m in choices)]+=1
    print('Set, (B/B rows per sound, has side, unique whales, exact minute):',new,details,'total',sum(details.values()))

# Solar centre, geometric horizon (Julian date, apparent longitude, equation of time).
def altitude(t,unit):
    lat,lon,_=coords[unit]
    days=(t-datetime(2000,1,1,12)).total_seconds()/86400
    mean=radians((280.460+0.9856474*days)%360)
    anomaly=radians((357.528+0.9856003*days)%360)
    e=radians(23.439-0.0000004*days)
    lam=mean+radians(1.915*sin(anomaly)+0.020*sin(2*anomaly))
    dec=asin(sin(e)*sin(lam))
    hour=radians((days%1)*360+lon)+mean-atan2(cos(e)*sin(lam),cos(lam))
    lat=radians(lat)
    return degrees(asin(sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(hour)))

def events(source='whale',when='start'):
    counts=Counter()
    for group in sounds:
        # Earliest accepted onset with a usable side and clicking minute.
        for a in sorted(group,key=lambda a:float(a['second_in_recording']),reverse=when=='later'):
            sec=float(a['second_in_recording'])
            if when=='mid': sec+=float(a['lasts_s'])/2
            if when=='precise': sec=float(a['buzz'].split('_')[2])
            m=int(sec//60)
            choices=candidates(a,source)
            available=[(w,m) for w in choices if m in minutes[w]]
            if when=='nearest' and choices and not available:
                available=[min(((w,n) for w in choices for n in minutes[w]),key=lambda v:abs(v[1]*60+30-sec))]
            if len(available)==1:
                counts[available[0]]+=1
                break
    return counts

def position(a,r):
    if not a['depth']: return -1,-1
    d=float(a['depth'])
    return d,hypot(float(a['range']),coords[r][2]-d)

data=[]
for w,v in minutes.items():
    k,i=w
    r=k[0]
    for n,a in v.items():
        t=start[k]+timedelta(seconds=60*n+30)
        p=whales[w]
        data.append((w,n,labels[k],units.index(r),int(t.strftime('%Y%m%d')),int(k[1][:8]),altitude(t,r),altitude(t-timedelta(seconds=30),r),float(a['loud']),float(p['loud']),*position(a,r),*position(p,r),int(a['clicks'])))
ids=[(x[0],x[1]) for x in data]
new,unit,date,recdate,sun,sun0,loud,track_loud,md,mr,td,tr,clicks=map(np.asarray,zip(*(x[2:] for x in data)))
def vector(source='whale',when='start'):
    ev=events(source,when)
    return np.array([ev[i] for i in ids])

B=vector()
assert B[new==0].sum()==316
F=new==1
def describe(b,db,mask):
    level=np.digitize(db,[15,18,21,25,30])
    for i,tag in enumerate(['<15','15-18','18-21','21-25','25-30','30+']):
        use=mask & (level==i)
        h=use.sum()/60
        print(f'{tag:7} {b[use].sum():4} {h:8.3f} h {b[use].sum()/h:7.3f}/h')

def thirds(db,groups):
    ret=np.zeros(len(db),dtype=int)
    cuts=[]
    for g in np.unique(groups[F]):
        mask=(groups==g)&F
        cut=np.quantile(db[mask],[1/3,2/3])
        cuts.append(cut)
        ret[mask]=np.digitize(db[mask],cut)
    return ret,cuts

def compare(name,mask,side,group,b=B,day=date,mle=False,eligible=False,exposure=None):
    use=F & mask
    days=np.unique(day[use if eligible else F])
    d=np.searchsorted(days,day[use])
    keys,idx=np.unique(group[use],return_inverse=True)
    # Sides: 0=high/day, 1=deep/night. Each date contains both recorders.
    code=(d*len(keys)+idx)*2+side[use].astype(int)
    def tally(weights):
        return np.bincount(code,weights,minlength=len(days)*len(keys)*2).reshape(len(days),len(keys),2)
    raw=np.stack((tally(None if exposure is None else exposure[use]),tally(b[use])),axis=-1)
    both=(raw.sum(0)[:,:,0]>0).all(axis=1)
    tab=raw[:,both]
    total=tab.sum((0,1))
    def text(t):
        return ' vs '.join(f'{n:.0f}/{m/60:.3f}h' for m,n in t[::-1])
    rng=np.random.default_rng(20261227)
    weights=np.vstack([np.ones(len(days)),rng.multinomial(len(days),np.full(len(days),1/len(days)),size=2000)])
    a=(weights@tab.reshape(len(days),-1)).reshape(len(weights),-1,2,2)
    h0,b0,h1,b1=a.reshape(len(weights),-1,4).transpose(2,0,1)
    if mle:
        lo=np.zeros(len(weights)); hi=np.full(len(weights),1e4)
        for _ in range(40):
            ratio=(hi+lo)/2
            den=h0+ratio[:,None]*h1
            score=((b1*h0-b0*h1*ratio[:,None])/np.where(den>0,den,1)).sum(1)
            lo=np.where(score>0,ratio,lo); hi=np.where(score>0,hi,ratio)
    else:
        den=np.where(h0+h1>0,h0+h1,1)
        ratio=(b1*h0/den).sum(1)/(b0*h1/den).sum(1)
    ci=np.quantile(ratio[1:],[.025,.975])
    print(f'{name:30} {ratio[0]:.4f} [{ci[0]:.4f},{ci[1]:.4f}] {text(total)} matched {both.sum()}/{len(keys)}; all {text(raw.sum((0,1)))}')
    return ratio[0]

def depth(name,d=td,dist=tr,b=B,mask=F,**kw):
    return compare(name,mask & (d>=0) & ((d<400)|(d>=600)),d>=600,unit*3+np.digitize(dist,[1500,2500]),b,**kw)

ym=date//100
month=ym%100
pooled,cuts=thirds(loud,unit*0)
def night(name,third=pooled,mo=ym,nighttime=sun<0,b=B,mask=F,**kw):
    return compare(name,mask,nighttime,(unit*1000000+mo)*3+third,b,**kw)

print('Mantel-Haenszel; matched and all: deep vs high, night vs day. Third cuts:',cuts)
depth('track position')
depth('minute position',md,mr)
depth('minute else track',np.where(md<0,td,md),np.where(md<0,tr,mr))
depth('track if minute measured',mask=md>=0)
depth('track MLE',mle=True)
depth('minute MLE',md,mr,mle=True)
depth('track recording dates',day=recdate)
depth('track eligible dates',eligible=True)
depth('track upper inclusive',dist=np.nextafter(tr,-np.inf))
night('night')
night('night MLE',mle=True)
night('night recording dates',mo=recdate//100,day=recdate)
night('month across years',mo=month)
night('third per recorder',thirds(loud,unit)[0])
night('third per recorder-month',thirds(loud,unit*1000000+ym)[0])
night('third boundary lower',np.digitize(loud,cuts[0],right=True))
night('track loudness',thirds(track_loud,unit*0)[0])
night('sun at minute start',nighttime=sun0<0)
night('apparent sunrise',nighttime=sun<-.833)
for source,when in [('whale','mid'),('whale','nearest'),('whale','later'),('whale','precise'),('fallback','start'),('beam','start')]:
    b=vector(source,when)
    print(source,when,'changed minute counts',abs(b[F]-B[F]).sum())
    if not np.array_equal(b[F],B[F]):
        depth('track '+source+' '+when,b=b)
        depth('minute '+source+' '+when,md,mr,b)
        night('night '+source+' '+when,b=b)
print('Combined, minute loudness')
describe(B,loud,new>=0)
print('Combined, track loudness')
describe(B,track_loud,new>=0)

print('Plan wording and choices (other readings below or above):')
print('“That leaves 1,311 recordings and 269 hours, in which whales were followed 3,167 times on 146 dates, against 98 hours before.”')
print('Tracks identified by recording, bearing AND clicks, not rounded bearing alone. Count only the original whale, never an echo.')
side_ids=[(w[0],whales[w]['bearing']) for w,n in ids]
unique_side=set()
one_side=[]
for side_id,(_,n) in zip(side_ids,ids):
    pair=side_id,n
    one_side.append(pair not in unique_side)
    unique_side.add(pair)
print('Faint: unique rounded bearings, tracks, same-bearing minute collisions:',len({sid for sid in side_ids if sid[0] in faint}),len({w for w,n in ids if w[0] in faint}),sum(F & ~np.array(one_side)))
depth('first per rounded side-minute',mask=one_side)
night('first per rounded side-minute',mask=one_side)
print('“All 1,327 recordings of the same two recorders, November 2018 to October 2020, in which whales were followed and none came at 25 dB or more over the noise.”')
print('Use tracks.csv cohort: all whale medians <25. Literal exclusion of even a single clicking minute >=25 would also remove:')
loud_recordings={w[0] for (w,n),level in zip(ids,loud) if w[0] in faint and level>=25}
print(len(loud_recordings))
quiet=np.array([w[0] not in loud_recordings for w,n in ids])
depth('no minute at 25+',mask=quiet)
night('no minute at 25+',np.digitize(loud,np.quantile(loud[F&quiet],[1/3,2/3])),mask=quiet)
print('“How often are whales 600 m deep or deeper heard to buzz, for each time that whales less than 400 m deep are, at the same recorder and a like distance (up to 1.5 km, to 2.5 km, farther)?”')
print('Track position primary, minute position alternative; no missing positions in a comparison. Straight slant range, boundaries in upper class. MH vs common Poisson MLE.')
print('“A buzz counts if both readers say B ([plan](plan-look-rest.md)) and it comes from the side of that whale.”')
print('Primary uses whale, resolved to non-echo, exact onset in a clicking minute. Also compared using midpoint, nearest, beam fallback or beam alone, and reversing duplicate order.')
print('“So night and day are compared only among minutes of the same recorder, the same month and the same third of the loudness of the whale over the noise.”')
print('Use year-month, clicking-minute loudness pooled across new recordings, ties upward, thresholds fixed. Alternatives above. Full minute exposure vs clipping to track and file boundaries:')
length=np.array([min(60*(n+1),float(rec[w[0]]['seconds']),int(whales[w]['last'])+30)-max(n*60,int(whales[w]['first'])-30) for w,n in ids])/60
assert np.all((length>0)&(length<=1))
depth('clipped track',exposure=length)
depth('clipped minute',md,mr,exposure=length)
night('clipped night',exposure=length)
print('“98 hours of 1,141 whales on 47 dates, 54.5 by night, that is with the sun under the horizon, and 43.6 by day.”')
print('Sun centre below zero, at minute midpoint; alternatives at start, or apparent upper limb. Old night hours:',round(sum(~F & (sun<0))/60,3))
print('“The range comes from 2,000 draws of whole dates.”')
print('UTC minute dates pooled over both recorders, sorted, replacement, percentile bounds; also recording-start dates, dates with depth data, and local solar dates.')
solar_date=np.array([int((start[w[0]]+timedelta(seconds=60*n+30+240*coords[w[0][0]][1])).strftime('%Y%m%d')) for w,n in ids])
depth('local solar dates',day=solar_date)
night('local solar dates',mo=solar_date//100,day=solar_date)
print('Summary of sampled dates, overlap with old:',len(set(date[F])),len(set(date[F])&set(date[~F])))

# Recompute pooled cut points at each draw without copying individual minutes.
dates,di=np.unique(date[F],return_inverse=True)
db,li=np.unique(loud[F],return_inverse=True)
hist=np.zeros((len(dates),len(db)),dtype=int)
np.add.at(hist,(di,li),1)
draws=np.random.default_rng(20261227).multinomial(len(dates),np.full(len(dates),1/len(dates)),size=2000)
cumulative=(draws@hist).cumsum(axis=1)
def threshold(q):
    p=(cumulative[:,-1]-1)*q
    a=db[(cumulative>np.floor(p)[:,None]).argmax(axis=1)]
    b=db[(cumulative>np.ceil(p)[:,None]).argmax(axis=1)]
    return np.searchsorted(db,a+(b-a)*(p%1),side='left')

cut_indices=np.stack([threshold(1/3),threshold(2/3)],axis=1)
_,month_id=np.unique(unit[F]*1000000+ym[F],return_inverse=True)
redrawn=np.empty(len(draws))
for cut in np.unique(cut_indices,axis=0):
    subset=(cut_indices==cut).all(axis=1)
    cat=(month_id*3+np.digitize(li,cut))*2+(sun[F]<0)
    counts=np.zeros((len(dates),(month_id.max()+1)*6,2))
    np.add.at(counts[:,:,0],(di,cat),1)
    np.add.at(counts[:,:,1],(di,cat),B[F])
    h0,b0,h1,b1=(draws[subset]@counts.reshape(len(dates),-1)).reshape(subset.sum(),-1,4).transpose(2,0,1)
    den=np.maximum(h0+h1,1)
    redrawn[subset]=(b1*h0/den).sum(1)/(b0*h1/den).sum(1)
print('Night with thirds recalculated at each draw, 95%:',np.quantile(redrawn,[.025,.975]))

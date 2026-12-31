"""Check clock evidence from 3S pings, visual times, and explicit sonar flags.

Uses the read-only primitive-vector reader from #3847, pinned by hash. Clock
scenarios are indicative, not calibrations of unknown arrival times at B.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import load,check,PAIR,M
from transport import early,EARLY,testset,train_test


def read_archive(root,file):
    check(file,'osf')
    code=Path(root)/'experiments/tagged-course/norway/table.py'
    assert hashlib.sha256(code.read_bytes()).hexdigest()=='1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e'
    read=runpy.run_path(str(code))['frame']
    with gzip.open(file,'rb') as f:
        f.seek(2666801)
        source=read(f.read(3933884),0,['ind','GMTtime','range'])
        f.seek(177151528)
        minutes=read(f.read(53734898),0,['Deploy','datetime','depth_min','Vis_time','Session','UPAS','SON','Lat','Lon'])
        f.seek(527381899)
        calls=read(f.read(8299781),0,['ind','GMTtime','label','duration'])
    return source,minutes,calls


def corrected_pings(src,calls,tag,day1,day2):
    rows=(src['ind']==tag)&np.isfinite(src['range'])&np.isfinite(src['GMTtime'])
    times=src['GMTtime'][rows]
    ranks=np.argsort(times)
    observed=np.sort(calls['GMTtime'][(calls['label']=='SON')&(calls['ind']==tag)])
    corrected=observed-np.interp(observed,times[ranks],src['range'][rows][ranks])/1.48
    start,stop=[np.datetime64('2019-09-'+v,'s').astype(float)for v in (day1,day2)]
    return corrected[(corrected>start)&(corrected<stop)]


def match(source,calls,t1,t2,start,stop):
    # Each pair votes for a range of possible quarter-second shifts. Follow #3847's
    # criterion: count each start of the first tag only once per offset.
    a,b=[corrected_pings(source,calls,'sw19_'+t,start,stop) for t in (t1,t2)]
    gaps=a[:,None]-b[None,:]
    ticks=np.arange(-14400,14401)
    hits=np.zeros(len(ticks),int)
    for row in gaps:
        z=np.zeros(len(ticks)+1,int)
        lo=np.searchsorted(ticks,(row-.7)*4)
        hi=np.searchsorted(ticks,(row+.7)*4,side='right')
        np.add.at(z,lo,1);np.add.at(z,hi,-1)
        hits+=np.cumsum(z[:-1])>0
    best=ticks[hits==max(hits)]/4
    mode=best[np.argmin(abs(best))]
    center=best[abs(best-mode)<2].mean()
    matched=gaps[np.arange(len(a)),np.argmin(abs(gaps-center),axis=1)]
    shift=float(np.median(matched[abs(matched-center)<1.5]))
    return dict(n=[len(a),len(b)],matches=int(max(hits)),seconds=shift,
                matching_at_zero=int(hits[len(hits)//2]))


def sightings(tab,tag):
    rows=(tab['Deploy']=='sw19_'+tag)&np.isfinite(tab['Vis_time'])
    t=tab['datetime'][rows];elapsed=tab['Vis_time'][rows]*60
    above=t[tab['depth_min'][rows]<3]
    candidate=[]
    for s in np.sort(np.r_[t-elapsed,t+elapsed]):
        if s<=t[0]+60 or s>=t[-1]-60:continue
        if np.min(abs(s-t)-elapsed)<-.6:continue
        if not candidate or s>candidate[-1]+.7:candidate.append(s)
    matches=[]
    for offset in range(-180,181):
        # Time as read on shore = tag time + offset.
        matches.append(sum(bool(np.any((above+offset<=u)&(u<above+offset+60)))for u in candidate))
    peak=[k-180 for k,n in enumerate(matches) if n==max(matches)]
    return dict(n=len(candidate),nominal=matches[180],most=max(matches),
                maximizing_offsets=peak,all=[i-180 for i,n in enumerate(matches)if n==len(candidate)])


def version_time(tables,raw):
    n=0; cover={}
    for a,tag in tables.items():
        label=('sw05_' if a.startswith('199') else 'sw17_' if a.startswith(('182','186')) else 'sw19_')+a
        vals=raw['ind']==label
        for name,data in [('BUZZ',tag.buzz),('RC',tag.rc)]:
            where=vals&(raw['label']==name)
            ev=sorted((round(1000*t),round(1000*d))for t,d in zip(
                raw['GMTtime'][where],raw['duration'][where],strict=True))
            n+=len(ev)
            if name=='BUZZ':assert sorted(set(e[0]for e in ev))==data
            else:assert [(t,t+v) for t,v in ev]==data
        cover[a]=len(tag.buzz)
    return n


def mask_sonar(row,tables,m):
    # Require explicit minute-table support on both tags over the observed histories
    # and the target. This is a retrospective screen, not a predictor of future exposure.
    t=tables[row.b].start(row.i)
    a=tables[row.a].start(row.e)
    u=row.u
    spans={row.a:(min(a,u)-5*M,max(a,u)),
           row.b:(min(t-5*M,u-4*M),t+M)}
    for tag,(start,stop) in spans.items():
        times,bad=m[tag]
        lo=times.searchsorted(start-M,'right')
        hi=times.searchsorted(stop,'left')
        if lo>=hi or times[lo]>start or times[hi-1]+M<stop or np.any(np.diff(times[lo:hi])>M):
            return 'uncovered'
    return 'marked' if any(np.any(bad[(times<end)&(times+M>begin)])
            for tag,(begin,end) in spans.items() for times,bad in (m[tag],)) else 'screened'


def control(clip,tags,age):
    m={}
    for k in tags:
        lab=('sw05_' if k.startswith('199') else 'sw17_' if k.startswith(('182','186')) else 'sw19_')+k
        take=clip['Deploy']==lab
        t=np.rint(clip['datetime'][take]*1000).astype(np.int64)
        bad=(clip['SON'][take]>0)|~np.isin(clip['UPAS'][take],('','None'))
        m[k]=(t,bad)
    test,_=testset(EARLY,tags,age)
    train,_=testset(PAIR,tags,age)
    def summarize_cases(rows):
        classes=[mask_sonar(x,tags,m) for x,y in rows]
        kept=[r for r,k in zip(rows,classes) if k=='screened']
        return kept,dict(n=len(rows),kept=len(kept),marked=classes.count('marked'),
                         uncovered=classes.count('uncovered'))
    kept,summary=summarize_cases(test)
    _,late=summarize_cases(train)
    if len(set(r.pair for r,y in kept))==3:
        summary['fixed_2019_train']=train_test(train,kept)
    return dict(test=summary,late_coverage=late)


def run(root,sw,old,osf):
    src,tab,raw=read_archive(root,osf)
    ping=[match(src,raw,*row) for row in [('255b','255c','12T15:20','12T15:32'),
                                           ('244a','245a','02T23:10','03T03:00')]]
    assert [round(v['seconds'],1)for v in ping]==[12.3,-2.4]
    vis={k:sightings(tab,k)for k in ('259a','259b')}
    assert (vis['259a']['n'],vis['259b']['n'])==(2,36)
    tags=load(sw,root)
    tags.update(early(old,root)[0])
    n=version_time(tags,raw)
    ctr={str(d):control(tab,tags,d)for d in (None,30000,80488,61900,63668,81459)}
    return dict(pings=ping,visual=vis,checked_event_records=n,sonar=ctr)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    a=argparse.ArgumentParser(description=__doc__)
    for v in ('root','late','early','osf'):a.add_argument(v,type=Path)
    args=a.parse_args()
    print(json.dumps(run(*vars(args).values()),sort_keys=True,indent=1,allow_nan=False))

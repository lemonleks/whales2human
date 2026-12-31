"""Independent time references are stress scenarios only. No positions retained."""
import argparse
import json
from math import radians, sin, cos,asin,sqrt
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clock_data import read_archive,sightings
from inputs import M,load
from forecast import build,evaluate
from sensitivity import stability


def interpolate(table,tag,time):
    keep=(table['Deploy']=='sw19_'+tag)
    stamp=np.rint(table['datetime'][keep]*1000).astype(np.int64)
    assert np.all(np.diff(stamp)>0)
    j=stamp.searchsorted(time,'right')
    if j==0 or j>=len(stamp) or stamp[j]-stamp[j-1]!=M:return None
    frac=(time-stamp[j-1])/M
    out=[]
    for key in ('Lat','Lon'):
        lo,hi=table[key][keep][j-1:j+1]
        if not np.isfinite(lo+hi):return None
        out.append(radians((1-frac)*lo+frac*hi))
    assert abs(out[0])<=np.pi/2 and abs(out[1])<=np.pi
    return out


def horizontal(a,b):
    lat,lon=a
    x,y=b
    s=sin((lat-x)*.5)**2+cos(lat)*cos(x)*sin((lon-y)*.5)**2
    return 2*6371.0088*asin(sqrt(s))


def positions(tags,times,tab):
    A=tags['259a']
    selected=[r for r in build(tags,rotate=False).rows if r.key in (44022,44140)]
    out={}
    assert len(selected)==2
    for r in selected:
        assert r.a=='259a' and r.b=='259b'
        t=tags['259b'].start(r.i)
        onsets=[u for u in A.buzz if r.u-M<=u<r.u]
        assert len(onsets)==1
        u=onsets[0]
        z=interpolate(tab,'259a',u)
        distances={}
        for shift in times:
            other=interpolate(tab,'259b',u-shift*1000)
            if other and z:
                distances[shift]=horizontal(z,other)
        out[str(r.key)]={'age_ms':t-u,'count':len(distances),'nominal_km':distances.get(0),
                         'extent_km':[min(distances.values()),max(distances.values())] if distances else None}
    return out


def run(root,sw,raw):
    tags=load(sw,root)
    _,tab,_=read_archive(root,raw)
    a,b=[sightings(tab,x)['all']for x in ('259a','259b')]
    times=sorted({j-i for j in b for i in a})
    assert times==list(range(-134,70))
    out=dict(geometry=positions(tags,times,tab))
    for mode,age in [('native',None),('aligned',30000)]:
        baseline=evaluate(build(tags,age))
        for context,added in [('published',{}),('ping',{'245a':-2400,'255c':12300})]:
            variants=[stability(build(tags,age,{'259b':s*1000,**added}),baseline) for s in times]
            out[mode+'_'+context]=dict(n=len(times),
                pct=[min(v['pct'] for v in variants),max(v['pct'] for v in variants)],
                negative=sum(v['pct']<0 for v in variants),
                passes=sum(v['pass_parent'] for v in variants),
                at_zero=variants[times.index(0)])
    return out


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    for v in ('root','sw','osf'):ap.add_argument(v,type=Path)
    a=ap.parse_args()
    print(json.dumps(run(a.root,a.sw,a.osf),indent=1,sort_keys=True,allow_nan=False))

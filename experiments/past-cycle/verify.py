"""Independent S2648R selection, matching, day exclusion and rational predictions.

Only the primitive R table reader and offsets are shared with the first program.
"""
from collections import defaultdict
from functools import lru_cache
from fractions import Fraction as Q
import gzip
import hashlib
from itertools import combinations
from math import isfinite, nan
from pathlib import Path
import sys
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[1]
READER = BASE/'tagged-course'/'norway'
PIN = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'


def mean(xs):
    xs = list(xs)
    return sum(xs,Q())/len(xs)


class Minute(NamedTuple):
    day:int
    tag:int
    a:int
    cycle:int
    group:tuple
    age:int
    z:float
    y:tuple


def step(x):
    return int(x>=13.5)-int(x<=-13.5)


def history(day,tag,grid,calls):
    size = max(grid)+1
    z = [grid.get(k,(nan,))[0] for k in range(size)]
    moves = [0]+[step(b-a) for a,b in zip(z,z[1:])]
    starts = set(int(s//1)-1 for s,_ in calls)
    cycle,top,returned,diving = 0,0,None,False
    exposed = -61
    for a,h in enumerate(z):
        _,lo,hi,ship = grid.get(a-1,(nan,nan,nan,False))
        if ship:
            exposed = a-1
        if not isfinite(h):
            cycle+=1
            top,returned,diving = a,None,False
            continue
        if h<=22.5 or lo<=22.5:
            if diving or (hi>=200 and h>22.5):
                cycle+=1
                returned = a
            top,diving = a,False
        else:
            diving |= h>=200 or hi>=200
        if not diving and returned is None:
            continue
        if a<30 or a+1>=size or not all(map(isfinite,z[a-30:a+2])):
            continue
        if any(s<a+1 and f>=a-30 for s,f in calls):
            continue
        direction = sum(moves[a-2:a+1])
        phase = moves[a] if diving else 2 if h<=22.5 else 3
        group = (phase,exposed>=a-60,(direction>0)-(direction<0))
        age = a-(top if diving else returned)
        good = a+20<size and all(map(isfinite,z[a+2:a+21]))
        scores = tuple(Q(sum(moves[a+i:a+i+12]),12) for i in (9,-15)) if good else ()
        yield a in starts,Minute(day,tag,a,cycle,group,age,h,scores)


def raw(path):
    if hashlib.sha256((READER/'table.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=(
        '1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e'):
        raise ValueError('reader changed')
    sys.path.insert(0,str(READER))
    import table
    with open(path,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=PIN:
            raise ValueError('check source hash')
    with gzip.open(path,'rb') as f:
        data = f.read()
    depth = table.frame(data,177151528,('Deploy','sfromtot','depth_first','depth_min',
                                         'depth_max','Session','UPAS','SON'))
    sound = table.frame(data,527381899,('ind','sfromtot','duration','label','label_orig'))
    del data
    origins,grids,calls = {},defaultdict(dict),defaultdict(list)
    for i,k in enumerate(depth['Deploy']):
        if k=='sw19_255d':
            continue
        seconds = float(depth['sfromtot'][i])
        origins.setdefault(k,seconds)
        minute = round((seconds-origins[k])/60)
        assert minute not in grids[k]
        sess = depth['Session'][i]
        active = ((sess!='Baseline' and sess[:4]!='Post') or
                  depth['UPAS'][i] not in {'','None'} or depth['SON'][i]>0)
        grids[k][minute] = tuple(float(depth[key][i]) for key in
                                ('depth_first','depth_min','depth_max'))+(active,)
    for i,k in enumerate(sound['ind']):
        if k in origins and sound['label'][i]=='CODA' and sound['label_orig'][i] not in {'clang','trumpet'}:
            start = float(sound['sfromtot'][i])
            duration = float(sound['duration'][i])
            end = start+(duration if isfinite(duration) else 0)
            calls[k].append(((start-origins[k])/60,(end-origins[k])/60))
    dates = sorted({k[:8] for k in grids})
    events,controls,extra = [],defaultdict(list),[]
    for tag,k in enumerate(sorted(grids)):
        for marked,m in history(dates.index(k[:8]),tag,grids[k],calls[k]):
            if marked:
                (events if m.y else extra).append(m)
            elif m.y:
                controls[m.group].append(m)
    print('days',*(d[2:] for d in dates))
    print('eligible / complete / control',len(events)+len(extra),len(events),
          sum(map(len,controls.values())))
    assert len(events)==29 and not extra
    return events,controls,dates


def matches(e,candidates,same=False):
    cycle = defaultdict(list)
    phase = e.group[0]
    old = phase>=2 and e.age>=20
    for m in candidates:
        if same:
            if e.tag!=m.tag or e.cycle==m.cycle or abs(m.a-e.a)<54:
                continue
        elif e.day==m.day:
            continue
        if phase!=2 and abs(e.z-m.z)>max(25,.15*e.z):
            continue
        if phase>=2 and old!=(m.age>=20):
            continue
        threshold = {2:1,3:5}.get(phase,10)
        if not old and abs(m.age-e.age)>threshold:
            continue
        cycle[m.tag,m.cycle].append(m)
    for seq in cycle.values():
        yield seq if old else [min(seq,key=lambda b:(abs(b.age-e.age),b.a))]


class Audit:
    def __init__(self,events,pool):
        self.events = events
        self.pool = pool

    def links(self,e):
        return matches(e,self.pool[e.group],True)

    @lru_cache(None)
    def profiles(self,e):
        grouped = defaultdict(list)
        for group in matches(e,self.pool[e.group]):
            grouped[group[0].day].append(tuple(mean(v) for v in zip(*(m.y for m in group))))
        return {day:(len(seq),tuple(mean(v) for v in zip(*seq))) for day,seq in grouped.items()}

    def baseline(self,e,drop,outcome):
        groups = [v for k,v in self.profiles(e).items() if k not in drop]
        if len(groups)>=3 and sum(n for n,v in groups)>=10:
            return mean(v[outcome] for n,v in groups)

    def gain(self,e,i,drop,w):
        baseline = self.baseline(e,drop,i)
        if baseline is not None:
            return 2*w*(e.y[i]-baseline)-w*w

    @lru_cache(None)
    def supports(self,m):
        return any(q.a<=m.a-54 and self.baseline(q,set(),0) is not None
                   for group in self.links(m) for q in group)

    def rows(self,drop,i=0,repeated=False):
        for day in sorted({m.day for m in self.events}-set(drop)):
            train = defaultdict(list)
            for e in self.events:
                if e.day!=day and e.day not in drop:
                    pred = self.baseline(e,(*drop,day),i)
                    if pred is not None:
                        train[e.day].append(e.y[i]-pred)
            if len(train)<8:
                continue
            offset = mean(mean(v) for v in train.values())
            for e in self.events:
                if e.day!=day:
                    continue
                pred = self.baseline(e,drop,i)
                if pred is None:
                    continue
                past,later = [],[]
                for group in self.links(e):
                    gains = []
                    for m in group:
                        g = self.gain(m,i,drop,offset)
                        if g is not None and (not repeated or (m.a<e.a and self.supports(m))):
                            gains.append(g)
                    if gains:
                        (past if group[0].a<e.a else later).append(mean(gains))
                yield ((day,e.tag,e.a),(pred,offset,e.y[i],len(past),len(later),
                      mean(past) if past else None,mean(later) if later else None))


def evaluate(rows):
    by_day,contrast,onset,control = (defaultdict(list) for _ in range(4))
    for (d,_,_),(p,w,y,n,_,c,_) in rows:
        gain = 2*w*(y-p)-w*w
        by_day[d].append(gain if n else Q())
        if n:
            onset[d].append(gain)
            control[d].append(c)
            contrast[d].append(gain-c)
    def daily(groups):
        return mean(mean(g) for g in groups.values()) if groups else None
    return (len(rows),sum(map(len,onset.values())),len(onset),daily(by_day),daily(contrast),
            daily(onset),daily(control))


def fmt(x):
    return '-' if x is None else f'{float(x):+.9f}'


def check(audit,days,trace):
    expected = {}
    with open(trace) as f:
        for line in f:
            label,drop,day,tag,a,*fields = line.split()
            key = (label,int(drop),(int(day),int(tag),int(a)))
            assert key not in expected
            expected[key] = tuple(None if x=='None' else Q(x) for x in fields)
    n = len(expected)
    summary = []
    for i,label in enumerate(('future','mirror')):
        for drop in ([-1]+list(range(len(days))) if not i else [-1]):
            rows = list(audit.rows(() if drop==-1 else (drop,),i))
            for key,vals in rows:
                assert expected.pop((label,drop,key))==vals
            counts = evaluate(rows)
            if drop==-1:
                print(label,*counts[:3],*map(fmt,counts[3:]))
            else:
                summary.append(counts)
    assert not expected
    print('exact trace matches / single omissions',n,len(summary))
    for key in (3,4):
        print('single omission range',key,fmt(min(r[key] for r in summary)),fmt(max(r[key] for r in summary)))


def challenge(audit,days,output):
    values = {}
    for pair in combinations(range(len(days)),2):
        result = evaluate(list(audit.rows(pair)))
        values[pair] = result
    with open(output,'w') as stream:
        print('date1','date2','measured','changed','days','gain','contrast','G','C',sep='\t',file=stream)
        for (i,j),v in values.items():
            print(days[i][2:],days[j][2:],*v[:3],*map(fmt,v[3:]),sep='\t',file=stream)
    supported = {k:v for k,v in values.items() if v[2]>=8}
    print('two-day checks / available / supported',len(values),
          sum(v[4] is not None for v in values.values()),len(supported))
    for k,label in ((3,'gain'),(4,'contrast')):
        ix = min(supported,key=lambda pair:supported[pair][k])
        print(label,'nonpositive / min / max / worst',sum(v[k]<=0 for v in supported.values()),
              fmt(supported[ix][k]),fmt(max(v[k] for v in supported.values())),*(days[i][2:] for i in ix))
    print('either nonpositive',sum(min(v[3:5])<=0 for v in supported.values()))
    r = evaluate(list(audit.rows((),repeated=True)))
    print('repeated all / changed / days / gain / contrast / G / C',*r[:3],*map(fmt,r[3:]))


if __name__=='__main__':
    ev,pool,dates = raw(sys.argv[1])
    audit = Audit(ev,pool)
    check(audit,dates,sys.argv[2])
    challenge(audit,dates,sys.argv[3])

"""T-4475 audit. Use original matching and nested day exclusions."""
from collections import defaultdict
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import hashlib

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'before-dive'
for name,pin in [
    ('forecast.py','3d8ca3e2e0af895a45e23553d2d8745c6fb25bb8ff801b2ccb9da1cb823056e8'),
    ('reference.py','3e2b9978d1695da6999457167c2c68708dcde8cb3484e0e4fd3104fc79ea0b02'),
]:
    if hashlib.sha256((PARENT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=pin:
        raise ValueError(f'Check version of {name}')
sys.path.insert(0,str(PARENT))
import forecast as model
from reference import average as avg, load

DAYS = """05_196 05_199 08_152 09_141 09_142 09_153 09_160 10_147 10_149
10_150 16_126 16_130 16_131 16_134 16_135 16_136 17_179 17_180 17_182
17_184 17_186 17_188 17_191 19_241 19_243 19_244 19_245 19_248 19_250
19_253 19_254 19_255 19_259""".split()


def fmt(x):
    return '-' if x is None else f'{float(x):+.9f}'


def daily(rows, field):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r['day']].append(r[field])
    return avg(avg(g) for g in grouped.values()) if grouped else None


def comparisons(tracks, controls, events, outcome):
    result, cache = {}, {}
    for e in events:
        groups = []
        for _,group in model.cycles(tracks,controls,e,'trend',same=True):
            sides = {m.a<=e.a-54 for m in group}
            assert len(sides)==1 and all(abs(m.a-e.a)>=54 for m in group)
            for m in group:
                if m not in cache:
                    cache[m] = model.profile(tracks,controls,m,'trend',outcome)
            groups.append((sides.pop(),[cache[m] for m in group]))
        result[e] = groups
    return result


def estimate(profiles, alternatives, omitted=None):
    skip = () if omitted is None else (omitted,)
    for tests, offset, _ in model.daily(profiles,omitted):
        for e,residual,observed in tests:
            prior, later = [], []
            for earlier, group in alternatives[e]:
                available = [p.residual(skip) for p in group]
                keep = [r for r in available if r is not None]
                if keep:
                    (prior if earlier else later).append(avg(keep))
            def gain(x):
                return x*x-(x-offset)**2
            g = gain(residual)
            r = dict(day=profiles[e].date,tag=e.tag,a=e.a,pred=observed-residual,
                     offset=offset,obs=observed,base=residual**2,always=g)
            for key,links in [('past',prior),('later',later),('bothways',prior+later)]:
                control = gain(avg(links)) if links else None
                r[key] = g if links else F()
                r[key+'N'] = len(links)
                r[key+'C'] = control
                r[key+'D'] = g-control if links else None
            yield r


def pair_summary(rows,key):
    s = [r for r in rows if r[key+'N']]
    ds = sorted(set(r['day'] for r in s))
    wins = sum(daily([r for r in s if r['day']==d],key+'D')>0 for d in ds)
    return (len(s),len(ds),wins,daily(s,'always'),daily(s,key+'C'),daily(s,key+'D'))


def report(rows):
    n = len(rows)
    print('measured / days / baseline',n,len(set(r['day'] for r in rows)),fmt(daily(rows,'base')))
    print('rule / applied / loss / gain')
    for key in ('never','always','past','later','bothways'):
        gain = daily(rows,key) if key!='never' else F()
        print(key,sum(bool(r.get(key+'N',key=='always')) for r in rows),
              fmt(daily(rows,'base')-gain),fmt(gain))
    print('scope / control side / n / days / wins / G / C / G-C')
    for key in ('bothways','past','later'):
        result = pair_summary(rows,key)
        print('all',key,*result[:3],*map(fmt,result[3:]))
    for p,l,label in [(1,0,'only-earlier'),(0,1,'only-later'),(1,1,'two-sided'),(0,0,'neither')]:
        sub = [r for r in rows if bool(r['pastN'])==p and bool(r['laterN'])==l]
        for key in (['past','later'] if p and l else ['past'] if p else ['later'] if l else []):
            result = pair_summary(sub,key)
            print(label,key,*result[:3],*map(fmt,result[3:]))
        if not (p or l):
            print(label,'-',len(sub),len(set(r['day'] for r in sub)),'-',fmt(daily(sub,'always')),'- -')


def issue(tracks):
    for j,x in enumerate(tracks):
        for a in sorted(set(math.floor(start)-1 for start,_ in x.events)):
            if not (30<=a<len(x.p)-1 and x.feature.phase[a]):
                continue
            if (all(map(math.isfinite,x.p[a-30:a+2])) and
                    not any(start<a+1 and end>=a-30 for start,end in x.events)):
                yield model.Moment(j,a)


def cutoff(tracks,controls,profiles,rows,trace):
    eligible = set(issue(tracks))
    assert eligible.issuperset(profiles)
    extra = sorted(eligible-set(profiles),key=lambda e:(e.tag,e.a))
    additions = []
    for e in extra:
        src = tracks[e.tag]
        by_day = defaultdict(list)
        for day,group in model.cycles(tracks,controls,e,'trend'):
            by_day[day].append(avg(tracks[m.tag].net(m.a+2) for m in group))
        fit = model.fit(profiles,src.day,())
        if len(by_day)<3 or sum(map(len,by_day.values()))<10 or fit is None:
            print('extra',DAYS[src.day],'unsupported')
            continue
        baseline = avg(avg(values) for values in by_day.values())
        # Restrict the held-out deployment before choosing control minutes.
        subset = controls.copy()
        subset[e.tag] = controls[e.tag][controls[e.tag]<=e.a-54]
        prior = comparisons(tracks,subset,[e],model.FUTURE)[e]
        flag = any(p.residual() is not None for before,g in prior if before for p in g)
        shift = fit[0] if flag else F()
        values = [2*shift*(y-baseline)-shift**2 for y in (-1,1)]
        additions.append(dict(day=src.day,lo=min(values),hi=max(values)))
        print('extra',DAYS[src.day],'apply',int(flag),'bounds',*map(fmt,sorted(values)))
        print('extra',-1,src.day,e.tag,e.a,baseline,fit[0],int(flag),file=trace)
    all_rows = [dict(day=r['day'],lo=r['past'],hi=r['past']) for r in rows]+additions
    low,high = [daily(all_rows,k) for k in ('lo','hi')]
    print('cutoff eligible / new / supported new / total / lower / upper',
          len(eligible),len(extra),len(additions),len(all_rows),fmt(low),fmt(high))
    return low


def run(tracks,trace):
    events,controls = model.roster(tracks)
    assert len(tracks)==41 and len(events)==29
    assert {t.day for t in tracks}==set(range(len(DAYS)))
    print('events / controls / tags / days',len(events),sum(map(len,controls)),len(tracks),len(DAYS))
    for label,outcome in [('future',model.FUTURE),('mirror',model.PAST)]:
        print(label)
        profiles = {e:model.profile(tracks,controls,e,'trend',outcome) for e in events}
        alternatives = comparisons(tracks,controls,events,outcome)
        checks = []
        for drop in [None]+(list(range(len(DAYS))) if label=='future' else []):
            rows = list(estimate(profiles,alternatives,drop))
            for r in rows:
                print(label,-1 if drop is None else drop,*(r[k] for k in
                      ('day','tag','a','pred','offset','obs','pastN','laterN','pastC','laterC')),
                      file=trace)
            n,nd,_,g,c,diff = pair_summary(rows,'past')
            gain = daily(rows,'past')
            if drop is None:
                if label=='future':
                    parent = pair_summary(rows,'bothways')
                    assert (len(rows),parent[:3])==(28,(23,13,9))
                    assert [model.fmt(x) for x in [daily(rows,'base'),daily(rows,'always'),*parent[3:]]]==[
                        '+0.2061370','-0.0011097','+0.0255732','-0.0270019','+0.0525751']
                report(rows)
                if label=='mirror':
                    break
                print('day / n / changed / base / always / bothways / policy / G / C / G-C')
                for day in sorted(set(r['day'] for r in rows)):
                    sub = [r for r in rows if r['day']==day]
                    q = pair_summary(sub,'past')
                    print('day',DAYS[day],len(sub),q[0],*(fmt(daily(sub,k)) for k in
                          ('base','always','bothways','past')),*map(fmt,q[3:]))
                low = cutoff(tracks,controls,profiles,rows,trace)
                main = nd,diff
                print('delete / n / changed / days changed / policy / G-C')
            else:
                print('delete',DAYS[drop],len(rows),n,nd,fmt(gain),fmt(diff))
                checks.append((gain,diff))
        if label=='future':
            valid = [(g,h) for g,h in checks if g is not None and h is not None]
            print('valid',len(valid),'of',len(DAYS),'positive gains / contrasts',
                  sum(g>0 for g,h in valid),sum(h>0 for g,h in valid))
            ok = low>0 and main[1] is not None and main[1]>0 and len(valid)==len(DAYS) and all(
                min(g,h)>0 for g,h in valid)
            print('decision','unresolved' if main[0]<8 else 'pass' if ok else 'retire')


if __name__=='__main__':
    with open(sys.argv[2],'w') as stream:
        run(list(load(sys.argv[1])),stream)

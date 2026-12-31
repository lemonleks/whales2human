"""Refit by year and compare two readers at the level of every prediction."""
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import verify as v
import score as s
assert Path(v.__file__).resolve().parent==Path(__file__).resolve().parents[1]


def year(day):
    return int('20'+s.DAYS[day][:2])


def fixed_fit(profiles,alts,drop=None):
    rows = {}
    days = set(range(len(s.DAYS)))
    for hold in sorted({p.date for p in profiles.values()}-{drop}):
        skip = tuple(d for d in sorted(days-{hold}) if d==drop or year(d)>=year(hold))
        fit = s.model.fit(profiles,hold,skip)
        nk = len({p.date for p in profiles.values()
                  if p.date not in skip and p.date!=hold and
                  p.residual((hold,)+skip) is not None})
        if drop is None:
            print('held',s.DAYS[hold],'earlier training coda days',nk)
        if fit is None:
            assert nk<8
            continue
        w,n = fit
        assert n==nk>=8
        for e,p in profiles.items():
            if p.date!=hold:
                continue
            r = p.residual(skip)
            if r is None:
                continue
            matched = []
            for earlier,group in alts[e]:
                if not earlier:
                    continue
                kept = [q.residual(skip) for q in group if q.residual(skip) is not None]
                if kept:
                    matched.append(s.avg(kept))
            c = None if not matched else 2*w*s.avg(matched)-w*w
            rows[hold,e.tag,e.a] = (p.obs-r,w,p.obs,len(matched),c)
    return rows


def independent(audit,drop=None):
    # Instead of removing terms from a full sum, construct a training archive
    # containing only older years. No contemporary controls enter the fit.
    out = {}
    for y in sorted(set(map(year,range(len(s.DAYS))))):
        older = {i for i in range(len(s.DAYS)) if year(i)<y and i!=drop}
        target = {i for i in range(len(s.DAYS)) if year(i)==y and i!=drop}
        def expected(e):
            days = [val for day,val in audit.profiles(e).items() if day in older]
            if len(days)>=3 and sum(n for n,est in days)>=10:
                return v.mean(est[0] for n,est in days)
        residual = defaultdict(list)
        for e in audit.events:
            if e.day in older:
                p = expected(e)
                if p is not None:
                    residual[e.day].append(e.y[0]-p)
        if len(residual)<8:
            continue
        w = v.mean(v.mean(day) for day in residual.values())
        for e in audit.events:
            if e.day not in target:
                continue
            p = expected(e)
            if p is None:
                continue
            q = []
            for seq in v.matches(e,[m for m in audit.pool[e.group] if m.a<=e.a-54],True):
                gains = []
                for m in seq:
                    b = expected(m)
                    if b is not None:
                        gains.append((m.y[0]-b)**2-(m.y[0]-b-w)**2)
                if gains:
                    q.append(v.mean(gains))
            out[e.day,e.tag,e.a] = (p,w,e.y[0],len(q),v.mean(q) if q else None)
    return out


def describe(rows):
    vals = defaultdict(list)
    contrast = defaultdict(list)
    for (day,tag,a),(p,w,y,n,c) in rows.items():
        b = (y-p)**2
        g = b-(y-p-w)**2 if n else Q()
        vals[day].append((b,g))
        if n:
            contrast[day].append(g-c)
    def meanfield(i):
        return v.mean(v.mean(pair[i] for pair in day) for day in vals.values())
    if not vals:
        return (0,0,0,0,None,None,None,None,None)
    base,gain = map(meanfield,(0,1))
    diff = v.mean(v.mean(day) for day in contrast.values()) if contrast else None
    return (len(rows), len(vals), sum(map(len,contrast.values())), len(contrast),
            base,base-gain,gain,100*gain/base if base else None,diff)


def show(label,rows):
    z = describe(rows)
    print(label,*z[:4],*map(v.fmt,z[4:]))


def main(path):
    tracks = list(s.load(path))
    events,controls = s.model.roster(tracks)
    prof = {e:s.model.profile(tracks,controls,e,'trend',s.model.FUTURE) for e in events}
    alts = s.comparisons(tracks,controls,events,s.model.FUTURE)
    ev,pool,dates = v.raw(path)
    assert [d[2:] for d in dates]==s.DAYS
    check = v.Audit(ev,pool)
    full = {(r['day'],r['tag'],r['a']):(r['pred'],r['offset'],r['obs'],r['pastN'],r['pastC'])
            for r in s.estimate(prof,alts)}
    assert full=={k:(p,w,y,n,c) for k,(p,w,y,n,_,c,_) in check.rows(())}
    new = fixed_fit(prof,alts)
    assert new==independent(check)
    assert new.keys()<=full.keys()
    print('year / eligible / held-day / forward')
    for y in sorted(set(map(year,range(len(s.DAYS))))):
        print(y,sum(year(p.date)==y for p in prof.values()),
              sum(year(k[0])==y for k in full),sum(year(k[0])==y for k in new))
    print('scope / forecasts / days / adjusted / adjusted days / base / policy / saved / % / G-C')
    show('original',full)
    show('original-common',{k:full[k] for k in new})
    show('forward',new)
    print('decision changed',sum(bool(new[k][3])!=bool(full[k][3]) for k in new))
    for label, sample in [('original',full),('original-common',{k:full[k] for k in new}),('forward',new)]:
        grouped = defaultdict(list)
        for (day,tag,a),(p,w,y,n,c) in sample.items():
            if n:
                grouped[day].append(((y-p)**2-(y-p-w)**2,c))
        if grouped:
            g,control = [v.mean(v.mean(row[i] for row in group) for group in grouped.values())
                         for i in (0,1)]
            assert g-control==describe(sample)[-1]
            print('gains',label,'at-coda / at-control',v.fmt(g),v.fmt(control))
    for day in sorted({k[0] for k in new}):
        show(s.DAYS[day],{k:x for k,x in new.items() if k[0]==day})
    total = len(new)
    for i,day in enumerate(s.DAYS):
        fit = fixed_fit(prof,alts,i)
        assert fit==independent(check,i)
        total+=len(fit)
        show('omit-'+day,fit)
    print('prediction matches including deletions',total)
    print('earlier-supported day deficit',max(0,8-describe(new)[3]))


if __name__=='__main__':
    main(sys.argv[1])

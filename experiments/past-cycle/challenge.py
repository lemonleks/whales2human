"""Recheck both challenges using #4475's cached cross-day profiles."""
import csv
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import DAYS, avg, fmt, load, model


def replay(tracks,pairs):
    events,controls = model.roster(tracks)

    @lru_cache(None)
    def profile(e):
        return model.profile(tracks,controls,e,'trend',model.FUTURE)

    @lru_cache(None)
    def earlier(e):
        prior = controls.copy()
        prior[e.tag] = controls[e.tag][controls[e.tag]<=e.a-54]
        return [group for _,group in model.cycles(tracks,prior,e,'trend',same=True)]

    @lru_cache(None)
    def eligible(e):
        return any(profile(m).residual() is not None for group in earlier(e) for m in group)

    profiles = {e:profile(e) for e in events}

    def refit(drop,repeat=False):
        totals,matched = [],[]
        for day in sorted({p.date for p in profiles.values()}-set(drop)):
            fit = model.fit(profiles,day,drop)
            if fit is None:
                continue
            w,_ = fit
            def saving(x):
                return x**2-(x-w)**2
            gains,conditional = [],[]
            for e,p in profiles.items():
                if p.date!=day:
                    continue
                residual = p.residual(drop)
                if residual is None:
                    continue
                alternatives = []
                for group in earlier(e):
                    available = [profile(m).residual(drop) for m in group if not repeat or eligible(m)]
                    kept = [saving(x) for x in available if x is not None]
                    if kept:
                        alternatives.append(avg(kept))
                if alternatives:
                    conditional.append((saving(residual),avg(alternatives)))
                gains.append(saving(residual) if alternatives else 0)
            if gains:
                totals.append((len(gains),avg(gains)))
            if conditional:
                matched.append((len(conditional),*map(avg,zip(*conditional))))
        n,policy = zip(*totals)
        k,g,c = zip(*matched)
        return sum(n),sum(k),len(k),avg(policy),avg(g)-avg(c),avg(g),avg(c)

    with open(pairs) as f:
        rows = list(csv.reader(f,delimiter='\t'))[1:]
    assert len(rows)==528
    for (i,j),row in zip(combinations(range(len(DAYS)),2),rows):
        result = refit((i,j))
        check = [DAYS[i],DAYS[j],*map(str,result[:3]),*map(fmt,result[3:])]
        assert row==check
    print('second two-day calculation matched',len(rows),'refits')
    result = refit((),True)
    print('repeated',*result[:3],*map(fmt,result[3:]))
    assert [*result[:3],*map(fmt,result[3:])]==[
        28,9,9,'+0.009578193','+0.005602329','+0.024797345','+0.019195016']


if __name__=='__main__':
    replay(list(load(sys.argv[1])),sys.argv[2])

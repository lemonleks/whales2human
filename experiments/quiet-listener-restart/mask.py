"""Exhaustively replace the four outcomes, then run the original grid search again."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from selection import select


def challenge(separate, jitter):
    step=240 if separate else 120
    anchors=tuple(range(240,241+3*step,step))
    windows=[(t-120,t+30) for t in anchors] if separate else [(120,630)]
    grid={t: (a,b) for a,b in windows for t in range(a,b+1) if t-a>=120 and b-t>=30}
    slots=tuple(sorted({t+d for t in anchors for d in (-105,15)}))
    law={None:F(1,2),-1:F(1,4),1:F(1,4)} if jitter else {None:F(1,2),0:F(1,2)}

    @lru_cache(None)
    def chosen(times):
        return select(grid,anchors[-1],times)[1]

    def replace(context,assignment,draws):
        new=[t+15+d for t,d in zip(assignment,draws,strict=True) if d is not None]
        return tuple(sorted(context+tuple(new)))

    @lru_cache(None)
    def all_fills(context,assignment):
        same=0
        for fills in product(law,repeat=4):
            same+=chosen(replace(context,assignment,fills))==assignment
        return same

    matched=stable=0
    prob=survive=F(0)
    failures=[0]*4
    for trial in product(law,repeat=len(slots)):
        times=tuple(t+d for t,d in zip(slots,trial,strict=True) if d is not None)
        assignment=chosen(times)
        if assignment is None:
            continue
        weight=F(1)
        for d in trial:
            weight*=law[d]
        matched+=1
        prob+=weight
        context=tuple(x for x in times if all(not (t<x<=t+30) for t in assignment))
        same=all_fills(context,assignment)
        assert same==(len(law)**4 if separate else (len(law)-1)**3*len(law))
        if same==len(law)**4:
            stable+=1
            survive+=weight
        for i,t in enumerate(assignment):
            rest=tuple(x for x in times if not t<x<=t+30)
            failures[i]+=any(chosen(replace(rest,(t,),(d,)))!=assignment for d in law)
    assert prob==F(1,16)
    assert failures==([0]*4 if separate else [0,matched,matched,matched])
    assert survive==(prob if separate else 0)
    print('separated' if separate else 'adjacent','jitter',jitter,
          'histories',len(law)**len(slots),'matched',matched,'contexts',all_fills.cache_info().currsize)
    print('joint fills per context',len(law)**4,'stable histories',stable,
          'conditional stable mass',survive/prob,'one-arm failures',*failures)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for v in (False,True):
        for j in (False,True):
            challenge(v,j)

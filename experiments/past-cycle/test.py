"""Synthetic tests for the incoming clock, censoring and prior controls."""
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify
import score


def matches():
    e = verify.Minute(0,0,180,4,(2,False,0),22,10.,())
    other = [e._replace(cycle=cycle,a=a) for cycle,a in
             [(2,124),(2,125),(2,126),(3,127),(4,95),(5,233),(6,234)]]
    groups = list(verify.matches(e,other,True))
    assert [[m.a for m in g] for g in groups]==[[124,125,126],[234]]
    short = [m._replace(age=1) for m in other]
    assert [g[0].a for g in verify.matches(e._replace(age=1),short,True)]==[124,234]
    assert not list(verify.matches(e,other))
    assert len(list(verify.matches(e,[m._replace(day=1) for m in other])))==5


def cutoff():
    ref = score.model.base
    def track(n,start,gap=None):
        p = np.zeros(n)
        p[:5] = 250
        if gap is not None:
            p[gap] = np.nan
        ship = np.zeros(n,dtype=bool)
        return ref.Track(0,p,p,p,ship,((start,start+.01),),ref.features(p,p,p,ship),None,None)
    target = score.model.Moment(0,80)
    for r in (track(82,81.),track(120,81.99,90),track(120,81.)):
        assert list(score.issue([r]))==[target]
    assert score.model.roster([track(82,81.)])[0]==[]
    assert score.model.roster([track(120,81.)])[0]==[target]
    assert list(score.issue([track(120,81.,81)]))==[]
    assert list(score.issue([track(120,82.)]))==[score.model.Moment(0,81)]
    grid = {i:((250.,)*3 if i<5 else (0.,)*3)+(False,) for i in range(120)}
    def own(x):
        return [r for marked,r in verify.history(0,0,x,[(81.,81.01)]) if marked]
    before = own({i:v for i,v in grid.items() if i<82})[0]
    after = own(grid)[0]
    assert before.a==80 and before[:-1]==after[:-1] and before.y==()
    assert after.y==(Fraction(),Fraction())


def weights():
    rows = [dict(day=0,value=Fraction(1)),dict(day=1,value=Fraction(0)),
            dict(day=1,value=Fraction(0))]
    assert score.daily(rows,'value')==Fraction(1,2)


if __name__=='__main__':
    matches()
    cutoff()
    weights()
    print('54-minute edges, cycle ties, cutoff, lost follow-up and day weights passed')

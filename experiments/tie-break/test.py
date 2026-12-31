"""Constructed choices. No archive access, real measurements or tuned cutoffs."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import Index, PAIR, excess, find, outside, project, pulse
from score import choices, percent, tally


def train(before, residual=0):
    return (140000-before,140000+residual,148000,156000,164000,172000)


def marks(values):
    t = np.array(values,dtype=int)
    u = np.tile([1.,0.,0.],(len(t),1))
    return pulse.Marks(t,u,u)


def example(es, ed, ts=8000, td=9000):
    m = marks(train(8000))
    a = train(ts,es)
    d = train(td,ed)
    s = a[1:]
    f = (140000,148000,164000,172000)
    row = (1,"T01A","T01B")+s+f+(156000,156000,156000,1,0)
    data = {"T01A":m,"T01B":marks(a),"F001":marks(d)}
    bank = Index(["F001"],{"F001":[d[1:]]})
    matched, = list(find(row,"ocean",bank,data,None))
    record = dict(zip(PAIR.split(),matched,strict=True))
    link = dict(zip("PAMBNpabn",s+f))
    link["t"] = "T01A"
    return choices(link,record)


def main():
    # Tolerance is inclusive. A tie is settled by just one passing outside interval.
    assert example(22,23,9000,8000)["scores"][:4]==(1,-1,1,1)
    assert example(23,22)["scores"][:4]==(-1,1,-1,-1)
    assert example(23,23)["scores"][:4]==(0,1,1,0)
    assert example(0,0,8096,8097)["scores"][:4]==(0,1,1,0)
    assert example(0,0,8100,8000)["scores"][2]==-1
    assert example(0,0,8096,8000)["scores"][2]==0
    assert example(96,96,9000,9000)["scores"][2]==0
    assert example(0,0,8000,40000) is None
    assert tally([]).shape==(6,3)
    f = (140000,148000,164000,172000)
    assert outside(marks([101600,137600,*f,210400]),f)==(2400,38400)
    assert outside(marks([101599,*f,210401]),f)==(0,0)
    assert project((0,10,11,12,17),(0,10,11,17))==10
    assert project((0,10,11,12,17),(0,10,13,17))==12
    # A candidate inside both 96-sample windows must be unique.
    seq = train(8000)[1:]
    idx = Index(["F001"],{"F001":[seq]})
    assert not list(idx.rivals("T01A",marks([140000,140096,148000,164000,172000]),f))
    xyz = np.zeros((3,240))
    assert abs(excess(xyz,xyz,tuple(x+16000 for x in seq),f,156000)-1468)<1e-8
    grid = np.zeros((2,2,5),int)
    grid[0,1,:] = (2,1,2,-1,0)
    wt = np.array([[1,1],[2,0]])
    assert percent(grid,wt,wt).tolist()==[[50.,50.,-50.]]
    print("Ties, abstentions, thresholds, rounding, geometry and missing draws OK.")


if __name__=="__main__":
    main()

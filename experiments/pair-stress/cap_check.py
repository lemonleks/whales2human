"""T-5051. Separate checks of the nominal obstruction and of the 5 m proxy."""
from fractions import Fraction as F
from itertools import combinations
from math import isqrt, lcm
from pathlib import Path
import runpy
import sys

from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get


def future(triple, clock):
    """Independently sum the two affine endpoint bounds of T-3495 in SI."""
    b,q = clock[1]
    delta = (1+q)/2000
    gaps = [(b+q*y-x)/1000 for _,x,y in triple]
    U,V = [F(626,100)*F(1500,1495) + 1500*h + 5*abs(h) + F(5,1000)
           for h in (gaps[0]+delta,gaps[2]+delta)]
    L = 1495*(abs(gaps[1])-delta)-F(5,1000)
    s,t = [(y[1]-x[1])/1000 for x,y in zip(triple,triple[1:])]
    assert min(L,s,t)>0
    u,p,c = map(F,('0.687656','7.932556','0.576796'))
    T = s+t
    def major(a,d,side):
        square = a*a+d*d+2*a*d*c
        r = F(isqrt(int(square*10**20))+1,10**10)
        return (r+(a+side*d)**2/r)/2
    def endpoint(side):
        h = t/256
        values = [major(-p*s*(t-i*h),u*(s+i*h),side) for i in range(257)]
        integral = h*(sum(values)-(values[0]+values[-1])/2)
        return ((U+2*s*s)*major(p*t,-u,side)+V*major(p*s,T+u,side)+4*integral)/T+2*u*u-p*L
    return max(map(endpoint,(-1,1)))


def chord(pairs, vectors):
    """Project the central vector on the allowed line segment in integer units."""
    units = 10**18
    width = F(1,1000)+F(5,1495)-F(5,1505)
    times = [pair[0][0]/1000 for pair in pairs]
    den = lcm(width.denominator, *(t.denominator for t in times))
    T = [int(den*t) for t in times]
    w = int(den*width)
    scores = []
    for i,j,k in combinations(range(len(T)),3):
        a,b,c = [vectors[n] for n in (i,j,k)]
        p,q = T[j]-T[i], T[k]-T[j]
        assert min(p,q)>w
        v = [z-x for x,z in zip(a,c)]
        r = [(y-x)*(p+q) for y,x in zip(b,a)]
        d = sum(x*x for x in v)
        u = min((p+w)*d,max((p-w)*d,sum(x*y for x,y in zip(r,v))))
        if not d:
            d = 1
        r2 = sum((x*d-y*u)**2 for x,y in zip(r,v))
        gap = max(0,isqrt(r2)//(d*(p+q))-2)
        score = gap*den**2-2*units*(p+w)*(q+w)
        scores.append((score,i,j,k))
    v,i,j,k = max(scores)
    return (v//1, 2*units*den**2, (i+1,j+1,k+1), sum(s>0 and k-i==2 for s,i,j,k in scores))


def run(root):
    audit = runpy.run_path(str(root/'experiments/axis-tolerance/axis_audit.py'))
    sample = audit['sample']
    base, _ = sample.selected(root)
    raw = loadmat(root/'sw15_090aprh10.mat',variable_names=['head','pitch'],squeeze_me=True)
    for name,m,pool,focal in get(root):
        if name=='first':
            continue
        if name=='original':
            old = m
        trip = []
        for _,x,y in old[138:141]:
            item, = [row for row in m if abs(row[1]-x)<=1 and abs(row[2]-y)<=1]
            trip.append(item)
        assert [r[0][0] in focal for r in trip]==[True,False,True]
        top = future(trip,sample.CLOCK)
        assert top < 4
        print(name,'future upper m',f'{float(top):.12f}')
        if name in ('sum','s01'):
            assert all(a not in focal for (a,i,b,j),x,y in m[13:22])
            assert 2164 not in focal
            _,x,y = m[13]
            b,q = sample.CLOCK[1]
            gap = b+q*y-x
            assert gap>0
            print('rank 13 converted ms',f'{float(gap):.9f}')
            for width,late in ((F(1,2),0),(F(1),0),(F(1,2),F(3,20))):
                lo = b+q*(y-width)-late-(x+width)
                assert 1500*lo > 20000+5*lo
                print('minimum over mark errors ms',f'{float(lo):.9f}',
                      'excess at cap mm',f'{float(1495*lo-20000):.6f}')
        pairs = sorted(((x,a,i),(y,b,j)) for (a,i,b,j),x,y in m if a in focal)
        ref = audit['directions'](raw,pairs,0)
        v,d,indices,hits = chord(pairs,ref)
        assert v>0 and 2*v<d
        print('vertical sign ±, credited',len(pairs),'exact proxy adjacent failures',hits,
              'needed m >=',v*10**9//d/1e9,'ranks',indices)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))

"""Post hoc, exact interpolation conditional on the external mark pairs."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import D, MAIN, PINS, boats, hashlib, np, scale, seconds, tags

# r in ppm. With original seconds in units 10^-18, affine bounds
# on d in 10^-24 seconds have integer coefficients even before solving.
N = 10**18
U = N*10**6


def units(t):
    x = F(t)*N
    assert x.denominator == 1
    return int(x)


def data(book,table,external):
    for p,digest in zip((book,table,external),PINS):
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("different release "+p.name)
    with redirect_stdout(StringIO()):
        b = boats(book)[MAIN]
        t,nom,_ = tags(table,external)
    t0 = nom["C"][MAIN]+seconds(MAIN)-10800-seconds("101400")
    with external.open() as f:
        times = sorted(D(row.split()[1])-t0 for row in f if '"sw15_090c"' in row)
    raw = [v for v in times if -120<=v<=120]
    x = [v for v in raw if not -20<=v<=30]
    z = [v for v in raw if -20<=v<=30]
    assert [round(v*1000) for v in x] == list(t["C"])
    assert all(b-a>D(".04") for a,b in zip(z,z[1:]))
    assert len(z)==110 and len(x)==193
    y = scale(b,-200)-97170
    mask = abs(t["C"][:,None]-y) <= 10
    assert mask.sum()==79 and max(mask.sum(axis=1))==1 and max(mask.sum(axis=0))==1
    pairs = [(int(i),int(j)) for i,j in zip(*np.where(mask))]
    return list(map(units,x)),list(map(units,z)),list(map(units,b)),pairs


def strip(t,b,tol):
    center=(b-t)*10**6
    return (b,center-tol),(b,center+tol)


def domain(lower,upper,start=F(-4000),end=F(4000)):
    # Every lower bound on d has to be below every upper bound.
    for a,b in lower:
        for c,d in upper:
            if a==c:
                if b>d:
                    return None
            elif a>c:
                end=min(end,F(d-b,a-c))
            else:
                start=max(start,F(d-b,a-c))
            if start>end:
                return None
    return start,end


def at(line,r):
    return line[0]*r.numerator + line[1]*r.denominator


def possible(lower,upper,x,boat,interval):
    # Reject far strips on a bounding box. Then test exact feasibility.
    low=min(F(at(l,r),r.denominator) for l in lower[1:] for r in interval)
    high=max(F(at(l,r),r.denominator) for l in upper[1:] for r in interval)
    for i,t in enumerate(x):
        for j,b in enumerate(boat):
            a,c=strip(t,b,U//100)
            if (at(c,interval[1]) < low*interval[1].denominator or
                    at(a,interval[0]) > high*interval[0].denominator):
                continue
            if domain(lower,[c],*interval) and domain([a],upper,*interval):
                feasible=domain([a],upper,*interval)
                if domain(lower,[c],*feasible):
                    yield i,j,a,c


def events(lines,start,end):
    # Segment ordering changes only at an intersection. Include the
    # intersections themselves because all matching strips are closed.
    cuts={start,end}
    for (a,b),(c,d) in combinations(lines,2):
        if a!=c:
            r=F(d-b,a-c)
            if start < r < end:
                cuts.add(r)
    prev=None
    for r in sorted(cuts):
        if prev is not None:
            yield (r+prev)/2
        yield r
        prev=r


def counts(lower,upper,candidates,r):
    lo=max(at(l,r) for l in lower)
    hi=min(at(l,r) for l in upper)
    assert lo<=hi
    starts,ends=defaultdict(list),defaultdict(list)
    for i,j,a,c in candidates:
        low,high=max(lo,at(a,r)),min(hi,at(c,r))
        if low<=high:
            starts[low].append(i)
            ends[high].append(i)
    prev=None
    active=Counter()
    for v in sorted({lo,hi}|set(starts)|set(ends)):
        if prev is not None:
            yield len(active), F(prev+v,2*r.denominator)
        active.update(starts[v])
        yield len(active),F(v,r.denominator)
        for i in ends[v]:
            active[i]-=1
            if active[i]==0:
                del active[i]
        prev=v
    assert not active


def evaluate(x,z,boat,pairs,tol):
    lower,upper=[(0,0)],[(0,boat[-1]*10**6)]
    for i,j in pairs:
        lo,hi=strip(x[i],boat[j],tol*U//1000)
        lower.append(lo)
        upper.append(hi)
    interval=domain(lower,upper)
    if interval is None:
        print("outer ms",tol,"no common region")
        return
    cand=list(possible(lower,upper,z,boat,interval))
    lines=lower+upper+[l for _,_,a,c in cand for l in (a,c)]
    achieved=set()
    best,worst=None,None
    dmin,dmax=None,None
    for r in events(lines,*interval):
        low=F(max(at(l,r) for l in lower),r.denominator)
        high=F(min(at(l,r) for l in upper),r.denominator)
        dmin=low if dmin is None else min(low,dmin)
        dmax=high if dmax is None else max(high,dmax)
        for n,d in counts(lower,upper,cand,r):
            achieved.add(n)
            if best is None or n>best[0]:
                best=n,r,d
            if worst is None or n<worst[0]:
                worst=n,r,d
    print("outer ms",tol,"r ppm",*(f"{float(u):.8f}" for u in interval),
          "d ms",*(f"{float(u*1000/U):.8f}" for u in [dmin,dmax]),
          "candidate edges",len(cand))
    print("distinct counts",len(achieved),"all integers",achieved==set(range(min(achieved),max(achieved)+1)))
    print("extrema",worst[0],best[0],"of",len(z))
    # Simple interior witnesses chosen after the exact enumeration.
    for label,(n,r,d) in [("fewest",(worst[0],F(-150),F("97.174")*U)),
                          ("most",(best[0],F(-290),F("97.171")*U))]:
        assert all(abs(boat[j]*(1000000+r)-x[i]*1000000-d)<=tol*U//1000 for i,j in pairs)
        actual=sum(any(abs(b*(1000000+r)-v*1000000-d)<=U//100 for b in boat) for v in z)
        assert actual==n
        print(label,n,"of",len(z),"witness r ppm",r,"d s",d/U)
    return worst[0],best[0]


if __name__=="__main__":
    inputs=data(*map(Path,sys.argv[1:]))
    for tol in [10,11]:
        evaluate(*inputs,tol)

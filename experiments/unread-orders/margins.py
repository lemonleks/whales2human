"""T-5044 follow-up. Constructed cells only, exact rational risks."""
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError("Run without -O")


def delta(p,m,x):
    return Q(14+x,40+p)-Q(8+m-x,60-p)


def direct(h, pooled):
    scores = {}
    for p,r in product(range(10-h,11+h), repeat=2):
        if pooled and p+r != 20:
            continue
        a = (max(0,p-18), min(p,2))
        b = (max(0,r-2), min(r,18))
        # Each stratum contribution has positive slope in its plus dives.
        for x,y in zip(a,b):
            value = (delta(p,2,x)+delta(r,18,y))/2
            scores[value] = (p,x,r,y)
    return [(v, scores[v]) for v in (min(scores),max(scores))]


def compositions(m):
    # Split the two response totals separately instead of choosing order totals.
    rows = []
    for yes,no in product(range(m+1),range(21-m)):
        t = 40 + yes + no
        u = 100 - t
        num = (14+yes)*u - (8+m-yes)*t
        rows.append((yes+no, Q(num,t*u)))
    return rows


for pooled in [False, True]:
    print("known pooled + count", pooled)
    first = [None]*3
    for h in range(11):
        (lo,x),(hi,y) = direct(h,pooled)
        vals = [(a+b)/2 for (p,a),(r,b) in product(compositions(2),compositions(18))
                if max(abs(p-10),abs(r-10))<=h and (not pooled or p+r==20)]
        assert (lo,hi) == (min(vals),max(vals))
        # Post-hoc cross-check of the envelope on this finite grid.
        t = min(h, 8)
        assert 100*lo == Q(20000-4200*t,2500-t*t)
        assert 100*hi == Q(40000+4200*t,2500-t*t)
        assert 0 not in vals
        for i,yes in enumerate((lo<=Q(5,100),lo<=0,lo<0)):
            if yes and first[i] is None:
                first[i] = h
        print("h", h, "min/max pp", lo*100, hi*100, "witnesses", x, y)
    print("first h for <=5, <=0, <0 points", first)

"""Alternative count by prefix sums and a second graph construction."""
from bisect import bisect_right
from fractions import Fraction as F


def ranks(points,grid,scales):
    # Recompute scales on the eligible grid. Compare distances as exact fractions.
    fields = {}
    for i,rows in points.items():
        ends = [t+30 for t,_,_ in rows]
        signed = [0]
        for t,y,v in rows:
            signed.append(signed[-1]+(v>=3)-(v<=-3))
        for m in grid+[0]:
            lo,mid,hi = [bisect_right(ends,m-dt) for dt in (900,360,0)]
            fields[i,m] = (F(signed[hi]-signed[lo],3+hi-lo),F(hi-mid))
    if scales is None:
        scales = []
        for col in (0,1):
            values = [fields[i,m][col] for i in points for m in grid]
            avg = sum(values)/len(values)
            scales.append(sum(x*x for x in values)/len(values)-avg*avg)
    orders = {}
    for i in points:
        choices = []
        for m in grid:
            distance = sum((b-a)**2/v for a,b,v in zip(fields[i,0],fields[i,m],scales) if v)
            choices.append((distance,m))
        orders[i] = [m for d,m in sorted(choices)]
    return orders,scales


def cross(points,keep,m,reverse):
    # Shift by the outcome's origin and inspect centres directly.
    times = [(t-(m if reverse else 0),k) for t,k in zip(points,keep)]
    h = -m if reverse else m
    allowed = [t for t in range(361,1081) if 0<=h-t-30<900]
    common = [k for t,k in times if t in allowed]
    return bool(allowed),len(common),sum(common)


def compare(b,depths,points,grid,scales,paired):
    order,var = ranks(points,grid,scales)
    result = {}
    for i,p in points.items():
        ms = order[i][:3]
        if paired:
            ms = [next(m for m in order[i] if m*sign>0) for sign in (-1,1)]
        mask = [b.steep(x,depths[i]) for x in p]
        valid = [x for x,k in zip(p,mask) if k]
        ref = b.window(valid,360)
        for m in ms:
            other = b.window(valid,m+360)
            k = min(ref.n,other.n)
            reuse = tuple(cross([r[0] for r in p],mask,m,reverse) for reverse in (False,True))
            result[i,m] = ref.q[k]-other.q[k],k,reuse
    return result,var

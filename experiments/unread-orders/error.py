"""T-5044. One possible wrong reference order across both contexts."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit

if not __debug__:
    raise RuntimeError("Enable assertions")


def neighborhood(k,a,j,b):
    yield a,b
    if a>0:
        yield a-1,b
    if a<k:
        yield a+1,b
    if b>0:
        yield a,b-1
    if b<j:
        yield a,b+1


def box(p,k):
    return max(0,p+k-20),min(p,k)


def distance(a,p,k):
    lo,hi=box(p,k)
    return max(0,lo-a,a-hi)


@lru_cache(None)
def clear(k,a,j,b,pooled):
    # All plausible original reports must pass. Count only those with a
    # nonempty joint completion. Refuse an inconsistent observation.
    options=[(x,y) for x,y in neighborhood(k,a,j,b)
             if not pooled or (x+y<=20 and k+j-x-y<=20)]
    return bool(options) and all(audit.decide(k,x,j,y,pooled) for x,y in options)


def robust(k,a,j,b,pooled):
    yes=all(clear(k,x,j,y,pooled) for x,y in neighborhood(k,a,j,b))
    # Independent calculation. True draws come from the balanced census.
    safe=all(distance(a,p,k)+distance(b,r,j)>2 for p,r in audit.bad
             if not pooled or p+r==20)
    assert yes==safe
    return yes


def chance(k,j,pooled):
    draws=product(audit.weights(10,k).items(),audit.weights(10,j).items())
    n=sum(m*t for (a,m),(b,t) in draws if robust(k,a,j,b,pooled))
    return Q(n,comb(20,k)*comb(20,j))


def witness(k,j,pooled):
    for p,r in sorted(audit.bad):
        if pooled and p+r!=20:
            continue
        xs,xe=box(p,k)
        ys,ye=box(r,j)
        for a,b in product(range(xs,xe+1),range(ys,ye+1)):
            for x,y in neighborhood(k,a,j,b):
                if audit.decide(k,x,j,y,pooled):
                    assert not clear(k,x,j,y,pooled)
                    return (p,r),audit.minimum[p,r],(a,b),(x,y)


for pooled in [True,False]:
    print('pooled',pooled)
    scores={t:chance(*t,pooled) for t in audit.pairs}
    for rule in ['best','balanced','L first','H first']:
        for m in range(41):
            options=audit.choices(m,rule)
            rate=max(scores[t] for t in options)
            winners=[t for t in options if scores[t]==rate]
            if rate>=Q(19,20):
                print(rule,'first 95%',m,'previous',prev,'at target',rate,winners)
                break
            prev=rate
        else:
            print(rule,'unattainable, full inspection',scores[20,20])
    for k,j in ([(19,0),(0,19)] if pooled else [(11,20)]):
        print('naive failure',k,j,'truth, contrast, inspected +, reported +',
              witness(k,j,pooled))

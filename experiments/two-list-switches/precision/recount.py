"""Recompute the primary T-4005 bounds with integer hidden-state matrices."""
from fractions import Fraction as F
from itertools import product
from math import ceil

DEPTH = 8
M = 10**20


def mul(a,b):
    p,q,r,s = a
    t,u,v,w = b
    return p*t+q*v, p*u+q*w, r*t+s*v, r*u+s*w


def law(flip, high):
    # Use the probability of switching on the recorded list and
    # the larger probability in the first column as inputs.
    low = F(3,4)-high
    em = (low, F(1,4), high)
    den = max(v.denominator for v in em)*4
    assert all((v*den).denominator == 1 for v in em)
    entries = [int(x*den) for x in em]
    b, a = flip.numerator, flip.denominator-flip.numerator
    tr = a,b,b,a
    obs = [mul((u,0,0,v),tr) for u,v in zip(entries,reversed(entries))]
    step = (a+b)*den

    def prediction(i,j):
        # The Bernoulli argument is conditional on a nonshared mark.
        return (high-low)/(high+low)*F(i-j,i+j)

    def before_next(mat):
        p,q,r,s = mat
        return prediction(p+r,q+s)

    data = {}
    # A,B,C index emitted marks, including a zero-contrast shared mark.
    for n in range(DEPTH+1):
        total = 0
        for word in product(range(3),repeat=n):
            mat = (1,0,0,1)
            for letter in word:
                mat = mul(mat,obs[letter])
            total += sum(mat)
            contrast = before_next(mat)
            lo = hi = contrast
            if n == DEPTH:
                # Unknown distribution before the transition into this
                # suffix. Row extremes span every possible earlier history.
                p,q,r,s = mul(tr,mat)
                lo,hi = sorted((prediction(p,q),prediction(r,s)))
                assert lo <= contrast <= hi
                for first in obs:
                    assert lo <= before_next(mul(first,mat)) <= hi
            data[word] = F(sum(mat),2*step**n),lo,hi
        assert total == 2*step**n
    return data


def score(a,b):
    assert a.keys() == b.keys()
    same = all(a[x][0] == b[x][0] for x in product(range(3),repeat=2))
    totals = [0,0]
    for word,(p,lo,hi) in a.items():
        q,u,v = b[word]
        top = max(x*x for x in (lo,hi,u,v))
        width2 = max((x-y)**2 for x in (lo,hi) for y in (u,v))
        value = 3*width2/(8*(1-top))
        count = (50000-DEPTH) if len(word)==DEPTH else 1
        for i,probability in enumerate((p,q)):
            totals[i] += ceil(M*count*probability*value)
    return same, tuple(ceil(F(t,10**10)) for t in totals)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O to keep the checks.")
    for high,other in [(F(1,2),F(13,28)), (F(7,16),F(47,112))]:
        base = law(F(3,5),high)
        for j,(flip,emission) in enumerate([(F(87,125),other), (F(7,10),high)]):
            same,units = score(base,law(flip,emission))
            assert same == (j == 0)
            print("Synthetic high", high, "same pair probabilities",same,
                  "KL ceilings in 1e-10 nats",*units)

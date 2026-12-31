"""Exact false reply risk across positive unordered splits of 80 into 8."""
from math import comb
from fractions import Fraction


def cutoff(n):
    return next(k for k in range(n+1)
                if 20*sum(comb(n,j) for j in range(k,n+1)) <= 2**n)


def profiles(n, count, low=1):
    if count == 1:
        if n >= low:
            yield (n,)
        return
    for first in range(low, n//count+1):
        for rest in profiles(n-first, count-1, first):
            yield (first,)+rest


def count_profiles():
    # Subtract one from each part, conjugate, then count sums of parts 1..8.
    ways = [1]+[0]*72
    for size in range(1,9):
        for j in range(size,73):
            ways[j] += ways[j-size]
    return ways[-1]


THRESHOLD = cutoff(80)
DEN = 5**8 * 4**80
# If c exchanges are flagged, only 80-c trials can vote for a reply.
TAIL = [4**c*sum(comb(80-c,j)*3**j for j in range(THRESHOLD,81-c))
        for c in range(81)]


def enumerate_scores(n, blocks, low, prefix, terms):
    for size in range(low,n//blocks+1) if blocks > 1 else [n]:
        # Each covered period contributes a weight of 4, every outage 1.
        # Paths with over 32 flagged exchanges cannot pass.
        states = terms + [(c+size,weight*4) for c,weight in terms if c+size<=80-THRESHOLD]
        if blocks == 1:
            yield prefix+(size,), sum(TAIL[c]*weight for c,weight in states)
        else:
            yield from enumerate_scores(n-size,blocks-1,size,prefix+(size,),states)


def convolve(sizes):
    mass = [1]
    for n in sizes:
        # Count wins directly, without conditioning on total outage length.
        part = [comb(n,j)*3**j for j in range(n+1)]
        part[0] += 4*4**n
        new = [0]*(len(mass)+n)
        for i,x in enumerate(mass):
            for j,y in enumerate(part):
                new[i+j] += x*y
        mass = new
    assert sum(mass) == DEN
    return Fraction(sum(mass[48:]),sum(mass))


def main():
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    assert THRESHOLD == 48
    bad = total = 0
    best = {}
    equal = None
    for sizes,score in enumerate_scores(80,8,1,(),[(0,1)]):
        total += 1
        bad += 20*score > DEN
        if sizes == (10,)*8:
            equal = score, sizes
        cap = sizes[-1]
        if cap not in best or score > best[cap][0]:
            best[cap] = score, sizes
    assert total == count_profiles()
    assert equal and abs(float(Fraction(equal[0],DEN))-.000343764470756)<1e-14
    print('profiles',total,'above 5%',bad)
    first = min((m for m,(v,_) in best.items() if 20*v>DEN), default=None)
    print('minimum largest period permitting a violation',first)

    def report(name, item):
        score,sizes = item
        rate = Fraction(score,DEN)
        assert rate == convolve(sizes)
        print(name, sizes, f'{float(rate)*100:.9f}%')

    def maximum(limit):
        return min((v for k,v in best.items() if k<=limit),key=lambda p:(-p[0],p[1]))

    report('equal',equal)
    if first is not None:
        report('worst below boundary',maximum(first-1))
        report('boundary witness',maximum(first))
    report('worst overall',maximum(73))
    critical = cutoff(8)
    prob = Fraction(sum(comb(8,k) for k in range(critical,9)),256)
    print('period votes required',critical,'fair upper bound',prob,f'{100*float(prob):.6f}%')
    print('partition count and witness convolutions verified')


if __name__ == '__main__':
    main()

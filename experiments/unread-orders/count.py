"""T-5044. Exact bounds on a constructed census. Python 3.11+, no inputs."""
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError("Run without -O")


def cells(n):
    """Dives in + and - among ten unread of each, given n dives."""
    return [(u, n-u) for u in range(max(0, n-10), min(n, 10)+1)]


def feasible(k, b):
    """All full differences in percentage points, each with a witness."""
    out = {}
    for n in range(max(0, 2-k), min(20, 2+k)+1):
        for (u, v), (w, z) in product(cells(n), cells(20-n)):
            # One exchange alters the difference in counts by -2, 0 or 2.
            # Up to eight same-direction swaps fit even in one stratum.
            for change in range(-b, b+1):
                plus = 28 + u + w + change
                minus = 16 + v + z - change
                assert plus + minus == 64
                out.setdefault(plus-minus, (u, v, w, z, change))
    return out


def allocate():
    """Assign one outcome to each of the 20 unread slots per stratum."""
    outcomes = {(0, 0)}
    for slot in range(20):
        outcomes |= {(n+1, diff+(1 if slot < 10 else -1)) for n, diff in outcomes}
    return outcomes


def swaps():
    """Second construction: choose which readable dive labels to exchange."""
    # j disjoint swaps in a stratum. Remove i and add h divers from plus.
    one = {}
    for j in range(9):
        one[j] = {6 + 2*(h-i) for i in range(15) for h in range(9)
                  if 0 <= j-i <= 26 and 0 <= j-h <= 32}
    return [{x+y for i in range(b+1) for j in range(b+1-i)
             for x in one[i] for y in one[j]} for b in range(9)]


def grid():
    dp, exchange = allocate(), swaps()
    results = {}
    for k in range(19):
        unseen = {x+y for n, x in dp for m, y in dp if n+m == 20 and abs(n-2) <= k}
        for b in range(9):
            counts = feasible(k, b)
            assert set(counts) == {s+t for s in unseen for t in exchange[b]}
            results[k, b] = min(counts)
            if (k, b) in [(0, 0), (18, 0)]:
                print("k,b", k, b, "attainable (pp)", sorted(counts))
                for end in [min(counts), max(counts)]:
                    print(" endpoint", end, "unread dives L+,L-,H+,H-",
                          *counts[end][:4])
    print("verified error budgets", len(results))
    for label, fn in (("at most 5", lambda x:x <= 5), ("zero", lambda x:x == 0),
                      ("negative", lambda x:x < 0)):
        good = [(k,b) for k,b in results if any(map(fn, feasible(k, b)))]
        print(label, "first k / b / k+b", min(k for k,b in good if not b),
              min(b for k,b in good if not k), min(k+b for k,b in good))
    return results


def limits(n, e, use_grid):
    """Risk difference in one stratum, in percentage points."""
    lo, hi = [], []
    for u,v in cells(n):
        p, q = 2*(14+u), 2*(8+v)
        if use_grid:
            # Unknown P(dive under + | -), P(dive under - | +) in whole points.
            # Every corner is on this grid, as p, q and e are integers.
            values = [Q(p + x - y - q, 2) for x in range(101) if abs(x-p)<=e
                      for y in range(101) if abs(y-q)<=e]
            lo.append(min(values))
            hi.append(max(values))
        else:
            lo.append(Q(p + max(0,p-e) - min(100,q+e) - q, 2))
            hi.append(Q(p + min(100,p+e) - max(0,q-e) - q, 2))
    return min(lo), max(hi)


def causal():
    first = {}
    for e in range(101):
        strata = []
        for n in [2,18]:
            pair = limits(n,e,False)
            assert pair == limits(n,e,True)
            strata.append(pair)
        a,b = [sum(x)/2 for x in zip(*strata)]
        if e in (0, 3, 8, 9, 100):
            print("risk allowance",e,"causal limits (pp)",a,b)
        if a <= 5:
            first.setdefault("at most 5", e)
        if a <= 0 <= b:
            first.setdefault("zero", e)
        if a < 0:
            first.setdefault("negative", e)
    print("first allowance (pp)", first)


if __name__ == "__main__":
    print("readable contrast (pp)", 100*(Q(14,40)-Q(8,40)))
    grid()
    causal()

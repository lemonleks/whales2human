"""T-5044. Exact subset probabilities for a synthetic, outcome-blind label audit."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb

if not __debug__:
    raise RuntimeError("Enable assertions")

N = 20
pairs = list(product(range(N+1), repeat=2))


def worst(p, m):
    # A + dive increases the contrast at both denominators for any given p.
    x = max(0, p+m-N)
    return Q(14+x,40+p)-Q(8+m-x,60-p)


minimum = {(p,r): (worst(p,2)+worst(r,18))/2 for p,r in pairs}


def cells(m):
    # Independently allocate + labels among divers and nondivers.
    for i,j in product(range(m+1),range(21-m)):
        t = 40+i+j
        yield i+j, Q((14+i)*(100-t)-(8+m-i)*t, t*(100-t))


bad = set()
for (p,u),(r,v) in product(cells(2), cells(18)):
    value = (u+v)/2
    assert value >= minimum[p,r]
    if value <= Q(1,20):
        bad.add((p,r))
assert bad == {pr for pr in pairs if minimum[pr] <= Q(1,20)}


@lru_cache(None)
def decide(k,a,j,b,pooled):
    # k,j = counts examined. a,b = numbers +. Intersect both intervals.
    if pooled:
        lo,hi=max(a,j-b),min(a+N-k,N-b)
        allowed = [(p,N-p) for p in range(lo,hi+1)]
    else:
        allowed = list(product(range(a,a+N-k+1),range(b,b+N-j+1)))
    ok = bool(allowed) and min(minimum[t] for t in allowed)>Q(1,20)
    # Independent check: could this report have arisen from a bad table?
    possible = [(p,r) for p,r in (pooled_pairs if pooled else pairs)
                if p>=a and N-p>=k-a and r>=b and N-r>=j-b]
    assert set(allowed)==set(possible)
    assert ok == (bool(possible) and bad.isdisjoint(possible))
    return ok


pooled_pairs = [(p,N-p) for p in range(N+1)]


def erasures(k,a,j,b):
    if a:
        yield (k-1,a-1,j,b)
    if k>a:
        yield (k-1,a,j,b)
    if b:
        yield (k,a,j-1,b-1)
    if j>b:
        yield (k,a,j-1,b)


@lru_cache(None)
def multiplicities(p):
    # Expand choose-or-skip choices one individual at a time.
    dp={(0,0):1}
    for i in range(N):
        for (k,a),count in list(dp.items()):
            key=k+1,a+int(i<p)
            dp[key]=dp.get(key,0)+count
    for (k,a),num in dp.items():
        assert num==comb(p,a)*comb(N-p,k-a)
    return dp


@lru_cache(None)
def weights(p,k):
    out={a:w for (n,a),w in multiplicities(p).items() if n==k}
    assert sum(out.values())==comb(N,k)
    return out


def probability(k,j,p,scenario):
    num=0
    for (a,wa),(b,wb) in product(weights(p,k).items(),weights(N-p,j).items()):
        yes=decide(k,a,j,b,scenario!='no pool')
        if scenario=='erase':
            yes=yes and all(decide(*z,True) for z in erasures(k,a,j,b))
        num+=int(yes)*wa*wb
    return Q(num,comb(N,k)*comb(N,j))


def choices(m,rule):
    space=[(k,m-k) for k in range(max(0,m-N),min(m,N)+1)]
    if rule=='balanced':
        return [(k,j) for k,j in space if abs(k-j)<=1]
    if rule=='L first':
        return space[-1:]
    if rule=='H first':
        return space[:1]
    return space


def run(scenario):
    truth=[9,10,11] if scenario=='worst split' else [10]
    scores={(k,j):min(probability(k,j,p,scenario) for p in truth) for k,j in pairs}
    assert scores[0,0]==0 and scores[N,N]==1
    for k,j in pairs:
        if k:
            assert scores[k-1,j]<=scores[k,j]
        if j:
            assert scores[k,j-1]<=scores[k,j]
    print(scenario)
    first={}
    for rule in ['best','balanced','L first','H first']:
        curve=[]
        for m in range(41):
            options=choices(m,rule)
            value=max(scores[t] for t in options)
            winners=[k for k,j in options if scores[k,j]==value]
            curve.append((value,winners))
        if rule=='best':
            print('budget : exact probability : all optimal L counts')
            for m,(v,ks) in enumerate(curve):
                print(m,v,','.join(map(str,ks)))
        h=next((m for m,(v,_) in enumerate(curve) if v>=Q(19,20)),None)
        first[rule]=h
        if h is None:
            print(rule,'unattainable')
        else:
            print(rule,'first 95%',h,'previous',curve[h-1],'at target',curve[h])
    if scenario=='primary':
        print('saves at least four',first['balanced']-first['best']>=4)


if __name__=='__main__':
    for s in ['primary','no pool','worst split','erase']:
        run(s)

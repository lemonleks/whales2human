"""Both check positions required, continuous affine clock, exact integer strips."""
import sys
from bisect import bisect_left, bisect_right
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from pathlib import Path
from hashlib import sha256

sys.path.insert(0,str(Path(__file__).resolve().parent))
from continuous import units, N
from check import PINS, boats, tags

M = 10**6
W = N * M // 200   # +/- 5 ms in units 10^-24 seconds
LIMITS = (0, 200, 4000)


def fit(t,y):
    assert t[12] == 0 and min(b-a for a,b in zip(t,t[1:]))*M > 2*W
    assert all(a<b for a,b in zip(y,y[1:]))
    scores = {r:0 for r in LIMITS}
    pairs = {r:0 for r in LIMITS}
    winners = {}
    # For a fixed first boat partner j, the relative translation
    # h = M*d - (M+r)*y[j] lies in [-W,W]. Every other possible
    # partner must have an interval touching this box for some rate.
    def edges(i):
        x=t[i]
        span=(max(LIMITS)*abs(x) + 2*W)//(M-max(LIMITS))+1
        for k in range(bisect_left(y,o+x-span),bisect_right(y,o+x+span)):
            a=y[k]-o
            b=(a-x)*M
            if abs(b)<=2*W+max(LIMITS)*abs(a):
                yield i,k,a,b
    for j,o in enumerate(y):
        other=list(edges(14))
        if not other:
            continue
        for _,k,a,b in other:
            assert k>j and a>0
            for r in LIMITS:
                pairs[r]+=abs(b)<=2*W+r*a
        lines=[(12,j,0,0)]+other
        for i in range(len(t)):
            if i not in (12,14):
                lines.extend(edges(i))
        # A selected set of edges defines closed strips. Their bounded
        # intersection has a vertex. Test both rate bounds and all
        # intersections of strip boundaries, including tangencies.
        walls=[(a,b+c) for i,k,a,b in lines for c in (-W,W)]
        corners=set()
        for a,b in walls:
            for r in (-4000,-200,0,200,4000):
                if abs(a*r+b)<=W:
                    corners.add((r,a*r+b,1))
        for (a,b),(c,d) in combinations(walls,2):
            if a==c: continue
            s,p=a-c,d-b
            if s<0: s,p=-s,-p
            q=a*p+b*s
            if abs(p)<=4000*s and abs(q)<=W*s:
                corners.add((p,q,s))
        for p,q,s in sorted(corners):
            if not any(abs(a*p+b*s-q)<=W*s for _,_,a,b in other):
                continue
            matched={i for i,k,a,b in lines if abs(a*p+b*s-q)<=W*s}
            assert {12,14}<=matched
            for r in LIMITS:
                if abs(p)<=r*s and len(matched)>scores[r]:
                    scores[r]=len(matched)
                    winners[r]=(p,q+(M*s+p)*o,s)
    # Verify each witness against every original mark by binary search,
    # without any thinning, relative-coordinate pruning or edge list.
    for r,(p,d,s) in winners.items():
        boat=[(M*s+p)*u-d for u in y]
        hits=[i for i,u in enumerate(t) if
              bisect_right(boat,(M*u+W)*s)>bisect_left(boat,(M*u-W)*s)]
        assert abs(p)<=r*s and len(hits)==scores[r] and {12,14}<=set(hits)
    return [(pairs[r],scores[r]) for r in LIMITS]


def run(*files):
    assert len(files)==3
    for p,pin in zip(files,PINS):
        assert sha256(p.read_bytes()).hexdigest()==pin
    with redirect_stdout(StringIO()):
        data=boats(files[0])
        _,_,rows=tags(*files[1:])
    assert len(data)==12
    scores={}
    print("tag file order pairs/score at 0 200 4000 ppm")
    for tg in ('A','B'):
        t=list(map(units,rows[tg]))
        for file,v in data.items():
            raw=list(map(units,v))
            for sign,y in [('+',raw),('-',[raw[-1]-u for u in raw[::-1]])]:
                s=fit(t,y)
                scores[tg,file,sign]=s
                print(tg,file,sign,*('%d/%d'%p for p in s),flush=True)
    for tg,f,expect in [('A','195623',(21,5)),('B','195623',(20,5)),
                        ('A','165950',(11,3)),('B','165950',(19,4))]:
        assert scores[tg,f,'+'][0]==expect
    for idx,limit in enumerate(LIMITS):
        for tg in ('A','B'):
            best=max(v[idx][1] for (tag,f,sign),v in scores.items() if tag==tg)
            print('best',limit,tg,best)
        passed=[]
        for file in data:
            def ok(tg):
                value=scores[tg,file,'+'][idx][1]
                rival=max(v[idx][1] for (u,f,s),v in scores.items()
                          if u==tg and (f,s)!=(file,'+'))
                return value>=18 and value>=rival+6
            if all(ok(tg) for tg in ('A','B')):
                passed.append(file)
        print("pass",limit,passed)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

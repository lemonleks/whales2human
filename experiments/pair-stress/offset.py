"""T-5051. Unanchored offset support. Integer endpoints in a data-dependent exact unit."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from math import lcm
from pathlib import Path
import runpy
import sys


def times(table):
    rows = dict(enumerate(csv.DictReader(table.splitlines()), 2))
    def key(r):
        return r['Tag'], r['REC'], r['Bout']
    out = {}
    for k, r in rows.items():
        if r['Tag'] not in ('sw090a', 'sw090b'):
            continue
        ticks = [1000*F(r['TsTo'])]
        for j in range(1, int(r['nClicks'])):
            d = F(r.get('ICI'+str(j)) or 0)
            if d <= 0:
                break
            ticks.append(ticks[-1]+1000*d)
        out[k] = ticks
    return out, {k for k in out if key(rows[k]) == key(rows[2460])}, {
        t:{k for k in out if rows[k]['Tag']==t} for t in ('sw090a','sw090b')}


def inputs(root):
    file = root/'transport.py'
    assert sha256(file.read_bytes()).hexdigest() == 'f14d788b23b0e2856c5020dc9c7b3a7f82fa0acc495e55fed3a2c89038af64eb'
    source = runpy.run_path(str(file))
    views = {n:(*times(t), h) for n,t,h in source['versions'](root)
             if n in ('original','sum','s01')}
    den = lcm(2,*(y.denominator for out,*_ in views.values() for seq in out.values() for y in seq))
    def scaled(x):
        z = x*den
        assert z.denominator == 1
        return z.numerator
    for view in ('sum','s01','original'):
        out,brows,tags,hist = views[view]
        marks = {k:[scaled(x) for x in values] for k,values in out.items()}
        target = views['sum' if view=='original' else view]
        test = [scaled(x) for x in target[0][2452]]
        assert len(test)==15 and len(target[0][2164])==16
        all_a = [(k,j,x) for k in sorted(target[2]['sw090a'])
                 for j,t in enumerate(target[0][k]) for x in [scaled(t)]]
        blocked=set()
        for group in tags.values():
            pool=sorted((x,k,j) for k in group for j,x in enumerate(marks[k]))
            for i,(x,k,j) in enumerate(pool):
                end=bisect_right(pool,(x+den,float('inf')))
                for _,u,v in pool[i+1:end]:
                    if k!=u:
                        blocked.update([(k,j),(u,v)])
        for veto in ([False,True] if view!='original' else [False]):
            def clean(group,drop):
                return {k:[x for j,x in enumerate(marks[k]) if not veto or (k,j) not in blocked]
                        for k in sorted(group) if hist[k][0] not in drop}
            A = sorted(x for row in clean(tags['sw090a'],(2164,2165)).values() for x in row)
            B = clean(brows,(2452,))
            yield view+('-veto' if veto else ''),A,B,all_a,test,den


class Sweep:
    """Closed intervals. A row votes once, even at endpoints where two options meet."""
    def __init__(self,groups):
        L,R=[],[]
        for intervals in groups:
            last=None
            for a,b in sorted(intervals):
                assert a<=b
                if last is None or a>last:
                    L.append(a)
                    R.append(b)
                    last=b
                elif b>last:
                    last=b
                    R[-1]=b
        L.sort()
        R.sort()
        # At a run of equal left endpoints only the last count is needed
        # for a range maximum. A closed end is active through its coordinate.
        peaks=bytearray()
        j=0
        for i,x in enumerate(L,1):
            while R[j]<x:
                j+=1
            peaks.append(i-j)
        self.L,self.R,self.peaks=L,R,peaks
        self.best=max(peaks)
        self.first=L[peaks.index(self.best)]

    def at(self,x):
        return bisect_right(self.L,x)-bisect_left(self.R,x)

    def ceiling(self,left,right):
        if left>right:
            return 0
        i,j=bisect_right(self.L,left),bisect_right(self.L,right)
        return max(i-bisect_left(self.R,left),max(self.peaks[i:j],default=0))


def probe(A,B,all_a,test,den,D,ppm,e2):
    # Time integer denominator den per ms. One additional multiplier for all interval arithmetic.
    factor=1495*10**6
    unit=den*factor
    pad=1000*D*den*10**6+(2*10**6+ppm)*1495*(den//2)*e2
    def width(y):
        return pad+1495*ppm*abs(y-test[0])
    def intervals(row):
        return [((x-y)*factor-w,(x-y)*factor+w) for y in row for w in [width(y)] for x in A]
    z=Sweep(intervals(ys) for ys in B.values())
    assert z.at(z.first)==z.best<=len(B)
    intended=[]
    other=0
    rivals=[[] for y in test]
    for j,y in enumerate(test):
        w=width(y)
        for k,i,x in all_a:
            t=(x-y)*factor
            v=z.ceiling(t-w,t+w)
            if (k,i,j)==(2164,0,0):
                old=v
            if (k,i)==(2164,j+1):
                intended.append((t-w,t+w,v))
            else:
                other=max(other,v)
                rivals[j].append((v,k,i))
    assert len(intended)==15
    joint=z.ceiling(max(a for a,b,_ in intended),min(b for a,b,_ in intended))
    rates=[v for a,b,v in intended]
    return (z.best,old,max(rates),joint,other,rates,rivals,
            sum(a<=z.first<=b for a,b,_ in intended),F(z.first,unit))


def tests():
    empty=[]
    groups=[[(0,2),(1,3),(3,4)],[(4,6)],[(1,1),(2,2)],empty]
    s=Sweep(groups)
    assert (s.first,s.best,s.at(4),s.ceiling(3,4),s.at(3))==(1,2,2,2,1)
    for i in range(-1,8):
        for j in range(i,8):
            assert s.ceiling(i,j)==max(sum(any(a<=x<=b for a,b in row) for row in groups)
                                       for x in range(i,j+1))
    # A triangular offset reaches the envelope on either side of the center.
    ticks=[(-20000,1),(0,0),(20000,1)]
    assert all(abs(a-b)*10**6<=50*abs(x-y) for x,a in ticks for y,b in ticks)
    assert ticks[0][1]+ticks[2][1]!=2*ticks[1][1]
    print('closed boundary, tied peaks, repeated row, empty row, non-affine rate: passed')


def main(root):
    tests()
    for label,A,B,all_a,test,den in inputs(root):
        print(label,'A marks',len(A),'B rows',len(B),'B marks',sum(map(len,B.values())),
              'empty',sum(not seq for seq in B.values()),'target scan',len(all_a),'by',len(test))
        print('D ppm twice_error_ms | constant hits_at_first | maximum A0/B0 best15 joint15 other | available intended | other partners by B ordinal')
        cache={}
        params=[(20,50,1),(40,50,1),(100,50,1),(20,50,2),(20,0,1),(20,200,1),(100,200,2)]
        for D,ppm,e2 in (params if label in ('sum','s01') else params[:1]):
            if (D,e2) not in cache:
                cache[D,e2]=probe(A,B,all_a,test,den,D,0,e2)
            fixed=cache[D,e2]
            res=probe(A,B,all_a,test,den,D,ppm,e2) if ppm else fixed
            N=fixed[0]
            assert res[0]>=N
            alt=[int(v>=N) for v in res[5]]
            other=[sum(v>=N for v,k,i in row) for row in res[6]]
            print(D,ppm,e2,'|',N,fixed[7],'|',*res[:5],'|',sum(alt),'|',*other,flush=True)
            if (D,ppm,e2)==params[0]:
                print('leftmost constant ms',f'{float(fixed[8]):.9f}','intended ceilings',*res[5])
                print('rival indices',[(j,k,i,v) for j,row in enumerate(res[6]) for v,k,i in row if v>=N])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('enable assertions')
    main(Path(sys.argv[1]))

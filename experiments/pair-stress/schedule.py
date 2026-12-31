"""T-5051. Common emission schedules. Units are ms, mm, ticks=10^-6 ms."""
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil, floor, isqrt
from pathlib import Path
import json
import sys
import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get


def events(m, depth):
    for (a,i,b,j),x,y in m:
        z = []
        for side,t in enumerate((x,y)):
            l,h = (t-1000)//100,(t+1000)//100
            assert 30<l<=h<min((368510,324230)[side],len(depth[side]))
            z.append(max(0,ceil(1000*F(float(max(depth[side][l:h+1])))))+2010)
        yield Mark((x,y),tuple(z),((a,i),(b,j)))


def independent(a,b):
    # Bound both rays at once. Round the square root upwards to 10^-9 mm
    # using a common integer denominator. No Pair methods or latent paths.
    dt = [y-x for x,y in zip(a.t,b.t)]
    eps = 1+max(map(abs,dt))/10000
    def extent(t,z):
        d = t.denominator
        y = (100*t.numerator**2+z*d*d)*10**18
        r = (isqrt(y-1)//d)+1
        assert (r-1)**2*d*d < y <= r*r*d*d
        return F(r,10**9)
    def window(v):
        low,high = [0],[]
        for t,x,y in zip(dt,a.z,b.z):
            u,w = v*t-eps,v*t+eps
            low.append(floor((1500*u-extent(u,4*x*y))*10**6/1510))
            high.append(ceil((1500*w+extent(w,4*x*y))*10**6/1490))
        return max(low)-min(high)
    return min(window(1),window(-1))


def screen(p):
    bad,ceilings = {},{}
    for ij,pair in p.pairs.items():
        # With g=0 the widest window uses a D to R change or R to D.
        # Only enumerate the 48 branches if the pair can limit g up to 50 ms.
        i,j = ij
        if any(pair.window(0,0,o,50000001) for o in (1,-1)):
            continue
        options = list(pair.choices(0))
        if not options:
            margin = independent(p.events[i],p.events[j])
            # Separate minimum at each tag for each end is a relaxation.
            if margin<=0:
                raise AssertionError(('relaxation inconclusive',ij))
            bad[ij]=margin
        elif not any(o==0 for _,_,o,_ in options):
            ceilings[ij]=max(max(map(abs,interval)) for _,_,_,interval in options)
    return bad,ceilings


def test(p, kept, labels, g):
    rank = {i:k for k,i in enumerate(sorted(kept,key=lambda i:p.events[i].t[0]))}
    lab = {i:labels[i] for i in kept}
    for i,j in combinations(sorted(kept),2):
        if not p.pairs[i,j].window(lab[i],lab[j],1 if rank[i]<rank[j] else -1,g):
            return False
    n,edges = graph(p,lab,rank,g,latent=True,copies=False)
    values = potentials(n,edges)
    return values is not None and all(values[j]-values[i]<=w for i,j,w in edges)


def run(name,m,depth,proposals,original):
    p = Problem(list(events(m,depth)))
    old = {k:r for r,(_,x,y) in enumerate(original) for k,(_,a,b) in enumerate(m)
           if abs(a-x)<=1 and abs(b-y)<=1}
    assert len(set(old.values()))==len(old)==len(original)
    items = [z for z in proposals if z['first']==(2092 if name=='first' else 2173)]
    vertices = set(range(len(m)))
    series = {a[0] for a,x,y in m}
    bad, upper = screen(p)
    print(name,'n',len(m),'series',len(series),'zero infeasible pairs',len(bad))
    if bad:
        i,j = max(bad,key=bad.get)
        print('max relaxed gap ticks',bad[i,j],'indices',i,j,'A lines',m[i][0][0],m[j][0][0])
    def labels(item,mapped):
        return {i:2*(k in item['A'])+(k in item['B']) for i in vertices
                for k in [old.get(i,-1) if mapped else i]}
    for z in items:
        if z['omit'] is None:
            print('unchanged then mapped',z['case'],*(int(test(p,vertices,labels(z,mode),z['floor_ticks'])) for mode in (False,True)))
    passed = []
    def assess(keep,line):
        conflicts = [ij for ij in bad if set(ij)<=keep]
        if conflicts:
            return ('empty',len(conflicts),'-','-')
        hi = min([50000000]+[g for ij,g in upper.items() if set(ij)<=keep])
        lo = max([0]+[g for subset,g in passed if keep<=subset])
        if lo//1000 < hi//1000:
            for z in sorted((z for z in items if z['omit'] in (None,line)),key=lambda z:(z['omit']!=line,-z['floor_ticks'])):
                lab = labels(z,True)
                for g in sorted({hi,1000*(hi//1000),z['floor_ticks'],17173325,10000000},reverse=True):
                    if lo>=g or g>hi:
                        continue
                    if test(p,keep,lab,g):
                        passed.append((keep,g))
                        lo=g
                        print('witness',line,z['case'],g,'n',len(keep))
                        break
                if lo//1000==hi//1000:
                    break
        return ('fit' if lo and lo//1000==hi//1000 else 'bracket',0,lo,hi)
    masks = [set()]
    if name in ('sum','s01'):
        masks.extend([{i} for i in range(13,22)]+[set(range(13,22))])
    for mask in masks:
        keep=vertices-mask
        title=','.join(map(str,sorted(mask))) or '-'
        result=assess(keep,None)
        print('drop',title,*result)
        if name=='first':
            assert result[2]>=25000000
            continue
        groups = {}
        for line in sorted({m[k][0][0] for k in keep}):
            key=assess({i for i in keep if m[i][0][0]!=line},line)
            groups.setdefault(key,[]).append(line)
        for key,lines in groups.items():
            print('also omit',*key,'count',len(lines),'lines',*lines)
        if name=='original':
            assert result[2]==result[3]==14615973
            assert sorted(i for k,l in groups.items() if k[2]>=17173325 for i in l)==[2168,2169]


if __name__=='__main__':
    root=Path(sys.argv[1])
    folder=root/'experiments/emission-schedule'
    sys.path.insert(0,str(folder))
    from model import Problem, Mark, graph, potentials
    from sample import files
    files(root)
    depth=[]
    for side in 'ab':
        mat=loadmat(root/f'sw15_090{side}prh10.mat',variable_names=['fs','p'],squeeze_me=True)
        assert mat['fs']==10 and mat['p'].ndim==1 and np.isfinite(mat['p']).all()
        depth.append(mat['p'])
    props=json.loads((folder/'schedules.json').read_text())
    for name,m,pool,focal in get(root):
        if name in ('first','original'):
            original=m
        run(name,m,depth,props,original)

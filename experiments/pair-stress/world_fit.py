"""T-5051: transplant old assignments, test new rays, certify a new proposal."""
from copy import copy
from fractions import Fraction as F
from hashlib import sha256
from itertools import product, combinations
from math import floor, ceil
from pathlib import Path
import json
import runpy
import sys
import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world import get, imports, charts, midpoint, MU, C

SEARCH = {
    'direct-worlds':'6d468d544bdf182f88cea60775f277d7e3a49c5d52b5133b5d8ef57e0117ba83',
    'smooth-source':'6df1becaf5681c2f59ee1447956068b16097f33ed945d0af8c1710e49aed9bd2',
}


def propose(base, folder, mod, proof):
    file = base/folder/'search.py'
    assert sha256(file.read_bytes()).hexdigest() == SEARCH[folder]
    sys.modules['sample'] = mod
    sys.modules['proof'] = types.SimpleNamespace(**proof)
    run = runpy.run_path(str(file))
    del sys.modules['sample'], sys.modules['proof']
    return run['propose']


def pressure(p, extra):
    """An old pressure slice may only be used if its endpoints still match."""
    for k, (base,z) in enumerate(p.pressure):
        t = [pair[k][0] for pair in p.marks]
        assert base == floor((min(t)-MU)/100)-extra
        assert base+len(z)-1 == ceil((max(t)+MU)/100)+extra


def mapped(path, tr):
    w = json.loads(path.read_text())
    w['returns'] = [[tr[k] for k in ids] for ids in w['returns']]
    return w


def explore_direct(p, w, new, dp, ds):
    """Count possible old-track timings for new pairs, before joint constraints."""
    rec = dp['paths'](p,w)[0]
    origins = [dp['point'](x) for x in w['direct_mm']]
    src = dp['point'](w['single_mm'])
    mirror = (*src[:2],-src[2])
    def possible(i, pair):
        left,right = [],[]
        for j, (b,q) in enumerate(ds.CLOCK):
            t = b+q*p.marks[i][j][0]
            def value(at):
                return C*at-dp['root_down'](dp['squared'](rec[j].at(at),pair[j]))
            left.append(value(t-q*MU))
            right.append(value(t+q*MU))
        gap = min(right)-max(left)
        assert abs(gap) > F(2,10**6)
        return gap>0
    print(' direct compatible new marks by source',
          *[sum(possible(i,[s,s]) for i in new) for s in origins],
          'one source by DD DR RD RR',
          *[sum(possible(i,a) for i in new) for a in product((src,mirror),repeat=2)])


def explore_smooth(p,w,new,sp):
    rays = [sp['Receiver'](p,w,k,5,2) for k in (0,1)]
    counts = []
    for choice in product((0,1),repeat=2):
        n = 0
        for i in new:
            for r, flag in zip(rays,choice):
                (r.reflected.add if flag else r.reflected.discard)(i)
            gap = min(r.inside(i,1) for r in rays)-max(r.inside(i,-1) for r in rays)
            assert abs(gap)>F(2,10**6)
            n += int(gap>0)
        counts.append(n)
    print(' smooth compatible new marks by DD DR RD RR',*counts)


def certificate(p,w,dp,ds):
    """Verify common emissions once and transfer only by exact range identity."""
    assert w['first']==p.first and w['limit_m']==20
    rec,err,sep = dp['paths'](p,w)
    single = dp['point'](w['single_mm'])
    src = [dp['point'](v) for v in w['direct_mm']]
    assert len(src)==2
    if 'third_mm' in w:
        src.append(dp['point'](w['third_mm']))
        assert [b[1] for a,b in p.marks if a[1]==2184]==[2471]*5
    assert all(0 < s[2] <= 1000000 for s in src+[single])
    assert all(dp['squared'](a,b)>=50000**2 for a,b in combinations(src,2))
    mirrors = w['returns']
    for seq in mirrors:
        assert sorted(set(seq))==seq and all(0<=i<len(p.marks) for i in seq)
    emissions,checks = [],[]
    for i,pair in enumerate(p.marks):
        rays = [(*single[:2],-single[2] if i in seq else single[2]) for seq in mirrors]
        e,ranges = dp['emit_pair'](pair,rec,rays)
        emissions.append(e)
        checks.extend(ranges)
    assert len(set(emissions))==len(p.marks)
    gaps = []
    for number in range(2,len(src)+1):
        for pattern in ('ABAB','ABBA'):
            labels = {line:int(line in w['use_B']) for line in ds.spans(p)}
            labels.update({p.first+k:int(letter=='B') for k,letter in enumerate(pattern)})
            if number==3:
                labels[2184] = 2
            assert set(labels.values())==set(range(number))
            assert dp['equal_pairs'](p,rec,labels,src,single,mirrors)==len(p.marks)
            gaps.append(dp['direct_rules'](p,labels,emissions))
    show = dp['show']
    print(' certified accounts',1+len(gaps),'n',len(p.marks),
          'pressure_m',show(err,1000),'separation_m',show(dp['root_down'](sep)+F(1,10**6),1000),
          'time_error_ms',show(max(x[0] for x in checks)),
          'min_same_source_gap_ms',show(min(gaps),lower=True),
          'returns_A_B',*map(len,mirrors))


def compare(root):
    (ds,dp,dc),(ss,sp,sc) = imports(root)
    base = root/'experiments'
    direct = propose(base,'direct-worlds',ds,dp)
    smooth = propose(base,'smooth-source',ss,sp)
    for name,m,_,_ in get(root):
        if name in ('first','original'):
            old = m
        split = name in ('sum','s01')
        if split:
            assert m[13][0][::2]==(2164,2452)
            assert m[:13]+m[22:]==clicks
            m = m[:13]+m[14:]
        if name=='clicks':
            clicks = m
        tr = {i:j for i,(_,a,b) in enumerate(old) for j,(_,x,y) in enumerate(m)
              if abs(a-x)<=1 and abs(b-y)<=1}
        assert len(tr)==len(set(tr.values()))==len(old)
        new = sorted(set(range(len(m)))-set(tr.values()))
        first = name=='first'
        d,s = copy(dc[int(not first)]),copy(sc[int(not first)])
        d.marks = s.marks = charts(m)
        pressure(d,1)
        pressure(s,0)
        s.offset = (F(0),midpoint(m))
        print(name,'drop',13 if split else 'none','pairs',len(m),'new',len(new))
        for third in ([False] if first else [False,True]):
            filename = str(d.first)+('-third' if third else '')+'.json'
            print('D',filename)
            w = mapped(base/'direct-worlds'/filename,tr)
            if new:
                explore_direct(d,w,new,dp,ds)
            if split:
                original = w
                w = direct(d,third)
                for key in ('direct_mm','single_mm','third_mm','returns','use_B'):
                    assert w.get(key)==original.get(key)
                print(' new rational controls')
            certificate(d,w,dp,ds)
        for count in ([3] if first else [14,15]):
            filename = f'{s.first}-{count}.json'
            print('S',filename)
            w = mapped(base/'smooth-source'/filename,tr)
            if new:
                explore_smooth(s,w,new,sp)
            if split:
                proposal = smooth(s,.70,1200,w['returns'],.05,1.40)
                assert proposal['source_mm']==w['source_mm'] and proposal['returns']==w['returns']
                w = proposal
                print(' new rational controls')
            # Passing 5/2 implies 10/10 for these identical trajectories.
            sp['certify'](s,w,5,2)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks need assertions')
    compare(Path(sys.argv[1]))

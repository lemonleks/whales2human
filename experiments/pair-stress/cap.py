"""T-5051. Proximity controls for T-3489, T-3495 and T-3808."""
from collections import Counter
from contextlib import redirect_stdout
from copy import copy
from fractions import Fraction as F
from io import StringIO
from math import ceil, floor
from pathlib import Path
import json
import runpy
import sys

from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get


def alternative(root, name, m, pool):
    """Catalogue's own maximizer, then mutual uniqueness and the same veto."""
    transport = runpy.run_path(str(root/'transport.py'))
    data = next(data for tag, data, _ in transport['versions'](root) if tag == name)
    cat = runpy.run_path(str(root/'tools/coda_pairs.py'))
    rows = list(cat['read'](data))
    a, b = (rows[i-2] for i in (2164, 2452))
    clock = cat['clock'](*[[r for r in rows if r['tag']==tag] for tag in transport['TAGS']])
    offset = clock(a['clicks'][0])
    n, shift, left, right = cat['shared'](a, b, offset)
    lags = sorted((y-x-offset, i, j) for i,x in enumerate(a['clicks']) for j,y in enumerate(b['clicks'])
                  if abs(y-x-offset) <= cat['WIDE'])
    windows = [[e for e in lags[k:] if e[0] <= d+cat['CLICK']] for k,(d,i,j) in enumerate(lags)]
    edges = max(windows, key=lambda w: min(len({e[k] for e in w}) for k in (1,2)))
    assert {i for d,i,j in edges} == left and {j for d,i,j in edges} == right
    count = [Counter(e[k] for e in edges) for k in (1,2)]
    keep = []
    for _, i, j in edges:
        if count[0][i] != 1 or count[1][j] != 1:
            continue
        x, y = [next(z for z,k,q in seq if k==line and q==idx)
                for seq,line,idx in zip(pool,(2164,2452),(i,j))]
        if any(k!=line and abs(z-t)<=1 for seq,line,t in zip(pool,(2164,2452),(x,y)) for z,k,q in seq):
            continue
        keep.append(((2164,i,2452,j),x,y))
    print(name, '5ms shared edges retained', n, len(edges), len(keep),
          'local B-A median ms', f'{1000*(offset+shift):.6f}')
    print('A/B ordinals and signed converted ms',
          *[f'{i}/{j}:{float(B+Q*y-x):.6f}' for (_,i,_,j),x,y in sorted(keep)])
    return sorted([r for r in m if r[0][::2] != (2164,2452)] + keep)


def independent(p, focal, answers, mu=F(1,2), extra=0, one_sided=False, drop=None):
    """Recompute each displayed obstruction directly in seconds and metres."""
    def terms(i):
        (ta, line, _), (tb, _, _) = p.marks[i]
        assert line != drop
        h = (B + Q*(tb+mu)+extra - (ta-mu))/1000
        l = (B + Q*(tb-mu)-extra - (ta+mu))/1000
        r = max(0, -h, 0 if one_sided else l)
        return (ta/1000, line in focal, max(0,1495*r-mu/100),
                1500*h+5*abs(h)+mu/100, max(0,-1495*h))
    for value, ids in answers:
        if not ids:
            assert value == 0
            continue
        t, yes, _, upper, radius = terms(ids[0])
        assert yes
        if len(ids)>1:
            mid, _, lower, _, _ = terms(ids[1])
            bound = upper+10*abs(mid-t)
            if len(ids)==3:
                end, yes, _, u, _ = terms(ids[2])
                assert yes and t < mid < end
                bound = upper + (u-upper)*(mid-t)/(end-t) + 2*(end-mid)*(mid-t)
            radius = (lower-bound)*F(1495,3000)
        assert value == 1000*radius


def distances(p, focal, kw):
    # At true A arrival, moving B through the uncertainty interval costs at
    # most v times the true absolute gap. No nominal-time correction here.
    mu = kw.get('mu', F(1,2))
    err = mu*(1+Q)+kw.get('extra',0)
    gaps = [B+Q*b[0]-a[0] for a,b in p.marks if a[1]!=kw.get('drop')]
    span = max([0]+[1495*((-g if kw.get('one_sided') else abs(g))-err) for g in gaps])
    # Second check by separately forming the two endpoint times.
    z = []
    for a,b in p.marks:
        if a[1] == kw.get('drop'):
            continue
        lo = B+Q*(b[0]-mu)-kw.get('extra',0)-(a[0]+mu)
        hi = B+Q*(b[0]+mu)+kw.get('extra',0)-(a[0]-mu)
        z.append(max(0,-hi,0 if kw.get('one_sided') else lo))
    assert 1495*max(z)==span
    if not focal:
        return [span]
    ans = lower['constraints'](p, focal, **kw)
    independent(p,focal,ans,**kw)
    return [span]+[v for v,ids in ans]


def translated(p, focal, doc, radius, minimum):
    """Use the archived exact verifier's primitives, with variable mark counts."""
    track = attached['Tracks'](p,doc)
    corr = F(doc['adjustment_us'],1000)
    assert track.floor>=minimum*1000 and track.d<=radius*1000 and 0<corr<F(1,2)
    times, margins = [], []
    for pair in p.marks:
        row = pair[0][1]
        if row in focal:
            e, allowance = attached['attached'](pair, track, corr)
            margins.append(allowance)
            times.append((e,e))
            continue
        ta,tb = attached['choose'](pair, focal, corr)
        assert abs(ta-pair[0][0])<=corr and abs((tb-B)/Q-pair[1][0])<=corr
        a,b = track.at(ta,0),track.at(tb,1)
        if doc['echo'] and row==2186:
            a = a[0],a[1],-a[2]
        l,h,allowance = attached['ranges'](a,b,tb-ta)
        margins.append(allowance)
        times.append((ta-h/1500,ta-l/1500))
    times.sort()
    assert len(times)==len(p.marks) and times[0][0]>=track.start*track.h
    assert min(b[0]-a[1] for a,b in zip(times,times[1:]))>0 and min(margins)>0
    return track.floor/1000


def proxy(p, focal, doc, raw):
    sign = doc['sign']
    assert sign in (-1,1) and doc['shift']==0
    pairs = [pair for pair in p.marks if pair[0][1] in focal]
    nominal = iter(audit['directions'](raw,pairs,0))
    with redirect_stdout(StringIO()):
        track = axis['Track'](doc,p)
    times, errors = [], []
    for pair in p.marks:
        if pair[0][1] in focal:
            x,y,z = next(nominal)
            vec = [F(t,10**18) for t in (x,y,sign*z)]
            e,dev,margin = axis['credited'](track,pair,vec)
            errors.append(dev)
        else:
            e,margin = axis['free'](track,pair)
        assert margin>0
        times.append(e)
    times.sort(key=lambda a:a.l)
    U = axis['U']
    assert min(y.l-x.h for x,y in zip(times,times[1:]))>0 and len(times)==len(p.marks)
    assert times[0].l>track.start*track.h*U and times[-1].h<(track.start+len(track.c)-3)*track.h*U
    assert max(errors)<=U//2
    return F(max(errors),U)


def too_short(track,p,focal,verifier):
    """For fixed tracks even optimal corrections may fail on link 2164."""
    gaps = []
    for (ta,line,i),(tb,row,j) in p.marks:
        if line!=2164:
            continue
        assert line not in focal
        t = B+Q*tb
        a,b = track.at(ta,0),track.at(t,1)
        if verifier is axis:
            upper = F(axis['norm'](axis['sub'](a,b)).h*1000,axis['U'])
        else:
            upper = verifier['enclosure'](sum((x-y)**2 for x,y in zip(a,b)))[1]
        e = (1+Q)/2
        gaps.append((1500*(abs(t-ta)-e)-upper-5*e,i,j))
    if gaps and max(gaps)[0]>0:
        v,i,j=max(gaps)
        print('fixed track insufficient at 2164/2452',i,j,'shortfall mm >=',floor(v*10**4)/10**4)
        return True
    return False


def witnesses(p, focal, raw):
    for d in ('direct','echo'):
        doc = json.loads((froot/(d+'.json')).read_text())
        assert doc['echo']==(d=='echo')
        print('free',d,end=' ')
        if too_short(free['Tracks'](p,doc),p,focal,free):
            continue
        with redirect_stdout(StringIO()):
            radius = free['verify'](p, focal, doc)
        print('sufficient radius m',free['upper'](radius))
    for d,r,m in (('direct',5,8),('echo',3,4),('inverse','3.446071',4),
                  ('turn','3.327516',4),('attached','3.231044',4)):
        doc = json.loads((aroot/(d+'.json')).read_text())
        assert doc['echo']==(d=='echo')
        print('attached',d,end=' ')
        if too_short(attached['Tracks'](p,doc),p,focal,attached):
            continue
        floor_m = translated(p,focal,doc,F(r),m)
        print('radius m',r,'spacing >=',floor(floor_m*10**6)/10**6)
    for sign in (-1,1):
        doc = json.loads((xroot/f'cert{sign}.json').read_text())
        assert doc['sign']==sign
        print('proxy',sign,end=' ')
        if any(a[1]==2164 for a,b in p.marks):
            with redirect_stdout(StringIO()):
                track = axis['Track'](doc,p)
            if too_short(track,p,focal,axis):
                continue
        bound = proxy(p,focal,doc,raw)
        print('error m <=',ceil(bound*10**7)/10**7)


def run(root):
    global B,Q,lower,free,attached,audit,axis,froot,aroot,xroot
    froot,aroot,xroot = [root/'experiments'/s for s in ('focal-radius','attached-source','axis-tolerance')]
    sys.path.insert(0,str(aroot))
    import sample, bounds
    B,Q = sample.B,sample.Q
    lower,free,attached,axis,audit = [runpy.run_path(str(p)) for p in
        (froot/'lower.py',froot/'verify.py',aroot/'verify.py',xroot/'verify.py',xroot/'axis_audit.py')]
    base, _ = sample.selected(root)
    raw = loadmat(root/'sw15_090aprh10.mat',variable_names=['head','pitch','fs'],squeeze_me=True)
    assert raw['fs']==10
    for name,m,pool,focal in get(root):
        print(name,'count',len(m),'links',len({k[::2] for k,x,y in m}),'focal',sum(k[0] in focal for k,x,y in m))
        if name=='original':
            reference = m
        variants = [('all',m)]
        if name in ('sum','s01'):
            variants += [(f'omit{i}',m[:i]+m[i+1:]) for i in range(13,22)]
            variants += [('omit9',m[:13]+m[22:]),('5ms',alternative(root,name,m,pool))]
        for desc, rows in variants:
            p = copy(base)
            p.marks = [((a,i,j),(b,k,l)) for (i,j,k,l),a,b in rows]
            if name=='original':
                assert p.marks == base.marks
            print(name, desc, len(rows), 'spacing, single, speed, chord in m')
            for label,kw in [('direct',{}),('wide',dict(mu=F(1))),('extra',dict(extra=F(3,20))),
                             ('lateB',dict(one_sided=True)),('no2186',dict(drop=2186))]:
                vals = distances(p,focal,kw)
                print(label,*(f'{float(x/1000):.9f}' for x in vals))
                if label=='direct':
                    impossible = vals[0]>20000
            if name=='first':
                assert not focal
                continue
            for side,(k,z) in enumerate(p.pressure):
                times = [pair[side][0] for pair in p.marks]
                assert k == floor((min(times)-F(1,2))/100)-1
                assert k+len(z)-1 == ceil((max(times)+F(1,2))/100)+1
            # Translate old positional indices by two timestamps without reselecting.
            def mapped(idx):
                _,a,b = reference[idx]
                j, = [i for i,(_,x,y) in enumerate(rows) if abs(a-x)<=1 and abs(b-y)<=1]
                return j
            bounds.PANEL = tuple(map(mapped,(138,139,140)))
            data = bounds.panel(p,focal)
            future = max(bounds.certificate(data,*bounds.PARAMETERS))
            assert future < 4
            print('mapped',*bounds.PANEL,'future R3.13 upper',bounds.show(future),
                  'single ceilings R5/3/3.13',*[bounds.show(bounds.single(p,focal,r)[0])
                                                for r in (5,3,bounds.TIGHT)])
            if impossible:
                assert any(k[::2]==(2164,2452) and abs(B+Q*y-x)>200 for k,x,y in rows)
                print('direct and 2186-only echo ruled out by separation')
            else:
                witnesses(p,focal,raw)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))

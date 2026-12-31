"""T-5051: necessary bounds for T-3461 and T-3379. Distances mm, times ms."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import ceil, floor, isqrt, lcm
from pathlib import Path
import importlib.util
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get

MU = F(1, 2)
C = 1500
Q = F(205450067768625183022964074073, 205451257437561618233232245370)
B = F(29786908090383526662348837183541179206057099, 20545125743756161823323224537000000000)
PINS = {
    'direct-worlds/sample.py':'e018737c774f6e61d085e5a12c27687e137aa5d26bd19e952ccad7ba46336d36',
    'direct-worlds/proof.py':'473860cd6f00370ff0d0a812ad65a7b55058a0ae3da008660cd56bb3443889fc',
    'smooth-source/sample.py':'81207e97f321ae26bea4498519311bcf89a7f1938f1733e244adb7033109dab5',
    'smooth-source/verify.py':'7ca5a24504940193c389747b478aebb4c9a21dec9135cc4ebc5d59bb7f6ffafd',
    'smooth-source/2092-3.json':'2198af29273ece272773df4aa017ae23dd3654b713e54590f0c96258e46a111f',
    'smooth-source/2173-14.json':'13deb4353413022a6e6eebbf0bf486366d5a685d0c84bdc03f5550f91aaed544',
    'smooth-source/2173-15.json':'3438e5f83a833667f3b977b4a1cee540f18e4142ba8688941276f2f238a1df43',
    'direct-worlds/2092.json':'9083c4d41ad8ac155f2da7e7fd310e153625ecc1b2592f907b93f5638db2b7ad',
    'direct-worlds/2173-third.json':'ef7ba927e40669dd40304c1229c498b327a30183054d05328d56a9730d6f0645',
    'direct-worlds/2173.json':'acb220e08ceba15d80cbebd5ae3d068d90d49d24f3b4695321843d4d361544a0',
}


def imports(root):
    """Load the two archived readers without confusing their sample modules."""
    ex = root / 'experiments'
    for name, digest in PINS.items():
        assert sha256((ex/name).read_bytes()).hexdigest() == digest, name
    for folder, module in [('direct-worlds','proof'), ('smooth-source','verify')]:
        spec = importlib.util.spec_from_file_location('sample', ex/folder/'sample.py')
        mod = importlib.util.module_from_spec(spec)
        sys.modules['sample'] = mod
        spec.loader.exec_module(mod)
        check = runpy.run_path(str(ex/folder/(module+'.py')))
        cases = list(mod.samples(root))
        del sys.modules['sample']
        yield mod, check, cases


def charts(m):
    return [((x,a,i),(y,b,j)) for (a,i,b,j),x,y in m]


def midpoint(m):
    values = [b-a for _,a,b in m]
    return (min(values)+max(values))/2


def caps(m, pressure, speed, q):
    """Upper bound from the nearest pressure observation on each local clock."""
    z = []
    for _, x, y in m:
        row = []
        for (base, dep), t, slope in zip(pressure, (x,y), (1,q)):
            k = round(t/100)
            assert 0 <= k-base < len(dep)
            row.append(dep[k-base] + 1000 + speed*slope*(abs(t-100*k)+MU))
        assert min(row)>0
        z.append(row)
    return z


def floors(m, pressure):
    depths = caps(m, pressure, 5, Q)
    for (_,x,y), (za,zb) in zip(m,depths):
        delta = B+Q*y-x
        direct = max(F(0), 1495*(abs(delta)-MU*(1+Q)))
        # Only the later receiver can increase the signed range difference.
        mirrored = max(F(0), direct - 2*(zb if delta>0 else za))
        plus = B + Q*(y-MU) - (x+MU)
        minus = (x-MU) - B - Q*(y+MU)
        assert direct == 1495*max(0,plus,minus)
        assert mirrored == max(0,1495*plus-2*zb,1495*minus-2*za)
        yield direct, mirrored


def direct(m, tol):
    """Independent of the archived envelope: test both endpoint inequalities."""
    den = lcm(2, *(t.denominator for _,a,b in m for t in (a,b)))
    times = [(int(a*den),int(b*den)) for _,a,b in m]
    pad = int(2*tol*den)
    n,d = Q.numerator, Q.denominator
    out = {}
    for i,j in combinations(range(len(m)),2):
        a = times[j][0]-times[i][0]
        b = times[j][1]-times[i][1]
        gap = max(min((s*a-pad)*d*u*u for u in (1495,1505)) -
                  max((s*b+pad)*n*v*v for v in (1495,1505)) for s in (-1,1))
        if gap>0:
            out[i,j] = F(gap,den*d*1495*1505)
    return out


def stationary(m, pressure, speed):
    """Round pressure caps up to nm, then test both ray changes by squaring."""
    den = lcm(10**6, *(t.denominator for _,a,b in m for t in (a,b)))
    times = [(int(a*den),int(b*den)) for _,a,b in m]
    z = [[ceil(v*den) for v in row] for row in caps(m,pressure,speed,1)]
    fixed, flip = {}, {}
    for i,j in combinations(range(len(m)),2):
        da, db = [b-a for a,b in zip(times[i],times[j])]
        lhs = C*(abs(da-db)-2*den)
        diff = lhs-speed*(abs(da)+abs(db)+2*den)
        if diff<=0:
            continue
        fixed[i,j] = F(diff,C*den)
        aa,bb = [(speed*(abs(t)+den))**2 + 4*z[i][k]*z[j][k]
                 for k,t in enumerate((da,db))]
        value = lhs*lhs-aa-bb
        impossible = value>0 and value**2>4*aa*bb
        # Separate inner and outer integer square-root comparison.
        lo = isqrt(aa*10**12)+isqrt(bb*10**12)
        if impossible:
            assert lhs*10**6 > lo+2
            flip[i,j] = F(lhs*10**6-lo-2, C*den*10**6)
        else:
            assert lhs*10**6 <= lo
    return fixed, flip


def bipartite(edges):
    graph = {}
    for i,j in edges:
        graph.setdefault(i,set()).add(j)
        graph.setdefault(j,set()).add(i)
    colors = {}
    for root in graph:
        if root in colors:
            continue
        colors[root] = 0
        stack = [root]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in colors:
                    colors[v] = 1-colors[u]
                    stack.append(v)
                elif colors[v] == colors[u]:
                    return False
    return True


def masks(name):
    yield 'all', set()
    if name in ('sum','s01'):
        for k in range(13,22):
            yield str(k),{k}
        yield 'nine',set(range(13,22))


def score(root):
    (ds, dp, dc), (ss, sp, sc) = imports(root)
    assert ds.B==B and ds.Q==Q
    for name,m,_,_ in get(root):
        ix = int(name!='first')
        case = dc[ix]
        smooth = sc[ix]
        if name in ('first','original'):
            assert case.marks==smooth.marks==charts(m)
        case.marks = charts(m)
        floors_all = list(floors(m,case.pressure))
        assert max(d for d,r in floors_all)==ds.separation_floor(case)
        domains, rays = [], []
        for tol in (MU,F(1)):
            conflicts = direct(m,tol)
            assert conflicts == {(i,j):g for g,i,j in ds.conflicts(case,tol)}
            domains.append(conflicts)
        for speed in (5,10):
            fixed, flip = stationary(m,smooth.pressure,speed)
            count, peak, where = sp['control'](case.marks,speed)
            assert len(fixed)==count and max(fixed.values(),default=0)==peak
            if count:
                assert max(fixed,key=fixed.get)==where[:2]
            rays.append((fixed,flip))
        print(name,'maxima rounded down at 6 decimals')
        for mask,omit in masks(name):
            kept = [i for i in range(len(m)) if i not in omit]
            case.marks = charts([m[k] for k in kept])
            for side in (0,1):
                for model,extra in ((case,1),(smooth,0)):
                    t = [pair[side][0] for pair in case.marks]
                    k,z = model.pressure[side]
                    assert k==floor((min(t)-MU)/100)-extra
                    assert k+len(z)-1==ceil((max(t)+MU)/100)+extra
            span = list(ds.overlaps(case))
            rows = {m[i][0][0] for i in kept}
            offset = midpoint([m[i] for i in kept])
            bounds = [max(floors_all[i][s] for i in kept) for s in range(2)]
            print('drop',mask,'n',len(kept),'series',len(rows),'mid_shift_ms',
                  f'{float(offset-smooth.offset[1]):.6f}','floor_m',
                  *(down(x/1000) for x in bounds),'span_edges',len(span))
            if name in ('sum','s01'):
                assert (bounds[1]>40000) == (13 not in omit)
                assert (offset==smooth.offset[1]) == (13 in omit)
            for tol,table in zip((.5,1),domains):
                bad = {k:g for k,g in table.items() if omit.isdisjoint(k)}
                edges = [(m[i][0][0],m[j][0][0]) for i,j in bad]
                robust = sum(any(line not in e for e in edges) for line in rows)
                print(' D',tol,len(bad),down(max(bad.values(),default=0)),
                      'whole',robust,'same',sum(x==y for x,y in edges),
                      'two',int(bipartite(edges)),int(bipartite(edges+span)))
            for speed,(fixed,flip) in zip((5,10),rays):
                def summary(data):
                    eligible = [k for k in data if omit.isdisjoint(k)]
                    if not eligible:
                        return '0 0 -'
                    i,j = max(eligible,key=data.get)
                    return (f'{len(eligible)} {down(data[i,j])} '
                            f'{i},{j}@{m[i][0][0]},{m[j][0][0]}')
                print(' S',speed,summary(fixed),'switch',summary(flip))


def down(value):
    return f'{floor(value*10**6)/10**6:.6f}'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks need assertions')
    score(Path(sys.argv[1]))

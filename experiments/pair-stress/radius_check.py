"""Independent rational replay of the direct witness in metres and seconds."""
from fractions import Fraction as F
from math import ceil, floor, isqrt
from pathlib import Path
import json
import sys

from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
from radius import panels


def value(track,t0,h,t):
    # Repeated linear interpolation rather than expanded cubic weights.
    idx = (t-t0)/h
    j = floor(idx)
    points = track[j:j+4]
    assert 0<=j<len(track)-3
    for width in (3,2,1):
        nxt = []
        for i in range(width):
            u = (idx-j+width-1-i)/width
            assert 0<=u<=1
            nxt.append(tuple(x+u*(y-x) for x,y in zip(points[i],points[i+1])))
        points = nxt
    return points[0]


def squared(p,q):
    return sum((x-y)**2 for x,y in zip(p,q))


def length(p,q):
    scale = 10**12
    w = isqrt(floor(squared(p,q)*scale**2))
    return F(w,scale),F(w+1,scale)


def audit(root,p,focal,clock,w):
    assert w['echo'] is False and len(p.marks)==251
    b,q = clock
    h = F(w['step'],1000)
    mu = F(w['adjustment_us'],10**6)
    assert 0<=mu<F(1,2000) and h in (F(1,4),F(1,10),F(1,20))
    seq = []
    for i,tag in enumerate('ab'):
        data = loadmat(root/f'sw15_090{tag}prh10.mat',variable_names=['fs','p'])
        assert data['fs'].item()==10
        z = data['p'].ravel()
        t = [row[i][0]/1000 for row in p.marks]
        left = floor(10*(min(t)-F(1,2000)))-1
        right = ceil(10*(max(t)+F(1,2000)))+1
        assert right-left+1==1149
        seq.append([(b+q*F(k,10) if i else F(k,10), F(float(z[k]))) for k in range(left,right+1)])
    start = h*floor(min(vals[0][0] for vals in seq)/h)
    tracks = [[(F((2*i-1)*r[0],10**6), F(r[i+1],10**6)) for r in w['controls_um']] for i in range(2)]
    assert all(squared(a,b_)<=400 for a,b_ in zip(*tracks))
    for track, pressures in zip(tracks,seq):
        assert min(v[1] for v in track)>0
        for t,z in pressures:
            assert abs(value(track,start,h,t)[1]-z)<=1
        for limit in (5,2):
            track = [tuple((v-u)/h for u,v in zip(x,y)) for x,y in zip(track,track[1:])]
            assert max(x*x+y*y for x,y in track)<=limit**2
    gaps, radii, epochs = [], [], []
    for (a,line,_),(y,_,_) in p.marks:
        x = a/1000
        z = b+q*y/1000
        e = mu if line in focal else sorted([-mu,mu,(x-z)/(1+q)])[1]
        t,r = x-e,z+q*e
        assert abs(t-x)<F(1,2000) and abs((r-b)/q-y/1000)<F(1,2000)
        A,B = (value(track,start,h,at) for track,at in zip(tracks,(t,r)))
        gap = 1500*(r-t)
        lo,hi = length(A,B)
        assert lo>abs(gap)
        gaps.append(lo-abs(gap))
        # H is between lo and hi. Both source fraction and emission time
        # vary monotonically with H. Bracket by their two endpoint values.
        fractions = [F(1,2)-gap/(2*s) for s in (lo,hi)]
        assert min(fractions)>0 and max(fractions)<1 and min(A[1],B[1])>0
        earliest, latest = [t-(s-gap)/3000 for s in (hi,lo)]
        epochs.append((earliest,latest))
        if line in focal:
            # Bound at earliest emission, then allow the tag to move for
            # latest-earliest. Norm on an interval is bounded at an endpoint.
            R = value(tracks[0],start,h,earliest)
            points = [tuple(u+f*(v-u) for u,v in zip(A,B)) for f in fractions]
            radii.append(max(length(R,P)[1] for P in points)+5*(latest-earliest))
    epochs.sort()
    assert epochs[0][0]>=start and epochs[-1][1]<start+h*(len(tracks[0])-3)
    sep = min(v[0]-u[1] for u,v in zip(epochs,epochs[1:]))
    assert sep>0 and len(radii)==71
    print('distinct emissions',len(epochs),'positive A marks',len(radii),
          'pressure per tag',len(seq[0]))
    print('minimum gap ms >=',floor(sep*10**9)/10**6,
          'minimum triangle slack mm >=',floor(min(gaps)*10**9)/10**6)
    print('source to A at emission, metres <=',ceil(max(radii)*10**9)/10**9)
    assert max(radii)<=F('3.128591')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    root,adapters,path = map(Path,sys.argv[1:4])
    plan = (root/'experiments/focal-radius/plan.md').read_text()
    b,q = [F(line.split(' = ')[1]) for line in plan.splitlines()
           if line.startswith(('b = ','q = '))]
    seen = []
    for name,p,focal in panels(root,adapters):
        print(name)
        audit(root,p,focal,(b/1000,q),json.loads(path.read_text()))
        seen.append(name)
    assert seen==['sum','s01']

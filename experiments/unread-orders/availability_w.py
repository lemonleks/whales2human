"""P5 W. Synthetic exercise with one common clock and paired losses. Python 3.12."""
import csv
import hashlib
from itertools import product
import json
from math import sqrt, fsum
from pathlib import Path
from random import Random
from collections import Counter

ROOT=Path(__file__).resolve().parent
TRAIN=2048
TEST=8192
CASES=tuple(product((-1,1),repeat=4))
PAIRS=((0,1),(1,2),(3,4))
MODES=("wide16","near16","equal16")
DIGEST="e3d09060eb976911b8f6b20ff82bca1f940b99408ef057500ac3892e333e2ae0"


def templates():
    data=(Path(__file__).resolve().with_name("channel-masks-w.txt")).read_bytes()
    assert hashlib.sha256(data).hexdigest()==DIGEST
    masks={}
    for row in csv.DictReader(data.decode().splitlines()):
        mode=row["mode"]
        if row["method"]!="S" or row["family"]!="P5" or mode not in MODES:
            continue
        def fields(s):
            return tuple(int(row[x]) for x in s.split())
        assert not any(fields("CW RW WC WR WW wrong"))
        cc,cr,rc,rr=fields("CC CR RC RR")
        assert fields("pairs forward reverse refused")== (cc,cr,rc,rr)
        assert fields("abstain right")== (cr+rc+rr*2,cc*2+cr+rc)
        assert mode not in masks and cc+cr+rc+rr==400
        masks[mode]=(cc,cr,rc,rr)
    assert [masks[m] for m in MODES]==[(336,4,40,20),(17,0,359,24),(8,0,368,24)]
    return {m:[bits for bits,n in zip(((1,1),(1,0),(0,1),(0,0)),masks[m]) for _ in range(n)]
            for m in MODES}


def draws(seed,n):
    rng=Random(seed)
    for _ in range(n):
        context=rng.randrange(2)*2-1
        flag=rng.randrange(32)
        channel=rng.randrange(400)
        thresholds=[(rng.randrange(100),11+rng.randrange(100)) for _ in CASES]
        yield context,flag,channel,thresholds


def onset(g,m,e,s,o,u,t):
    # Times are integer milliseconds. No crossing is represented by 20000.
    if u<6+2*o:
        return 800
    return 100*t if u<42+6*m+7*e+4*g+7*s+12*o else 20000


def group(draw,mask,world):
    g,a,b,thresholds=draw
    plus,minus=mask[b]
    for (e,m,s,o),(u,t) in zip(CASES,thresholds,strict=True):
        hidden_family,hidden_order=s,o
        if world=="C":
            s0,o0=hidden_family,hidden_order
        elif world=="R":
            s0,o0=s,o
        else:
            assert world=="N"
            s0,o0=0,0
        start=onset(g,m,e,s0,o0,u,t)
        read=plus if o==1 else minus
        access=0 if a==0 else 1+read
        yield e,m,s,o,access,start


def keys(e,m,s,o,access,early):
    # Encode only visible attributes. Duplicated keys are exact fallback.
    base=(0,e,m,early)
    if access==0:
        return (base,)*5
    bag=(1,e,m,early,s)
    aware=(3,e,m,early,s,access==2)
    if access==1:
        return base,bag,bag,aware,aware
    ordered=(2,e,m,early,s,o)
    extra=(4,e,m,early,s,True,o)
    return base,bag,ordered,aware,extra


def train(data,mask,world):
    hits=Counter()
    n=Counter()
    for draw in data:
        for e,m,s,o,h,t in group(draw,mask,world):
            for key in set(keys(e,m,s,o,h,t<=1000)):
                n[key]+=1
                hits[key]+=int(1000<t<=11000)
    assert sum(count for key,count in n.items() if key[0]==0)==TRAIN*16
    return {k:(hits[k]+1)/(v+2) for k,v in n.items()}


def moments(x):
    n=len(x)
    mean=fsum(x)/n
    se=sqrt(fsum((v-mean)**2 for v in x)/((n-1)*n))
    return mean,se


def rd_group(flags,a):
    # Ordered by pair, then (-,+). Balance recovers a single unread sign.
    assert len(flags)==8
    nominal=sum((1 if i%2 else -1)*int(t<=10000) for i,(h,t) in enumerate(flags))
    if a in (0,2):
        return nominal,-4,4
    low=[]
    high=[]
    for shift in ((0,50) if a==1 else (0,)):
        l=u=0
        for (f1,t1),(f2,t2) in zip(flags[::2],flags[1::2]):
            d=int(t2+shift<=10000)-int(t1+shift<=10000)
            if max(f1,f2)<2:
                l-=abs(d)
                u+=abs(d)
            else:
                l+=d
                u+=d
        low.append(l)
        high.append(u)
    return nominal,min(low),max(high)


def rd_totals(intervals):
    known,low,high=zip(*intervals)
    # A reversal [l,h] -> [-h,-l] changes either endpoint by -(l+h).
    delta=[0]+[-l-h for l,h in zip(low,high)]
    return [sum(known),sum(low),sum(high),sum(low)+min(delta),sum(high)+max(delta)]


def score(trainset,testset,mask,world):
    table=train(trainset,mask,world)
    totals=[0.0]*5
    seen=[0.0]*3
    branches=[0]*3
    rd=[]
    gain=[([],[],[]) for _ in PAIRS]
    influence=[0.0]*3
    scenarios=Counter()
    masks=Counter()
    absent=set()
    early=0
    early_main=0
    by_sign=[0,0]
    for draw in testset:
        a=draw[1]
        free=a in (0,2)
        scenarios["no_bag_lost" if a==0 else "clock" if a==1 else "movement_lost" if a==2 else "exact"]+=1
        masks["".join("C" if b else "R" for b in mask[draw[2]])]+=1
        flags=[]
        exact=[0.0]*3
        lower=[0.0]*3
        upper=[0.0]*3
        for e,m,s,o,h,t in group(draw,mask,world):
            if s==-1:
                flags.append((h,t))
                early_main+=int(t==800)
                by_sign[int(o==1)]+=int(t<=10000)
            early+=int(t==800)
            ks=keys(e,m,s,o,h,t<=1000)
            absent.update(k for k in ks if k not in table)
            p=[table.get(k,0.5) for k in ks]
            if h!=2:
                assert p[1]==p[2] and p[3]==p[4]
            if h==0:
                assert len(set(p))==1
            if h==2:
                assert p[2]==p[4]
            branches[h]+=1
            y=int(1000<t<=11000)
            costs=[(q-y)**2 for q in p]
            for i,v in enumerate(costs):
                totals[i]+=v
            for i,(j,k) in enumerate(PAIRS):
                value=costs[j]-costs[k]
                exact[i]+=value
                if h==2:
                    seen[i]+=value
                if free:
                    d0=p[j]**2-p[k]**2
                    d1=(1-p[j])**2-(1-p[k])**2
                    lower[i]+=min(d0,d1)
                    upper[i]+=max(d0,d1)
                else:
                    # Common positive correction; nominal is the other branch.
                    corrected=1000<t+50<=11000 if a==1 else y
                    shifted=(p[j]-corrected)**2-(p[k]-corrected)**2
                    lower[i]+=shifted
                    upper[i]+=shifted
        rd.append(rd_group(flags,a))
        assert rd[-1][1]<=rd[-1][0]<=rd[-1][2]
        for j in range(3):
            assert not free or lower[j]-1e-12<=exact[j]<=upper[j]+1e-12
            gain[j][0].append(exact[j]/16)
            gain[j][1].append(min(exact[j],lower[j])/16)
            gain[j][2].append(max(exact[j],upper[j])/16)
    assert sum(branches)==TEST*16 and branches[2]>0
    sums=rd_totals(rd)
    assert by_sign[1]-by_sign[0]==sums[0]
    losses=[v/(TEST*16) for v in totals]
    rows=[]
    for i,(j,k) in enumerate(PAIRS):
        row=[v for samples in gain[i] for v in moments(samples)]+[seen[i]/branches[2]]
        assert abs(row[0]-losses[j]+losses[k])<1e-10
        assert row[2]-1e-12<=row[0]<=row[4]+1e-12
        influence[i]=max(abs(a-row[0]) for a in gain[i][0])/(TEST-1)
        rows.append(row)
    result=dict(branches=branches,loss=losses,rd=sums,gains=rows)
    info=dict(masks=masks,scenarios=scenarios,early=early,early_main=early_main,
              starts_minus_plus=by_sign,empty_cells=len(absent),max_drop_one=influence)
    return result,info


def controls():
    from itertools import product as states
    unit=[(0,-1,1),(1,1,1),(-1,-1,0),(0,0,1),(0,0,0)]
    for x in states(unit,repeat=3):
        brute=[]
        for val in states(*(range(lo,hi+1) for _,lo,hi in x)):
            brute.append(sum(val))
            brute.extend(sum(val)-2*a for a in val)
        assert [min(brute),max(brute)]==rd_totals(x)[-2:]
    assert rd_group([(2,20000),(2,10000)]*4,1)==(4,0,4)
    assert rd_group([(1,20000),(1,10000)]*4,1)==(4,-4,4)
    assert rd_group([(2,20000),(2,10000)]*4,2)==(4,-4,4)
    assert rd_group([(2,10000),(1,10000)]*4,1)==(0,0,0)
    assert onset(1,1,1,1,1,7,110)==800 and onset(1,1,1,1,1,8,110)==11000
    assert keys(1,1,1,1,1,False)==keys(1,1,1,-1,1,False)
    assert keys(1,1,1,1,0,False)==keys(1,1,-1,-1,0,False)


def main():
    controls()
    masks=templates()
    trainset=list(draws(9160351,TRAIN))
    testset=list(draws(9160352,TEST))
    out={}
    meta={}
    for mode in MODES:
        for world in ("R","C","N"):
            key=mode+"/"+world
            result,info=score(trainset,testset,masks[mode],world)
            out[key]=result
            meta[key]=info
            print(key,result["branches"],result["rd"],[round(p[0],8) for p in result["gains"]])
        assert out[mode+"/C"]==out[mode+"/R"]
        assert meta[mode+"/C"]==meta[mode+"/R"]
    for file,results in (("availability_w.json",out),("diagnostics_w.json",meta)):
        p=ROOT/file
        raw=(json.dumps(results,sort_keys=True,indent=2)+"\n").encode()
        if not p.exists():
            with p.open("xb") as f:
                f.write(raw)
        assert raw==p.read_bytes()


if __name__=="__main__":
    main()

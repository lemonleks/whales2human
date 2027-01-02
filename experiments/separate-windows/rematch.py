"""T-5318: count shared fits and match without using any outcome minute."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re
from statistics import mean,pvariance
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from readers import pinned,STUDY
from second import compare


def intersect(m,v):
    return max(m-930,v+360)<min(m-30,v+1080)


def common(r,m,v):
    selected = [keep for t,d,w,keep in r if m-900<t+30<=m and v+360<t<=v+1080]
    return intersect(m,v),len(selected),sum(selected)


def complete_minute(m,v):
    return max(m-960,v+330)<min(m,v+1110)


def pick(values,two_sided):
    order = sorted(values,key=lambda m:(values[m],m))
    if not two_sided:
        return order[:3]
    return [next(m for m in order if m<0),next(m for m in order if m>0)]


def classify(supported, low, avg, lo):
    if not supported or len(low)!=4:
        return 'INCONCLUSIVE'
    if avg<=0:
        return 'FAIL'
    return 'PASS' if min(low)>0 and lo>0 else 'INCONCLUSIVE'


def tests():
    assert classify(1,[0]*4,0,0)=='FAIL'
    assert classify(0,[0]*4,0,0)=='INCONCLUSIVE'
    assert classify(1,[0]*3,0,0)=='INCONCLUSIVE'
    assert classify(1,[1]*4,1,1)=='PASS'
    assert not intersect(390,0) and intersect(391,0)
    assert intersect(2009,0) and not intersect(2010,0)
    assert intersect(0,-1260) and not intersect(0,1260)
    test = [(v,0,0,v<1000) for v in [360,361,1080,1081]]
    assert common(test,1260,0)==(True,2,1)
    assert common([(t-1260,d,w,k) for t,d,w,k in test],0,-1260)==(True,2,1)
    # A candidate excluded from the restricted set can affect the
    # original ranking even when it is then removed from the scores.
    values = {-2340:3,-2160:2,1260:0,2160:1,2340:4}
    old = [m for m in pick(values,False) if m!=1260]
    new = pick({m:v for m,v in values.items() if m!=1260},False)
    assert old==[2160,-2160] and new==old+[-2340]
    assert complete_minute(2160,1440) and not complete_minute(2160,0)


def clock_checks(clocks,grid):
    choices = grid+[0]
    assert not any(complete_minute(m,v) for m,v in product(choices,repeat=2))
    pairs = set()
    for (a,(dep,x)),(b,(dep2,y)) in product(clocks.items(),repeat=2):
        if a==b or dep!=dep2:
            continue
        if any(complete_minute(x+m,y+v) for m,v in product(choices,repeat=2)):
            pairs.add((a,b))
    print('cross-encounter history/readout pairs same deployment',len(pairs))
    assert not pairs


def match(a,rows,hist,grid,scales,two_sided):
    out = {}
    for i,r in rows.items():
        d = {m:sum((x-y)**2/z for x,y,z in zip(hist[i,0],hist[i,m],scales) if z)
             for m in grid}
        left = a.graphs(r,0,False)
        for m in pick(d,two_sided):
            right = a.graphs(r,m,False)
            k = min(left[0],right[0])
            value = a.chance(left[0],left[2],k)-a.chance(right[0],right[2],k)
            out[i,m] = value,k,(common(r,m,0),common(r,0,m))
    return out


def reuse(out,arm):
    print('min_abs_offset history slots window any_fit retained_fit all_rows retained_rows encounters_any encounters_retained')
    for cut in [0,1260]:
        for side in [0,1]:
            r = [(i,z[2][side]) for (i,m),z in out.items() if abs(m)>=cut]
            a,b,c = zip(*(v for i,v in r))
            if side==0:
                expect = {'new':[(51,219),(24,163)],'known':[(48,207),(26,172)]}
                assert (sum(a),len(r))==expect[arm][int(cut>0)]
            print(cut,['control','reference'][side],len(r),sum(a),
                  sum(k>0 for k in b),sum(k>0 for k in c),sum(b),sum(c),
                  *(len({i for i,v in r if v[j]}) for j in (1,2)))


def summarize(a,b,arm,out,dates,labels,primary,old):
    scores = defaultdict(list)
    for (i,m),(d,k,shared) in out.items():
        scores[i].append((m,d))
        if primary:
            assert shared==((False,0,0),(False,0,0))
    votes = {i:mean(d for m,d in items) for i,items in scores.items()}
    avg = mean(votes.values())
    supported = sum(v[1]>=2 for v in out.values())
    print('encounters groups slots supported D',len(scores),len(dates),len(out),supported,a.points(avg))
    if old:
        section = (STUDY/'summary.txt').read_text(encoding='utf8').split(
            'ID group deployment controls(3) differences(3) mean in points')[1 if arm=='new' else 2]
        saved = [x.split() for x in section.splitlines() if re.match(r'^\d+ \d+ dep',x)]
        assert len(saved)==len(scores)
        for record in saved:
            i = int(record[0])
            assert [m for m,d in scores[i]]==list(map(int,record[3:6]))
            assert a.points(*(d for m,d in scores[i]),votes[i])==' '.join(record[6:])
        reuse(out,arm)
        return
    for w in [-1,1]:
        side = [d for (i,m),(d,k,s) in out.items() if m*w>0]
        print('side slots D',w,len(side),a.points(mean(side)) if side else 'none')
    if not primary:
        return
    print('ID group earlier later Qdifferences and mean in points')
    for i in sorted(scores):
        (m,d),(n,e) = scores[i]
        print(i,labels[i][0],m,n,a.points(d,e,votes[i]))
    lo,hi = a.interval(dates,votes)
    other = list(b.ci(dates,votes))
    assert abs(lo-other[0])+abs(hi-other[1])<1e-11
    print('D lower upper',a.points(avg,lo,hi))
    low = []
    for j,name in enumerate(('date','deployment','instrument','site')):
        values = {labels[i][j] for i in votes}
        if len(values)<2:
            continue
        d = [mean(v for i,v in votes.items() if labels[i][j]!=g) for g in values]
        low.append(min(d))
        print('omit',name,len(d),a.points(min(d),max(d)))
    decision = classify(supported, low, avg, lo)
    print(arm,decision)


def main(a,b):
    tests()
    b.check_files()
    rows,days,labels,excluded = a.inputs()
    scales = {}
    second_scales = {}
    clocks = {}
    for arm,depths,dates,info in b.panels():
        panel = {i:r for (k,i),r in rows.items() if k==arm and (k=='new' or i not in excluded)}
        assert panel.keys()==info.keys()
        assert a.components({i:days[arm,i] for i in info})==list(map(set,dates))
        assert all(labels[arm,i]==info[i][1:] for i in info)
        for r in b.read(b.TABLES/arm/'encounters.csv'):
            i = int(r['encounter'])
            if i in info:
                clocks[arm,i] = (r['deployment'],F(r['clock']))
        alt = b.fit_table(arm,info)
        features = {(i,m):a.history(r,m) for i,r in panel.items() for m in a.GRID+[0]}
        designs = {'original':a.GRID,'distance':[m for m in a.GRID if abs(m)>=2160]}
        for x in range(2160,2701,180):
            designs[x] = [-(x+180),-x,x,x+180]
        for name,grid in designs.items():
            print('panel design',arm,name)
            if arm=='new':
                scales[name] = [pvariance(features[i,m][j] for i in panel for m in grid)
                                for j in [0,1]]
            paired = isinstance(name,int)
            if paired and arm=='known':
                clock_checks(clocks,grid)
            result = match(a,panel,features,grid,scales[name],paired)
            ref,var = compare(b,depths,alt,grid,second_scales.get(name),paired)
            second_scales[name] = var
            assert scales[name]==var and result==ref, (arm,name)
            summarize(a,b,arm,result,dates,info,name==2160,name=='original')


if __name__=='__main__':
    with pinned() as (a,b):
        main(a,b)

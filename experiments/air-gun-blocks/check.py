"""Independent reconstruction of #5452 and fixed 7/14/21/28-day block audit."""
import argparse
import csv
import gzip
import hashlib
from datetime import date
from collections import defaultdict
from pathlib import Path
from statistics import mean
from math import sqrt

parser = argparse.ArgumentParser()
parser.add_argument('source', type=Path)
root = parser.parse_args().source
pins = (root / 'week-inputs.sha256').read_text().splitlines()
assert {s.split()[1] for s in pins} == {'minutes.csv.gz','laid.csv','starts-each.csv','stn7.csv.gz','told.txt'}
for pin in pins:
    digest, filename = pin.split()
    assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest

def records(filename):
    p = root / filename
    opener = gzip.open if filename.endswith('.gz') else open
    with opener(p, 'rt', newline='') as f:
        return list(csv.DictReader(f))

def tslot(d, h):
    h = h.replace(':', '')
    return date.fromisoformat(d).toordinal()*72 + (int(h[:2])*60+int(h[2:4]))//20

def at(r):
    return r['station'], tslot(r['day'], r['clock'])

def ishit(s, sea):
    return int(bool(s) and float(s) >= float(sea) + 14)

minute = defaultdict(list)
placed = defaultdict(list)
for r in records('minutes.csv.gz'):
    minute[at(r)].append((int(r['place']),int(r['minute']),ishit(r['whale'],r['sea'])))
for r in records('laid.csv'):
    placed[at(r)].append((int(r['place']),ishit(r['before'],r['sea']),ishit(r['after'],r['sea'])))
sea = []
for r in records('starts-each.csv'):
    d,h = r['first_with'].split('T')
    key = r['station'], tslot(d,h)
    m, p = minute.pop(key), placed.pop(key)
    assert sorted((a,b) for a,b,_ in m) == [(i,j) for i in range(-6,6) for j in range(11)]
    assert sorted(a for a,_,_ in p) == list(range(6))
    before, after = sum(c for a,b,c in m if a<0), sum(c for a,b,c in m if a>=0)
    assert (before,after) == (int(r['loud_before']),int(r['loud_with']))
    sea.append((key[1]//72,before/66,after/66,sum(b for a,b,c in p),sum(c for a,b,c in p)))
assert not minute and not placed

# Independent scanner over the full grid: no use of upstream weeks.py or its functions.
grid = defaultdict(dict)
for r in records('stn7.csv.gz'):
    g = grid[r['recorder'],r['day'][:4]]
    n = tslot(r['day'],r['clock'])
    state = int(r['shots'])
    if state==0 and r['loud'] and float(r['loud']) > 13:
        state=2
    assert n not in g
    g[n]=[state,int(r['whale'])/int(r['pieces'])]
bank = []
for g in grid.values():
    first,last = min(g),max(g)
    i=first
    # Bridge maximal runs of 2 with equal flanks, if length is 1 or 2.
    while i<=last:
        if g.get(i,[-1])[0]!=2:
            i+=1
            continue
        j=i
        while g.get(j,[-1])[0]==2:
            j+=1
        left,right=g.get(i-1,[-1])[0],g.get(j,[-1])[0]
        if j-i in (1,2) and left==right and left in (0,1):
            for k in range(i,j): g[k][0]=left
        i=j
    i=first
    while i<=last-11:
        if any(g.get(k,[-1])[0]!=0 for k in range(i,i+6)):
            i+=1
            continue
        j=i+6
        while j<i+10 and g.get(j,[-1])[0]==2:
            j+=1
        if j-i<=9 and all(g.get(k,[-1])[0]==1 for k in range(j,j+6)):
            bank.append((j//72,mean(g[k][1] for k in range(i,i+6)),mean(g[k][1] for k in range(j,j+6)),1,1))
            i=j+6
        else:
            i+=1
assert len(sea)==355 and len(bank)==23, (len(sea),len(bank))
print('starts',len(sea),len(bank),'dates',len({r[0] for r in sea}),len({r[0] for r in bank}))

def score(rows, adjusted):
    multiplier = sum(r[3] for r in rows)/sum(r[4] for r in rows) if adjusted else 1
    return 100 * (mean(r[2] for r in rows)*multiplier - .8*mean(r[1] for r in rows))

def estimate(rows, length, shift, adjusted):
    key = lambda row:(row[0]+shift)//length
    groups = sorted(set(map(key,rows)))
    if len(groups)<2: return len(groups),None,None
    deletion = [score([r for r in rows if key(r)!=g], adjusted) for g in groups]
    center = mean(deletion)
    se = sqrt((len(groups)-1)/len(groups)*sum((x-center)**2 for x in deletion))
    return len(groups),score(rows,adjusted),2.24*se

baseline=[]
bylen={}
for length in (7,14,21,28):
    out=[]
    for shift in range(length):
        deep, d, e=estimate(sea,length,shift,False)
        _, a,w=estimate(sea,length,shift,True)
        control,c,ce=estimate(bank,length,shift,False)
        if control<5 or deep<2:
            print('unsupported',length,shift,deep,control)
            continue
        penalty=max(0,c+ce)
        lower=a-w-penalty-.035*mean(r[1] for r in sea)/.3515
        upper=a-w-penalty-.025*mean(r[1] for r in sea)/.3525
        if length==7:
            if shift==0:sunday=penalty
            fixed=a-w-sunday-.035*mean(r[1] for r in sea)/.3515
            baseline.append(('Sun Sat Fri Thu Wed Tue Mon'.split()[shift],deep,control,d-e,penalty,fixed,lower,upper))
        out.append((shift,deep,control,lower,upper,d-e,penalty,w))
    if length==7:
        expected=(root/'weeks.txt').read_text().splitlines()[1:]
        got=[' '.join(map(str,row[:3]))+' '+' '.join(f'{v:.4f}' for v in row[3:]) for row in baseline]
        assert expected==got,(expected,got)
        print('All seven baseline origins agree with published output exactly at four decimals.')
    bylen[length]=out
    print('span',length,'eligible',len(out),'positive',sum(r[3]>0 for r in out),'criterion-not-met',sum(r[4]<=0 for r in out),'rounding-straddle',sum(r[3]<=0<r[4] for r in out))
    if out:
        print('min',min(out,key=lambda r:r[3]),'max',max(out,key=lambda r:r[3]))
        for row in out:print('  ',row[0],row[1],row[2],*(f'{v:.6f}' for v in row[3:]))

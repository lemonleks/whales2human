"""After the fact: the new rule on the T-4710 dates that suggested it. Standard library.

All 16 conflicts there passed the physical limits (conflicts.txt), so using witness 2
in each of them skips the 8 ms cutoff alone."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

OLD = Path(__file__).resolve().parent.parent/'buoy-votes'
RULES = ['old','new2','new1','first','second','median','last']


def read(name):
    with (OLD/name).open(newline='') as f:
        return list(csv.DictReader(f))


days,conflicts,either = defaultdict(list),[0]*len(RULES),0
for r,o in zip(read('predictions.csv'),read('outcomes.csv'),strict=True):
    if any(r[k]!=o[k] for k in ('file_date','target','anchor')):
        raise ValueError('Rows differ')
    if r['state']!='pair':
        continue
    clash = r['policy']=='conflict'
    r.update(old=r['both'],new1=r['first' if clash else 'both'],new2=r['second' if clash else 'both'])
    h = [int(o['state']=='valid' and abs(int(r[m])-int(o['detected']))<=64) for m in RULES]
    days[r['group']].append(h)
    if clash:
        conflicts = [a+b for a,b in zip(conflicts,h)]
        either += h[3] or h[4]
rate = [[F(sum(c),len(z)) for c in zip(*z)] for _,z in sorted(days.items())]
mean = lambda rows: [sum(c)/len(rows) for c in zip(*rows)]
gain = lambda rows,i: 100*float(mean(rows)[i]-max(mean(rows)[3:]))
print('rules',*RULES)
print('hits',*[sum(h[i] for z in days.values() for h in z) for i in range(len(RULES))])
print('in the 16 conflicts',*conflicts,'either witness',either)
for i,m in enumerate(RULES[:3]):
    left = [gain(rate[:k]+rate[k+1:],i) for k in range(len(rate))]
    print(m,f'gain {gain(rate,i):+.3f} points, leaving out a date {min(left):+.3f} to {max(left):+.3f}')

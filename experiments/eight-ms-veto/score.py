"""Compare the rules. Standard library only, from the committed tables."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = ['old','new2','new1','first','second','median','last']


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def pt(x):
    return f'{100*float(x):+.3f}'


def main():
    pairs = [r for r in read('predictions.csv') if r['state']=='pair']
    days = defaultdict(list)
    for r,o in zip(pairs,read('outcomes.csv'),strict=True):
        if any(r[k]!=o[k] for k in ('file_date','target','anchor')):
            raise ValueError('Rows differ')
        t = int(o['detected']) if o['state']=='valid' else None
        hits = {m:int(t is not None and abs(int(r[m])-t)<=64) for m in RULES}
        days[r['file_date']].append((r,o,hits))
    every = [z for d in days.values() for z in d]
    print('pairs',len(every),'dates',len(days),'outcomes',dict(sorted(Counter(o['state'] for _,o,_ in every).items())))
    print('date pairs apart',*RULES)
    rate = {}
    for d,z in sorted(days.items()):
        n = [sum(h[m] for _,_,h in z) for m in RULES]
        rate[d] = {m:F(k,len(z)) for m,k in zip(RULES,n)}
        print(d,len(z),sum(r['cause']=='apart' for r,_,_ in z),*n)
    mean = lambda m,skip=None: sum(v[m] for d,v in rate.items() if d!=skip)/(len(rate)-(skip is not None))
    print('total',len(every),sum(r['cause']=='apart' for r,_,_ in every),*[sum(h[m] for _,_,h in every) for m in RULES])
    print('equal dates, %',*[f'{100*float(mean(m)):.2f}' for m in RULES])
    print('by policy: trials and hits')
    for p in ('agree','first','second','neither','conflict'):
        z = [h for r,_,h in every if r['policy']==p]
        print(' ',p,len(z),*[sum(h[m] for h in z) for m in RULES])
    print('causes',dict(Counter(r['cause'] for r,_,_ in every if r['cause'])))

    apart = [r for r,_,_ in every if r['cause']=='apart']
    diff = lambda skip=None: mean('new2',skip)-mean('old',skip)
    left = [diff(d) for d in sorted(rate)] if len(rate)>1 else []
    enough = len(apart)>=10 and len({r['file_date'] for r in apart})>=3
    print('Q1 new2 - old',pt(diff()),'new1 - old',pt(mean('new1')-mean('old')),
          'random pick - old',pt((mean('new1')+mean('new2'))/2-mean('old')))
    print('   leaving out each date',*map(pt,left))
    print('   decision','inconclusive' if not enough else 'costly' if diff()>0 and min(left)>0
          else 'harmless or useful' if diff()<=0 else 'mixed across dates')
    gain = lambda m,skip=None: mean(m,skip)-max(mean(s,skip) for s in ('first','second','median','last'))
    left = [gain('new2',d) for d in sorted(rate)] if len(rate)>1 else []
    print('Q2 new2 - best single',pt(gain('new2')),'old - best single',pt(gain('old')))
    print('   leaving out each date',*map(pt,left))
    print('   decision','inconclusive' if len(every)<50 or len(rate)<5
          else 'passed' if gain('new2')>=F(1,20) and min(left)>0 else 'failed')


if __name__=='__main__':
    main()

"""Secondary replay: existing reviewed extractor plus independent totals algebra."""
import argparse
import collections
import math
from pathlib import Path
import runpy
import statistics

p=argparse.ArgumentParser()
p.add_argument('source', type=Path)
m=runpy.run_path(str(p.parse_args().source / 'weeks.py'))
sea, bank=list(m['deep']()), list(m['shallow']())

def calc(rows, length, shift, fix=False):
    blocks=collections.defaultdict(lambda:[0,0.,0.,0,0])
    for day,b,a,x,y in rows:
        v=blocks[(day+shift)//length]
        v[0]+=1; v[1]+=b; v[2]+=a; v[3]+=x; v[4]+=y
    total=[sum(v[j] for v in blocks.values()) for j in range(5)]
    def D(v):
        n,b,a,x,y=v
        return 100*(a*(x/y if fix else 1)-.8*b)/n
    n=len(blocks)
    deleted=[D([a-b for a,b in zip(total,v)]) for v in blocks.values()]
    width=2.24*math.sqrt((n-1)/n*sum((x-statistics.mean(deleted))**2 for x in deleted))
    return n,D(total),width
for L in (7,14,21,28):
    vals=[]
    def low(shift):
        t,u=calc(sea,L,shift,True),calc(bank,L,shift)
        return t[1]-t[2]-max(0,u[1]+u[2])-.035*statistics.mean(r[1] for r in sea)/.3515
    for k in range(L):
        if calc(bank,L,k)[0]>=5:
            vals.append((low(k),k))
    print(L,len(vals), min(vals),max(vals), 'all positive',all(x>0 for x,k in vals))

"""Check the lag contrast without using study.py, score.py or either reader."""
import csv
from pathlib import Path
import sys

import numpy as np


def audit(split):
    key,n={'dev':(62470531,12),'test':(91384761,500)}[split]
    with np.load(split+'.npz',allow_pickle=False) as a:
        y=a['label']
        clock=a['truth']
        assert np.array_equal(a['why']==0,y>=0)
        assert np.all(a['gate'][y>=0]) and np.all(a['num'][y>=0]==1)
        assert np.all(a['tie'][y>=0]==0)
    # Derive the schedules directly from the saved plan. Ties round to even.
    forward=[(35,45,55,65),(42,48,52,58)]
    forms=[g for gaps in forward for g in (gaps,gaps[::-1])]
    forms= forms+[(a,c,b,d) for a,b,c,d in forms]
    for i in range(n):
        def draw(j):
            return np.random.default_rng([key+j,i])
        t=min(int(draw(1).integers(620,681)),871-int(draw(3).integers(62,248)))
        jitter=[0,*draw(2).integers(-16,17,size=3).tolist(),0]
        for j,duration in enumerate([198,200,202]):
            for f,gaps in enumerate(forms):
                expected=[t+round(sum(gaps[:p])*duration*2/25)+jitter[p] for p in range(5)]
                assert clock[i,j,f].tolist()==expected

    # Compare every row of the external scalar recount.
    def rows(name):
        with Path(split+'-'+name+'.txt').open(encoding='utf-8-sig',newline='') as f:
            return list(csv.reader(f))
    main=rows('omissions')
    assert main==rows('independent') and len(main)==361
    print('All',n*24,'schedules and 360 rows x 21 fields verified.')
    diffs=[]
    table=np.zeros((2,2),dtype=int)
    for i in range(n):
        total=0
        for direction in (2,3):
            for deletion in (4,5):
                row=5+5*direction+deletion
                earlier=int(y[i,-1,4+1,row]!=-1)
                later=int(y[i,-1,8+1,row]!=-1)
                table[earlier,later]+=1
                total+=earlier-later
        diffs.append(total)
    print('Rows absent/issued at 4, columns absent/issued at 8:',table.tolist())
    assert table.sum()==4*n
    for lag,s in [(4,table[1].sum()),(8,table[:,1].sum())]:
        assert sum(int(x[4])+int(x[5]) for x in main[1:] if
                   x[0:3]==['202',str(lag),'P5'] and x[3] in ['4','5'])==s
    # Draw once, count multiplicities of whole backgrounds within each stratum.
    rng=np.random.default_rng(38571241)
    draws=rng.integers(n//2,size=(2,10000,n//2))
    changes=np.array(diffs).reshape(-1,2).T
    dist=np.zeros(10000,dtype=int)
    for h in range(2):
        weights=np.stack([np.bincount(r,minlength=n//2) for r in draws[h]])
        dist+=weights@changes[h]
    dist.sort()
    # Linear interpolation at 9999*0.025 and 9999*0.975.
    low=(dist[249]+39*dist[250])/40
    high=(39*dist[9749]+dist[9750])/40
    print('Difference and limits in percentage points:',*(v*25/n for v in (sum(diffs),low,high)))
    print('Omit one:',(sum(diffs)-max(diffs))*25/(n-1),(sum(diffs)-min(diffs))*25/(n-1))
    print('Pass:',sum(diffs)*100>=8*n and low>0)


if __name__=='__main__':
    assert __debug__
    audit(sys.argv[1])

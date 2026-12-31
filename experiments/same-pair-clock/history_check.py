"""Independent check of old vs fresh, using the trace verified from both readers."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import runpy
import sys
from statistics import mean

import numpy as np


def main(folder,trace):
    check = runpy.run_path(str(Path(__file__).with_name('verify.py')))
    meta,_,_ = check['pinned'](folder)
    rates = {(r['recording'],int(r['whale']),int(r['minute'])):
             (float(r['depth']),float(r['rate']))
             for table in meta.values() for r in table if r['rate']}
    with trace.open() as f:
        lines = [r for r in csv.reader(f,delimiter='\t') if len(r)>15]
    for v in ('A','B'):
        for old in (15,16):
            selected = [r for r in lines if r[0]==v]
            count = Counter(tuple(r[1:5]) for r in selected)
            n = Counter(k[1] for k in count)
            z = []
            ix = defaultdict(list)
            for r in selected:
                name,rec = r[1:3]
                target,t,a = map(int,r[3:6])
                p,y,x = map(float,r[8:11])
                cells = [rates[rec,target,m] for m in (t-2,t-1) if (rec,target,m) in rates]
                depth,rate = [mean(q) for q in zip(*cells)]
                d = depth/500
                w = 1/(n[rec]*count[tuple(r[1:5])])
                if name!='2018-2019':
                    ix[rec,target,a].append(len(z))
                z.append([1,p,rate,d,min(d,.6),d*d,d*rate,float(r[old]),x,y,w,name=='2018-2019'])
            data = np.asarray(z)
            train = data[:,-1]==1
            X,Y,W = data[:,:9],data[:,9],data[:,10]
            def fit(cols):
                M = X[:,cols]
                H = (M[train].T*W[train])
                return M @ np.linalg.solve(H@M[train],H@Y[train])
            f,g = fit([8]),fit([7])
            w = W*(~train)
            base = w@(Y*Y)
            prior = w@((X[:,1]-g)**2-(X[:,1]-f)**2)
            move = 2*w@((Y-X[:,1])*(f-g))
            free = 0
            for j in ix.values():
                for a in j:
                    for b in j:
                        free += w[a]*w[b]/sum(w[j])*((Y[a]-g[b])**2-(Y[a]-f[b])**2)
            errors = []
            for extra in ([],[7],[8],[7,8]):
                err = Y-fit(list(range(7))+extra)
                errors.append(np.sqrt(w@(err*err)/sum(w)))
            print(v,'early' if old==15 else 'late','gap prior movement reassigned',
                  *(f'{100*x/base:.8f}' for x in (prior+move,prior,move,free)))
            print('history old current both',*(f'{x:.6f}' for x in errors))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

"""Cross-check fractional ages against the separate raw reader and least squares fits."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rawcheck import archives, prep, OLD, NEW, panel, measure, predictions


def run(late,early,osf,root):
    values=np.genfromtxt(root/'continuum.csv',names=True,delimiter=',')
    assert all(np.isfinite(values[k]).all()for k in values.dtype.names)
    assert np.all(values['derivative']<0)
    assert max(values['upper'])<1
    intervals=values[values['radius']>0]
    special=values[values['radius']==0]
    assert np.array_equal(intervals['d'],np.arange(30000,90000))
    assert np.all(intervals['radius']==.0005) and np.all(intervals['center']==.0005)
    assert set(special['d'])=={32000,53800,63000,78800,85000}
    assert min(values['upper']-values['point'])>0
    v=np.genfromtxt(root/'cross.csv',names=True,delimiter=',')
    u=intervals['upper'].copy()
    u[special['d'].astype(int)-30000]=special['upper']
    assert min(u-v['early_oracle'])>0
    a=archives(late,early,osf)
    old=prep(a,OLD);new=prep(a,NEW)
    def check_one(t):
        b=panel(old,t)
        c=panel(new,t)
        return len(b),measure(b,*predictions(b,c))[1]
    idx=np.argmax(values['upper'])
    where=int(values['d'][idx])
    shifts=sorted({30000,89999,where,where-1,where+1,80459,80488,81179,63668,81459}|
                  set(map(int,special['d']))|set(range(30000,90000,1000)))
    error=[]
    for x in special:
        n,best=check_one(int(x['d']))
        assert n==x['n']
        error.append(abs(best-x['point']))
    inside=0
    for d in shifts:
        x=intervals[d-30000]
        for plus in (.125,.5,.875):
            n,best=check_one(d+plus)
            assert n==x['n'] and best<=x['upper'],(d,plus,n,best,x)
            inside+=1
            if plus==.5:
                error.append(abs(best-x['point']))
    assert max(error)<1e-8
    return dict(cells=len(intervals),isolated=special['d'].astype(int).tolist(),
                max_pct_bound=float(values['upper'][idx]),near_ms=where,
                least_negative_slope_at_1=float(values['derivative'].max()),
                fractional_tests=inside,isolated_tests=len(special),
                most_error=float(max(error)),max_depth=int(max(values['depth'])))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    for n in ['late','early','osf','root']:cli.add_argument(n,type=Path)
    print(json.dumps(run(*vars(cli.parse_args()).values()),indent=1,allow_nan=False))

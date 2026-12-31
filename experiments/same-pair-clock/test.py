"""Exhaustive integer couplings in small examples and boundary checks."""
from itertools import permutations
from pathlib import Path
from random import Random
import runpy

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name('score.py')))
rng = Random(21)
for n in range(1,5):
    for _ in range(10):
        y = [rng.randrange(-5,6) for i in range(n)]
        x = [rng.randrange(-5,6) for i in range(n)]
        w = [rng.randrange(1,3) for i in range(n)]
        xs = np.repeat(x,w).tolist()
        ys = np.repeat(y,w).tolist()
        losses = [sum((a-b)**2 for a,b in zip(ys,v)) for v in set(permutations(xs))]
        for rev,goal in [(True,max(losses)),(False,min(losses))]:
            assert s['extreme'](y,x,w,rev)==goal
        independent = sum((a-b)**2 for a in ys for b in xs)/len(xs)
        assert abs(sum(losses)/len(losses)-independent)<1e-10
r = s['R']
assert r['older']({0:1,1:3,2:4,4:7,5:4},6)==((2,2.),(3,3.5))
assert r['older']({1:12,4:4},5)==((2,12.),)
assert r['window']({},1) is None
assert r['bearing']([-179,178,180])==180
print('40 exact coupling tests, missingness and bearing passed')

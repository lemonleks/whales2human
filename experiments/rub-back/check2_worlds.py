"""Second reviewer: do the made-up worlds of rub.py carry as much information as the real runs?
Usage: python3 -I check2_worlds.py RUB.PY feb.xlsx   (uses the author's generator on purpose)"""
import importlib.util, sys
sys.dont_write_bytecode = True
import numpy as np
def L(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
rub=L('rub',sys.argv[1]); rows=rub.read(sys.argv[2]); runs,_=rub.runs_of(rows)
def info(rs):
    big=[r for r in rs if 0<r['g'].sum()<len(r['g']) and len(r['g'])>2]
    return len(big), sum((np.diff(r['t'])<=60).sum() for r in big), sum(0<r['g'].sum()<len(r['g']) for r in rs)
print('real runs>=3 touches with both givers, scored steps in them, runs with both givers',tuple(map(int,info(runs))))
for sp in (4,1,.5,.3):
  for a in (0,.2,.3):
    rng=np.random.default_rng(9); z=np.array([info(rub.makeup(runs,rng,answer=a,spread=sp)) for _ in range(1000)])
    print(sp,a,z.mean(0).round(1),'share of worlds with as few runs / steps / both-giver runs',(z<=np.array(info(runs))).mean(0).round(3))

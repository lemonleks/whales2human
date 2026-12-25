# how well does the 1 to 5 km row see an answer given only by neighbours within 5 km (made-up worlds)
import sys, importlib.util, numpy as np
sp=importlib.util.spec_from_file_location('leaps',sys.argv[1]); L=importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
G,_,_=L.prepare(L.load(sys.argv[2])); r=np.random.default_rng(5); pool=[(t-t[0],k) for g in G for t,k in L.bouts(g.ev,g.kd)]
for q in (0,.2,.3,.4):
    L.FAR=5.; W=[L.world(G,r,pool,plant=q) for _ in range(200)]
    for d in ((0,5),(0,10)):
        J=[L.judge(L.measure(G,w,dist=d)[0],r,499) for w in W]
        print('set off within 5 km',q,'row',d,'chances',np.median([j['n'] for j in J]),'p<=.05',np.mean([j['p']<=.05 for j in J]),'NO',np.mean([j['verdict']=='NO' for j in J]),'extra',round(float(np.median([j['extra'] for j in J])),3),flush=True)

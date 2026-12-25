"""Self-check on made-up whales: deaf ones score zero, planted ones do not, a missed slow click is filled"""
import numpy as np
import beat as B
rng=np.random.default_rng(1)
assert np.allclose(B.fill(np.array([0,6,18.]),6),[0,6,12,18])
assert np.allclose(B.phase(np.array([-1,0,3,9,12.]),np.array([0,6,12.]))[1:4],[0,.5,.5]) and np.isnan(B.phase(np.array([-1.,13]),np.array([0,6,12.]))).all()
def world(n=250,size=0.,lost=0.):
    C=[]
    for k in range(n):
        g=rng.uniform(5,7); s=20+np.cumsum(g*np.exp(rng.normal(0,.07,rng.integers(6,14)))); ici=rng.uniform(.5,1.); t=np.cumsum(ici*np.exp(rng.normal(0,.06,300)))
        if size or lost: t=B.plant(t,s,rng,size,lost)
        t=t[(t>s[0]-3)&(t<s[-1]+3)]; t=t[rng.random(len(t))>.1]
        C.append(dict(day=str(k//3),hunt=t,slow=s)); C[-1]['week']=k//12
    return C
B.DRAWS=100
for name,kw in (('nothing',{}),('nothing',{}),('20 ms later',dict(size=.02)),('40 ms later',dict(size=.04)),('silence after 1 in 5',dict(lost=.2))):
    C=world(**kw); w=np.array([c['week'] for c in C])
    for k,c in enumerate(C): c['key']=k
    T=B.totals(C); r=[B.judge(T,B.totals(C,how=(h,)),w,j) for j,h in enumerate(B.PLANT)]
    print(f"{name:22s}",*(f"{a}: {x[0]:9s} {x[1]:+.3f} ± {x[2]:.3f} p {x[3]:.3f}, planted adds {x[4]:+.3f} ± {x[5]:.3f} |" for a,x in zip(('delay','pause'),r)))
    if name.startswith('40'): assert r[0][0]=='yes'
    if name=='nothing': assert r[0][0]!='yes' and r[1][0]!='yes'

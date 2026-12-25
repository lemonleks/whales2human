"""Points of @DenisSergeevitch's review: peaks of one or two days, and Maury apart from the Census.
Uses the author's moon.py. usage: python -I narrow.py aowl_20250916.txt"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import moon as m, numpy as np
day,cat,_,parts=m.load(sys.argv[1]); fs=m.false_months(600); rng=np.random.default_rng(9)
for n,T in zip(('Maury','Census'),parts):
    N=m.Noise(np.array([T.fit(('sperm',),f,(i*7.3)%m.SYN)['sperm'][0] for i,f in enumerate(fs)])); r=T.fit(('sperm',))['sperm']
    print(n,'days',r[1],'b',np.round(r[0],3),'p %.3f swing %.1f%% limit %.1f%%'%(N.p(r[0])[0],100*m.swing(r[0]),100*m.swing_limit(r[0],N.V)),flush=True)
N=m.Noise(np.array([day.fit(('sperm',),f,(i*7.3)%m.SYN)['sperm'][0] for i,f in enumerate(fs)]))
print('extra sperm whale days only within a peak centred on full moon, 200 trials with false months')
for days,up in((1,.2),(1,.3),(1,.5),(1,1.),(2,.2),(2,.3),(2,.5)):
    a=n=0
    for _ in range(200):
        f=rng.choice(fs); o=rng.random()*m.SYN
        keep=lambda psi:(abs(psi/(2*np.pi)%1-.5)<days/2/m.SYN)|(rng.random(len(psi))<1/(1+up))
        r0=day.fit(('sperm',),f,o)['sperm']; r=day.fit(('sperm',),f,o,{'sperm':keep})['sperm']; sc=r0[1]/r[1]
        if N.p(r[0],sc)[0]<.05: a+=1
        elif m.swing_limit(r[0],N.V*sc)<.2: n+=1
    print(f'  {days} day(s), {100*up:.0f}% more: found {a/2:.1f}%, wrong NO {n/2:.1f}%',flush=True)

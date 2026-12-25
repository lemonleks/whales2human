"""crowded.py five.npz: the drop at MC and GC by how many clicks a five-minute bin holds. Analysts of Scripps had removed what is not sperm whale by hand. Not planned"""
import sys,numpy as np
rng=np.random.default_rng(9); F=sys.argv[1]; z=np.load(F); sys.argv=['gulf.py',F]; import gulf
for k in ('MC','GC','DT'):
    a=z[k]; ok=np.isfinite(a[:,1])&(a[:,0]>=240); r=a[:,1]/a[:,0]; c=gulf.wrap(gulf.t%24-gulf.sun(k)[0]); day=((gulf.t-gulf.sun(k)[0]+12)//24).astype(int); N=day.max()+1
    print(k,'clicks a second in bins with clicks, 10, 50, 90%%: %.2f %.2f %.2f'%tuple(np.percentile(r[ok&(r>0)],[10,50,90])))
    for nm,lo,hi in (('any click',0,1e9),('up to 1 a second',0,1),('1 to 2',1,2),('2 to 4',2,4),('more than 4',4,1e9)):
        x=[]; pos=ok&(r>lo)&(r<=hi)
        for u,v in ((-.7,-.1),(-2.2,-1.4),(.7,1.5)): w=(c>u)&(c<v); x+=[np.bincount(day[w&pos],minlength=N),np.bincount(day[w&ok],minlength=N)]
        x=np.array(x,float).T; m=len(x)//7; s=x[:m*7].reshape(m,7,6).sum(1)[rng.integers(0,m,(4000,m))].sum(1); f=lambda s:s[...,0]/s[...,1]/((s[...,2]/s[...,3]+s[...,4]/s[...,5])/2)-1
        t=x.sum(0); print('  %-18s %+.0f%% (%+.0f to %+.0f), heard in %.1f%% of bins at the sides'%(nm,100*f(t),*100*np.nanpercentile(f(s),[2.5,97.5]),50*(t[2]/t[3]+t[4]/t[5])))

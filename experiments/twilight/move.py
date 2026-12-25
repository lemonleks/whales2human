"""move.py gps.csv etopo.csv: exploratory, after surface.py. Do the tagged whales move to deeper or shallower water, or faster, around sunrise?"""
import sys,numpy as np
sys.argv=[sys.argv[0],*sys.argv[1:3]]
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): import surface as S
v={}
for w in sorted(set(S.wh)):
    p=np.array(sorted(S.W[w])); m=S.wh==w; days=np.unique(S.day[m]); s,sr=S.s[m],S.sr[m]
    for d in days:
        r=np.median(sr[S.day[m]==d])+24*d; at=lambda h:(np.interp(r+h,p[:,0],p[:,1]),np.interp(r+h,p[:,0],p[:,2]))
        if np.min(abs(p[:,0]-r))>1.5 or r-4<p[0,0] or r+4>p[-1,0]: continue
        for h in range(-10,11,1):
            a=at(h-1.); b=at(h+1.); la,lo=at(h); km=np.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*111.2*np.cos(np.radians(la))); g=[-S.Z[S.near(S.ela,np.array([x[0]]))[0],S.near(S.elo,np.array([x[1]]))[0]] for x in (a,b)]
            v.setdefault(h,[]).append((km/2,g[1]-g[0],-S.Z[S.near(S.ela,np.array([la]))[0],S.near(S.elo,np.array([lo]))[0]]))
print('hour from sunrise: mornings, km per hour over two hours, change of the bottom depth over two hours (m, with error), median bottom')
for h in sorted(v): x=np.array(v[h]); print('%+3d %4d  %.2f  %+4.0f (%.0f)  %.0f'%(h,len(x),x[:,0].mean(),x[:,1].mean(),x[:,1].std()/len(x)**.5,np.median(x[:,2])))

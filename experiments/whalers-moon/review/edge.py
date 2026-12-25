"""Edge of the catch charts: the first and last day of every voyage are catch days by construction.
Uses the author's moon.py. usage: python -I edge.py aowl_20250916.txt"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import moon as m, numpy as np
np.set_printoptions(suppress=True,linewidth=150)
day,cat,info,_=m.load(sys.argv[1])
e=np.r_[True,np.diff(cat.v)!=0]; e|=np.r_[np.diff(cat.v)!=0,True]; print('edge days',e.sum(),'with sperm',int(cat.y['sperm'][e].sum()))
cut=m.Table(cat.v[~e],cat.t[~e],{k:a[~e] for k,a in cat.y.items()})
bs=day.fit(('sperm',))['sperm'][0]
def joined(S,C,bt):
    Vs,Vt=S.T@S/600,C.T@C/600; W=np.linalg.inv(np.linalg.inv(Vs)+np.linalg.inv(Vt)); G=W@np.linalg.inv(Vs); H=np.eye(4)-G
    B=S@G.T+C@H.T; b=G@bs+H@bt; N=m.Noise(B); sd=np.sqrt(np.diag(N.V)); z=b/sd
    print('    joined b',np.round(b,4),'z',np.round(z,2),'p %.4f'%N.p(b)[0],'swing %.1f%% limit %.1f%%'%(100*m.swing(b),100*m.swing_limit(b,N.V)),
          'false months with any term as large %.3f'%(abs(B/sd).max(1)>=abs(z).max()).mean())
    print('    claim of 1959',m.spring(bs,bt,m.Noise(S),m.Noise(C)))
for nm,T in(('as scored',cat),('first and last date dropped',cut)):
    fs,S,O,C=m.noise(day,T,600); r=T.fit(('sperm',))['sperm']; Nt=m.Noise(C); d=C.mean(0); w=np.linalg.solve(Nt.V,bs)
    pr=C@w; print(nm,'| days used',r[1],'b',np.round(r[0],4),'false-month mean',np.round(d,4),'SD',np.round(np.sqrt(np.diag(Nt.V)),4),
      '| step 2 p %.4f'%Nt.along(r[0],bs),'share of false months pointing as far %.3f'%(pr>=r[0]@w).mean(),'| own p %.3f limit %.1f%%'%(Nt.p(r[0])[0],100*m.swing_limit(r[0],Nt.V)),flush=True)
    joined(S,C,r[0])

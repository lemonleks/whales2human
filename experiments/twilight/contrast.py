"""contrast.py pieces: each place over 1,100 m and less against S1 and S3 over 1,375 m and more, and the drop by the pace of the clicks. Not planned, after a review of @crimeacs"""
import sys,numpy as np
from hole import load
rng=np.random.default_rng(7); DEEP=['dep03_s3','dep04_s3','dep01_s1','dep02_s1','dep03_s1']
SH={'S6, 685 m':['s6-near/dep01_s6','s6-near/dep02_s6','s6-near/dep03_s6','s6-near/dep04_s6'],'S3, 712 m':['dep01_s3','dep02_s3'],'S9, 1,067 m':['dep02_s9_2']}
def days(names,has,keep=lambda r:True):
    D=load([sys.argv[1]+'/'+n+'.csv' for n in names]); x=[]
    for k in sorted(D):
        v=[[has(r) for r in part if keep(r)] for part in D[k]]
        if all(v): x.append([np.mean(q) for q in v])
    return np.array(x)
def rel(x): return x[:,1].mean()/((x[:,0].mean()+x[:,2].mean())/2)-1
def boot(x,n=10000):   # blocks of seven mornings
    b=len(x)//7; s=x[:b*7].reshape(b,7,3).sum(1)[rng.integers(0,b,(n,b))].sum(1); return s[:,1]/((s[:,0]+s[:,2])/2)-1
q=lambda v:tuple(100*np.percentile(v,[2.5,97.5])); pace=lambda r:float(r['sperm'])/float(r['sec'])
T=[('3 clicks or more (the rule)',lambda r:float(r['sperm'])>=3,lambda r:True),('1 click or more',lambda r:float(r['sperm'])>=1,lambda r:True),('6 clicks or more',lambda r:float(r['sperm'])>=6,lambda r:True),
   ('without pieces with dolphins',lambda r:float(r['sperm'])>=3,lambda r:float(r['high'])<10),('3 clicks or more, at most 4 a second',lambda r:float(r['sperm'])>=3 and pace(r)<=4,lambda r:True),('more than 4 clicks a second',lambda r:pace(r)>4,lambda r:True)]
for nm,has,keep in T:
    d=days(DEEP,has,keep); B=boot(d); print('%s\n  %-14s %+.0f%% (%+.0f to %+.0f), %d mornings'%(nm,'deep',100*rel(d),*q(B),len(d)))
    for p,l in SH.items(): a=days(l,has,keep); A=boot(a); print('  %-14s %+.0f%% (%+.0f to %+.0f), minus deep %+.0f points (%+.0f to %+.0f), %d mornings'%(p,100*rel(a),*q(A),100*(rel(a)-rel(d)),*q(A-B),len(a)))

"""Planned rows 4 and 5, and rows chosen after the score (marked). usage: rows.py global.csv"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import companions as M
from companions import *
d=load(sys.argv[1]); Y=d['Y']; g=usual(d,Y); R=company(d,Y,g); al,su=rows(d,Y,R,1.),rows(d,Y,R,.15)
def line(nm,k):
    o=[]
    for r in(al,su):
        q=r[k(r)]; a=q[:,3]==1; b,s1,s2=clogit(d,q,g); s=max(s1,s2); o.append(f'{q[a,2].sum():3d}/{a.sum():4d} against {q[~a,2].sum():3d}/{(~a).sum():4d}, ratio {math.exp(b):.2f} ({math.exp(b-1.96*s):.2f} to {math.exp(b+1.96*s):.2f})')
    print(f'{nm:34s} all rows {o[0]} | sure absences {o[1]}')
line('all',lambda r:r[:,0]>=0); print('PLANNED: each family left out as the one that comes, each ship left out')
for j,f in enumerate(d['fam']): line('without '+f,lambda r:r[:,1]!=j)
for v in sorted(set(d['v'])): line('without ship '+v,lambda r:d['v'][r[:,0]]!=v)
print('PLANNED: two halves of the years'); line('2005 to 2015',lambda r:d['yr'][r[:,0]]<=2015); line('2016 to 2022',lambda r:d['yr'][r[:,0]]>2015)
print('PLANNED: families seen at another ship in the 72 h before the haul')
E=np.array([bool((Y[:,b]&(d['v']!=d['v'][i])&(d['T']<=d['T'][i])&(d['T']>=d['T'][i]-72)).any()) for i,b,*_ in al]); e={(i,b) for (i,b,*_),x in zip(al,E) if x}; inn=lambda r:np.array([(i,b) in e for i,b,*_ in r]); line('seen elsewhere just before',inn); line('not seen elsewhere',lambda r:~inn(r))
print('AFTER THE SCORE: time to the next haul'); gp=d['gap']; line('under 6 h',lambda r:gp[r[:,0]]<6); line('6 h and more',lambda r:gp[r[:,0]]>=6)
print('AFTER THE SCORE: other limits for usual company')
for L in(1.2,2.): M.LIM=L; al,su=rows(d,Y,R,1.),rows(d,Y,R,.15); line(f'limit {L}',lambda r:r[:,0]>=0)

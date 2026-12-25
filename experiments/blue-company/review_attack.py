"""Attacks on T-2857 by the reviewing agent, all chosen after the score.   python3 -I review_attack.py BLUE SPERM   (numpy, uses blue.py)
How far from its first place A is seen again in both species, the reading of the plan on later days near that place, the size of the first sighting,
and planted fakes for the check "in one sighting again"."""
import sys,os,importlib.util,numpy as np,collections as C
s=importlib.util.spec_from_file_location('blue',os.path.join(os.path.dirname(os.path.abspath(__file__)),'blue.py')); b=importlib.util.module_from_spec(s); s.loader.exec_module(b); y,c=b.y,b.c
S=b.table('sperm',sys.argv[2]); B=b.table('blue',sys.argv[1]); rng=np.random.default_rng(3); R={}
def dist(X,name):
    for w,(lo,hi) in b.WINS.items():
        r=y.cases(X,lo,hi); q=[];nn=[]
        for d,a,*_ in r:
            for e in X.dates[a]:
                if lo<=e-d<=hi and (z:=y.apart(X,a,d,a,e)) is not None: q.append(z); nn.append(len({k for k in X.day[e]}))
        q=np.array(q); print(name,w,'later days with a place',len(q),'km from first place: median %.0f, quartiles %.0f %.0f'%(np.median(q),*np.percentile(q,[25,75])),'share within 8 km %.2f, 30 km %.2f, 100 km %.2f'%tuple((q<k).mean() for k in (8,30,100)),'names that day median',np.median(nn),flush=True)
b.use('sperm'); XS=c.Data(S); fs=c.families(XS); dist(XS,'sperm')
for a,z in ((0,8),(8,30),(30,100),(100,9999)): y.line(f'sperm years, A next seen {a}-{z} km',y.cases(XS,251,99999,keep=lambda x,d,e:(k:=y.apart(XS,x,d,x,e)) is not None and a<=k<z),fs,rng)
b.use('blue'); X=c.Data(B); f=c.families(X); dist(X,'blue')
for a,z in ((0,8),(0,30)): y.line(f'blue years, A next seen {a}-{z} km',y.cases(X,251,99999,keep=lambda x,d,e:(k:=y.apart(X,x,d,x,e)) is not None and a<=k<z),f,rng)
placed=lambda a,d,e:(a,e) in X.pos; one=lambda x,u,e:u in X.day[e] and b.same(X.day[e][x],X.day[e][u])
# size of the first sighting shared
size=C.Counter()
for d,v in X.day.items():
    for w,u in v.items():
        for h,p,*_ in {(i[0],i[1]) for i in u}: size[d,h,p]+=1
def sm(lim,small):
    M=b.mates(X)
    def g(d,a,u):
        k=M(d,a,u)
        if k=='near':
            z=min(size[d,i[0],i[1]] for i in X.day[d][a] for j in X.day[d][u] if i[0]==j[0] and i[1]==j[1])
            return k if (z<=lim)==small else None
        return k
    return g
for lab,k in (('all',b.mates(X)),('two names in first sighting',sm(2,True)),('three or more',sm(2,False))): y.line('days, one sighting again own-nb, '+lab,y.cases(X,1,14,kind=k,keep=placed,seen=one),f,rng); y.line('   there again own-nb, '+lab,y.cases(X,1,14,kind=k),f,rng)
# planted fakes for the check after the score
SK=y.skeleton(sorted(B,key=lambda r:(r[1],-1 if r[2] is None else r[2],r[3])))
for soc in ('corners','corners with regulars','corners for a stay','pairs of a year'):
    P=[];hit=0
    for i in range(40):
        Z=c.Data(b.made_up('blue',SK,soc,np.random.default_rng([77,i]))); ff=c.families(Z)
        r=y.cases(Z,1,14,kind=b.mates(Z),keep=lambda a,d,e:(a,e) in Z.pos,seen=lambda x,u,e:u in Z.day[e] and b.same(Z.day[e][x],Z.day[e][u]))
        P.append(c.estimate(r)[:3]); hit+=y.wide(r,ff,1000,np.random.default_rng([78,i]),y.points,.01)[0][0]>0
    P=np.array(P); print('made-up',soc,'one sighting again: mean',P.mean(0).round(4),'max diff %.3f'%P[:,0].max(),'99% range above zero',hit,'of 40',flush=True)
for k,t in (('sperm',S),('blue',B)):
    b.use(k); X=c.Data(t); f=c.families(X)
    for hi in (8,30): R[k,hi]=y.cases(X,251,99999,keep=lambda x,d,e:(z:=y.apart(X,x,d,x,e)) is not None and z<hi),f,X
for hi in (8,30):
    for k in ('sperm','blue'): y.line(f'{k} years, only later days with A within {hi} km of its first place',R[k,hi][0],R[k,hi][1],rng,10000,.025)
    print('   READING of the plan on these days:',b.reading(R['blue',hi][0],R['blue',hi][1],R['sperm',hi][0],R['sperm',hi][1],10000,rng))

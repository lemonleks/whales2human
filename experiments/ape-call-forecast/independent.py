# independent of ape.py: reads the spreadsheet, own rules typed from plan.md, sandwich errors + wild bootstrap by day
import zipfile,sys,re,numpy as np, xml.etree.ElementTree as E
z=zipfile.ZipFile(sys.argv[1]);ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
ss=[''.join(t.text or '' for t in si.iter(ns+'t')) for si in E.fromstring(z.read('xl/sharedStrings.xml'))]
def ci(ref):
    n=0
    for ch in re.match('[A-Z]+',ref)[0]: n=n*26+ord(ch)-64
    return n-1
M=[]
for row in E.fromstring(z.read('xl/worksheets/sheet2.xml')).iter(ns+'row'):
    d={}
    for c in row:
        v=c.find(ns+'v')
        if v is not None: d[ci(c.get('r'))]=ss[int(v.text)] if c.get('t')=='s' else v.text
    M.append([d.get(j,'') for j in range(343)])
h=M[0];D=np.array(M[1:],object);col={n:i for i,n in enumerate(h)}
Y=lambda n:(D[:,col[n]]=='yes')
a='Behaviour_audience_2_min_';c='Behaviour_caller_time_voca__';e='External_event_time_call_'
ok=Y(a+'Keeps_Keeps')|Y(a+'Stops_Stops')
y=np.zeros(len(D),bool)
for n in h:
    if n.startswith(a+'Starts_') and n not in(a+'Starts_Starts',a+'Starts_Vocalization'): y|=Y(n)
def pr(*x):
    o=np.zeros(len(D),bool)
    for n in x: o|=Y(a+'Keeps_'+n)|Y(a+'Stops_'+n)
    return o
A=[pr('Any_movement'),pr('Feeding'),pr('Resting'),pr('Builds_nest','Resting_nest'),pr('Grooming'),pr('Playing'),pr('Mother.infant')]
C=[Y(c+n) for n in('Any_movement','Feeding','Resting','Builds_nest','Involved_grooming','Any_display')]
s=np.zeros(len(D),bool)
for n in('Receives_agonism','Gives_agonism','Gives_affiliation_F','Gives_affiliation_M','Plays','Mother.infant','GG.rubbing_F','Sex','Mounting','Approaches_F'): s|=Y(c+n)
V=[Y(e+n) for n in('Soft_call_same_party','Loud_call_same_party','Loud_call_other_party','Food','Encounter','Disturbance','Thunder_rain','Play_other_ind','display_other_ind')]
rec=[r.split('-') for r in D[:,0]];day=np.array([r[0] for r in rec]);m=np.array([int(r[1][:2])*60+int(r[1][2:4]) for r in rec])
T=D[:,col['Duration_focal_sec']].astype(float);l=np.log(T);H=(m-660)/180
who=D[:,2];K=D[:,1]
W=[who==w for w in set(who) if (who==w).sum()>=10]
k=lambda v:K==v
oth=~np.isin(K.astype(str),['pe','ye','py','hh','gr','wi'])
X=np.column_stack([k('ye'),k('py'),k('hh'),k('gr'),k('wi'),oth,np.ones(len(D)),l,l*l,T==120,*A,sum(q.astype(int) for q in A),*C,s,*V,H,H**2,H**3,D[:,3]=='KKL',D[:,3]=='FKK',D[:,4]=='F',*W]).astype(float)[ok]
y=y[ok].astype(float);g=day[ok];print(len(y),int(y.sum()),X.shape)
def fit(X,y):
    P=np.linalg.pinv(X);b=P@y;u=y-X@b
    S=np.array([P[:,g==d]@u[g==d] for d in np.unique(g)]);return b,u,S.T@S
b,u,V=fit(X,y);t=b[:2]/np.sqrt(np.diag(V)[:2]);print('yelp %.3f se %.3f  peep-yelp %.3f se %.3f'%(b[0],V[0,0]**.5,b[1],V[1,1]**.5))
rng=np.random.default_rng(3);dd,ix=np.unique(g,return_inverse=True)
for j in(0,1):
    Xr=np.delete(X,j,1);b0,u0,_=fit(Xr,y);f=Xr@b0;n=0
    for _ in range(999):
        ys=f+u0*rng.choice([-1,1],len(dd))[ix];bb,_,VV=fit(X,ys);n+=abs(bb[j]/VV[j,j]**.5)>=abs(t[j])
    print('wild bootstrap p',(n+1)/1000)

"""surface.py gps.csv etopo.csv [--real]: are the tagged whales of the Gulf at the surface more often as day breaks? Plan: plan-8.md
A GPS tag gets a place only at the surface, at most one in five minutes. Unit: the slot of five minutes with a place or without"""
import sys,csv,collections,numpy as np,datetime as D
import listen as L
T0=D.datetime(2011,1,1); W=collections.defaultdict(list); rng=np.random.default_rng(8)
for r in csv.DictReader(open(sys.argv[1])):
    if r['manually-marked-outlier']!='true': W[r['individual-local-identifier']].append(((D.datetime.fromisoformat(r['timestamp'][:19])-T0).total_seconds()/3600,float(r['location-lat']),float(r['location-long'])))
E=list(csv.reader(open(sys.argv[2])))[2:]; ela=np.array(sorted({float(e[0]) for e in E})); elo=np.array(sorted({float(e[1]) for e in E})); Z=np.zeros((len(ela),len(elo)))
for a,o,z in E: Z[np.searchsorted(ela,float(a)),np.searchsorted(elo,float(o))]=float(z)
near=lambda g,v:np.clip(np.rint((v-g[0])/(g[1]-g[0])).astype(int),0,len(g)-1)
rows=[]   # whale, hour from sunrise, night number, fix, bottom, gap to the next place
for w,v in sorted(W.items()):
    v=np.array(sorted(v)); g=np.diff(v[:,0]); 
    if np.median(g)>1 or len(v)<300: continue
    s=np.arange(np.ceil(v[0,0]*12),np.floor(v[-1,0]*12))/12+1/24; n=np.histogram(v[:,0],np.append(s-1/24,s[-1]+1/24))[0]>0
    i=np.clip(np.searchsorted(v[:,0],s),1,len(v)-1); inside=v[i,0]-v[i-1,0]<6   # the tag was working
    la=np.interp(s,v[:,0],v[:,1]); lo=np.interp(s,v[:,0],v[:,2]); b=-Z[near(ela,la),near(elo,lo)]
    sr=np.array([L.suntimes((T0+D.timedelta(hours=float(h))).timetuple().tm_yday,a,o)[0] for h,a,o in zip(s[::12],la[::12],lo[::12])]).repeat(12)[:len(s)]
    c=(s%24-sr+12)%24-12; day=np.round((s-sr)/24).astype(int)
    for q in zip([w]*len(s),s,sr,day,n,b,inside): rows.append(q)
wh=np.array([r[0] for r in rows]); s,sr,day,n,b,ins=(np.array([r[k] for r in rows],float) for k in range(1,7)); n=n>0; ins=ins>0
def stat(shift,sel,w=None):
    c=(s-sr-shift+12)%24-12; w=np.ones(len(s)) if w is None else w; f=lambda m:(w[m]*n[m]).sum()/w[m].sum(); m=ins&sel
    d=f(m&(c>-.7)&(c<-.1)); e=f(m&(c>-2.2)&(c<-1.4)); a=f(m&(c>.7)&(c<1.5)); return d/((e+a)/2)-1,e,d,a
ALL=np.ones(len(s),bool); u,ix=np.unique([x+str(int(y)//2) for x,y in zip(wh,day)],return_inverse=True)
fake=np.array([stat(h,ALL)[0] for h in np.arange(3,21.1,.5)]); print('whales',sorted(set(wh)),'whale-days %.0f'%(ins.sum()/288),'share of slots with a place %.3f'%n[ins].mean()); print('false sunrises: mean %+.0f%%, spread %.0f%%'%(100*fake.mean(),100*fake.std()))
def boot(shift,sel,k=2000): return np.array([stat(shift,sel,np.bincount(rng.integers(0,len(u),len(u)),minlength=len(u))[ix].astype(float))[0] for _ in range(k)])
q=boot(12,ALL,300); print('error from whale-days drawn anew, at a false sunrise 12 h away %.0f%%'%(100*q.std())); print('bottom under the whales, quartiles',np.percentile(b[ins],[5,25,50,75,95]).round())
if '--real' in sys.argv:
    for nm,sel in (('VOTE all',ALL),('bottom under 1,250 m',b<1250),('bottom over 1,250 m',b>=1250),*((w,wh==w) for w in sorted(set(wh)))):
        o=stat(0,sel); q=boot(0,sel); print('%-24s %+.0f%% (%+.0f to %+.0f) | before %.3f dawn %.3f after %.3f | share of draws at zero or below %.4f'%(nm,100*o[0],*100*np.percentile(q,[2.5,97.5]),*o[1:],(q<=0).mean()))
    c=(s-sr+12)%24-12; print('by half hours:',' '.join('%+.1f:%.3f'%(h,n[ins&(c>=h-.25)&(c<h+.25)].mean()) for h in np.arange(-6,6.1,.5)))

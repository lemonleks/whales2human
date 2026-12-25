"""Second count for T-2857 by the reviewing agent.   python3 -I review_check.py BLUE.jsonl [asis|tens|drop]   (numpy for the ranges only)
Written from plan.md. The first run, before any program of the study was opened, shared a day only among its cases and differed (days 24.2% and 7.7%).
The plan shares it among all its whales that are seen again. With that, and "same area" as the same set of areas, all shares equal score.txt.
Shares, difference in points, and ranges with each of four units drawn again 4,000 times.
Not in the plan: "one sighting again", and the clock. Before 2004 no time ends in 10, 20, 30, 40 or 50 and 01 to 05 are far too many, so 10:30 seems to stand as 10:03.
tens: these minutes read as 10 to 50. drop: such rows make no neighbours, but keep own sightings and far whales."""
import sys, json, math, datetime as dt, collections as C
import numpy as np
D=C.defaultdict
def km(p,q):
    a,b,c,d=map(math.radians,(*p,*q)); h=math.sin((c-a)/2)**2+math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
    return 12742*math.asin(min(1,math.sqrt(h)))
def area(p):
    for top,n in ((33.3,'SD'),(35,'SBC'),(36.3,'BigSur'),(37.2,'Mont'),(39,'Far'),(42.5,'north')):
        if 30<=p[0]<top: return n
    return (int(p[0]//3),int(p[1]//8))
CLOCK=sys.argv[2] if len(sys.argv)>2 else 'asis'   # asis | tens: before 2004 minutes 01 to 05 read as 10 to 50 | drop: such rows give own sightings and far whales but no neighbours
R=[]; minute=C.Counter()
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r['organismID'] is None: continue
    e=r['eventDate']; day=dt.date.fromisoformat(e[:10]).toordinal(); t=int(e[11:13])*60+int(e[14:16]) if len(e)>=16 else 0
    p=(r['decimalLatitude'],r['decimalLongitude'])
    if t%60 in (10,20,30,40,50) and t: minute['10,20..50',e[:4]=='2004']+=1
    if 1<=t%60<=5: minute['01..05',e[:4]=='2004']+=1
    shaky=1<=t%60<=5 and e[:4]<'2004'
    if shaky and CLOCK=='tens': t=t-t%60+10*(t%60)
    ok=t>0 and not all(abs(x*10-round(x*10))<1e-6 for x in p)
    R.append((r['organismID'],day,t,p,ok,shaky and CLOCK=='drop'))
dates=D(set); on=D(set); use=D(lambda:D(list)); allp=D(list); sight=D(set)
bad={(d,t,p) for w,d,t,p,ok,n in R if n}
for w,d,t,p,ok,n in R:
    dates[w].add(d); on[d].add(w); allp[w,d].append(p)
    if ok: use[d][w].append((t,p)); sight[d,t,p].add(w)
print('CLOCK',CLOCK,'| rows by minute, (minutes, is 2004):',dict(minute)); print(len(R),'rows',len(dates),'whales',len(on),'dates; whales on one date',sum(len(v)==1 for v in dates.values()))
rel={}      # (day,A) -> {B:kind}
npair=C.Counter()
for d,W in use.items():
    ws=sorted(W)
    for i,a in enumerate(ws):
        for b in ws[i+1:]:
            near=any(abs(t-u)<=30 and km(p,q)<=3 and ((d,t,p) not in bad and (d,u,q) not in bad or (t,p)==(u,q)) for t,p in W[a] for u,q in W[b])
            own=any(x in W[b] for x in W[a])
            far=min(km(p,q) for t,p in W[a] for u,q in W[b])>=8 and {area(p) for t,p in W[a]}=={area(q) for t,q in W[b]}
            k='own' if own else 'nb' if near else 'far' if far else None
            npair[k]+=1
            if k: rel.setdefault((d,a),{})[b]=k; rel.setdefault((d,b),{})[a]=k
print('pairs',dict(npair))
# families: linked by near on two dates
cnt=C.Counter((a,b) for (d,a),v in rel.items() for b,k in v.items() if k!='far')
par={}
def find(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
for (a,b),n in cnt.items():
    if n>=2: par[find(a)]=find(b)
together=D(set)
for (d,t,p),W in sight.items():
    for a in W: together[a,d]|=W-{a}
def cases(lo,hi,g1,g2,mode='date',away=False,back=False):
    out=[]
    inw=lambda d,a: [x for x in dates[a] if lo<=((d-x) if back else (x-d))<=hi]
    def later(d,a):
        L=inw(d,a)
        if away: L=[x for x in L if a in use.get(x,{}) and min(km(p,q) for t,p in use[d][a] for u,q in use[x][a])>=8]
        if mode=='sight': L=[x for x in L if a in use.get(x,{})]
        return L
    n={d:sum(bool(later(d,a)) for a in W) for d,W in use.items()}
    for (d,a),v in rel.items():
        L=later(d,a)
        if not L: continue
        s=[]
        for g in (g1,g2):
            B=[b for b,k in v.items() if k in g]
            if not B: break
            if mode=='date': s.append(np.mean([[b in on[x] for b in B] for x in L]))
            elif mode=='sight': s.append(np.mean([[b in together[a,x] for b in B] for x in L]))
        if len(s)==2: out.append((d,a,s[0],s[1],1/n[d]))
    return out
rng=np.random.default_rng(5)
def score(name,c,q=97.5,N=4000):
    if not c: print(name,'none'); return
    k={x[0] for x in c}; w=np.array([x[4] for x in c]); n=np.array([x[2] for x in c]); f=np.array([x[3] for x in c])
    N0,F0=(w*n).sum()/w.sum(),(w*f).sum()/w.sum(); res=[]
    for lab,key in (('month',lambda x:dt.date.fromordinal(x[0]).strftime('%Y%m')),('week',lambda x:x[0]//7),('family',lambda x:find(x[1])),('whale',lambda x:x[1])):
        u={}; ix=np.array([u.setdefault(key(x),len(u)) for x in c]); m=len(u)
        S=np.array([np.bincount(ix,w*y,m) for y in (np.ones(len(c)),n,f)])
        b=S@rng.multinomial(m,np.ones(m)/m,N).T.astype(float); z=(b[1]-b[2])/np.where(b[0]>0,b[0],np.nan)
        res.append((*np.nanpercentile(z,[(100-q)/2,50+q/2]),lab))
    print(f'{name}: {len(c)} cases {len(k)} dates | {100*N0:.2f}% {100*F0:.2f}% diff {100*(N0-F0):+.2f} | {q}% month/week/family/whale '+' '.join(f'({100*a:+.1f},{100*b:+.1f})' for a,b,_ in res))
    return c
NR=('own','nb'); FA=('far',)
if __name__=='__main__':
    for wn,lo,hi in (('days',1,14),('years',251,10**6)):
        score(wn+' near-far',cases(lo,hi,NR,FA)); score(wn+' own-far',cases(lo,hi,('own',),FA)); score(wn+' nb-far',cases(lo,hi,('nb',),FA))
        score(wn+' own-nb',cases(lo,hi,('own',),('nb',)),99); score(wn+' A away',cases(lo,hi,NR,FA,away=True)); score(wn+' mirror',cases(lo,hi,NR,FA,back=True),95)
        score(wn+' NOT IN THE PLAN one sighting again own-nb',cases(lo,hi,('own',),('nb',),'sight'),99); score(wn+' NOT IN THE PLAN one sighting again own-far',cases(lo,hi,('own',),FA,'sight'),95)

"""Second program, written after the score from plan.md, sharing no code with companions.py. The ratio by the exact conditional likelihood. usage: check.py global.csv"""
import csv,sys,math
from datetime import datetime
from collections import defaultdict
from scipy.optimize import minimize
H={}
with open(sys.argv[1],encoding='latin-1') as fh:
    for r in csv.DictReader(fh):
        h=H.setdefault(r['Sighting.code'],{'ship':r['vessel.or.site'],'t':None,'pos':None,'first':None,'fam':set(),'ph':set()})
        t=datetime.strptime(r['date.time'],'%d/%m/%Y %H:%M')
        if h['t'] is None or t<h['t']: h['t']=t
        if h['first'] is None: h['first']=1; h['pos']=(float(r['lat']),float(r['long'])) if r['lat'] and r['long'] else None
        h['fam'].add(r['Unit']); h['ph'].add(r['photo'])
size=defaultdict(set)
with open(sys.argv[1],encoding='latin-1') as fh:
    for r in csv.DictReader(fh): size[r['Unit']].add(r['ID'])
h=sorted(H.values(),key=lambda x:x['t']); fam=sorted(size); hrs=lambda a,b:(a-b).total_seconds()/3600
for x in h:
    if x['pos'] is None: x['pos']=min((y for y in h if y['ship']==x['ship'] and y['pos']),key=lambda y:abs(hrs(x['t'],y['t'])))['pos']
share={f:sum(f in x['fam'] for x in h)/len(h) for f in fam}
def rate(x):
    tot=0; s=defaultdict(float)
    for y in h:
        a=abs(hrs(x['t'],y['t']))
        if a<240: continue
        dd=abs(x['t'].timetuple().tm_yday-y['t'].timetuple().tm_yday); dd=min(dd,365-dd)/30.4
        km=111.2*math.hypot(x['pos'][0]-y['pos'][0],(x['pos'][1]-y['pos'][1])*math.cos(math.radians(46.3)))
        w=math.exp(-(dd**2+(km/60)**2+(a/8766/1.5)**2)/2); tot+=w
        for f in y['fam']: s[f]+=w
    return {f:min(.95,max(.005,(s[f]+5*share[f])/(tot+5))) for f in fam}
for x in h: x['g']=rate(x)
days=defaultdict(list)
for x in h: days[x['ship'],x['t'].date()].append(x)
seen={k:set().union(*(x['fam'] for x in v)) for k,v in days.items()}; q={k:{f:1-math.prod(1-x['g'][f] for x in v) for f in fam} for k,v in days.items()}
for f in fam:
    c=sum(f in s for s in seen.values())/sum(p[f] for p in q.values())
    for p in q.values(): p[f]=min(1,p[f]*c)
usual={}
for y in sorted({k[1].year for k in days}):
    ks=[k for k in days if k[1].year!=y]
    for a in fam:
        for b in fam:
            if a<b: 
                ok=(sum(a in seen[k] and b in seen[k] for k in ks)+2)/(sum(q[k][a]*q[k][b] for k in ks)+2)>=1.5
                usual[y,a,b]=usual[y,b,a]=ok
ml=sum(math.log(len(size[f])) for f in fam)/len(fam); xs=[math.log(v) for v in(5,16,35,70,150)]; ys=[.58,.32,.20,.11,.12]
def miss(n):
    u=math.log(n)
    if u<=xs[0]: return ys[0]
    for a,b,c,e in zip(xs,xs[1:],ys,ys[1:]):
        if u<=b: return c+(e-c)*(u-a)/(b-a)
    return ys[-1]
ships=defaultdict(list)
for x in h: ships[x['ship']].append(x)
def table(lim):
    S=[]; n=[0]*4
    for L in ships.values():
        for k in range(1,len(L)):
            if hrs(L[k]['t'],L[k-1]['t'])>24: continue
            x=L[k]; back=[z for z in L[:k] if hrs(x['t'],z['t'])<=24]; rows=[]; y=x['t'].year
            for b in fam:
                if any(b in z['fam'] for z in back): continue
                with_=[any(usual[z['t'].year,b,a] for a in z['fam'] if a!=b) for z in back]; last=with_[-1]
                if last and math.prod(miss(len(z['ph'])) for z,w in zip(back,with_) if w)>lim: continue
                g=x['g'][b]; got=b in x['fam']; rows.append((got,[float(last),math.log(g/(1-g)),math.log(len(size[b]))-ml,float(any(with_) and not last)])); n[0 if last and got else 1 if last else 2 if got else 3]+=1
            S.append(rows)
    return S,n
def nll(th,S):
    s=0
    for rows in S:
        k=sum(r[0] for r in rows)
        if k==0 or k==len(rows): continue
        w=[sum(t*v for t,v in zip(th,r[1])) for r in rows]; e=[1.]+[0.]*k
        for v in w:
            ev=math.exp(v)
            for j in range(k,0,-1): e[j]+=e[j-1]*ev
        s-=sum(v for v,r in zip(w,rows) if r[0])-math.log(e[k])
    return s
for lim in(1.,.15):
    S,n=table(lim); r=minimize(nll,[0,.7,.1,0],args=(S,),method='BFGS'); print(f'chance of a miss <= {lim}: companion there {n[0]} of {n[0]+n[1]}, none there {n[2]} of {n[2]+n[3]}, ratio by exact likelihood {math.exp(r.x[0]):.2f}, naive error {math.sqrt(r.hess_inv[0,0]):.2f}')

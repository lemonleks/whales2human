"""Does a killer whale family's usual company turn up next at the same fishing ship? Method and reasons in plan.md.
  companions.py global.csv count                    structure only, nothing about who comes next
  companions.py global.csv worlds N SEED OUT.npz [F] N made-up tables with random settings (following fixed at F if given)
  companions.py global.csv test DIR                 lines, error rates and power, made-up tables only
  companions.py global.csv fake DIR I               the scoring program on made-up table I of the check banks
  companions.py global.csv score DIR                the one score on the real table
  companions.py global.csv cut DIR family|ship NAME [K I]  the same without one family or ship, rule and lines made anew from the same tables cut alike (or made-up table I of bank K)
DIR holds train.npz (3000, seed 101), one.npz (1500, seed 201, F=1), two.npz (500, seed 202, F=2), three.npz (500, seed 203, F=3)"""
import csv,sys,math,collections as C,datetime as D
import numpy as np
expit=lambda x:1/(1+np.exp(-x)); logit=lambda p:np.log(p/(1-p))
LIM=1.5                                   # usual company: seen together 1.5 times as often as place, season and year explain
def load(path):
    S={}
    for r in csv.DictReader(open(path,encoding='latin-1')):
        s=S.setdefault(r['Sighting.code'],dict(v=r['vessel.or.site'],t=[],pos=[],U=set(),ph=set(),w=set()))
        s['t'].append(D.datetime.strptime(r['date.time'],'%d/%m/%Y %H:%M')); s['pos'].append((float(r['lat'] or 'nan'),float(r['long'] or 'nan')))
        s['U'].add(r['Unit']); s['ph'].add(r['photo']); s['w'].add((r['Unit'],r['ID']))
    L=[s for _,s in sorted(S.items(),key=lambda x:(x[1]['v'],min(x[1]['t']),x[0]))]; fam=sorted(set().union(*(s['U'] for s in L)))
    W=set().union(*(s['w'] for s in L)); t0=[min(s['t']) for s in L]
    d=dict(fam=fam,Y=np.array([[u in s['U'] for u in fam] for s in L]),size=np.array([sum(u==f for u,_ in W) for f in fam]),n=np.array([len(s['ph']) for s in L]),
        v=np.array([s['v'] for s in L]),T=np.array([(t-D.datetime(2005,1,1)).total_seconds()/3600 for t in t0]),yr=np.array([t.year for t in t0]),
        doy=np.array([t.timetuple().tm_yday for t in t0]),P=np.array([s['pos'][0] for s in L]),date=np.array([str(t.date()) for t in t0]))
    P=d['P']; bad=np.isnan(P).any(1)        # a missing place comes from the nearest haul of that ship in time
    for i in np.flatnonzero(bad): c=np.flatnonzero((d['v']==d['v'][i])&~bad); P[i]=P[c[np.argmin(abs(d['T'][c]-d['T'][i]))]]
    dd=abs(d['doy'][:,None]-d['doy'][None]); dd=np.minimum(dd,365-dd)/30.4; dt=abs(d['T'][:,None]-d['T'][None])
    km=111.2*np.hypot(P[:,None,0]-P[None,:,0],(P[:,None,1]-P[None,:,1])*math.cos(math.radians(46.3)))
    d['near']=np.exp(-dd**2/2-(km/60)**2/2-(dt/8766/1.5)**2/2)*(dt>=240)
    d['day']=np.unique(np.char.add(d['v'],d['date']),return_inverse=True)[1]; d['lg']=np.log(d['size'])-np.log(d['size']).mean()
    return order(d)
def order(d):
    """runs (hauls of one ship, each within 24 h of the one before), the hauls of the 24 h before, and blocks of runs: a new block when no run starts for 5 days, or after 15 days"""
    d['gap']=np.r_[1e9,np.diff(d['T'])]; d['step']=np.r_[False,(d['v'][1:]==d['v'][:-1])&(np.diff(d['T'])<=24)]; d['run']=np.cumsum(~d['step'])-1
    t=d['T'][~d['step']]; o=np.argsort(t,kind='stable'); c=np.zeros(len(t),int); a=t[o[0]]; k=0
    for i,j in zip(o[1:],o[:-1]):
        if t[i]-t[j]>120 or t[i]-a>360: k+=1; a=t[i]
        c[i]=k
    d['blk']=c[d['run']]; d['st']=np.flatnonzero(d['step']); d['prev']=[[j for j in range(max(0,i-40),i) if d['v'][j]==d['v'][i] and d['T'][i]-d['T'][j]<=24] for i in range(len(d['T']))]
    return d
def mirror(d):
    """the same hauls with time turned round"""
    e=dict(d); 
    for k in('Y','n','v','T','yr','doy','P','date','day'): e[k]=d[k][::-1]
    e['T']=-e['T']; e['near']=d['near'][::-1,::-1]; return order(e)
def usual(d,Y): K=d['near']; return np.clip((K@Y+5*Y.mean(0))/(K.sum(1,keepdims=True)+5),.005,.95)
def company(d,Y,g):
    """for each year: ship-days on which two families were both seen, over the number expected from g, all OTHER years"""
    day=d['day']; m=day.max()+1; G=Y.shape[1]; YD=np.zeros((m,G)); np.maximum.at(YD,day,Y*1.); yd=np.zeros(m,int); yd[day]=d['yr']
    q=1-np.exp(np.array([np.bincount(day,np.log(1-g[:,j]),m) for j in range(G)])).T; q=np.minimum(q*YD.sum(0)/q.sum(0),1); R={}
    for y in np.unique(d['yr']): k=yd!=y; r=(YD[k].T@YD[k]+2)/(q[k].T@q[k]+2); np.fill_diagonal(r,0); R[y]=r
    return R
MISS=lambda n:np.interp(np.log(n),np.log([5,16,35,70,150]),[.58,.32,.20,.11,.12])   # seen in the haul before and after, missed between: real shares, all families together
def rows(d,Y,R,lim):
    """(haul, family, turned up, usual companion seen at the last haul, only at an earlier one) for families not seen at this ship in the 24 h before.
    A family with a companion there counts if the hauls that showed a companion would all have missed it with chance lim or less"""
    K=np.zeros(Y.shape,bool)
    for y in R: k=d['yr']==y; K[k]=Y[k].astype(float)@(R[y]>=LIM)>0
    o=[]; LG=np.log(MISS(d['n']))
    for i in d['st']:
        p=d['prev'][i]; mi=np.exp((LG[p][:,None]*K[p]).sum(0)); ab=~Y[p].any(0)&~(K[i-1]&(mi>lim)); B=np.flatnonzero(ab)
        o.append(np.stack([np.full(len(B),i),B,Y[i,B],K[i-1,B],~K[i-1,B]&K[p][:,B].any(0)],1))
    return np.concatenate(o).astype(int)
def clogit(d,r,g,drop=None):
    """which of the absent families turned up, haul by haul; also usual rate and family size. log odds ratio, se by blocks, se by families"""
    i,B,y=r[:,0],r[:,1],r[:,2]; X=np.stack([r[:,3],logit(g[i,B]),d['lg'][B],r[:,4]],1).astype(float)
    s=np.unique(i,return_inverse=True)[1]; k=np.bincount(s,y); q=((k>0)&(k<np.bincount(s)))[s]; X,y,B,b=X[q],y[q],B[q],d['blk'][i[q]]; s=np.unique(s[q],return_inverse=True)[1]; k=np.bincount(s,y); th=np.zeros(4)
    for _ in range(30):
        w=np.exp(X@th); w/=np.bincount(s,w)[s]; Z=X-np.stack([np.bincount(s,w*x) for x in X.T],1)[s]; H=(Z*(w*k[s])[:,None]).T@Z+.1*np.eye(4); dl=np.linalg.solve(H,(Z*y[:,None]).sum(0)-.1*th); th+=np.clip(dl,-1,1)
        if abs(dl).max()<1e-8: break
    V=np.linalg.inv(H); e=Z*(y-w*k[s])[:,None]; se=[]
    for lab in(b,B): u=np.unique(lab,return_inverse=True)[1]; M=np.zeros((u.max()+1,4)); np.add.at(M,u,e); c=len(M); se.append(math.sqrt((V@(M.T@M)@V)[0,0]*c/(c-1)))
    return th[0],se[0],se[1]
def balance(d,Y,U):
    """A seen at both hauls of a step, B at one: log (B appears / B vanishes) for usual pairs over the same for other pairs"""
    S,E=Y[d['st']-1],Y[d['st']]; b,u,v=(S&E)*1.,(~S&E)*1.,(S&~E)*1.; W=1-U-np.eye(len(U)); t=[((u@M)*b).sum()+.5 for M in(U*1.,W)]; w=[((v@M)*b).sum()+.5 for M in(U*1.,W)]
    return math.log(t[0]*w[1]/w[0]/t[1]),t[0]-.5,w[0]-.5
FEAT='hauls with 1 family|2|3+|family-hauls|usual pairs together, times chance|pairs 1.2 to 1.5, times chance|stays to the next haul|joins|missed between, <25 photos|25-99|100+|runs that begin with one family'.split('|')
def feat(d,Y,Rm):
    """what a made-up table must share with the real one. None says who comes after whom"""
    n=Y.sum(1); F=Y.astype(float); c=(F.T@F)/len(n); e=F.mean(0); x=c/np.outer(e,e); s=d['step']; a=np.flatnonzero(s[1:-1]&s[2:])+1; S=Y[a-1]&Y[a+1]; b=np.digitize(d['n'][a],[25,100]); st=d['st']
    return [(n==1).sum(),(n==2).sum(),(n>2).sum(),n.sum(),x[Rm>=LIM].mean(),x[(Rm>=1.2)&(Rm<LIM)].mean(),(Y[st]&Y[st-1]).sum()/Y[st-1].sum(),(Y[st]&~Y[st-1]).sum()]+[(S&~Y[a])[b==k].sum()/max(1,S[b==k].sum()) for k in range(3)]+[(n[~s]==1).mean()]
KEYS='f bring shape sd out back loose own newm solo add join dep det'.split()
def draw(rng,f=None):
    on=lambda p,hi:rng.uniform(0,hi) if rng.random()<p else 0.
    return dict(f=(1. if rng.random()<.4 else math.exp(rng.uniform(0,math.log(5)))) if f is None else f,bring=rng.uniform(.5,7),shape=rng.uniform(.6,1.6),sd=rng.uniform(.3,2),out=rng.uniform(.02,.25),back=rng.uniform(.25,.8),
        loose=on(.5,1.5),own=on(.5,1),newm=on(.5,1.5),solo=rng.random()<.3,add=rng.uniform(-.9,.2),join=rng.random()<.5,dep=rng.uniform(-.4,.4),det=rng.uniform(-.6,.4))
def world(d,g,Rm,rng,f,bring,shape,sd,out,back,loose,own,newm,solo,add,join,dep,det):
    """a made-up table on the real hauls (ship, minute, place, number of photographs). Families come at their usual rate for place and season; one that comes brings each absent friend in the SAME haul;
    a party leaves as one (solo: each alone); a family that is there may be missed: few photographs, a lasting lack of photographs (sd), out of reach for some hauls (out, back), not yet in the haul it comes (newm).
    loose: friends are around in the same weeks; own: each family has its own weeks. f: a family with a usual companion seen at the LAST haul comes f times as often (f=1: nobody follows)"""
    N,G=d['Y'].shape; U=Rm>=LIM; ex=np.maximum(Rm-1,0)**shape; J=1-np.exp(-bring*ex); np.fill_diagonal(J,0); q=logit(g)+1.7; ga=np.log(np.clip(d['gap'],.5,24)/8); nb=d['blk'].max()+1; Y=np.zeros((N,G),bool)
    A=U+np.eye(G); w=own*rng.standard_normal((nb,G))+loose*(rng.standard_normal((nb,G))@A)/np.sqrt((A**2).sum(0)); w=w[d['blk']]-(own**2+loose**2)/4; sh=-.3*min(bring,3)*np.maximum(Rm-1,0).sum(1)+add
    pini=expit(-1.61+1.06*q+w+sh); parr=expit(-2.94+.73*q+.4*ga[:,None]+w+sh); pbase=expit(-2.94+.73*q+.4*ga[:,None]); pdep=expit(-2.8+dep-.41*q+1.46*ga[:,None]); ld=3+det+1.29*np.log(d['n']/40)[:,None]+.3*d['lg']
    def bring_in(on,pres,par):
        for a in np.flatnonzero(on):
            for b in np.flatnonzero((rng.random(G)<J[a])&~pres): pres[b]=True; par[b]=par[a]
    pp=np.zeros(G,bool)
    for i in range(N):
        s=d['step'][i]
        for _ in range(300):
            if not s: vis=sd*rng.standard_normal(G)+.35*sd; far=rng.random(G)<out; pres=rng.random(G)<pini[i]; par=np.arange(G); bring_in(pres.copy(),pres,par)
            else:
                far=np.where(pf,rng.random(G)<1-back,rng.random(G)<back*out/(1-out)); par=pq.copy(); go=rng.random(G)<pdep[i]; pres=pp&~(go if solo else go[par]); on=(rng.random(G)<parr[i])&~pp; pres|=on; par[on]=np.flatnonzero(on); bring_in(on,pres,par)
                if f>1:
                    fr=U&Y[i-1]
                    for b in np.flatnonzero((rng.random(G)<(f-1)*pbase[i])&~pp&~pres&fr.any(1)): pres[b]=True; par[b]=par[rng.choice(np.flatnonzero(fr[b]))] if join else b
            y=pres&~far&(rng.random(G)<expit(ld[i]-.71*(min(pres.sum()-1,4)-1)+vis-newm*(pres&~pp if s else pres)))
            if y.any(): break
        else: y=pres.copy(); y[rng.integers(G)]=True; pres=pres|y
        pp,pq,pf=pres,par,far; Y[i]=y
    return Y
def stats(d,e,Y,R,Rm):
    """0-2 ratio over all rows and its two errors, 3-5 the same with sure absences, 6-8 balance, 9 and 10 the two ratios with time turned round"""
    g=usual(d,Y); f=lambda d,Y,g:[clogit(d,rows(d,Y,R,l),g) for l in(1.,.15)]; a=f(d,Y,g); b=f(e,Y[::-1],g[::-1]); return [*a[0],*a[1],*balance(d,Y,Rm>=LIM),b[0][0],b[1][0]]
def design(F,S): F=np.asarray(F,float); return np.column_stack([np.ones(len(F)),np.log(F[:,:6]+1),logit(np.clip(F[:,6:7],.01,.99)),np.log(F[:,7:8]+1),F[:,8:]]+([S] if S is not None else []))
class Reader:
    """linear rule learned from made-up tables near the real one: expected ratio with no following, given the features; and log f from features and ratios"""
    def __init__(s,z,real,keep=.6):
        F,S,p=z['F'],z['S'],z['P']; X=design(F,None)[:,1:]; x=design([real],None)[:,1:]; s.m,s.sd=X.mean(0),X.std(0); s.x=x; s.near=(((X-x)/s.sd)**2).sum(1); s.cut=np.quantile(s.near,keep); k=s.near<=s.cut
        t=S[:,[0,3,6]]; X2=design(F,t); w=k&np.isfinite(X2).all(1); A=X2[w]; s.b=np.linalg.solve(A.T@A+1e-3*np.eye(A.shape[1]),A.T@np.log(p[w,0])); s.n=w.sum()
        n=w&(p[:,0]==1); A=design(F,None)[n]; s.c=[np.linalg.solve(A.T@A+1e-3*np.eye(A.shape[1]),A.T@S[n,j]) for j in(0,3)]
    def ok(s,F): X=design(F,None)[:,1:]; return (((X-s.x)/s.sd)**2).sum(1)<=s.cut
    def logf(s,F,S): S=np.atleast_2d(S); return design(F,S[:,[0,3,6]])@s.b
    def due(s,F): return [design(F,None)@c for c in s.c]
def cut(d,Y,R,Rm,hk,fk):
    e=dict(d)
    for k in('n','v','T','yr','doy','P','date','day'): e[k]=d[k][hk]
    e['day']=np.unique(e['day'],return_inverse=True)[1]; e['near']=d['near'][np.ix_(hk,hk)]; e['Y']=Y[np.ix_(hk,fk)]; e['fam']=[f for f,k in zip(d['fam'],fk) if k]; e['size']=d['size'][fk]; e['lg']=np.log(e['size'])-np.log(e['size']).mean()
    return order(e),{y:R[y][np.ix_(fk,fk)] for y in R},Rm[np.ix_(fk,fk)]
YES,NO=.985,.05                           # yes above the 98.5% point of tables where nobody follows; no below the 5% point of tables where followers come twice as often
def lines(r,B):
    e={k:r.logf(B[k]['F'],B[k]['S']) for k in('one','two','three')}; ok={k:r.ok(B[k]['F']) for k in e}; odd=np.arange(len(e['one']))%2==1
    return e,ok,odd,np.quantile(e['one'][ok['one']&odd],YES),np.quantile(e['two'][ok['two']],NO),np.quantile(e['three'][ok['three']],NO)
def report(d,e,Y,g,R,Rm,B,real):
    r=Reader(B['train'],real); E,ok,odd,hi,lo,lo3=lines(r,B); F=feat(d,Y,Rm); S=stats(d,e,Y,R,Rm); x=float(r.logf([F],S)[0]); X=np.exp
    like=bool(r.ok([F])[0]); print('like enough to the made-up tables:',like); due=r.due([F]); q=B['one']; k=ok['one']; w=[np.quantile(q['S'][k,c]-z,[.025,.975]) for c,z in zip((0,3),r.due(q['F'][k]))]
    for j,(c,nm) in enumerate(((0,'all rows'),(3,'sure absences'))):
        z=rows(d,Y,R,(1.,.15)[j]); a=z[:,3]==1; print(f'{nm}: companion there, turned up {z[a,2].sum()} of {a.sum()}; none there {z[~a,2].sum()} of {(~a).sum()}; odds ratio {X(S[c]):.2f} (errors {S[c+1]:.2f} by blocks, {S[c+2]:.2f} by families); due with no following {X(due[j][0]):.2f}, 95% {X(due[j][0]+w[j][0]):.2f} to {X(due[j][0]+w[j][1]):.2f}')
    print(f'STRENGTH OF FOLLOWING {X(x):.2f} | yes from {X(hi):.2f}, no (doubling excluded) below {X(lo):.2f}, tripling excluded below {X(lo3):.2f} | share of tables with no following at or above it {np.mean(E["one"][k]>=x):.3f}, of doubled at or below it {np.mean(E["two"][ok["two"]]<=x):.3f}, of tripled {np.mean(E["three"][ok["three"]]<=x):.3f}')
    print('VERDICT','NONE, not like the made-up tables' if not like else 'YES' if x>=hi else 'NO' if x<lo else 'UNDECIDED'+(', tripling excluded' if x<lo3 else ''))
    print(f'90% point of tables with no following {X(np.quantile(E["one"][k],.9)):.2f}'); print(f'appears {S[7]:.0f}, vanishes {S[8]:.0f} beside a usual companion that stays; ratio over other pairs {X(S[6]):.2f}; made-up 95%: '+', '.join(f'{k} {X(np.quantile(B[k]["S"][ok[k],6],[.025,.975])).round(2)}' for k in E))
    print(f'time turned round: ratios {X(S[9]):.2f}, {X(S[10]):.2f}; forward over turned round {X(S[0]-S[9]):.2f}, {X(S[3]-S[10]):.2f}; made-up 95%: '+', '.join(f'{k} {X(np.quantile(B[k]["S"][ok[k],0]-B[k]["S"][ok[k],9],[.025,.975])).round(2)}' for k in E))
    return x
if __name__=='__main__':
    d=load(sys.argv[1]); e=mirror(d); Y=d['Y']; g=usual(d,Y); R=company(d,Y,g); Rm=np.mean([R[y] for y in R],0); real=feat(d,Y,Rm); cmd=sys.argv[2]
    if cmd=='count':
        print('hauls',len(Y),'dates',len(set(d['date'])),'ships',len(set(d['v'])),'families',len(d['fam']),'runs',d['run'].max()+1,'steps',d['step'].sum(),'blocks',d['blk'].max()+1,'usual pairs, mean over years',int((Rm>=LIM).sum()//2),'by year',[int((R[y]>=LIM).sum()//2) for y in R])
        for k,x in zip(FEAT,real): print('  ',k,round(float(x),3))
        for l in(1.,.15): r=rows(d,Y,R,l); print('chance of a miss <=',l,'rows',len(r),'steps',len(set(r[:,0])),'companion there',r[:,3].sum(),'on dates',len(set(d['date'][r[r[:,3]>0,0]])),'turned up, of any kind',r[:,2].sum(),'on dates',len(set(d['date'][r[r[:,2]>0,0]])))
        print('usual pairs:',', '.join(f"{d['fam'][a]} with {d['fam'][b]} {Rm[a,b]:.1f}" for a in range(17) for b in range(a) if Rm[a,b]>=LIM))
    elif cmd=='worlds':
        n,seed=int(sys.argv[3]),int(sys.argv[4]); fs=float(sys.argv[6]) if len(sys.argv)>6 else None; rng=np.random.default_rng(seed); F,S,Q,Z=[],[],[],[]
        for _ in range(n): p=draw(rng,fs); y=world(d,g,Rm,rng,**p); F.append(feat(d,y,Rm)); S.append(stats(d,e,y,R,Rm)); Q.append([float(p[k]) for k in KEYS]); Z.append(np.packbits(y))
        np.savez(sys.argv[5],F=np.array(F,float),S=np.array(S,float),P=np.array(Q),Y=np.array(Z)); print('made',n,'seed',seed)
    else:
        B={k:dict(np.load(f'{sys.argv[3]}/{k}.npz')) for k in('train','one','two','three')}
        if cmd=='test':
            r=Reader(B['train'],real); E,ok,odd,hi,lo,lo3=lines(r,B); X=np.exp; k1=ok['one']; ev=k1&~odd; F=np.concatenate([B[k]['F'] for k in E]); print('trained on',r.n,'near tables; near among checks',{k:int(v.sum()) for k,v in ok.items()})
            for j,nm in enumerate(FEAT): print(f'   {nm:40s} real {float(real[j]):8.2f}  made-up 5/50/95% {np.percentile(F[:,j],[5,50,95]).round(2)}')
            for k in E: print(f'{k}: strength 5/50/95% {X(np.quantile(E[k][ok[k]],[.05,.5,.95])).round(2)}')
            print(f'yes from {X(hi):.3f}, no below {X(lo):.3f}, tripling excluded below {X(lo3):.3f}'); v=E['one']
            print(f'nobody follows, tables not used for the line ({ev.sum()}): yes {np.mean(v[ev]>=hi):.3f}, no {np.mean(v[ev]<lo):.3f}, tripling excluded {np.mean(v[ev]<lo3):.3f}'); 
            for k in('two','three'): u=E[k][ok[k]]; print(f'{k}: yes {np.mean(u>=hi):.3f}, no {np.mean(u<lo):.3f}, tripling excluded {np.mean(u<lo3):.3f}')
            P=B['one']['P']
            for j,k in enumerate(KEYS[1:],1): c=P[k1,j]; h=c>=np.quantile(c,.8); l=c<=np.quantile(c,.2); print(f'   false yes, {k:6s} lowest fifth {np.mean(v[k1][l]>=hi):.3f}, highest fifth {np.mean(v[k1][h]>=hi):.3f}')
            c=lambda nm:P[:,KEYS.index(nm)]; far=k1&(c('sd')>1)&(c('out')>.12); print(f'   false yes, always together and often missed (friends brought, sd>1, out>.12, {far.sum()}): {np.mean(v[far]>=hi):.3f}; find the ship alone in shared weeks (loose>.7, {(k1&(c("loose")>.7)).sum()}): {np.mean(v[k1&(c("loose")>.7)]>=hi):.3f}')
        if cmd=='fake':
            i=int(sys.argv[4]); k=sys.argv[5] if len(sys.argv)>5 else 'one'; y=np.unpackbits(B[k]['Y'][i])[:Y.size].reshape(Y.shape).astype(bool); print('made-up table',k,i); report(d,e,y,usual(d,y),R,Rm,B,real)
        if cmd=='cut':
            hk=np.ones(len(Y),bool); fk=np.ones(Y.shape[1],bool); 
            if sys.argv[4]=='ship': hk=d['v']!=sys.argv[5]
            else: fk=np.array([f!=sys.argv[5] for f in d['fam']])
            get=lambda k,i:np.unpackbits(B[k]['Y'][i])[:Y.size].reshape(Y.shape).astype(bool)
            y0=get(sys.argv[6],int(sys.argv[7])) if len(sys.argv)>7 else Y; keep=y0[:,fk].any(1)&hk; c,Rc,Rmc=cut(d,y0,R,Rm,keep,fk); X=np.exp
            f1,s1=feat(c,c['Y'],Rmc),stats(c,mirror(c),c['Y'],Rc,Rmc)
            for k in B:
                F,S=[],[]
                for i in range(len(B[k]['Y'])): a=get(k,i); q,_,_=cut(d,a,R,Rm,a[:,fk].any(1)&hk,fk); F.append(feat(q,q['Y'],Rmc)); S.append(stats(q,q,q['Y'][::1],Rc,Rmc)[:9]+[0,0])
                B[k]['F'],B[k]['S']=np.array(F,float),np.array(S,float)
            r=Reader(B['train'],f1); E,ok,odd,hi,lo,lo3=lines(r,B); x=r.logf([f1],s1)[0]; l90=np.quantile(E['one'][ok['one']],.9)
            print('without',sys.argv[4],sys.argv[5],'| hauls',len(c['Y']),'| like the made-up tables',bool(r.ok([f1])[0]),f"| ratios {X(s1[0]):.2f}, {X(s1[3]):.2f}, due {X(r.due([f1])[0][0]):.2f}, {X(r.due([f1])[1][0]):.2f} | strength {X(x):.2f} | 90% point {X(l90):.2f}, yes from {X(hi):.2f}, no below {X(lo):.2f}, tripling excluded below {X(lo3):.2f}")
        if cmd=='score': report(d,e,Y,g,R,Rm,B,real)

"""Independent check of audit plan (A2, A6, B1). Written from plan.md only."""
import sys, os, io, csv, re, json, time, runpy, warnings, traceback
from collections import defaultdict
from pathlib import Path
import numpy as np
warnings.simplefilter('ignore')
import scipy.io
UP=Path(__file__).resolve().parents[1]; D=Path(__file__).resolve().parents[2]/'data'; ST=Path(__file__).resolve().parent
OUT=Path('check')
REAL=json.load(open(ST/'S-real.json'))
S={t:json.load(open(ST/f'S-{t}.json'))['S'] for t in('a2','a6','b1')}
CELLS={'zero':(0,0,'d'),'q1m1':(1,1,'d'),'q.5m1':(.5,1,'d'),'q1m4':(1,4,'d'),'real':(1,1,'r')}
SEED=424242
ONW={r['tag'][5:]:(float(r['on_whale_s']),float(r['off_whale_s'])) for r in csv.DictReader(open(UP/'behaviour-labels/deployments.csv'))}

class Stop(BaseException): pass
class Tee(io.StringIO):
    """collects lines; raises Stop once decide(lines) is true"""
    def __init__(s,decide): super().__init__(); s.L=[]; s.buf=''; s.decide=decide
    def write(s,x):
        s.buf+=x
        while '\n' in s.buf:
            l,s.buf=s.buf.split('\n',1); s.L.append(l)
            if s.decide(l,s.L): raise Stop
        return len(x)

def run(prog,args,decide,want):
    """Run program in-process; return lines and wanted locals of its frames."""
    t=Tee(decide); old=sys.stdout,sys.argv; got={}
    sys.argv=[str(prog)]+args; sys.stdout=t
    try: runpy.run_path(str(prog),run_name='__main__')
    except Stop as e:
        tb=e.__traceback__
        while tb:
            if tb.tb_frame.f_code.co_filename==str(prog):
                for k in want:
                    if k in tb.tb_frame.f_locals: got.setdefault(k,tb.tb_frame.f_locals[k])
            tb=tb.tb_next
    finally: sys.stdout,sys.argv=old
    return t.L,got

rc=lambda u:(1-np.cos(np.pi*np.clip(u,0,1)))/2
def bump(t,up,hold_until,back_until):
    """0->1 over [0,up], 1 until hold_until, 1->0 by back_until (all since answer start)"""
    return rc(t/up)-rc((t-hold_until)/(back_until-hold_until))

def triggers(t):
    """sorted first-click times -> those >10 s after last trigger (sec.15.1)"""
    out=[];last=-1e9
    for i in np.argsort(t,kind='stable'):
        if t[i]-last>10: out.append(i); last=t[i]
    return out

# ---------- S06 reader ----------
_load=scipy.io.loadmat; _raw={}
def raw(path):
    k=Path(path).name
    if k not in _raw: _raw[k]=_load(str(path),squeeze_me=True)
    return _raw[k]
def tagof(path): return Path(path).name[5:9]
def draw_delta(rng): return rng.uniform(60,300)*rng.choice([-1,1])
def displaced(path,delta,release=None):
    d=raw(path); fs=float(d['fs']); out={'fs':d['fs']}
    n=len(d['p']); tag=tagof(path)
    vs=[v for v in('p','pitch','roll')]
    if delta is None:
        for v in vs: out[v]=d[v].astype(float).copy()
        return out
    on,off=ONW.get(tag,(0,n/fs))
    if release and tag in release: off=min(off,release[tag]-30)
    lo,hi=int(np.ceil(on*fs)),min(n,int(off*fs)); k=int(round(delta*fs))
    a,b=max(lo,lo+k),min(hi,hi+k)
    for v in vs:
        x=np.full(n,np.nan); x[a:b]=d[v][a-k:b-k]; out[v]=x
    return out
def onanimal(tag,t): 
    on,off=ONW.get(tag,(0,1e9)); return on<=t<=off
class Reader:
    def __init__(s,build): s.build=build; s.c={}
    def __call__(s,path,**k):
        n=Path(path).name
        if n not in s.c: s.c[n]=s.build(path)
        base,pl=s.c[n]
        return {v:(x.copy() if isinstance(x,np.ndarray) else x) for v,x in pl.items()}

# ---------- A2 ----------
def a2_calls():
    calls=defaultdict(list)
    for r in csv.DictReader(open(D/'S01/sperm-whale-dialogues.csv',encoding='utf-8-sig')):
        n=int(r['nClicks'])
        t=float(r['TsTo'])+np.cumsum([0]+[float(r[f'ICI{k}']) for k in range(1,n)])
        if r['Whale']!='1' and n>=5 and t[4]-t[0]>=.5-1e-9: calls[r['REC'][2:6]].append((t[0],t[4]))
    return calls
A2R={"061b":26830,"078a":35600,"085a":34260,"090b":32485,"106a":30655,"106b":32175,"114b":23390,"119a":33470,"119b":31620}
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
def a2_setup(rng,q,m,base,S_):
    deltas={}; info={'ans':defaultdict(list)}
    calls=a2_setup.calls
    def build(path):
        tag=tagof(path); day=tag[:3]
        if base=='d' and day not in deltas: deltas[day]=draw_delta(rng)
        b=displaced(path,deltas.get(day),A2R); p=dict(b)
        if q:
            fs=10.; n=len(b['roll']); off=np.zeros(n)
            C=calls.get(tag,[]); 
            for i in triggers(np.array([c[0] for c in C])):
                if rng.random()>=q or not onanimal(tag,C[i][1]): continue
                t0=C[i][1]+rng.uniform(0,2); side=rng.choice([-1,1])
                k0=int(np.ceil(t0*fs)); k=np.arange(k0,min(n,k0+202))
                off[k]+=side*np.radians(m*S_)*bump(k/fs-t0,2,10,20)
                info['ans'][tag].append(C[i][0])
            p['roll']=np.where(off!=0,wrap(b['roll']+off),b['roll'])
        return b,p
    return Reader(build),info
def a2_change(roll,end):
    f=lambda i:np.angle(np.exp(1j*roll[i-4:i+1]).mean(),deg=True)
    return abs((f(end)-f(end+50)+180)%360-180)
def a2_rule(L):
    i=next((k for k,l in enumerate(L) if l.startswith('primary {')),None); r=dict()
    rows=[]
    for l in L[i+2:]:
        if not re.match(r'\d{4}-',l): break
        f=l.split(); rows.append((f[0],*(int(x) for x in(f[2]+'/'+f[3]).split('/')),float(f[7])))
    nf=sum(x[2] for x in rows); ns=sum(x[4] for x in rows); ev=sum(x[1]+x[3] for x in rows)
    r['support']=int(sum(x[2]>0 and x[4]>0 for x in rows)>=3 and nf>=20 and ns>=20 and ev>=10)
    r['stat']=float(next(l for l in L if l.startswith('primary Brier')).split()[-1])
    r['survive']=int(r['support'] and r['stat']>=.01 and all(x[5]>0 for x in rows))
    om=[float(l.split()[-1]) for l in L if l.startswith('Omit')]
    rot=[l for l in L if l.startswith('Rotations')]
    r['pass']=int(bool(r['survive'] and rot and om and min(om)>0 and float(rot[0].split()[-1])<.05))
    r['alt']=r['pass']; r['n']=nf+ns; r['cuen']=ns
    return r
def a2_world(rng,q,m,base,full=False):
    if not hasattr(a2_setup,'calls'): a2_setup.calls=a2_calls()
    rd,info=a2_setup(rng,q,m,base,REAL['a2'] if base=='r' else S['a2'])
    scipy.io.loadmat=rd
    def dec(l,L):
        if l.startswith('primary Brier'): return not full and not a2_rule(L)['survive']
        if l.startswith('Omit'): return not full and float(l.split()[-1])<=0
        return l.startswith('Rotations')
    try: L,g=run(UP/'roll.py',[str(D)],dec,['primary','windows'])
    finally: scipy.io.loadmat=_load
    r=a2_rule(L); W=[w for w in g['windows'] if w.slow]; ch=[];ev=[];hit=0
    for w in W:
        yr=next(n for n in rd.c if n[5:9]==w.tag); b,p=rd.c[yr]; e=int(w.time*10)
        x,y=a2_change(b['roll'],e),a2_change(p['roll'],e); assert abs(y-w.change)<1e-6
        ch.append(y-x); ev.append(int(y>=10)-int(x>=10))
        if y!=x: hit+=1
    r['chg']=np.mean(ch); r['chg2']=np.mean(ev); r['touched']=hit/len(W)
    return r,rd,L

# ---------- A6 ----------
def a6_prep():
    v=runpy.run_path(str(UP/'vowel_move.py'),run_name='lib'); co,date=v['load'](D); lab=v['labels'](D,False)
    cues=defaultdict(list)   # listener tag -> (first click, last click) on its clock
    for x in co:
        for y in co:
            if x!=y and date[x]==date[y]:
                off,_=v['clock'](co[x],co[y])
                if off is None: continue
                for c in co[x]:
                    if c.claimed and lab.get(c.num,(None,))[0]=='a': cues[y].append((c.start+off,c.end+off))
    return cues
def a6_setup(rng,q,m,base,S_):
    deltas={}
    def build(path):
        tag=tagof(path); day=tag[:3]
        if base=='d' and day not in deltas: deltas[day]=draw_delta(rng)
        b=displaced(path,deltas.get(day)); p=dict(b)
        if q:
            fs=float(b['fs']); n=len(b['p']); off=np.zeros(n); dw=np.zeros(n); C=a6_setup.cues.get(tag,[])
            for i in triggers(np.array([c[0] for c in C])):
                if rng.random()>=q or not onanimal(tag,C[i][1]): continue
                t0=C[i][1]+rng.uniform(.5,3); k0=int(np.ceil(t0*fs)); k=np.arange(k0,min(n,k0+int(101*fs)))
                off[k]+=m*S_*bump(k/fs-t0,10,40,100)
            dw[1:]=np.diff(off)*fs; cap=np.abs(dw)>1.5
            if cap.any(): dw=np.clip(dw,-1.5,1.5); off=np.cumsum(dw)/fs
            p['p']=b['p']+off
            t=np.arcsin(np.clip(np.sin(b['pitch'])-dw,-1,1)); p['pitch']=np.where(dw!=0,t,b['pitch'])
            build.caps=getattr(build,'caps',0)+cap.sum()
        return b,p
    return Reader(build)
def a6_rule(L):
    r={}
    g=lambda s:next((l for l in L if l.strip().startswith(s)),None)
    r['support']=int(int(g('dates with').split(':')[1].split()[0])>=3)
    l=g('PRIMARY'); f=lambda l:float(re.search(r'saving ([+-][\d.]+)',l)[1])
    r['stat']=f(l); pos=int(re.search(r'on (\d)/',l)[1])
    ok=r['support'] and r['stat']>0 and pos>=3
    r['survive2']=int(bool(r['support'] and r['stat']>0))
    sh=g('label shuffle'); pl=g('placebo (A'); dm=g('DOMINANT')
    full=sh and pl and dm
    if not full: r['pass']=r['alt']=0
    else:
        a=ok and float(re.search(r'p = ([\d.]+)',sh)[1])<=.05 and f(dm)>0; P=f(pl)
        r['pass']=int(bool(a and P<float(pl.split()[-1]))); r['alt']=int(bool(a and P<r['stat']))
    r['survive']=r['pass']; return r
def a6_world(rng,q,m,base,full=False):
    if not hasattr(a6_setup,'cues'): a6_setup.cues=a6_prep()
    rd=a6_setup(rng,q,m,base,REAL['a6'] if base=='r' else S['a6']); scipy.io.loadmat=rd
    def dec(l,L):
        if not full and l.startswith('PRIMARY'):
            return not(float(re.search(r'saving ([+-][\d.]+)',l)[1])>0 and int(re.search(r'on (\d)/',l)[1])>=3)
        if not full and l.startswith('label shuffle'): return float(re.search(r'p = ([\d.]+)',l)[1])>.05
        return l.startswith('DOMINANT')
    try: L,g=run(UP/'vowel_move.py',[str(D)],dec,['cases'])
    finally: scipy.io.loadmat=_load
    r=a6_rule(L); C=[c for c in g['cases'] if c['cue']==0]; ch=[]
    co=a6_world.off
    for c in C:
        x,y=c['pair']; nm=next(n for n in rd.c if n[5:9]==y); b,p=rd.c[nm]; fs=float(b['fs'])
        k=int(np.floor(fs*(c['t0']+co[x,y])+1e-9)); h=round(fs*10)
        assert abs(p['p'][k+h]-p['p'][k]-c['y'])<1e-9
        ch.append(c['y']-(b['p'][k+h]-b['p'][k]))
    r['chg']=np.mean(ch); r['chg2']=np.nan; r['touched']=np.mean(np.array(ch)!=0); r['n']=len(g['cases']); r['cuen']=len(C)
    return r,rd,L
def a6_offs():
    v=runpy.run_path(str(UP/'vowel_move.py'),run_name='lib'); co,date=v['load'](D)
    return {(x,y):v['clock'](co[x],co[y])[0] for x in co for y in co if x<y and date[x]==date[y]}|{(y,x):-o for x in co for y in co if x<y and date[x]==date[y] for o in [v['clock'](co[x],co[y])[0]] if o is not None}

# ---------- B1 ----------
PAIRS=[("241a","241b"),("244a","245a"),("255b","255c"),("259a","259b")]
F=["depth_first","fluken","BUZZ_pres","DW_2h","UPAS_2h","TS"]
def b1_raw():
    import rdata
    b1_raw.orig=rdata.read_rda
    d=rdata.read_rda(D/'s160w/Supplementary_data.Rdata'); b1_raw.d=d; return d
def b1_setup(rng,q,m,base,S_,stop=False,cap=False):
    d=getattr(b1_raw,'d',None) or b1_raw(); M=d['mtab']; ind=M.ind.astype(str).to_numpy(); tt=M.datetime.to_numpy()
    X=np.column_stack([M[c].to_numpy(dtype=float,na_value=np.nan) for c in F]); B=np.asarray(d['fitBool_baseline']).copy()
    X=X.copy(); ix={t:np.flatnonzero(ind=='sw19_'+t) for p in PAIRS for t in p}
    if base=='d':
        for _,t in PAIRS:
            k=int(rng.integers(10,41))*int(rng.choice([-1,1])); i=ix[t]; n=len(i)
            x=np.full((n,6),np.nan); y=np.zeros(n,bool); a,b=max(0,k),min(n,n+k)
            x[a:b]=X[i][a-k:b-k]; y[a:b]=B[i][a-k:b-k]; X[i]=x; B[i]=y
    X0=X.copy(); moved=set()
    if q:
        for a,b in PAIRS:
            for A,L in((a,b),(b,a)):
                ia,il=ix[A],ix[L]; ta,tl=tt[ia],tt[il]; za=X0[ia]; z0=X0[il,0]; n=len(il)
                ans=defaultdict(list); mxs=np.nanmax(abs(np.diff(z0)))
                for j in np.flatnonzero(za[:,2]==1):   # minutes 60 s apart: each triggers
                    if j+1>=len(ia) or rng.random()>=q: continue
                    k=np.searchsorted(tl,ta[j]+60)+int(rng.integers(2))
                    if k+1>=n or tl[k]-ta[j]>=180 or not B[il[k]] or not z0[k]>100: continue
                    tg=(za[j,0]+za[j+1,0])/2
                    if np.isfinite(tg): ans[k].append(tg)
                want=np.zeros(n+20); off=np.zeros(n)
                pr=np.r_[0,np.ones(6),1-rc(np.arange(1,6)/5)]  # rows k..k+11
                for k in range(n):
                    if k: off[k]=off[k-1]+np.clip(want[k]-off[k-1],-90,90)
                    if np.isfinite(z0[k]): off[k]=max(off[k],min(0,-z0[k]))
                    if cap and k and np.isfinite(z0[k]+z0[k-1]):
                        st=z0[k]-z0[k-1]; off[k]=off[k-1]+np.clip(st+off[k]-off[k-1],-mxs,mxs)-st
                    for tg in ans.get(k,()):
                        gap=tg-(z0[k]+off[k]); s=min(m*S_,90.)
                        if stop: s=min(s,abs(gap))
                        want[k:k+12]+=np.sign(gap)*s*pr; moved.add((L,int(k)))
                X[il,0]=z0+off
    out=M.copy()
    for c,name in enumerate(F): out[name]=X[:,c]
    return {'mtab':out,'fitBool_baseline':B},X0,X,ix
def b1_rule(L):
    P={}
    for l in L:
        f=l.split()
        if len(f)==15 and re.fullmatch(r'-?\d+\.\d{6}',f[6]): P[f[0]]=dict(n=int(f[1]),buzz=int(f[2]),**dict(zip(('last','H','C','F','reverse','always','saved'),map(float,f[6:13]))))
    pair={'1':0,'3':1,'8':2,'9':3}; sup=[g for g,i in pair.items() if g in P and all(t in P for t in PAIRS[i]) and P[g]['n']>=60 and P[g]['buzz']>=10 and P[g]['n']-P[g]['buzz']>=10]
    A=P['all']; r={'support':int(len(sup)>=3),'stat':A['saved'],'n':A['n'],'cuen':A['buzz']}
    r['survive']=int(r['support'] and A['saved']>0 and sum(P[g]['saved']<0 for g in sup)<2)
    core=r['survive'] and A['saved']>=.01*A['C'] and all(P[g]['saved']>0 for g in sup) and all(A['F']<A[k] for k in('H','last','reverse','always'))
    rot=[l for l in L if l.startswith('rotation')]
    r['core']=int(bool(core)); r['pass']=r['alt']=0
    if core and rot:
        tail=float(re.search(r'percentiles \d+ \d+ ([\d.]+)',rot[0])[1])
        g=['no-prior-approach','first-runs','no-B-buzz-overlap']+[k for k in P if k.startswith('omit')]
        r['alt']=int(tail<=.05 and all(k in P and P[k]['saved']>0 for k in g))
        r['pass']=int(r['alt'] and all(k in P and P[k]['saved']>0 for k in('A-shift-1','A-shift+1')))
    return r
def b1_world(rng,q,m,base,full=False,stop=False,cap=False):
    import rdata
    dd,X0,X,ix=b1_setup(rng,q,m,base,REAL['b1'] if base=='r' else S['b1'],stop,cap)
    rdata.read_rda=lambda p,*a,**k:dd
    def dec(l,L):
        if l.startswith('all '): return not full and not b1_rule(L)['core']
        return l.startswith('post hoc mean')
    try: L,g=run(UP/'buzz_layer.py',[str(D/'s160w/Supplementary_data.Rdata')],dec,['r'])
    finally: rdata.read_rda=b1_raw.orig
    r=b1_rule(L); R=g['r']; R=R[R.cue==1]
    i=R.i.to_numpy(); lab=dd['mtab'].index.to_numpy(); pos=np.searchsorted(lab,i); assert (lab[pos]==i).all()
    d0,d1=X0[pos+1,0]-X0[pos,0],X[pos+1,0]-X[pos,0]; assert np.allclose(d1,R.y)
    s=R.s.to_numpy(); r['chg']=np.mean((d1-d0)*s); r['chg2']=np.nan; r['touched']=np.mean(np.abs(d1-d0)>1e-9)
    return r,(X0,X,ix),L

W={'a2':a2_world,'a6':a6_world,'b1':b1_world,'b1stop':lambda *a,**k:b1_world(*a,**k,stop=True),'b1cap':lambda *a,**k:b1_world(*a,**k,cap=True)}
K=['draw','pass','alt','survive','survive2','core','support','stat','chg','chg2','touched','n','cuen','sec']
TID={'a2':2,'a6':6,'b1':9,'b1stop':10,'b1cap':11}
def world(t,cell,draw,full=False):
    q,m,b=CELLS[cell]; rng=np.random.default_rng([SEED,TID[t],list(CELLS).index(cell),draw])
    if t=='a6' and not hasattr(a6_world,'off'): a6_world.off=a6_offs()
    return W[t](rng,q,m,b,full)
if __name__=='__main__':
    t,cell,N,limit=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); f=OUT/f'{t}-{cell}.csv'
    done={int(r['draw']) for r in csv.DictReader(open(f))} if f.exists() else set()
    T=time.time()
    with open(f,'a',newline='') as h:
        w=csv.DictWriter(h,K,restval='',extrasaction='ignore')
        if not done and f.stat().st_size==0: w.writeheader()
        for d in range(N):
            if d in done: continue
            if time.time()-T>limit: break
            z=time.time(); r,_,_=world(t,cell,d); r.update(draw=d,sec=round(time.time()-z,2)); w.writerow(r); h.flush()

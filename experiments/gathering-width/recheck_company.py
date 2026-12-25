"""Reviewer, after the score: does "short" stand without ships that stayed within 25 km on 3 days of any 11, by the author's own scorer,
and how often is it still found in invented worlds? Columns: same-day lift over two years off, its lower limit, lift 20-40 days
off over two years off, difference with 95% limits, short yes or no.   python3 -I recheck_company.py DATA_FOLDER"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pairs as P, score as M, synthetic as Y
base=sys.argv[1]+"/"; D,_=P.read(base); M.add_blocks(D); T,_=P.pair_table(D,P.spoken(base,D["names"]))
n=len(D["names"]); p,q=D["ship"][T["a"]],D["ship"][T["b"]]; code=np.minimum(p,q).astype(np.int64)*n+np.maximum(p,q)
z=(T["lag"]==0)&(T["ns"]<25)&(p<q); t={}
for c,d in zip(code[z],D["day"][T["a"][z]]): t.setdefault(int(c),[]).append(int(d))
bad=[c for c,v in t.items() if len(v)>2 and min(np.array(sorted(v))[2:]-np.array(sorted(v))[:-2])<=10]
keep=~np.isin(code,bad); m=(T["lag"]==0)&(T["ns"]<30)&(T["a"]<T["b"]); D["close"]=np.stack([T["a"][m],T["b"][m]],1)
Q={"all":(M.Lift(D,T,M.NEAR,M.DAY,M.YEARS),M.Lift(D,T,M.NEAR,M.MONTH,M.YEARS)),"no 25 km company":(M.Lift(D,T,M.NEAR,M.DAY,M.YEARS,keep),M.Lift(D,T,M.NEAR,M.MONTH,M.YEARS,keep))}
del T
def short(S,a,b):
    x,y=a.value(S,S),b.value(S,S); lo=x[0]*np.exp(-1.96*M.spread(D,[(1,x[1])])); e=y[0]-1-.5*(x[0]-1); s=M.spread(D,[(y[0],y[1]),(-.5*x[0],x[1])])
    return x[0],lo,y[0],e,e-1.96*s,e+1.96*s,bool(lo>1 and e+1.96*s<0)
for k,(a,b) in Q.items(): print("REAL",k,np.round(short(D["sperm"],a,b),2),flush=True)
for kind in ("wide 0.8","wide 1.0","company 0.3"):
    r={k:[] for k in Q}
    for i in range(100):
        S,_=Y.world(np.random.default_rng([5,i,*kind.encode()]),D,kind)
        for k,(a,b) in Q.items(): r[k].append(short(S,a,b)[-1])
    print(kind,{k:np.mean(v) for k,v in r.items()},flush=True)

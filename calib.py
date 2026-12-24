"""How often does the rule say yes, WITHOUT its fourth condition, if clicks hide some of the calls and nobody reacts? And what does the check measure then?"""
import sys, numpy as np, concurrent.futures as c
import worlds as w, silence as s
def one(a):
    i,k,hide,three=a; global R
    try: R
    except NameError: R=w.Record("clicks_soldeg.csv")
    m=s.Minutes(w.world(R,np.random.default_rng([i,k,7]),k,three=three,hide=hide)); v=s.verdict(m,say=lambda x:None); out=[]
    for q in s.QUESTIONS:
        r=v[q]
        if r is None: out.append((0,0,np.nan,np.nan)); continue
        a_=m.alarms["orca_call"]; f=lambda p: sum(s.noticed(a_,t,p) for t in r["when"]); out.append((s.answer(r)=="yes",r["encounters"],r["ratio"],f(1-hide)/f(1.0)))
    return out
if __name__=="__main__":
    part=int(sys.argv[1]); jobs=[(k,h,t) for t,k in ((True,300),(False,300)) for h in (0.0,.05,.1,.15,.2,.3,.45,.6)]
    with c.ProcessPoolExecutor(4) as p:
        for k,h,t in jobs[part::8]:
            g=list(p.map(one,[(i,k,h,t) for i in range(400)]))
            for j,q in enumerate(s.QUESTIONS):
                x=np.array([[float(v) for v in r[j]] for r in g]); print(f"RESULT {'three calls' if t else 'many calls'}, {k} encounters, hidden {h:.0%} | {q}: yes {int(x[:,0].sum())} of 400, {np.median(x[:,1]):.0f} count, ratio {np.nanmedian(x[:,2]):.2f}, noticed over clicks {np.nanmean(x[:,3]):.2f} times as often",flush=True)

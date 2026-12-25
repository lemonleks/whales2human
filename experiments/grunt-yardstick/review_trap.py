"""Reviewer: the plan's "too early for a grunt" trap put on the FRIENDLY line. Uses the race of grunt.py on purpose (an attack, not a recount).
python -I review_trap.py grunt.py INPUTS [tables]"""
import importlib.util,sys,numpy as np
sp=importlib.util.spec_from_file_location('grunt',sys.argv[1]); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
src=open(sys.argv[1]).read()
a="return np.vstack([E(fr), tw, E(ca), E(no)])"; assert a in src
new=src.replace(a,"""if EF:
            H=fr*np.exp(-t0/TAU)*6*TAU; u=r.exponential(1,N); v=np.divide(u,H,out=np.full(N,2.),where=H>1e-9); tf=np.where(v<1,-TAU*np.log(np.clip(1-v,1e-12,1)),np.inf)
            return np.vstack([tf,tw,E(ca),E(no)])
        return np.vstack([E(fr), tw, E(ca), E(no)])""").replace('fr = L(.02,','fr = L(BASE,').replace('for k in {tuple(x[:2]) for x in t.keys}}','for k in sorted({tuple(x[:2]) for x in t.keys})}')   # sorted: grunt.py walks a set, so its trials change from run to run
rows=G.chacma(sys.argv[2]); t=G.Table(rows)
y=G.ys(rows)['friendly']; real=G.same_pair(t,y,B=10,R=9)['odds']
for nm,EF,TAU,BASE,early in(('steady pace, as in after.py',0,1.,.0065,False),('friendly acts early (x6, fading by 1/e per unit, the plan rule for giving way)',1,1.,.0025,False),('friendly acts and giving way both early',1,1.,.0025,True)):
    ns={'__name__':'x','__file__':sys.argv[1],'EF':EF,'TAU':TAU,'BASE':BASE}; exec(compile(new,'x','exec'),ns)
    for f in(1.,1.5,2.,3.):
        s=[];o=[];ra=[]
        for i in range(int(sys.argv[3]) if len(sys.argv)>3 else 200):
            g,yy=ns['made_up'](t,np.random.default_rng([7,i]),f=f,early=early); y0=yy['friendly']; k=yy['gives way']==0
            d=G.same_pair(t,y0,g,B=300,R=799); e=G.same_pair(t,y0,g,B=300,R=799,keep=k)
            s.append((G.shown(d) and G.shown(e) and d['D']*e['D']>0)*np.sign(d['D'])); o.append(d['odds']); ra.append((y0.mean(),g.mean()))
        s=np.array(s); print(f'{nm}; true link x{f}: SHOWN up {100*(s>0).mean():.0f}%, SHOWN down {100*(s<0).mean():.0f}%, median odds seen x{np.median(o):.2f}, as low as real x{real:.2f} in {100*np.mean(np.array(o)<=real):.0f}%, friendly {100*np.mean([q[0] for q in ra]):.1f}%, grunts {np.mean([q[1] for q in ra]):.2f}',flush=True)

"""Ordinary size of each scored move at the real alignment, before any planting."""
import json, sys, numpy as np
import a124_common as c, a1, a2, a6, a7, a8, b1, w678 as w
out={}
for m,n in ((a1,"a1"),(a2,"a2")):
    st={t:{k:c.original(t)[k] for k in ("p","pitch","roll")} for t in m.TAGS}
    out[n]=float(np.median([abs(r[3]) for r in m.targets(st,st)]))
a6.setup(); out["a6"]=float(np.median(abs(np.array([x["y"] for x in a6._build({})]))))
a7.setup(); out["a7"]=float(np.median(np.abs(list(a7.outcomes(a7.unplanted(None)).values()))))
a8.setup(); out["a8"]=float(np.median([abs(e.now[1]) for e in a8._events({})]))
import s160
m,base=s160.displaced([0]*4); out["b1"]=float(np.median(abs(b1.rows(m,base).y.to_numpy())))
json.dump(out,open("S-real.json","w"),indent=1)
for k,v in out.items(): print(k, round(v,3), "displaced", round(json.load(open(f"S-{k}.json"))["S"],3))

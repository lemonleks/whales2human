"""Recount development cases and test new edits under both rules."""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
from detector import analyze
from study import REFS, edits, read, write


def cases(files,inputs_only=False):
    for i,(a,na) in sorted(files["a"].items()):
        for j,(b,nb) in sorted(files["b"].items()):
            ref = REFS.get((i,j))
            pair = f"A{i}/B{j}"
            batch = [("original" if ref is not None else "other",None,0,None,b,nb),
                     ("reversal",None,0,None,nb-1-b[::-1],nb)]
            if ref is not None:
                batch.extend(edits(b,na,nb,ref))
                lo,hi = max(0,-ref),min(nb,na-ref)
                kept = np.random.default_rng(5562+(i==16)).random(len(b))>=0.2
                batch.append(("loss_only",None,0,None,b[kept],nb))
                for pct in (25,45,55,75):
                    cut=lo+(hi-lo)*pct//100
                    for size in (-900,-300,-60,60,300,900):
                        z=b+size*(b>=cut)
                        batch.append(("fresh",pct,size,cut+ref,z,nb+size))
                        batch.append(("loss",pct,size,cut+ref,z[kept],nb+size))
                for size in (-300,-60,60,300):
                    fraction=np.clip((b-(lo+hi)//2+10000)/20000,0,1)
                    z=b+np.rint(size*fraction).astype(np.int64)
                    batch.append(("ramp",50,size,None,z,nb+size))
            for kind,pct,size,true_t,z,n in batch:
                x=dict(pair=pair,kind=kind,pct=pct,edit_ms=size,true_a_ms=true_t)
                if inputs_only:
                    yield x,a,z,na,n
                    continue
                for first in (True,False):
                    if first and kind not in ("fresh","loss","loss_only","ramp"):
                        continue
                    r=analyze(a,z,na,n,first_pass=first)
                    row=dict(**x,version=1 if first else 2,**r)
                    if true_t is not None:
                        dt = r["time_a_ms"]-true_t if r.get("time_a_ms") is not None else None
                        dj = r["step_ms"]-size if r["status"]=="step" else None
                        row.update(time_error_ms=dt,size_error_ms=dj,
                                   strict=int(dt is not None and abs(dt)<=5000 and abs(dj)<=12))
                        if not first and dj is not None:
                            row.update(bracket_contains=int(r["support_start_ms"]<=true_t<=r["support_end_ms"]))
                    yield row


def summary(rows):
    for v in (1,2):
        for kind in sorted(set(r["kind"] for r in rows)):
            subset=[r for r in rows if r["version"]==v and r["kind"]==kind]
            if not subset:
                continue
            print(v,kind,len(subset),dict(Counter(r["status"] for r in subset)))
            if subset[0]["true_a_ms"] is not None:
                for p in sorted(set(r["pair"] for r in subset)):
                    sub=[r for r in subset if r["pair"]==p]
                    print(" ",p,"strict",sum(r["strict"] for r in sub),
                          "size",sum(abs(r["size_error_ms"])<=12 for r in sub if r["status"]=="step"),
                          "interval-only",sum(r["reason"]=="interval_only" for r in sub),
                          "in bracket",sum(r.get("bracket_contains",0) for r in sub))
    for r in rows:
        if r["version"]==2 and ((r["status"]=="step" and r["true_a_ms"] is None)
                or (r["kind"] in ("loss","fresh") and r["strict"]==0)):
            print("review",*[r.get(k) for k in ("pair","kind","pct","edit_ms","status","reason","size_error_ms","time_error_ms")])


if __name__=="__main__":
    rows=list(cases(read(Path(sys.argv[1]))))
    write(rows,Path(sys.argv[2]))
    summary(rows)

"""Reproduce the fixed S04 timestamp perturbation grid. No raw data written."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
import sys
import numpy as np
from detector import analyze, peaks

BASE = Path(__file__).parent
REFS = {(15,19):-1190,(16,21):18277}


def read(root):
    files = {"a":{}, "b":{}}
    for line in (BASE/"audio.sha256").read_text().splitlines():
        sha,name = line.split()
        path = root/name
        with path.open("rb") as src:
            if hashlib.file_digest(src,"sha256").hexdigest()!=sha:
                raise ValueError(f"Unexpected version of {name}")
        files[name[5]][int(path.stem.split("_")[-1])] = peaks(path)
    return files


def edits(b,na,nb,lag):
    lo,hi = max(0,-lag),min(nb,na-lag)
    for kind,positions,sizes in [
            ("step",(15,35,65,85),(-1200,-600,-120,-35,35,120,600,1200)),
            ("pilot",(20,50,80),(50,250,1000))]:
        for pct in positions:
            cut = lo+(hi-lo)*pct//100
            for j in sizes:
                yield kind,pct,j,cut+lag,b+j*(b>=cut),nb+j
    for j in (-160,-80,-40,40,80,160):
        yield "drift",None,j,None,b+np.rint(b*j/nb).astype(np.int64),nb+j
    for pct in (25,50,75):
        c = lo+(hi-lo)*pct//100
        for width in (10000,30000):
            yield "gap",pct,width,None,b[(b<c-width//2)|(b>=c+width//2)],nb


def trials(files):
    for i,(a,na) in sorted(files["a"].items()):
        for j,(b,nb) in sorted(files["b"].items()):
            ref = REFS.get((i,j))
            pair = f"A{i}/B{j}"
            cases = [("original" if ref is not None else "other",None,0,None,b,nb),
                     ("reversal",None,0,None,nb-1-b[::-1],nb)]
            if ref is not None:
                cases.extend(edits(b,na,nb,ref))
            for kind,pct,size,true_t,z,n in cases:
                r = analyze(a,z,na,n,first_pass=True)
                row = dict(pair=pair,kind=kind,pct=pct,edit_ms=size,true_a_ms=true_t)
                if true_t is not None:
                    dt = r["time_a_ms"]-true_t if r["status"]=="step" else None
                    dj = r["step_ms"]-size if r["status"]=="step" else None
                    row.update(time_error_ms=dt,size_error_ms=dj,
                               strict=int(dt is not None and abs(dt)<=5000 and abs(dj)<=12))
                yield {**row,**r}


def write(rows,dest):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with dest.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=keys,lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(rows):
    for kind in ("original","step","pilot","drift","gap","other","reversal"):
        subset = [r for r in rows if r["kind"]==kind]
        print(kind,len(subset),dict(Counter(r["status"] for r in subset)))
    for p in ("A15/B19","A16/B21"):
        for lo,hi in ((35,35),(120,1200)):
            sub = [r for r in rows if r["kind"]=="step" and r["pair"]==p and lo<=abs(r["edit_ms"])<=hi]
            print(p,lo,hi,sum(r["strict"] for r in sub),"/",len(sub))
    for r in rows:
        if r["kind"] in ("step","pilot") and not r["strict"] or r["kind"] not in ("step","pilot") and r["status"]=="step":
            print("review",*[r.get(k) for k in ("pair","kind","pct","edit_ms","status","reason","size_error_ms","time_error_ms")])


if __name__=="__main__":
    rows=list(trials(read(Path(sys.argv[1]))))
    write(rows,Path(sys.argv[2]))
    report(rows)

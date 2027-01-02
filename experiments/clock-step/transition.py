"""Conservative check of abrupt changes against a range of smooth changes."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np
from detector import analyze, screen
from study import read, REFS, write
from waveform import score, audio_cases
from stress import cases


def challenge(files):
    for (i,j),lag in REFS.items():
        a,na = files["a"][i]
        b,nb = files["b"][j]
        lo,hi = max(0,-lag),min(nb,na-lag)
        for pct in (33,50,67):
            mid = lo+(hi-lo)*pct//100
            for size in (-500,-100,100,500):
                for seconds in (0,12,24,36):
                    width = seconds*1000
                    if width:
                        w = np.clip((b-mid+width//2)/width,0,1)
                    else:
                        w = b>=mid
                    z = b+np.rint(size*w).astype(np.int64)
                    row = dict(pair=f"A{i}/B{j}",kind=f"transition_{seconds}",pct=pct,
                               edit_ms=size,true_a_ms=None if width else mid+lag)
                    yield row,a,z,na,nb+size


def review(row,a,b,na,nb):
    before = analyze(a,b,na,nb)
    r = screen(a,b,na,before)
    return score(dict(**row,prior_status=before["status"]),r)


def evaluate(root):
    files = read(root)
    for row,a,b,na,nb in challenge(files):
        yield review(row,a,b,na,nb)
    for row,a,b,na,nb in audio_cases(root):
        yield review(row,a,b,na,nb)
    for row,a,b,na,nb in cases(files,inputs_only=True):
        yield review(row,a,b,na,nb)


def report(rows):
    for kind in sorted(set(r["kind"] for r in rows)):
        for pair in ("A15/B19","A16/B21") if kind not in ("other","reversal") else ("all",):
            sub = [r for r in rows if r["kind"]==kind and (pair=="all" or r["pair"]==pair)]
            print(kind,pair,len(sub),dict(Counter(r["status"] for r in sub)),
                  "strict",sum(r.get("strict",0) for r in sub))
    for r in rows:
        if r["status"]=="step" and (r["true_a_ms"] is None or not r["strict"]):
            print("review",*[r.get(k) for k in ("pair","kind","pct","edit_ms","reason","ramp_margin")])


if __name__=="__main__":
    rows = list(evaluate(Path(sys.argv[1])))
    write(rows,Path(sys.argv[2]))
    report(rows)

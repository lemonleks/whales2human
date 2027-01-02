"""Insert, delete or mute samples in memory before peak extraction."""
from collections import Counter
import hashlib
from pathlib import Path
import sys
import numpy as np
import soundfile as sf
from detector import analyze, extract, peaks
from study import BASE, REFS, write


def audio_cases(root):
    hashes = {name:sha for sha,name in
              (s.split() for s in (BASE/"audio.sha256").read_text().splitlines())}
    for (i,j),lag in REFS.items():
        pa,pb = root/f"sw140a_Coda_{i}.flac", root/f"sw140b_Coda_{j}.flac"
        for path in (pa,pb):
            with path.open("rb") as f:
                if hashlib.file_digest(f,"sha256").hexdigest()!=hashes[path.name]:
                    raise ValueError(f"Unexpected version of {path.name}")
        a,na = peaks(pa)
        data,_ = sf.read(pb,dtype="float32")
        nb = len(data)//60
        lo,hi = max(0,-lag),min(nb,na-lag)
        for pct in (30,50,70):
            cut = lo+(hi-lo)*pct//100
            k = 60*cut
            for duration in (75,450):
                silence = np.zeros(60*duration,dtype=data.dtype)
                for kind in ("insert","delete","mute"):
                    tail = k if kind=="insert" else k+len(silence)
                    middle = silence[:0] if kind=="delete" else silence
                    b,n = extract(np.concatenate([data[:k],middle,data[tail:]]))
                    edit = duration if kind=="insert" else -duration if kind=="delete" else 0
                    assert n==nb+edit
                    row = dict(pair=f"A{i}/B{j}",kind=kind,pct=pct,duration_ms=duration,
                               edit_ms=edit,true_a_ms=cut+lag if edit else None)
                    yield row,a,b,na,n


def score(row,r):
    t = row["true_a_ms"]
    scores = {}
    if t is not None:
        dt = r["time_a_ms"]-t if r.get("time_a_ms") is not None else None
        dj = r["step_ms"]-row["edit_ms"] if r["status"]=="step" else None
        scores.update(time_error_ms=dt,size_error_ms=dj,
                      strict=int(dt is not None and abs(dt)<=5000 and abs(dj)<=12),
                      bracket_contains=int(dj is not None and r["support_start_ms"]<=t<=r["support_end_ms"]))
    return {**row,**r,**scores}


def summary(rows):
    for pair in sorted(set(r["pair"] for r in rows)):
        for kind in ("insert","delete","mute"):
            sub = [r for r in rows if r["kind"]==kind and r["pair"]==pair]
            print(pair,kind,len(sub),dict(Counter(r["status"] for r in sub)))
            if kind!="mute":
                print("  strict",sum(r["strict"] for r in sub),
                      "size",sum(abs(r["size_error_ms"])<=12 for r in sub if r["status"]=="step"),
                      "in bracket",sum(r["bracket_contains"] for r in sub))
    for r in rows:
        if r.get("strict")==0 or r["kind"]=="mute" and r["status"]=="step":
            print("review",*[r.get(k) for k in ("pair","kind","pct","edit_ms","status","reason","size_error_ms","time_error_ms")])


if __name__=="__main__":
    rows = [score(row,analyze(a,b,na,nb)) for row,a,b,na,nb in audio_cases(Path(sys.argv[1]))]
    write(rows,Path(sys.argv[2]))
    summary(rows)

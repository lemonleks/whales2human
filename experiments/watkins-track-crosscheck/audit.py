"""Replay the frozen Watkins cross-pair engineering gate; no audio needed."""
import bisect
import collections
import csv
import gzip
import hashlib
import json
import math
import pathlib
import sys

FILES = {
    "83022_12": "03f515105e4bbb051066490b8df80bb18b39c70d",
    "83022_34": "64a5b14c698479c53f1a55ebfe3a7921ded2eb9f",
    "84015_12": "0626d569ae8aae213ab0d8506bd29ede4db3827c",
    "84015_34": "5c7ec86e26066f79f35c571877dbad2449f43ebe",
    "90040_12": "10fc7cacc6f7456d0782bfada06e262264153363",
    "90040_34": "7cdb069e7e1bb3d8348c20ab269d67275da15f9b",
}
LINES = {
    "83022": [(236,.8),(230,.5),(246,.6),(246,-.2)],
    "84015": [(-24,.8),(-14,-.7),(-6,-.4),(-3,-1.5)],
    "90040": [(2,24.3),(21,24),(-3,25),(3,25.5)],
}
EPS=1e-9
SHIFTS=(0,20,47,133)

def read(root, name):
    path=root/(name+".csv.gz")
    raw=path.read_bytes()
    actual=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    assert actual==FILES[name], (name,actual)
    with gzip.open(path,"rt",newline="") as handle:
        rows=[]
        for i,r in enumerate(csv.DictReader(handle)):
            t,d,s,l=(float(r[k]) for k in ("t_s","delay_ms","source","level_db"))
            if not all(map(math.isfinite,(t,d,s,l))) or s!=int(s):
                raise ValueError((name,i))
            rows.append((t,i,int(s)))
    rows.sort()
    return rows,hashlib.sha256(raw).hexdigest()

def windows(rows):
    by=collections.defaultdict(list)
    for row in rows:
        by[row[2]].append(row)
    out=[]; runs=remainders=0
    for key,group in by.items():
        run=[]
        def finish():
            nonlocal runs,remainders
            if not run: return
            runs+=1
            n=len(run)//5
            out.extend(tuple(run[5*i:5*i+5]) for i in range(n))
            remainders+=len(run)%5
        for row in group:
            if run and not .2-EPS<=row[0]-run[-1][0]<=2+EPS:
                finish();run=[]
            run.append(row)
        finish()
    out.sort(key=lambda x:(x[0][0],x[0][1]))
    assert len(out)*5+remainders==len(rows)
    return out,runs,remainders,len(by)

def clock(t,tape,direction):
    fit=[(a+b*t/60)/1000 for a,b in LINES[tape]]
    lo,hi=min(fit)-.1,max(fit)+.1
    return (-hi,-lo) if direction=="34" else (lo,hi)

def range_ids(times,lo,hi):
    return range(bisect.bisect_left(times,lo-EPS),bisect.bisect_right(times,hi+EPS))

def align(ts,times,lo,hi,shift,tol):
    """Count up to two possible paths; labels are unavailable here."""
    first=ts[0]; hits=0; answer=None
    for i in range_ids(times,first+lo+shift,first+hi+shift):
        lag=times[i]-first
        rest=[range_ids(times,x+lag-tol,x+lag+tol) for x in ts[1:]]
        count=math.prod(len(r) for r in rest)
        if count==0: continue
        hits+=count
        if hits>=2: return 2,None
        answer=(i,*(r.start for r in rest))
        assert all(a<b for a,b in zip(answer,answer[1:]))
    return hits,answer

def wilson(k,n):
    if not n:return None
    p=k/n; z=1.95996398454; den=1+z*z/n; center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [round(center-half,4),round(center+half,4)]

def summarize(matches,secondary,total,missing,ambig):
    usage=collections.Counter(i for _,p in matches for i in p)
    coherent=fragmented=prefix=prefix_break=0
    clean=clean_coherent=0; example=None
    for num,path in matches:
        labels=[secondary[i][2] for i in path]
        same=len(set(labels))==1
        coherent+=same;fragmented+=not same
        if len(set(labels[:4]))==1:
            prefix+=1;prefix_break+=not same
        if all(usage[i]==1 for i in path):
            clean+=1;clean_coherent+=same
        if not same and example is None:
            example={"window":num,"secondary_labels":labels}
    assert missing+ambig+len(matches)==total
    return dict(eligible=total,missing=missing,ambiguous=ambig,unique=len(matches),
                coherent=coherent,fragmented=fragmented,prefix_same=prefix,
                prefix_break=prefix_break,colliding=len(matches)-clean,
                noncolliding=clean,noncolliding_coherent=clean_coherent,
                coherence_wilson=wilson(coherent,len(matches)),first_fragment=example)

def run(root):
    tables={}; digests={}
    for name in FILES:
        tables[name],digests[name]=read(root,name)
    out={"sha256":digests,"panel":[]}
    for tape in LINES:
        for direction in ("34","12"):
            primary=tables[tape+"_"+direction]
            secondary=tables[tape+"_"+("12" if direction=="34" else "34")]
            times=[x[0] for x in secondary]
            wins,runs,rem,nlabels=windows(primary)
            eligible=[]
            for idx,w in enumerate(wins,1):
                ts=tuple(row[0] for row in w);lo,hi=clock(ts[0],tape,direction)
                if ts[0]+lo-.003>=times[0]-EPS and ts[-1]+hi+133+.003<=times[-1]+EPS:
                    eligible.append((idx,ts,lo,hi))
            for tolerance in (.002,.003,.005):
                panel=dict(tape=tape,primary=direction,tolerance_ms=round(tolerance*1000),
                           rows=len(primary),labels=nlabels,runs=runs,remainder_rows=rem,
                           windows=len(wins),edge_excluded=len(wins)-len(eligible),shifts={})
                for shift in SHIFTS:
                    missing=ambig=0;matches=[]
                    for idx,ts,lo,hi in eligible:
                        n,path=align(ts,times,lo,hi,shift,tolerance)
                        if n==0:missing+=1
                        elif n==2:ambig+=1
                        else: matches.append((idx,path))
                    panel["shifts"][str(shift)]=summarize(matches,secondary,len(eligible),missing,ambig)
                s=panel["shifts"]; real=s["0"]
                gates={
                    "n20":real["unique"]>=20,
                    "coverage25":4*real["unique"]>=real["eligible"] and real["eligible"]>0,
                    "coherence80":5*real["coherent"]>=4*real["unique"] and real["unique"]>0,
                    "shift10":10*sum(s[str(i)]["unique"] for i in SHIFTS[1:])<=3*real["unique"] and real["unique"]>0,
                }
                panel["gates"]=gates
                out["panel"].append(panel)
    main=[p for p in out["panel"] if p["tape"]!="90040" and p["tolerance_ms"]==3 and p["primary"]=="34"]
    out["both_main_pass"]=all(all(p["gates"].values()) for p in main)
    out["illustrative_binomial_pass"]={str(p):sum(math.comb(20,k)*p**k*(1-p)**(20-k) for k in range(16,21)) for p in (.9,.6)}
    return out

def self_test():
    ts=(1.,1.5,2.,2.5,3.)
    p=[x+.01 for x in ts]
    n,ids=align(ts,p,-.01,.02,0,.003); assert (n,ids)==(1,(0,1,2,3,4))
    assert align(ts,p[:-1],-.01,.02,0,.003)[0]==0
    assert align(ts,sorted(p+[2.012]),-.01,.02,0,.003)[0]==2
    rows=[(t,i,7) for i,t in enumerate(p)]; rows[4]=(p[4],4,8)
    r=summarize([(1,ids),(2,ids)],rows,2,0,0)
    assert (r["fragmented"],r["prefix_break"],r["colliding"])==(2,2,2)

if __name__=="__main__":
    self_test()
    print(json.dumps(run(pathlib.Path(sys.argv[1])),indent=2,sort_keys=True))

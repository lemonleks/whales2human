"""Separate SQL reconstruction of prefixes, paths, outcomes and controls."""
import collections
import json
import pathlib
import runpy
import sys

C=runpy.run_path(str(pathlib.Path(__file__).with_name("check.py")))
EPS=1e-9
KEYS=("issued","target","unique_target","missing","ambiguous","wrong","hit","no_target")

def get_blocks(db,pair):
    q="""with previous as (
        select *, lag(t) over(partition by label order by t,rid) as last
        from clicks where pair=?
      ), runs as (
        select *, sum(case when last is null or t-last<.2-1e-9 or t-last>2+1e-9 then 1 else 0 end)
          over(partition by label order by t,rid) as run from previous
      ), numbered as (
        select *, (row_number() over(partition by label,run order by t,rid)-1)/5 as block from runs
      )
      select label,run,block,t,rid from numbered order by label,run,block,t,rid"""
    group=collections.defaultdict(list)
    for label,run,block,t,rid in db.execute(q,(pair,)):group[(label,run,block)].append((t,rid))
    return sorted([x for x in group.values() if len(x)>=4],key=lambda x:x[0])

def query(db,pair,x,tol):
    return C["nearby"](db,pair,x-tol,x+tol)

def outcome(db,pair,target,lag,expected,tol,extra=0):
    if target is None:return "no_target",None
    found=query(db,pair,target+lag+extra,tol)
    if len(found)!=1:return ("ambiguous" if found else "missing"),None
    row=found[0]
    return ("hit" if row[2]==expected else "wrong"),row[0]

def summarize(events,kind):
    a=collections.Counter(e["status"] for e in events if e["kind"]==kind)
    a["issued"]=sum(a.values())
    a["target"]=a["issued"]-a["no_target"]
    a["unique_target"]=a["hit"]+a["wrong"]
    return {k:a[k] for k in KEYS}

def analyze(db,pair,eligible,shift,tol):
    prefix=collections.Counter(); events=[]
    for num,ts,lo,hi,target in eligible:
        possibilities=[]
        deadline=ts[3]+hi+shift+tol
        for first in C["nearby"](db,pair,ts[0]+lo+shift,ts[0]+hi+shift):
            choices=[query(db,pair,first[1]+t-ts[0],tol) for t in ts[1:]]
            if any(len(x)==0 for x in choices):continue
            if any(len(x)>1 for x in choices):
                possibilities=[None,None];break
            possibilities.append((first,*(x[0] for x in choices)))
            if len(possibilities)>1:break
        if len(possibilities)!=1:
            prefix["ambiguous" if possibilities else "missing"]+=1;continue
        path=possibilities[0]
        lag=path[0][1]-ts[0]
        if ts[-1]+.2+lag-tol<=deadline+EPS:
            prefix["deadline"]+=1;continue
        labels=[row[2] for row in path];kind="stable" if len(set(labels))==1 else "mixed"
        prefix[kind]+=1
        status,rid=outcome(db,pair,target,lag,labels[-1],tol)
        events.append(dict(kind=kind,status=status,target=target,lag=lag,label=labels[-1],
                           rows=[r[0] for r in path]+([] if rid is None else [rid])))
    r={"eligible":len(eligible),"eligible_targets":sum(x[-1] is not None for x in eligible),
       "prefix_counts":{k:prefix[k] for k in ("missing","ambiguous","deadline","stable","mixed")},
       **{k:summarize(events,k) for k in ("stable","mixed")}}
    if shift==0:
        uses=collections.Counter(i for e in events for i in e["rows"])
        survivor=[e for e in events if all(uses[i]==1 for i in e["rows"])]
        r["noncolliding"]={k:summarize(survivor,k) for k in ("stable","mixed")}
        r["target_shifts"]={}
        for extra in (20,47,133):
            moved=[]
            for e in events:
                status,rid=outcome(db,pair,e["target"],e["lag"],e["label"],tol,extra)
                moved.append(dict(e,status=status))
            r["target_shifts"][str(extra)]={k:summarize(moved,k) for k in ("stable","mixed")}
    return r

def compare(got,want):
    for k,v in got.items():
        if isinstance(v,dict):compare(v,want[k])
        else:assert v==want[k],(k,v,want[k])

def run(root,expected):
    want=json.loads(expected.read_text());count=0
    for tape in C["CLOCK"]:
        db=C["load_db"](root,tape)
        for pair in (34,12):
            other=46-pair
            blocks=get_blocks(db,pair)
            t_end=db.execute("select max(t) from clicks where pair=?",(pair,)).fetchone()[0]
            lo_end,hi_end=db.execute("select min(t),max(t) from clicks where pair=?",(other,)).fetchone()
            eligible=[]
            for idx,b in enumerate(blocks,1):
                ts=tuple(t for t,rid in b[:4]);target=b[4][0] if len(b)==5 else None
                lo,hi=C["bounds"](ts,tape,pair)
                if ts[-1]+2<=t_end+EPS and ts[0]+lo-.005>=lo_end-EPS and ts[3]+2+hi+133+.005<=hi_end+EPS:
                    eligible.append((idx,ts,lo,hi,target))
            for tol in (2,3,5):
                panel=next(p for p in want["panels"] if p["tape"]==tape and p["primary"]==str(pair) and p["tolerance_ms"]==tol)
                assert panel["prefixes"]==len(blocks) and panel["edge_excluded"]==len(blocks)-len(eligible)
                for shift in (0,20,47,133):
                    got=analyze(db,other,eligible,shift,tol/1000);compare(got,panel["shifts"][str(shift)])
                    count+=1
                if tol==3:
                    real=panel["shifts"]["0"]
                    print(tape,pair,real["eligible"],real["stable"]["issued"],real["stable"]["target"],real["stable"]["hit"],
                          real["mixed"]["target"],real["mixed"]["hit"])
    print(f"Agreed: {count} prefix-and-target panels, including 18 collision and 54 target-only shift panels.")

if __name__=="__main__":
    run(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path(__file__).with_name("prefix-output.json"))

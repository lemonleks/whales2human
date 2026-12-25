"""Four-click table-prefix follow-up: no fifth information enters the matcher."""
import bisect
import collections
import json
import pathlib
import runpy
import sys

A=runpy.run_path(str(pathlib.Path(__file__).with_name("audit.py")))
EPS=A["EPS"]; SHIFTS=A["SHIFTS"]

def scan(group):
    """Emit a prefix at mark four; only later associate a target, if eligible."""
    run=[]; out=[]
    for row in group:
        if run and not .2-EPS<=row[0]-run[-1][0]<=2+EPS:
            run=[]
        run.append(row)
        if len(run)==4:
            out.append([tuple(run),None])
        elif len(run)==5:
            out[-1][1]=row
            run=[]
    return out

def prefixes(rows):
    by=collections.defaultdict(list)
    for row in rows:by[row[2]].append(row)
    out=[]
    for group in by.values():
        pairs=scan(group)
        pos={row[1]:i for i,row in enumerate(group)}
        for prefix,target in pairs:
            # Remove every mark after the fourth, including the possible fifth.
            shorter=scan(group[:pos[prefix[-1][1]]+1])
            assert shorter[-1][0]==prefix and shorter[-1][1] is None
            out.append((prefix,target))
    return sorted(out,key=lambda x:(x[0][0][0],x[0][0][1]))

def predict(ts,times,secondary,lo,hi,shift,tol):
    deadline=ts[-1]+hi+shift+tol
    n,path=A["align"](ts,times,lo,hi,shift,tol)
    # Verify the full-array query did not rely on any mark beyond the deadline.
    cutoff=bisect.bisect_right(times,deadline+EPS)
    assert (n,path)==A["align"](ts,times[:cutoff],lo,hi,shift,tol)
    if n!=1: return ("missing" if n==0 else "ambiguous"),None
    lag=times[path[0]]-ts[0]
    if ts[-1]+.2+lag-tol<=deadline+EPS:return "deadline",None
    labels=[secondary[i][2] for i in path]
    kind="stable" if len(set(labels))==1 else "mixed"
    return kind,(path,lag,labels[-1])

def target_status(target,times,secondary,lag,label,tol,extra=0):
    if target is None:return "no_target",None
    t=target[0]+lag+extra
    ids=A["range_ids"](times,t-tol,t+tol)
    if not len(ids):return "missing",None
    if len(ids)>1:return "ambiguous",None
    i=ids.start
    return ("hit" if secondary[i][2]==label else "wrong"),i

def describe(events,kind):
    selected=[x for x in events if x["kind"]==kind]
    out={k:sum(x["status"]==k for x in selected) for k in ("no_target","missing","ambiguous","wrong","hit")}
    out["issued"]=len(selected)
    out["target"]=len(selected)-out["no_target"]
    out["unique_target"]=out["wrong"]+out["hit"]
    assert sum(out[k] for k in ("no_target","missing","ambiguous","wrong","hit"))==out["issued"]
    return out

def process(windows,times,secondary,shift,tol):
    counts=collections.Counter();events=[]
    first_failure=None
    for idx,ts,lo,hi,target in windows:
        kind,forecast=predict(ts,times,secondary,lo,hi,shift,tol)
        counts[kind]+=1
        if forecast is None:continue
        path,lag,label=forecast
        status,row=target_status(target,times,secondary,lag,label,tol)
        events.append(dict(index=idx,kind=kind,status=status,path=path,
                           lag=lag,label=label,row=row,target=target))
        if kind=="stable" and status in ("missing","ambiguous","wrong") and first_failure is None:
            first_failure={"prefix":idx,"status":status}
    result={"eligible":len(windows),"eligible_targets":sum(w[4] is not None for w in windows),
            "prefix_counts":{k:counts[k] for k in ("missing","ambiguous","deadline","stable","mixed")},
            "stable":describe(events,"stable"),"mixed":describe(events,"mixed"),
            "first_stable_failure":first_failure}
    assert sum(counts.values())==len(windows)
    if shift==0:
        uses=collections.Counter(row for e in events for row in (*e["path"],*(() if e["row"] is None else (e["row"],))))
        survivor=[e for e in events if all(uses[i]==1 for i in (*e["path"],*(() if e["row"] is None else (e["row"],))))]
        result["noncolliding"]={k:describe(survivor,k) for k in ("stable","mixed")}
        result["target_shifts"]={}
        for extra in SHIFTS[1:]:
            moved=[]
            for e in events:
                status,row=target_status(e["target"],times,secondary,e["lag"],e["label"],tol,extra)
                moved.append(dict(e,status=status,row=row))
            result["target_shifts"][str(extra)]={k:describe(moved,k) for k in ("stable","mixed")}
        stable=result["stable"];hit=stable["hit"]
        result["gates"]={
            "n20":stable["target"]>=20,
            "hit80":stable["target"]>0 and 5*hit>=4*stable["target"],
            "shift10":hit>0 and 10*sum(s["stable"]["hit"] for s in result["target_shifts"].values())<=3*hit,
        }
    return result

def run(root):
    data={}; hashes={}
    for f in A["FILES"]:data[f],hashes[f]=A["read"](root,f)
    panels=[]
    for tape in A["LINES"]:
        for pair in ("34","12"):
            primary=data[tape+"_"+pair];secondary=data[tape+"_"+("12" if pair=="34" else "34")]
            times=[r[0] for r in secondary]
            all_prefixes=prefixes(primary);eligible=[]
            for idx,(prefix,target) in enumerate(all_prefixes,1):
                ts=tuple(r[0] for r in prefix);lo,hi=A["clock"](ts[0],tape,pair)
                if (ts[-1]+2<=primary[-1][0]+EPS and ts[0]+lo-.005>=times[0]-EPS and
                    ts[-1]+2+hi+133+.005<=times[-1]+EPS):
                    eligible.append((idx,ts,lo,hi,target))
            for ms in (2,3,5):
                panels.append({"tape":tape,"primary":pair,"tolerance_ms":ms,"prefixes":len(all_prefixes),
                               "edge_excluded":len(all_prefixes)-len(eligible),
                               "shifts":{str(s):process(eligible,times,secondary,s,ms/1000) for s in SHIFTS}})
    main=[p for p in panels if p["primary"]=="34" and p["tolerance_ms"]==3 and p["tape"]!="90040"]
    return {"sha256":hashes,"panels":panels,"both_main_pass":all(all(p["shifts"]["0"]["gates"].values()) for p in main)}

def self_test():
    rows=[(i*.5,i,5) for i in range(4)]
    assert scan(rows)==[[tuple(rows),None]]
    fifth=(2.,4,5)
    assert scan(rows+[fifth])==[[tuple(rows),fifth]]
    assert scan(rows+[(4.,4,5)])==[[tuple(rows),None]]
    times=[.01,.51,1.01,1.51,2.01]; secondary=[(t,i,6) for i,t in enumerate(times)]
    kind,p=predict((0.,.5,1.,1.5),times,secondary,-.03,.03,0,.003)
    assert kind=="stable" and target_status(fifth,times,secondary,p[1],p[2],.003)[0]=="hit"
    assert target_status(fifth,times[:-1],secondary[:-1],p[1],p[2],.003)[0]=="missing"
    secondary[-1]=(times[-1],4,9)
    assert target_status(fifth,times,secondary,p[1],p[2],.003)[0]=="wrong"
    assert predict((0.,.5,1.,1.5),times,secondary,-.03,.25,0,.003)[0]=="deadline"

if __name__=="__main__":
    self_test()
    print(json.dumps(run(pathlib.Path(sys.argv[1])),indent=2,sort_keys=True))

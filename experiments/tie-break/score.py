"""Offline recount of fixed-delay decisions and the extra choices on ties. NumPy only."""
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
COLUMNS = ("F22", "E", "combined", "smaller", "early", "late")


def read(file):
    with file.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


META = {r["view"]:r["date"] for r in read(HERE/"views.csv")}


def residual(r, link):
    shift = int(link["a"])-int(r["A"])
    return max(abs(int(link[k])-int(r[k.upper()])-shift) for k in "pbn")


def choices(link, row):
    f, g = residual(link,link), residual(row,link)
    common = [d for d in ("before","after") if all(int(row[w+"_"+d]) for w in "tsd")]
    if not common:
        return
    def outside(w,delta):
        return int(any(abs(int(row["t_"+d])-int(row[w+"_"+d])-delta)<=96 for d in common))
    def vote(delta):
        return outside("s",delta)-outside("d",delta)
    fixed = int(f<=22)-int(g<=22)
    extra = vote(0)
    scores = (fixed,extra,fixed or extra,int(f<g)-int(g<f),vote(-1920),vote(1920))
    return dict(link=link, row=row, scores=scores, pass_both=max(f,g)<=22,
                t=META[link["t"]], r=META[row["rival"]])


def tally(rows):
    a = np.array([x["scores"] for x in rows], dtype=int).reshape(-1,len(COLUMNS))
    return np.stack([(a==k).sum(axis=0) for k in (1,-1,0)],axis=1)


def summarize(tag, rows):
    counts = tally(rows)
    both = sum(x["pass_both"] for x in rows)
    tied = [x for x in rows if x["scores"][0]==0]
    print(tag,len(rows),"F22, combined, smaller error (simultaneous / rival / unresolved)",
          *("/".join(map(str,counts[i])) for i in (0,2,3)), "F22 ties",len(tied),"both pass",both)
    return tied


def percent(grid, wt, wr):
    n = len(wt)
    prod = (wt[:,:,None]*wr[:,None,:]).reshape(n,-1)
    x = prod @ grid.reshape(-1,grid.shape[-1])
    ok = x[:,0]>0
    extra, small, early, late = (x[ok,1:]/x[ok,0:1]).T
    return 100*np.column_stack([extra, extra-np.maximum(early,late), extra-small])


def infer(tied, pool):
    dt = sorted({d for k,d in META.items() if k.startswith("T")})
    dr = dt if pool=="buoy" else sorted({d for k,d in META.items() if k.startswith("F")})
    n,m = len(dt),len(dr)
    grid = np.zeros((n,m,5),dtype=np.int64)
    for x in tied:
        _,e,_,s,u,v = x["scores"]
        grid[dt.index(x["t"]), dr.index(x["r"])] += [1,e,s,u,v]
    def remove(days, seq):
        return np.array([[int(x!=d) for x in days] for d in seq])
    seq = sorted(set(dt+dr))
    point = percent(grid, np.ones((1,n)), np.ones((1,m)))
    deleted = percent(grid,remove(dt,seq),remove(dr,seq))
    rng = np.random.default_rng(5087)
    def weights(k):
        a = rng.integers(k,size=(20000,k))
        return np.column_stack([(a==i).sum(axis=1) for i in range(k)])
    wt = weights(n)
    draws = percent(grid,wt,wt if pool=="buoy" else weights(m))
    coverage = (len(tied),len({x["t"] for x in tied}),len({x["r"] for x in tied}),
                len({x["link"]["t"][-1] for x in tied}))
    print("ties, target dates, rival dates, buoys", *coverage,
          "empty deletions",len(seq)-len(deleted),"empty draws",20000-len(draws))
    if not len(point) or not len(draws) or not len(deleted):
        print("inconclusive")
        return
    print("nonempty draws with no net gain",int(np.count_nonzero(draws[:,0]==0)))
    low,high = np.percentile(draws,[2.5,97.5],axis=0)
    dlow,dhigh = deleted.min(axis=0),deleted.max(axis=0)
    for i,name in enumerate(("gain","over shifted","over smaller")):
        print(name, "per 100 ties, delete and resample",
              *np.round([point[0,i],dlow[i],dhigh[i],low[i],high[i]],3))
    enough = all(v>=floor for v,floor in zip(coverage,(25,3,3,2)))
    gain = (len(deleted)==len(seq) and point[0,0]>=20 and point[0,1]>=10 and
            dlow[0]>0 and low[0]>0)
    smaller = gain and point[0,2]>=5 and dlow[2]>0 and low[2]>0
    def decision(passed):
        return "inconclusive" if not enough else "supported" if passed else "failed"
    print(pool, "gain",decision(gain),"beats smaller error",decision(smaller))


def thin(rows):
    last, kept = {}, []
    for x in sorted(rows,key=lambda x:(x["link"]["t"],int(x["link"]["sample"]))):
        l = x["link"]
        if int(l["p"])-38400>last.get(l["t"],-1):
            kept.append(x)
            last[l["t"]] = int(l["n"])+38400
    return kept


def describe(rows,pool):
    tied = summarize("first",rows)
    for name in ("both pass", "both fail"):
        part = [x for x in tied if x["pass_both"]==(name=="both pass")]
        print(name,len(part),"outside, smaller",*tally(part)[[1,3]].ravel())
    print("outside alone on all",*tally(rows)[1])
    # Post-score diagnostics. Neither changes the choices or the decision.
    print("smaller error wrong (id, combined vote)", *[(x["link"]["id"],x["scores"][2])
          for x in tied if x["scores"][3]<0])
    print("distinct simultaneous and rival middles",
          len({(x["link"]["w"],x["link"]["M"]) for x in rows}),
          len({(x["row"]["rival"],x["row"]["M"]) for x in rows}))
    print("ties per excerpt", *[(w,sum(x["link"]["t"][:3]==w for x in tied))
          for w in sorted({x["link"]["t"][:3] for x in tied})])
    print("early, late on ties",*tally(tied)[4:].ravel())
    for day in sorted({d for k,d in META.items() if k.startswith("T")}):
        part = [x for x in rows if x["t"]==day]
        extra = [x for x in part if not x["scores"][0]]
        print(day,len(part),len(extra),*tally(extra)[[1,3]].ravel())
    infer(tied,pool)
    summarize("nonoverlap",thin(rows))
    safe = [x for x in rows if float(x["link"]["max_excess_m"])<=10]
    summarize("within 10 m",safe)
    print("excess >0 and >10 m",sum(float(x["link"]["max_excess_m"])>0 for x in rows),len(rows)-len(safe))
    print("wrong additions", *(x["link"]["id"] for x in tied if x["scores"][2]<0))
    print("simultaneous additions >10 m", *(x["link"]["id"] for x in tied
          if x["scores"][2]>0 and float(x["link"]["max_excess_m"])>10))


def main(base):
    flows = read(base/"flow.csv")
    links = {x["id"]:x for x in read(base/"links.csv")}
    pairs = read(base/"pairs.csv")
    assert len(flows)==118 and len(links)==sum(int(r["visible"])+int(r["gaps"]) for r in flows)
    print("directions",len(flows))
    for k in list(flows[0])[2:]:
        print(k,sum(int(r[k]) for r in flows))
    for gap in (False,True):
        group = {k:r for k,r in links.items() if (r["m"]=="0")==gap}
        hits = {k:r for k,r in group.items() if r["hit"]=="1"}
        print("gaps" if gap else "visible",len(group),"hits",len(hits))
        for pool in ("ocean","buoy"):
            p = [r for r in pairs if r["pool"]==pool and r["id"] in hits]
            first = [x for x in p if x["choice"]!="closest"]
            assert len(first)==len({r["id"] for r in first})==len({(r["t"],r["sample"]) for r in hits.values()})
            print(pool,"distinct, offers, timed, exact",len(first),
                  *[sum(int(r[k])>0 for r in first) for k in ("offers","timed","exact")])
            for how in ("first","closest"):
                picked = [x for r in p if r["choice"] in (how,"both")
                          if (x:=choices(hits[r["id"]],r)) is not None]
                if not gap and how=="first":
                    describe(picked,pool)
                else:
                    summarize(how,picked)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)

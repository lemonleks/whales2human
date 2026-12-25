"""Independent SQLite range-join implementation of the frozen audit."""
import collections
import csv
import gzip
import json
import pathlib
import sqlite3
import sys

CLOCK={"83022":((236,.8),(230,.5),(246,.6),(246,-.2)),
       "84015":((-24,.8),(-14,-.7),(-6,-.4),(-3,-1.5)),
       "90040":((2,24.3),(21,24),(-3,25),(3,25.5))}
FUZZ=1e-9

def load_db(root,tape):
    db=sqlite3.connect(":memory:")
    db.execute("create table clicks(pair int, rid int, t real, label int, primary key(pair,rid))")
    for pair in (12,34):
        with gzip.open(root/f"{tape}_{pair}.csv.gz","rt") as f:
            db.executemany("insert into clicks values(?,?,?,?)",
                [(pair,i,float(r["t_s"]),int(float(r["source"]))) for i,r in enumerate(csv.DictReader(f))])
    db.execute("create index times on clicks(pair,t)")
    return db

def make_windows(db,pair):
    # SQL assigns runs with lag; row number within the run gives disjoint groups.
    q="""with prev as (
           select *, lag(t) over(partition by label order by t,rid) last
           from clicks where pair=?
        ), runs as (
           select *, sum(case when last is null or t-last<0.2-1e-9 or
                t-last>2+1e-9 then 1 else 0 end)
                over(partition by label order by t,rid) as run
           from prev
        ), numbered as (
           select *, (row_number() over(partition by label,run order by t,rid)-1)/5 chunk
           from runs
        )
        select label,run,chunk,t,rid from numbered order by label,run,chunk,t,rid"""
    groups=collections.defaultdict(list)
    for label,run,chunk,t,rid in db.execute(q,(pair,)):
        groups[(label,run,chunk)].append((t,rid))
    complete=sorted([a for a in groups.values() if len(a)==5],key=lambda a:a[0])
    return complete,len({(a,b) for a,b,c in groups}),sum(len(a) for a in groups.values() if len(a)!=5)

def bounds(times,tape,pair):
    t=times[0]
    xs=[a/1000+b*t/60000 for a,b in CLOCK[tape]]
    return (min(xs)-.1,max(xs)+.1) if pair==12 else (-max(xs)-.1,-min(xs)+.1)

def nearby(db,pair,lo,hi):
    return db.execute("select rid,t,label from clicks where pair=? and t>=? and t<=? order by t,rid",(pair,lo-FUZZ,hi+FUZZ)).fetchall()

def score(db,pair,wins,tolerance,shift):
    tally=collections.Counter();unique=[]
    for num,ts,lo,hi in wins:
        # Relationally enumerate distinct possible paths, stopping at two.
        found=[]
        for first in nearby(db,pair,ts[0]+lo+shift,ts[0]+hi+shift):
            choices=[nearby(db,pair,first[1]+t-ts[0]-tolerance,first[1]+t-ts[0]+tolerance) for t in ts[1:]]
            if any(not x for x in choices):continue
            if any(len(x)>1 for x in choices):
                found=[None,None];break
            found.append((first,*(x[0] for x in choices)))
            if len(found)>1:break
        if not found:tally["missing"]+=1;continue
        if len(found)>1:tally["ambiguous"]+=1;continue
        unique.append((num,found[0]))
    uses=collections.Counter(row[0] for _,path in unique for row in path)
    for _,path in unique:
        labels=[row[2] for row in path];same=len(set(labels))==1
        tally["coherent" if same else "fragmented"]+=1
        if len(set(labels[:4]))==1:
            tally["prefix_same"]+=1
            if not same:tally["prefix_break"]+=1
        if all(uses[row[0]]==1 for row in path):
            tally["noncolliding"]+=1
            if same:tally["noncolliding_coherent"]+=1
        else:tally["colliding"]+=1
    tally["unique"]=len(unique);tally["eligible"]=len(wins)
    return tally

def main(root,expected_file):
    expected=json.loads(expected_file.read_text())
    checked=0
    for tape in CLOCK:
        db=load_db(root,tape)
        for pair in (34,12):
            other=46-pair
            wins,runs,remainder=make_windows(db,pair)
            start,end=db.execute("select min(t),max(t) from clicks where pair=?",(other,)).fetchone()
            screened=[]
            for num,w in enumerate(wins,1):
                ts=[t for t,i in w];lo,hi=bounds(ts,tape,pair)
                if ts[0]+lo-.003>=start-FUZZ and ts[4]+hi+133+.003<=end+FUZZ:
                    screened.append((num,ts,lo,hi))
            for tol in (2,3,5):
                p=next(x for x in expected["panel"] if x["tape"]==tape and x["primary"]==str(pair) and x["tolerance_ms"]==tol)
                assert (len(wins),runs,remainder,len(wins)-len(screened))==(p["windows"],p["runs"],p["remainder_rows"],p["edge_excluded"])
                for shift in (0,20,47,133):
                    got=score(db,other,screened,tol/1000,shift)
                    want=p["shifts"][str(shift)]
                    for k in ("eligible","missing","ambiguous","unique","coherent","fragmented","prefix_same","prefix_break","colliding","noncolliding","noncolliding_coherent"):
                        assert got[k]==want[k],(tape,pair,tol,shift,k,got[k],want[k])
                    checked+=1
                if tol==3:
                    print(tape,pair,len(screened),p["shifts"]["0"]["unique"],p["shifts"]["0"]["coherent"])
    print(f"Agreed: {checked} tape-direction-tolerance-shift panels; 11 counts per panel; all run, remainder and edge counts.")

if __name__=="__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path(__file__).with_name("output.json"))

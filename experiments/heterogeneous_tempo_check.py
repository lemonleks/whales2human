"""Independent SQL case reconstruction and independent coefficient contrasts.

No case IDs are printed or distributed. If the registered coverage gate fails,
no contrast simulations are run by either implementation.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import sqlite3
from pathlib import Path
import heterogeneous_tempo as primary


def finite(v):
    try:
        n=float(v)
        if math.isfinite(n):
            return n
    except (TypeError,ValueError):
        pass
    return None


def sql_cases(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==primary.HASH
    db=sqlite3.connect(":memory:")
    db.create_function("ln",1,math.log)
    db.executescript("""
      CREATE TABLE rows(id INTEGER, day TEXT, tag TEXT, rec TEXT, bout TEXT,
                        t REAL, dur REAL, gap REAL, clicks REAL, wearer REAL);
    """)
    with open(path,encoding="utf-8-sig",newline="") as src:
        rd=csv.DictReader(src)
        for i,r in enumerate(rd):
            tag=r["Tag"].strip()
            day=dt.datetime.strptime(r["Date"].strip()[-4:]+tag[2:5],"%Y%j").date().isoformat()
            rec,bout=(v.strip() if v.strip().lower() not in
                      ('','nan','none','null') else None for v in (r["REC"],r["Bout"]))
            db.execute("INSERT INTO rows VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (i,day,tag,rec,bout,*[finite(r[k]) for k in
                       ('TsTo','Duration','ICI1','nClicks','Focal')]))
    db.executescript("""
      CREATE TEMP VIEW tagcounts AS SELECT day,tag,count(*) n FROM rows
          WHERE tag!='sw133b' GROUP BY day,tag;
      CREATE TEMP VIEW choice AS SELECT day,tag,n FROM (
          SELECT *,row_number() OVER(PARTITION BY day ORDER BY n DESC, tag) rk
          FROM tagcounts) WHERE rk=1;
      CREATE TEMP VIEW kept AS SELECT r.* FROM rows r JOIN choice c USING(day,tag);
      CREATE TEMP VIEW goodgroups AS SELECT day,tag,rec,bout FROM kept
          WHERE rec IS NOT NULL AND bout IS NOT NULL GROUP BY day,tag,rec,bout
          HAVING count(*)=count(DISTINCT t);
      CREATE TEMP TABLE ordered AS SELECT k.*,row_number() OVER(
          PARTITION BY day,tag,rec,bout ORDER BY t,id) rn
          FROM kept k JOIN goodgroups USING(day,tag,rec,bout);
      CREATE TEMP VIEW withprior AS SELECT *,max(CASE WHEN wearer=1 THEN rn END)
          OVER(PARTITION BY day,tag,rec,bout ORDER BY rn ROWS BETWEEN
               UNBOUNDED PRECEDING AND 2 PRECEDING) prior
          FROM ordered;
      CREATE TEMP TABLE candidates AS
          SELECT b.day,b.t,b.id AS bid,a.id AS aid,p.id AS pid,
                 CASE WHEN ln(a.gap/p.gap)>=ln(1.1) THEN 1 ELSE -1 END x,
                 ln(b.gap) response,ln(p.gap) previous
          FROM withprior b JOIN ordered a ON a.day=b.day AND a.tag=b.tag
          AND a.rec=b.rec AND a.bout=b.bout AND a.rn=b.rn-1
          JOIN ordered p ON p.day=b.day AND p.tag=b.tag AND p.rec=b.rec
          AND p.bout=b.bout AND p.rn=b.prior
          WHERE b.wearer=1 AND a.wearer=0
            AND p.clicks>=2 AND a.clicks>=2 AND b.clicks>=2
            AND p.gap>0 AND p.gap<=p.dur AND a.gap>0 AND a.gap<=a.dur
            AND b.gap>0 AND b.gap<=b.dur
            AND p.t+p.dur<=a.t AND a.t-p.t>0 AND a.t-p.t<=60
            AND b.t-(a.t+a.dur) BETWEEN .05 AND 10
            AND abs(ln(a.gap/p.gap))>=ln(1.1);
    """)
    chosen={d:(tag,n) for d,tag,n in db.execute("SELECT * FROM choice")}
    perday={d:[] for d, in db.execute("SELECT DISTINCT day FROM rows ORDER BY day")}
    rejected=0
    nvalid=0
    coverage={}
    all_ids={}
    groups={}
    for day in perday:
        candidates=list(db.execute("SELECT t,bid,aid,pid,x,response,previous FROM candidates WHERE day=? ORDER BY t,bid",(day,)))
        nvalid+=len(candidates)
        used=set()
        for c in candidates:
            ids=c[1:4]
            if any(i in used for i in ids):
                rejected+=1
                continue
            used.update(ids)
            perday[day].append(c)
        cases=perday[day]
        split=len(cases)//2
        support=[sum(q[4]==x for q in half) for half in (cases[:split],cases[split:]) for x in (1,-1)]
        eligible=len(cases)>=8 and all(n>=2 for n in support)
        tag,n=chosen.get(day,(None,0))
        coverage[day]={"tag":tag,"selected_rows":n,"valid_candidates":len(candidates),
                       "disjoint":len(cases),"earlier_plus_minus":support[:2],
                       "later_plus_minus":support[2:],"eligible":eligible}
        all_ids[day]=[c[1:5] for c in cases]
        if eligible:
            groups[day]=cases
    return groups,coverage,all_ids,{"valid_candidates":nvalid,"reused_row_rejected":rejected,
                                  "disjoint_cases":sum(len(c) for c in perday.values()),
                                  "eligible_dates":len(groups),"eligible_cases":sum(map(len,groups.values()))}


def weights(group):
    m=len(group)//2
    vecs=[]
    for lo,hi in ((0,m),(m,len(group))):
        pos=sum(group[i][4]==1 for i in range(lo,hi))
        neg=hi-lo-pos
        vecs.append([0 if not lo<=i<hi else (0.5/pos if c[4]==1 else -0.5/neg)
                     for i,c in enumerate(group)])
    return vecs


def independent_simulation(groups):
    groups=[groups[d] for d in sorted(groups)]
    d=len(groups)
    w=[weights(g) for g in groups]
    n=2000
    def world(offsets, signs, delta):
        ds=[]
        for g,ws,k,s in zip(groups,w,offsets,signs):
            # Different arithmetic: dot products against within-half contrast weights.
            residual=[g[(i+k)%len(g)][5]-g[i][6]+delta*s*g[i][4] for i in range(len(g))]
            ds.append(tuple(math.fsum(a*b for a,b in zip(v,residual)) for v in ws))
        u=abs(math.fsum(q[1] for q in ds)/d)
        score=math.fsum((1 if a>0 else -1 if a<0 else 0)*b for a,b in ds)/d
        return (u,score),[1 if a>0 else -1 if a<0 else 0 for a,b in ds]
    rng=random.Random(202612251)
    plus=[1]*d
    null=[world([rng.randint(1,len(g)-1) for g in groups],plus,0)[0] for _ in range(n)]
    th=[sorted(v[j] for v in null)[1899] for j in (0,1)]
    rng=random.Random(202612252)
    results={}
    accuracy={}
    for _ in range(n):
        offsets=[rng.randint(1,len(g)-1) for g in groups]
        balanced=[1]*((d+1)//2)+[-1]*(d//2)
        rng.shuffle(balanced)
        configurations=[("null",0,plus)]
        for r in (1.10,1.25,1.50):
            configurations.extend([(f"homogeneous_{r:.2f}",math.log(r),plus),
                                   (f"balanced_{r:.2f}",math.log(r),balanced)])
        for label,magnitude,signs in configurations:
            statistic,estimated=world(offsets,signs,magnitude)
            hits=results.setdefault(label,[0,0])
            for j in range(2):
                hits[j]+=statistic[j]>th[j]
            if label.startswith("balanced"):
                accuracy[label]=accuracy.get(label,0)+sum(a==b for a,b in zip(estimated,balanced))
    return th,results,accuracy


def compare_sim(groups,result):
    th,hits,accuracy=independent_simulation(groups)
    assert all(abs(v-result["thresholds"][name])<=1e-12 for v,name in zip(th,("U","S")))
    assert all(hits[k]==[v[name]["hits"] for name in ("U","S")]
               for k,v in result["conditions"].items())
    assert all(accuracy[k]==v["correct"] for k,v in result["balanced_sign_accuracy"].items())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("csv")
    parser.add_argument("result")
    args=parser.parse_args()
    result=json.loads(Path(args.result).read_text())
    groups,cov,ids,counts=sql_cases(args.csv)
    rows,recounts=primary.read(args.csv)
    audit={}
    primary.make_cases(rows,recounts,audit)
    assert audit==ids, "independent selected row IDs differ"
    assert cov==result["date_coverage"],"date coverage differs"
    assert all(v==result["counts"][k] for k,v in counts.items()),"counts differ"
    assert result["coverage_gate"]==(len(groups)>=4)
    print("Independent SQL: exact selected row IDs and all date support match.")
    print(json.dumps(counts,sort_keys=True))
    if len(groups)>=4:
        compare_sim(groups,result["simulation"])
        for day,v in result["omit_one"].items():
            compare_sim({d:c for d,c in groups.items() if d!=day},v["simulation"])
        print("Independent coefficient contrast: thresholds, hits and signs match.")
    else:
        print("Coverage gate failed in both implementations; no simulation was run.")


if __name__=="__main__":
    main()

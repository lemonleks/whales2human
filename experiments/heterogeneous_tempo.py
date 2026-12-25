"""Synthetic opposite-sign tempo calibration. See heterogeneous-tempo-plan.md.

No real target/cue effect is estimated or printed, and no source rows are exported.
Python 3.9+, standard library only.
"""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import math
import random
import re
import statistics
from pathlib import Path

HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
N = 2000
DELTAS = (1.10, 1.25, 1.50)
CAL_SEED, TEST_SEED = 202612251, 202612252


def num(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (ValueError, TypeError):
        return None


def label(x):
    v = x.strip()
    return None if v.lower() in ("", "nan", "none", "null") else v


def read(path):
    path = Path(path)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASH
    counts = collections.Counter()
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            tag = r["Tag"].strip()
            year = int(re.search(r"(\d{4})\s*$", r["Date"]).group(1))
            day = (dt.date(year, 1, 1) + dt.timedelta(days=int(tag[2:5])-1)).isoformat()
            match = re.fullmatch(r"(\d{1,2})-(\d{1,2})-(\d{4})", r["Date"].strip())
            if match:
                d, m, y = map(int, match.groups())
                counts["english_date_match" if dt.date(y,m,d).isoformat()==day
                       else "english_date_mismatch"] += 1
            rows.append(dict(id=i, day=day, tag=tag, rec=label(r["REC"]),
                             bout=label(r["Bout"]), start=num(r["TsTo"]),
                             duration=num(r["Duration"]), ici=num(r["ICI1"]),
                             clicks=num(r["nClicks"]), focal=num(r["Focal"])))
    counts["input_rows"] = len(rows)
    return rows, counts


def valid(r):
    return (r["clicks"] is not None and r["clicks"] >= 2
            and r["duration"] is not None and r["ici"] is not None
            and 0 < r["ici"] <= r["duration"])


def make_cases(rows, counts, audit=None):
    for key in ('english_date_match','english_date_mismatch','missing_group_rows','bad_start_groups',
                'bad_start_rows','adjacent_A_B','no_prior_B','invalid_call','timing_fail',
                'valid_geometry','deadband','valid_candidates','reused_row_rejected','disjoint_cases'):
        counts.setdefault(key,0)
    tagcounts = collections.Counter((r["day"], r["tag"]) for r in rows
                                    if r["tag"] != "sw133b")
    days = sorted({r["day"] for r in rows})
    chosen = {}
    for d in days:
        opts = [(n,t) for (day,t),n in tagcounts.items() if day==d]
        if opts:
            chosen[d] = min(opts, key=lambda q:(-q[0],q[1]))[1]
    counts["excluded_sw133b_rows"] = sum(r["tag"]=="sw133b" for r in rows)
    groups = collections.defaultdict(list)
    for r in rows:
        if chosen.get(r["day"]) != r["tag"]:
            continue
        counts["selected_tag_rows"] += 1
        if r["rec"] is None or r["bout"] is None:
            counts["missing_group_rows"] += 1
        else:
            groups[r["day"],r["tag"],r["rec"],r["bout"]].append(r)
    counts["groups"] = len(groups)
    candidates = collections.defaultdict(list)
    for key, group in groups.items():
        starts = [r["start"] for r in group]
        if None in starts or len(starts)!=len(set(starts)):
            counts["bad_start_groups"] += 1
            counts["bad_start_rows"] += len(group)
            continue
        group.sort(key=lambda r:(r["start"], r["id"]))
        prevwearer = None
        for i,b in enumerate(group):
            if i>=1 and group[i-1]["focal"]==0 and b["focal"]==1:
                a,p = group[i-1],prevwearer
                counts["adjacent_A_B"] += 1
                if p is None:
                    counts["no_prior_B"] += 1
                elif not all(valid(r) for r in (p,a,b)):
                    counts["invalid_call"] += 1
                elif not (p["start"]+p["duration"]<=a["start"]
                          and 0<a["start"]-p["start"]<=60
                          and .05<=b["start"]-(a["start"]+a["duration"])<=10):
                    counts["timing_fail"] += 1
                else:
                    counts["valid_geometry"] += 1
                    cue = math.log(a["ici"]/p["ici"])
                    x = 1 if cue>=math.log(1.1) else -1 if cue<=-math.log(1.1) else 0
                    if not x:
                        counts["deadband"] += 1
                    else:
                        counts["valid_candidates"] += 1
                        candidates[key[0]].append((b["start"],b["id"],a["id"],p["id"],
                                                   x,math.log(b["ici"]),math.log(p["ici"])))
            if b["focal"]==1:
                prevwearer=b
    selected={}
    coverage={}
    for day in days:
        used=set()
        cases=[]
        for c in sorted(candidates[day], key=lambda c:c[:2]):
            ids=set(c[1:4])
            if ids & used:
                counts["reused_row_rejected"] += 1
                continue
            used.update(ids)
            cases.append(c)
        m=len(cases)//2
        if audit is not None:
            audit[day] = [c[1:5] for c in cases]
        support=[sum(c[4]==x for c in half)
                 for half in (cases[:m],cases[m:]) for x in (1,-1)]
        eligible=len(cases)>=8 and min(support)>=2
        counts["disjoint_cases"] += len(cases)
        if eligible:
            selected[day]=cases
        coverage[day]={"tag":chosen.get(day),"selected_rows":tagcounts.get((day,chosen.get(day)),0),
                       "valid_candidates":len(candidates[day]),"disjoint":len(cases),
                       "earlier_plus_minus":support[:2],"later_plus_minus":support[2:],
                       "eligible":eligible}
    counts["eligible_dates"]=len(selected)
    counts["eligible_cases"]=sum(map(len,selected.values()))
    return selected,coverage,dict(counts)


def sign(v):
    return (v>0)-(v<0)


def contrast(xs, ys):
    return (statistics.mean(y for x,y in zip(xs,ys) if x==1)-
            statistics.mean(y for x,y in zip(xs,ys) if x==-1))/2


def null_offsets(groups, rng):
    return [rng.randrange(1,len(c)) for c in groups]


def contrasts(groups, offsets, magnitude, signs):
    train,test=[],[]
    for c,k,s in zip(groups,offsets,signs):
        m=len(c)//2
        x=[q[4] for q in c]
        y=[c[(i+k)%len(c)][5]-q[6]+magnitude*s*q[4] for i,q in enumerate(c)]
        train.append(contrast(x[:m],y[:m]))
        test.append(contrast(x[m:],y[m:]))
    return train,test


def stats(train,test):
    return abs(statistics.mean(test)), statistics.mean(sign(a)*b for a,b in zip(train,test))


def wilson(k,n):
    p=k/n
    z=1.959963984540054
    den=1+z*z/n
    cen=(p+z*z/(2*n))/den
    half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/den
    return [max(0,cen-half),min(1,cen+half)]


def simulate(selected):
    groups=[selected[d] for d in sorted(selected)]
    D=len(groups)
    rng=random.Random(CAL_SEED)
    all_plus=[1]*D
    cal=[stats(*contrasts(groups,null_offsets(groups,rng),0,all_plus)) for _ in range(N)]
    thresholds=[sorted(q[j] for q in cal)[1899] for j in (0,1)]
    rng=random.Random(TEST_SEED)
    labels=["null"]+[f"{kind}_{ratio:.2f}" for ratio in DELTAS
                     for kind in ("homogeneous","balanced")]
    hits={label:[0,0] for label in labels}
    signs_correct={f"balanced_{ratio:.2f}":0 for ratio in DELTAS}
    for _ in range(N):
        offsets=null_offsets(groups,rng)
        balance=[1]*((D+1)//2)+[-1]*(D//2)
        rng.shuffle(balance)
        conditions=[("null",0,all_plus)]+[(f"{kind}_{r:.2f}", math.log(r),
                  all_plus if kind=="homogeneous" else balance)
                  for r in DELTAS for kind in ("homogeneous","balanced")]
        for label,delta,signs in conditions:
            train,test=contrasts(groups,offsets,delta,signs)
            for j,v in enumerate(stats(train,test)):
                hits[label][j]+=v>thresholds[j]
            if label.startswith("balanced"):
                signs_correct[label]+=sum(sign(a)==s for a,s in zip(train,signs))
    return {"thresholds":dict(zip(("U","S"),thresholds)),
            "conditions":{label:{name:{"hits":k,"rate":k/N,"wilson95":wilson(k,N)}
                              for name,k in zip(("U","S"),ks)} for label,ks in hits.items()},
            "balanced_sign_accuracy":{l:{"correct":k,"total":D*N,"rate":k/(D*N)}
                                    for l,k in signs_correct.items()}}


def gates(sim):
    c=sim["conditions"]
    return {"null_U<=.075":c["null"]["U"]["rate"]<=.075,
            "null_S<=.075":c["null"]["S"]["rate"]<=.075,
            "homogeneous_1.25_U>=.80":c["homogeneous_1.25"]["U"]["rate"]>=.80,
            "balanced_1.25_U<=.20":c["balanced_1.25"]["U"]["rate"]<=.20,
            "balanced_1.25_S>=.80":c["balanced_1.25"]["S"]["rate"]>=.80}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--out")
    args=p.parse_args()
    rows,counts=read(args.csv)
    selected,coverage,counts=make_cases(rows,counts)
    out={"source_sha256":HASH,"counts":counts,"date_coverage":coverage,"simulation_worlds_per_condition":N,
         "coverage_gate":len(selected)>=4}
    if len(selected)>=4:
        out["simulation"]=simulate(selected)
        out["gates"]=gates(out["simulation"])
        out["all_gates"]=all(out["gates"].values())
        out["omit_one"]={}
        if len(selected)>4:
            for day in selected:
                r=simulate({d:cs for d,cs in selected.items() if d!=day})
                out["omit_one"][day]={"simulation":r,"gates":gates(r)}
        else:
            out["omit_one_note"]="Fewer than four dates remain; not run."
    else:
        out["note"]="Coverage gate failed; simulation not run. No threshold relaxation."
    payload=json.dumps(out,indent=2,sort_keys=True)+"\n"
    if args.out:
        Path(args.out).write_text(payload)
    else:
        print(payload,end="")


if __name__=="__main__":
    main()

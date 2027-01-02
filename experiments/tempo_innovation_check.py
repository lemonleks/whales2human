"""Independent SciPy/array check of the tempo-innovation loss contrast."""
import csv
import hashlib
import math
import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

H1 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
H2 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def rows1(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest() == H1
    ids = {"sw106a":"2014-04-16","sw106b":"2014-04-16","sw114a":"2014-04-24","sw114b":"2014-04-24","sw119a":"2014-04-29","sw119b":"2014-04-29","sw061b":"2015-03-02","sw078a":"2015-03-19","sw078b":"2015-03-19","sw078c":"2015-03-19","sw085a":"2015-03-26","sw090a":"2015-03-31","sw090b":"2015-03-31"}
    out=[]
    for line,r in enumerate(csv.DictReader(p.open(encoding="utf-8-sig",newline="")),2):
        tag=r["REC"][:6]
        if tag not in ids or int(r["nClicks"])<9: continue
        g=[float(r[f"ICI{i}"]) for i in range(1,int(r["nClicks"]))]
        if len(g)<8 or min(g[:8])<.015-1e-8 or max(g[:2])>.23+1e-7: continue
        k=int(g[1]>g[0]); pace=float(np.median(g[k+1:k+7] if g[k]>=.1-1e-10 else g[:6]))
        if not .03<=pace<=.06 or max(g[:2])>.23+1e-10: continue
        g=[round(v,7) for v in g]
        k=int(g[1]>g[0]); pace=float(np.median(g[k+1:k+7] if g[k]>=.1-1e-10 else g[:6]))
        if not .03<=pace<=.06: continue
        out.append((ids[tag],tag,line,g,pace))
    keep=[]
    for a in out:
        if any(a[0]==b[0] and a[1]!=b[1] and len(a[3])==len(b[3]) and max(map(lambda t:abs(t[0]-t[1]),zip(a[3],b[3])))<.002 for b in keep):
            continue
        keep.append(a)
    return keep


def rows2(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest() == H2
    out=[]
    for line,r in enumerate(csv.DictReader(p.open(encoding="utf-8-sig",newline="")),2):
        g=[float(v or 0) for name,v in r.items() if name.startswith("ICI")]
        while g and g[-1]==0: g.pop()
        if len(g)<8: continue
        if min(g)<=0: raise ValueError(f"bad internal gap row {line}")
        if min(g[:8])<.015-1e-8 or max(g[:2])>.23+1e-7: continue
        k=int(g[1]>g[0]); pace=float(np.median(g[k+1:k+7] if g[k]>=.1-1e-10 else g[:6]))
        if .03<=pace<=.06: out.append((r["date"],"S02",line,g,pace))
    return out


def design(rows):
    calls=[]; xx=[]; zz=[]; yy=[]; days=[]; cis=[]
    for ci,(d,t,line,g,pace) in enumerate(rows):
        for j in range(9,len(g)+2):
            # Distinct implementation from the main scorer, using click prefixes.
            prev_elapsed=sum(g[:j-2]); now_elapsed=prev_elapsed+g[j-2]
            pos=[j==10,j==11,j==12,13<=j<=15,j>=16]
            hist=[math.log(pace),math.log(prev_elapsed),math.log(g[j-3]),math.log(sum(g[j-5:j-2])/3),math.log(now_elapsed)]
            xx.append([float(q) for q in pos]+hist)
            zz.append(math.log(g[j-2]*g[j-4]/(g[j-3]**2)))
            yy.append(float(len(g)+1-j<=2)); days.append(d);cis.append(ci)
        calls.append((d,t,line,len(g)+1))
    return calls,np.array(xx),np.array(zz),np.array(yy),days,cis


def weights(days,cis):
    d_calls=defaultdict(set); count=defaultdict(int)
    for d,c in zip(days,cis): d_calls[d].add(c); count[c]+=1
    return np.array([1/len(d_calls)/len(d_calls[d])/count[c] for d,c in zip(days,cis)])


def fit_predict(x,y,w,xt):
    avg=np.average(x,axis=0,weights=w); var=np.average((x-avg)**2,axis=0,weights=w); scale=np.sqrt(var);scale[scale==0]=1
    x=(x-avg)/scale; xt=(xt-avg)/scale
    a=np.column_stack([np.ones(len(y)),x]); at=np.column_stack([np.ones(len(xt)),xt]); pen=np.r_[0.,np.ones(x.shape[1])]
    def obj(b):
        z=a@b
        return np.dot(w,np.logaddexp(0,z)-y*z)/math.log(2)+.5*np.dot(pen*b,b)
    def jac(b): return (a.T@(w*(1/(1+np.exp(-np.clip(a@b,-35,35)))-y)))/math.log(2)+pen*b
    res=minimize(obj,np.zeros(a.shape[1]),jac=jac,method="BFGS",options={"gtol":1e-10,"maxiter":3000})
    if not res.success and np.max(abs(jac(res.x)))>1e-7: raise RuntimeError(res.message)
    return 1/(1+np.exp(-np.clip(at@res.x,-35,35)))


def held_predictions(train, test, training):
    x, z, y, days, cis = train
    xt, zt = test
    if training is None:
        training = np.ones(len(y), dtype=bool)
    x, z, y = x[training], z[training], y[training]
    w = weights([d for d, keep in zip(days, training) if keep],
                [c for c, keep in zip(cis, training) if keep])
    return (fit_predict(x, y, w, xt),
            fit_predict(np.column_stack((x, z)), y, w, np.column_stack((xt, zt))))


def run_a(training, testing):
    return held_predictions(training[1:], testing[1:3], None)


def run_b(testing):
    _, x, z, y, days, _ = testing
    result = np.empty((2, len(y)))
    years = np.asarray([day[:4] for day in days])
    for year in sorted(set(years)):
        held = years == year
        result[:, held] = held_predictions(testing[1:], (x[held], z[held]), ~held)
    return result


def check_case_table(path, testing, predictions):
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    calls, _, _, y, _, cis = testing
    assert len(rows) == 2 * len(calls)
    reported = {(r["split"], r["date"], int(r["source_row"])): r for r in rows}
    assert len(reported) == len(rows), "duplicate export key"
    indices = defaultdict(list)
    for opportunity, call in enumerate(cis):
        indices[call].append(opportunity)

    for split, (baseline, candidate) in predictions.items():
        losses = defaultdict(list)
        exported_losses = defaultdict(list)
        positives = candidate >= .5
        false_positive = positives & (y == 0)
        missed_positive = ~positives & (y == 1)
        for ci, (date, _, loc, clicks) in enumerate(calls):
            take = indices[ci]
            r = reported[split, date, loc]
            labels = y[take]
            independently_scored = [float(np.mean(-np.log2(np.where(labels == 1, p[take], 1 - p[take]))))
                                    for p in (baseline, candidate)]
            from_table = [float(r[k]) for k in ("H_bits_per_coda", "HplusI_bits_per_coda")]
            actual_counts = [clicks, len(take), int(labels.sum()), int(false_positive[take].sum()),
                             int(missed_positive[take].sum())]
            table_columns = ("clicks", "opportunities", "positive_labels", "HplusI_false_positive_opportunities",
                             "HplusI_missed_positive_opportunities")
            assert actual_counts == [int(r[key]) for key in table_columns], (split, loc, actual_counts)
            assert np.allclose(independently_scored, from_table, rtol=0, atol=1e-6), (split, loc, from_table)
            losses[date].append(independently_scored)
            exported_losses[date].append(from_table)
        for date in losses:
            assert np.allclose(np.mean(losses[date], axis=0), np.mean(exported_losses[date], axis=0),
                               rtol=0, atol=1e-7), (split, date)
        means = np.mean([np.mean(loss, axis=0) for loss in losses.values()], axis=0)
        print(split, "date-equal loss H / H+I / gain", *means, means[0] - means[1],
              "false positives", int(false_positive.sum()), "missed positives", int(missed_positive.sum()),
              "called positive", int(positives.sum()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s02", type=Path, required=True)
    args = ap.parse_args()
    a, b = rows1(args.s01), rows2(args.s02)
    print("independent selection", len(a), len({r[0] for r in a}), len(b), len({r[0] for r in b}))
    training, testing = design(a), design(b)
    print("held-out opportunities", len(testing[3]))
    check_case_table(Path(__file__).with_name("tempo-innovation-cases.csv"), testing,
                     {"A": run_a(training, testing), "B": run_b(testing)})

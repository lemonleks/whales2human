"""Score the frozen local-tempo-innovation comparison for W01 endings."""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DAYS = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
BASE = "click10,click11,click12,click13_15,click16plus,log_pace,log_elapsed_prev,log_prev_gap,log_mean3_prev,log_elapsed_current".split(",")


def verify(path, expected):
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise ValueError(f"checksum mismatch: {path.name}: {got}")


def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = float(np.median(q[k+1:k+7] if q[k] >= .100 - 1e-10 else q[:6]))
    return pace if .030 <= pace <= .060 else None


def read_s01(path):
    verify(path, S01_SHA)
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag not in DAYS or int(r["nClicks"]) < 9:
                continue
            g = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
            p = opening(g)
            if p is None or max(g[:2]) > .23 + 1e-10:
                continue
            g = [round(x, 7) for x in g]
            p = opening(g)
            rows.append((DAYS[tag], tag, line, g, p))
    # Remove both sides of a same-day, cross-tag, equal-length near-copy.
    out, seen = [], defaultdict(list)
    for a in rows:
        duplicate = any(a[1] != tag and len(a[3]) == len(old)
                        and max(abs(x-y) for x, y in zip(a[3], old)) < .002
                        for tag, old in seen[a[0]])
        if not duplicate:
            out.append(a)
            seen[a[0]].append((a[1], a[3]))
    return out


def read_s02(path):
    verify(path, S02_SHA)
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            if min(g) <= 0:
                raise ValueError(f"nonpositive S02 internal gap at row {line}")
            p = opening(g)
            if p is not None:
                rows.append((r["date"], "S02", line, g, p))
    return rows


def features(g, pace, j):
    # click j is one-based; all feature gaps end at or before that click.
    n = len(g) + 1
    if not 9 <= j <= n:
        raise ValueError("bad opportunity")
    b = [float(j == 10), float(j == 11), float(j == 12),
         float(13 <= j <= 15), float(j >= 16)]
    ep = math.fsum(g[:j-2])
    ec = math.fsum(g[:j-1])
    prev = g[j-3]
    mean3 = math.fsum(g[j-5:j-2]) / 3
    current = g[j-2]
    innovation = math.log(current) - (2*math.log(g[j-3]) - math.log(g[j-4]))
    return [*b, math.log(pace), math.log(ep), math.log(prev), math.log(mean3), math.log(ec)], innovation


def make_data(rows):
    calls, X, Z, Y, day_ix, call_ix, j_ix = [], [], [], [], [], [], []
    for ci, (day, tag, line, g, pace) in enumerate(rows):
        cstart = len(Y)
        n = len(g) + 1
        for j in range(9, n+1):
            x, z = features(g, pace, j)
            X.append(x); Z.append(z); Y.append(float(n-j <= 2))
            day_ix.append(day); call_ix.append(ci); j_ix.append(j)
        calls.append((day, tag, line, len(g)+1, pace, cstart, len(Y)))
    return calls, np.asarray(X), np.asarray(Z), np.asarray(Y), day_ix, call_ix, j_ix


def weights(day_ix, call_ix):
    ncall = defaultdict(set); nopp = defaultdict(int)
    for d, ci in zip(day_ix, call_ix):
        ncall[d].add(ci); nopp[ci] += 1
    nd = len(ncall)
    w = np.asarray([1/nd/len(ncall[d])/nopp[ci] for d, ci in zip(day_ix, call_ix)])
    return w / w.sum()


def fit(X, y, w):
    mu = np.sum(X*w[:, None], axis=0)
    sd = np.sqrt(np.sum(((X-mu)**2)*w[:, None], axis=0))
    sd[sd == 0] = 1
    A = (X-mu)/sd
    D = np.column_stack([np.ones(len(A)), A])
    penalty = np.diag(np.r_[0., np.ones(A.shape[1])])
    beta = np.zeros(D.shape[1])
    for _ in range(1000):
        eta = np.clip(D@beta, -35, 35)
        p = 1/(1+np.exp(-eta))
        grad = D.T@(w*(p-y))/math.log(2) + penalty@beta
        if np.max(np.abs(grad)) < 1e-10:
            return beta, mu, sd
        hess = D.T@((w*p*(1-p)/math.log(2))[:, None]*D) + penalty
        step = np.linalg.solve(hess, grad)
        old = loss(D@beta, y, w) + .5*float(beta@penalty@beta)
        scale = 1.0
        while scale > 1e-14:
            trial = beta-scale*step
            new = loss(D@trial, y, w) + .5*float(trial@penalty@trial)
            if new <= old + 1e-15:
                beta = trial; break
            scale *= .5
        else:
            raise RuntimeError(f"Newton line search failed at gradient {np.max(np.abs(grad)):.3g}")
    raise RuntimeError("Newton convergence failed")


def loss(eta, y, w):
    # Stable weighted Bernoulli cross-entropy in bits.
    return float(np.sum(w*(np.logaddexp(0, eta)-y*eta))/math.log(2))


def predict(beta, mu, sd, X):
    return 1/(1+np.exp(-np.clip(np.column_stack([np.ones(len(X)), (X-mu)/sd])@beta, -35, 35)))


def score_calls(calls, indices, y, pa, pb):
    byday = defaultdict(list)
    for k, ci in enumerate(indices):
        byday[calls[ci][0]].append(k)
    rows, day_gain = [], {}
    for d, ks in sorted(byday.items()):
        per = []
        for ci in sorted({indices[k] for k in ks}):
            ck = [k for k in ks if indices[k] == ci]
            yy = y[ck]
            la = float(np.mean(-(yy*np.log2(np.clip(pa[ck],1e-15,1-1e-15))+(1-yy)*np.log2(np.clip(1-pa[ck],1e-15,1-1e-15)))))
            lb = float(np.mean(-(yy*np.log2(np.clip(pb[ck],1e-15,1-1e-15))+(1-yy)*np.log2(np.clip(1-pb[ck],1e-15,1-1e-15)))))
            brier = float(np.mean((pb[ck]-yy)**2))
            per.append((la, lb, len(ck), int(np.sum((pb[ck]>=.5)&(yy==0))), int(np.sum((pb[ck]<.5)&(yy==1))), brier))
        a = float(np.mean([q[0] for q in per])); b = float(np.mean([q[1] for q in per]))
        day_gain[d] = a-b
        brier_date = float(np.mean([q[5] for q in per]))
        rows.append((d, len(per), a, b, a-b, sum(q[2] for q in per),
                     sum(q[3] for q in per), sum(q[4] for q in per), brier_date))
    return rows, day_gain


def write_cases(path, calls, y, pa, pb):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["split", "date", "source_row", "clicks", "opportunities", "positive_labels", "H_bits_per_coda", "HplusI_bits_per_coda", "HplusI_false_positive_opportunities", "HplusI_missed_positive_opportunities"])
        for split, probs0, probs1 in (("A", pa[0], pa[1]), ("B", pb[0], pb[1])):
            for ci,c in enumerate(calls):
                ix=np.arange(c[5],c[6]); yy=y[ix]
                l0=float(np.mean(-(yy*np.log2(np.clip(probs0[ix],1e-15,1-1e-15))+(1-yy)*np.log2(np.clip(1-probs0[ix],1e-15,1-1e-15)))))
                l1=float(np.mean(-(yy*np.log2(np.clip(probs1[ix],1e-15,1-1e-15))+(1-yy)*np.log2(np.clip(1-probs1[ix],1e-15,1-1e-15)))))
                w.writerow([split,c[0],c[2],c[3],len(ix),int(yy.sum()),f"{l0:.12f}",f"{l1:.12f}",int(np.sum((probs1[ix]>=.5)&(yy==0))),int(np.sum((probs1[ix]<.5)&(yy==1)))])


def print_calibration(split, model, target, probabilities, weights):
    """Reliability on the test predictions with the same nested weights as log loss."""
    observed = float(weights @ target)
    forecast = float(weights @ probabilities)
    brier = float(weights @ ((probabilities - target) ** 2))
    positives = probabilities >= .5
    print("CAL", split, model, "observed", observed, "forecast", forecast, "brier", brier,
          "probability_range", float(probabilities.min()), float(probabilities.max()),
          "called_positive", int(positives.sum()), "false_positive", int((positives & (target == 0)).sum()),
          "missed_positive", int((~positives & (target == 1)).sum()))
    edges = np.linspace(0, 1, 11)
    bins = np.searchsorted(edges[1:-1], probabilities, side="right")
    for i in np.unique(bins):
        mask = bins == i
        mass = weights[mask].sum()
        print("RELIABILITY", split, model, f"{edges[i]:.1f}-{edges[i+1]:.1f}", int(mask.sum()),
              float(mass), float(weights[mask] @ probabilities[mask] / mass),
              float(weights[mask] @ target[mask] / mass))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", type=Path, required=True); ap.add_argument("--s02", type=Path, required=True)
    ap.add_argument("--check", action="store_true", help="run fixed feature and weighting invariants before scoring")
    args = ap.parse_args()
    if args.check:
        x, z = features([.04,.05,.06,.07,.08,.09,.10,.11], .06, 9)
        assert len(x) == len(BASE) and math.isfinite(z)
        w = weights(["a","a","b"],[0,0,1])
        assert abs(float(w.sum())-1) < 1e-15 and abs(w[0]-w[1]) < 1e-15
        assert abs(z-(math.log(.11)-2*math.log(.10)+math.log(.09))) < 1e-12
        print("fixed checks passed")
    s1, s2 = read_s01(args.s01), read_s02(args.s02)
    print("selected S01/S02", len(s1), len(s2), "dates", len({r[0] for r in s1}), len({r[0] for r in s2}))
    c1, x1, z1, y1, d1, ci1, j1 = make_data(s1)
    c2, x2, z2, y2, d2, ci2, j2 = make_data(s2)
    years = sorted({d[:4] for d in d2})
    # A: train S01, test all S02.
    tr = np.arange(len(y1)); te = np.arange(len(y2))
    wa = weights(d1, ci1)
    fit_a = fit(x1, y1, wa); fit_ai = fit(np.column_stack([x1,z1]), y1, wa)
    pa = predict(*fit_a, x2); pai = predict(*fit_ai, np.column_stack([x2,z2]))
    ca = c2; idxa = ci2
    ra, ga = score_calls(ca, idxa, y2, pa, pai)
    # B: leave one calendar year out; append predictions in source opportunity order.
    pb0=np.empty(len(y2)); pbi=np.empty(len(y2))
    for yr in years:
        train_calls=[i for i,c in enumerate(c2) if c[0][:4]!=yr]
        test_calls=[i for i,c in enumerate(c2) if c[0][:4]==yr]
        ti=np.asarray([k for k,ci in enumerate(ci2) if ci in train_calls]); vi=np.asarray([k for k,ci in enumerate(ci2) if ci in test_calls])
        ww=weights([d2[k] for k in ti], [ci2[k] for k in ti])
        f0=fit(x2[ti],y2[ti],ww); f1=fit(np.column_stack([x2[ti],z2[ti]]),y2[ti],ww)
        pb0[vi]=predict(*f0,x2[vi]); pbi[vi]=predict(*f1,np.column_stack([x2[vi],z2[vi]]))
    rb, gb=score_calls(c2,ci2,y2,pb0,pbi)
    write_cases(Path(__file__).with_name("tempo-innovation-cases.csv"), c2, y2, (pa, pai), (pb0, pbi))
    test_weights = weights(d2, ci2)
    for split, fitted in (("A", (pa, pai)), ("B", (pb0, pbi))):
        for model, probabilities in zip(("H", "H+I"), fitted):
            print_calibration(split, model, y2, probabilities, test_weights)
    print("years", years)
    for label, rr, gg in (("A",ra,ga),("B",rb,gb)):
        print(label,"date-equal loss H / H+I / gain",np.mean([r[2] for r in rr]),np.mean([r[3] for r in rr]),np.mean(list(gg.values())))
        for r in rr: print("DATE",label,*r)
        date_values=list(gg.items())
        date_deleted=[float(np.mean([v for d,v in date_values if d!=omit])) for omit,_ in date_values]
        year_values={yr:float(np.mean([v for d,v in date_values if d[:4]==yr])) for yr in sorted({d[:4] for d,_ in date_values})}
        year_deleted=[float(np.mean([v for d,v in date_values if d[:4]!=omit])) for omit in year_values]
        print("DELETE",label,"date min/max",min(date_deleted),max(date_deleted),"year min/max",min(year_deleted),max(year_deleted),"year means",json.dumps(year_values,sort_keys=True))
    # Fixed-seed year-block bootstrap for both the transfer and LOYO scores.
    rng=np.random.default_rng(20261223)
    def bootstrap(day_gain):
        grouped=defaultdict(list)
        for d,g in day_gain.items(): grouped[d[:4]].append(g)
        block={y:float(np.mean(v)) for y,v in grouped.items()}
        a=np.asarray([block[y] for y in sorted(block)])
        vals=np.asarray([np.mean(rng.choice(a,size=len(a),replace=True)) for _ in range(9999)])
        return np.quantile(vals,[.025,.975]).tolist(), {y:block[y] for y in sorted(block)}
    for label,gg in (("A",ga),("B",gb)):
        ci, blocks=bootstrap(gg); gain=float(np.mean(list(gg.values())))
        print("BOOT",label,gain,ci,"year blocks",json.dumps(blocks,sort_keys=True))
    # Retrospective W01 first-crossing categories are context, never a risk-set filter.
    w01=defaultdict(int)
    for day,tag,line,g,pace in s2:
        n=len(g)+1
        k=next((j for j in range(9,n+1) if g[j-2]>=.1),None)
        w01["none" if k is None else str(min(3,n-k))]+=1
    print("W01 first crossing remaining [0,1,2,3+,none]",*[w01[str(k)] for k in range(3)],w01["3"],w01["none"])


if __name__ == "__main__":
    main()

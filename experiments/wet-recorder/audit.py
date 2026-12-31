"""Independent source reconstruction first, then compare private keys in memory."""
import collections
import csv
import hashlib
from itertools import groupby, permutations
import json
from math import exp, fsum, log, log1p, floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
ADD = dict(zip("119a 119b 061b 061c 078a 078b 078c 090a 090b 091a 091b 133a 133b".split(),
               (0, 1870.17, 0, 3833.84, 0, 1224.22, 2466.84, 0, 1449.72, 0, 2011.47, 0, 109.28),
               strict=True))


def runs(z):
    """Whole runs reaching 200 m, plus all starts and their future labels."""
    deep, starts, i = [], {}, 0
    for high, rows in groupby(z, lambda v: v >= 10):
        values = list(rows)
        end = i + len(values)
        if high:
            if i:
                starts[i] = int(max(values[:601]) >= 200)
            if i > 60 and end < len(z) and max(values) >= 200:
                deep.append((i, end, max(values)))
        i = end
    return deep, starts


def read(root, alternate=False):
    for folder, label in [(root, "inputs"), (BASE, "repo")]:
        for row in (HERE / (label+".sha256")).read_text().splitlines():
            h, name = row.split()
            if hashlib.sha256((folder / name).read_bytes()).hexdigest() != h:
                raise ValueError(name)
    with (root/"retag.csv").open(encoding="utf-8-sig", newline="") as f:
        marks = collections.defaultdict(list)
        for r in csv.DictReader(f):
            s = float(r["TsTo"])
            marks[r["Tag"][2:]].append((s, s+float(r["Duration"]), float(r["Focal"] or -1)))
    with (BASE/"experiments/behaviour-labels/deployments.csv").open() as f:
        span = {r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    prior, parts = {}, {}
    for row in (HERE/"inputs.sha256").read_text().splitlines():
        path = root / row.split()[1]
        if path.suffix != ".mat":
            continue
        k = path.name[5:9]
        raw = loadmat(path, variable_names=["p","fs"], squeeze_me=True)
        hz = float(raw["fs"])
        p = raw["p"]
        indices = [round(j*hz) for j in range(floor((len(p)-1)/hz))]
        z = p[indices].astype(float)
        if k in ADD:
            v = z.copy()
            if k == "091a":
                v = np.insert(v, 6433, [v[6432]]*11)
            if k == "078c":
                v = v[:16346 if alternate else 16345]
            prior[k] = (v, runs(v)[0])
        if k != "061c":
            first, stop = span[k]
            if k == "078c":
                stop = 16345 if alternate else 16346
            for a, b in ([(first, 6433), (6433, stop)] if k == "091a" else [(first, stop)]):
                parts[k, a] = (z[a:b], ADD.get(k, 0) + (11.23 if a == 6433 else 0))
    return marks, prior, parts


def past(marks, prior):
    weight = json.loads((BASE/"experiments/next-move/model.json").read_text())["leave"]
    knots = [log(k) for k in (120, 240, 360, 480, 600, 900)]
    center = fsum(knots)/6
    out = {}
    for b, a in permutations(prior, 2):
        if b[:3] != a[:3] or not marks[a]:
            continue
        z, dives = prior[b]
        w = prior[a][0]
        signals = [(t+ADD[a]+(11.23 if a=="091a" and t>6432 else 0), f)
                   for t, _, f in marks[a] if a!="078c" or t<16346]
        prior_age = []
        for j in range(1, len(dives)):
            begin, end = dives[j-1][1], dives[j][0]
            for i in range(begin+60, min(begin+2400,end)+1, 10) if end>begin+60 else ():
                now = round(ADD[b])+i
                q = now-round(ADD[a])
                if q < 5 or q >= len(w):
                    continue
                recent = w[max(0,q-59):q+1]
                if sum(recent>=2) < 50:
                    continue
                ages = [prior_age[-1], fsum(prior_age)/len(prior_age)] if prior_age else [0,0]
                age = log(i-begin)
                x = [1,age] + [max(0,age-v) for v in knots] + ages + [
                    int(not prior_age),log1p(max(0,z[i])),(z[i]-z[i-30])/30]
                e = fsum(u*v for u,v in zip(weight["own"],x,strict=True))
                if w[q]>=10 and min(w[max(0,q-120):q])<10 and w[q]-w[q-5]>1.5:
                    e += weight["companion"]
                h = [f for t,f in signals if now-60<t<=now]
                out[b,a,now] = (int(end-i<10), bool(h), 1 in h, max(recent)>=50, e)
            prior_age.append(log(min(max(60,end-begin),2400))-center)
    return out


def expected(rows, by_cell):
    groups = collections.defaultdict(list)
    for (b, _, _), (y, h, _, deep, eta) in rows.items():
        groups[(b[:3],deep) if by_cell else None].append((y,h,exp(eta)))
    total = 0.
    for vals in groups.values():
        count = sum(y for y,_,_ in vals)
        left, right = -80,80
        for _ in range(70):
            mid = (left+right)/2
            if fsum(w/(w+exp(-mid)) for _,_,w in vals) < count:
                left = mid
            else:
                right = mid
        total += fsum(w/(w+exp(-mid)) for _,h,w in vals if h)
    return total


def forward(marks, parts):
    out = {}
    counts = np.zeros(6, int)
    for (b, lo), (z, base) in parts.items():
        deep, starts = runs(z)
        ends = [e for _,e,_ in marks[b] if lo<=e<lo+len(z)]
        for j, (_, back, _) in enumerate(deep):
            limit = deep[j+1][0] if j+1<len(deep) else len(z)-1
            for i in range(max(back+60,back+10*((300-back+9)//10)),min(limit,back+2400)+1,10):
                if z[i-1] >= 10:
                    continue
                counts[0] += 1
                if i+610>len(z):
                    continue
                t = lo+i
                h = any(t-61<e<=t-1 for e in ends)
                state = [starts[v] for v in range(i,i+10) if v in starts]
                d = max(state, default=0)
                counts[1:] += [1,d,h,h and bool(state),h and d]
                if b not in ADD:
                    continue
                for (a, first), (w, origin) in parts.items():
                    if a==b or a[:3]!=b[:3] or a not in ADD:
                        continue
                    at = t-1 + (base-origin)
                    q = floor(at)-first
                    if q<60 or q>=len(w) or sum(w[q-59:q+1]>=2)<50:
                        continue
                    f = [role for _,e,role in marks[a] if at-60<e<=at]
                    assert (b,a,t) not in out
                    # Rebuild the held-out design with slices on native clocks.
                    start, _, maximum = deep[j]
                    dry = next(k for k in range(i) if z[i-1-k] >= 10)
                    old = sum(t-301<e<=t-61 for e in ends)
                    start_ago = next((k for k in range(1,min(q,120)+1)
                                      if w[q-k]<10), None)
                    move = w[q]>=10 and start_ago is not None and w[q]-w[q-5]>1.5
                    features = [1, log((i-back)/600), log((back-start)/1800),
                                maximum/500, z[i-1]/10, (z[i-1]-z[i-31])/30,
                                sum(z[i-60:i]>=2)/60, sum(z[i-300:i]>=2)/300,
                                sum(z[i-60:i]>=5)/60, log1p(dry), h, min(10,old)/10,
                                max(w[q-59:q+1])>=50, move]
                    shifted = any(first <= e and at-360<e<=at-300 for _,e,_ in marks[a])
                    out[b,a,t] = (d,h,bool(f),1 in f,int(bool(state)),shifted), features
    return out, counts


def main(root):
    marks, prior, parts = read(root)
    old = past(marks, prior)
    new, counts = forward(marks, parts)
    marks2, prior2, parts_alt = read(root, alternate=True)
    new_alt, cnt_alt = forward(marks2, parts_alt)
    assert past(marks2, prior2) == old and new_alt == new
    np.testing.assert_equal(counts, cnt_alt)
    print("Alternate 078c cut: identical pair rows, designs and forward totals.")
    means = [expected(old, k) for k in [False, True]]
    print("from source, historical:", len(old), *(f"{m:.8f}" for m in means))
    print("from source, forward:", *counts, "paired", len(new))
    sys.path.insert(0,str(HERE))
    import study
    x = study.historical(root)
    assert len(x) == len(old)
    for r in x.itertuples():
        y,h,f,w,e = old.pop((r.b[-4:], r.a[-4:], r.t))
        assert (y,h,f,w) == (r.event,r.recent,r.focal,r.deep_a) and abs(e-r.eta)<1e-10
    assert not old
    assert abs(x.parent[x.recent].sum()-means[0])<1e-9
    assert abs(study.calibrated(x, study.CELLS)[x.recent].sum()-means[1])<1e-9
    assert list(counts)==[8334,8269,100,259,9,0]
    parts2 = list(study.segments(root, study.verify(root, HERE/"inputs.sha256")))
    v = study.pairs(study.ticks(parts2).dropna(subset=["event"]), parts2)
    import transfer
    wet = v[v.wet]
    for r, xrow in zip(wet.itertuples(), transfer.features(wet, parts2), strict=True):
        flags, features = new.pop((r.b[-4:],r.a[-4:],r.t))
        assert flags == (r.event,r.local,r.recent,r.focal,r.crossing,r.older)
        np.testing.assert_allclose(features, xrow, rtol=0, atol=1e-12)
    assert not new
    print("All historical pair keys, cues, depth classes, logits and events agree.")
    print("All forward wet pair keys, local and companion cues, roles, outcomes and 14 design columns agree.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

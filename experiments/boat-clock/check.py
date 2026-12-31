"""Timing transfer without using either nominated row to set the clock."""
import csv
from collections import defaultdict
from decimal import Decimal as D
import hashlib
from pathlib import Path
import sys

import numpy as np
import openpyxl

PINS = ("8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
MAIN, ALT = "195623", "165950"
VIEWS = {"A": (2163, 2166, "sw090a004_29065", "085411"),
         "B": (2451, 2453, "sw090b004_27614", "091820")}


def seconds(clock):
    h, m, s = map(int, (clock[:2], clock[2:4], clock[4:]))
    return h*3600 + m*60 + s


def boats(book):
    w = openpyxl.load_workbook(book, read_only=True, data_only=True)
    system, other = defaultdict(set), defaultdict(set)
    for row in w["F&U"].values:
        name = str(row[3]).strip()
        if not name.startswith("D15_20150331_"):
            continue
        assert len(name) == 19 and name[-6:].isnumeric()
        field = str(row[1]).strip().lower()
        if row[4] is None:
            continue
        t = D(str(row[4]))
        if t.is_finite() and t >= 0:
            (system if field.startswith("s") else other)[name[-6:]].add(t)
    w.close()
    for f in sorted(system):
        print("boat", f, len(system[f]), "also in other section", len(system[f] & other[f]))
    return {k: sorted(v) for k, v in sorted(system.items())}


def thin(raw):
    times = sorted(round(x*1000) for x in raw if -120 <= x <= 120 and not -20 <= x <= 30)
    picked = []
    for x in times:
        if not picked or x - picked[-1] >= 40:
            picked.append(x)
    return np.array(picked, dtype=np.int64)


def marks(r):
    cue = D(r["TsTo"])
    yield cue
    for k in range(1, int(r["nClicks"])):
        gap = r[f"ICI{k}"]
        if not gap or not D(gap).is_finite() or D(gap) <= 0:
            return
        cue += D(gap)
        yield cue


def tags(table, external):
    with table.open(encoding="utf-8") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    nom, held, t = {}, {}, {}
    for tag, (a, b, rec, start) in VIEWS.items():
        assert rows[a]["REC"] == rows[b]["REC"] == rec
        calls = list(marks(rows[a])) + list(marks(rows[b]))
        zero = calls[12]
        assert len(calls) == 29 and calls[14] == D(rows[b]["TsTo"])
        held[tag] = [x-zero for x in calls]
        raw = [x-zero for i, r in rows.items()
               if r["REC"] == rec and i not in {2163,2164,2165,2166,2451,2452,2453}
               for x in marks(r)]
        t[tag] = thin(raw)
        clock = seconds(rows[a]["TagOnTime"].replace(":", "")) + 3600*(tag == "B")
        nom[tag] = {MAIN: seconds(start)+zero+10800-seconds(MAIN),
                    ALT: clock+zero-seconds(ALT)}
    nom["C"] = nom["A"]
    ct = nom["C"][MAIN] + seconds(MAIN) - 10800 - seconds("101400")
    with external.open() as f:
        raw = [D(line.split()[1])-ct for line in f if '"sw15_090c"' in line]
    t["C"] = thin(raw)
    for tag, times in t.items():
        print("tag", tag, "external before/after", sum(times < 0), sum(times > 0),
              "nominal", *(f"{f} {v:.7f}s" for f, v in nom[tag].items()))
    return t, nom, held


def counts(scaled, t, limit):
    """Union of integer d intervals within each tag mark, then sum."""
    # At one boat mark the winning shifts lie in [boat-t-10,boat-t+10].
    # Unite touching intervals first so two boat echoes count only once.
    jumps = np.diff(scaled) > 21
    lo = scaled[np.r_[True,jumps]] - 10
    hi = scaled[np.r_[jumps,True]] + 11
    N = limit + 2
    def hist(bound):
        a = (bound[:, None] - t).ravel()
        return np.bincount(a.clip(0, N-1), minlength=N)
    return np.cumsum(hist(lo)[:-1]-hist(hi)[:-1], dtype=np.int32)


def scale(boat, r):
    return np.array([round(b*(1000000+r)/1000) for b in boat], dtype=np.int64)


def optimize(b, t):
    best, dmin, dmax, pick = -1, None, None, None
    limit = round(b[-1]*1000)
    for r in sorted(range(-4000,4001,100), key=lambda x: (abs(x),x)):
        u = scale(b,r)
        scores = counts(u,t,limit)
        value = int(scores.max())
        if r == 0:
            fixed = value
        if value < best:
            continue
        first, last = int(scores.argmax()), limit-int(scores[::-1].argmax())
        if value > best:
            best, pick, dmin, dmax = value,(r,first),first,last
        else:
            dmin, dmax = min(dmin,first),max(dmax,last)
    r, d = pick
    y = scale(b,r)-d
    hits = (abs(t[:,None]-y) <= 10).any(axis=1)
    before, after = int(sum(hits & (t < 0))), int(sum(hits & (t > 0)))
    assert before+after == best
    return best, r, d, dmin, dmax, before, after, fixed


def greedy(x, y, tol):
    ans = {}
    j = 0
    for i, v in enumerate(x):
        while j < len(y) and y[j] < v-tol:
            j += 1
        if j < len(y) and y[j] <= v+tol:
            ans[i] = j
            j += 1
    return ans


def anchored(held, boat, tol=50000, center=None):
    """Force 13th and 15th positions. Time unit is 10^-7 s."""
    x, y = (np.array([round(t*10000000) for t in times], dtype=np.int64)
            for times in (held,boat))
    z = y[None,:] - x[:,None]
    # All possible distinct ordered anchors with overlapping offset sets.
    left, right = np.where(abs(z[12][:,None]-z[14]) <= 2*tol)
    count, maximum = 0, 0
    for j, k in zip(left, right):
        if j >= k:
            continue
        a = max(z[12,j], z[14,k])-tol
        b = min(z[12,j], z[14,k])+tol
        if center is not None:
            a = max(a,center-50000000)
            b = min(b,center+50000000)
        if a > b:
            continue
        count += 1
        # Feasibility changes only when an edge enters or leaves.
        # A departure cannot improve the maximum matching size.
        starts = z-tol
        for d in np.union1d([a], starts[(starts >= a) & (starts <= b)]):
            v = y-d
            earlier = len(greedy(x[:12],v[:j],tol))
            middle = len(greedy(x[13:14],v[j+1:k],tol))
            later = len(greedy(x[15:],v[k+1:],tol))
            maximum = max(maximum, 2+earlier+middle+later)
    return count, maximum


def evaluate(files, tags_, nominal, held):
    calibrated = {}
    for tag, t in tags_.items():
        print("tag",tag,"file, hits, rate, d, d min/max, before/after, fixed, reversed")
        scores = {}
        for f, boat in files.items():
            if len(t) == 0 or len(boat) < 2:
                print(f, "unavailable")
                continue
            fit, rev = optimize(boat,t), optimize(boat,-t)
            scores[f] = (fit,rev[0])
            print(f,*fit,rev[0],flush=True)
        n = len(t)
        pre, post = int(sum(t<0)), int(sum(t>0))
        for f in (MAIN,ALT):
            if f not in scores:
                continue
            boat = files[f]
            (v,r,d,lo,hi,p,q,fixed), reverse = scores[f]
            wrong = max(max(u[0],w) for name,(u,w) in scores.items() if name != f)
            good = (n >= 40 and min(pre,post) >= 10 and 5*v >= 3*n
                    and 5*p >= 2*pre and 5*q >= 2*post
                    and 5*(v-max(wrong,reverse)) >= n
                    and abs(d-1000*nominal[tag][f]) <= 120000)
            print("candidate",tag,f,"score",v,"of",n,"wrong",wrong,"clock",good)
            if tag == "C":
                continue
            x = [round(h*1000) for h in held[tag]]
            y = scale(boat,r)-d
            assert min(np.diff(x)) > 60
            for tol in (3,10,30):
                matched = greedy(x,y,tol)
                early, late = [(abs(y-x[i]) <= tol) for i in [12,14]]
                print("holdout",tol,len(matched),"candidates",int(early.sum()),int(late.sum()))
                if tol == 10 and good and len(matched) >= 18 and early.sum()==late.sum()==1:
                    calibrated[tag,f] = int(early.argmax()),int(late.argmax())
            print("forced pairs, best total",*anchored(held[tag],boat))
    for f in (MAIN,ALT):
        print(f,"shared lead",("A",f) in calibrated and
              calibrated["A",f] == calibrated.get(("B",f)))


def main(book, table, external):
    for path, pin in zip((book,table,external),PINS):
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError("different input "+path.name)
    files = boats(book)
    t, nom, held = tags(table,external)
    evaluate(files,t,nom,held)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

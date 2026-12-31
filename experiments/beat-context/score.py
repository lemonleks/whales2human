"""Offline scores. Read small timing tables only, no access to recordings."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"wrong-day"
NAMES = ("outside", "drift16", "flat22", "early", "late", "drift+out", "flat+out")


def read(path):
    with path.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


META = {r["view"]:r for r in read(HERE/"views.csv")}
META.update({r["window"]+r["device"]:r for r in read(OLD/"views.csv") if r["source"]=="SADEON"})
DAYS = sorted({r["date"] for r in META.values()})
assert len(DAYS) == 15


def day(k):
    return META[k]["date"]


def ints(row, names):
    return tuple(int(row[k]) for k in names)


def error(s, f):
    P, A, _, B, N = s
    p, a, b, n = f
    miss = max(abs((x-p)*(N-P)-(X-P)*(n-p)) for X,x in ((A,a),(B,b)))
    spread = max(abs(x-X-a+A) for X,x in ((P,p),(B,b),(N,n)))
    return int(miss <= 16*(N-P)), int(spread <= 22), int(spread <= 16)


def rules(r, f):
    return error(ints(r, "PAMBN"), f)


def compare_old():
    flow = [r for r in read(OLD/"flow.csv") if r["t"][0]=="B" and day(r["t"]) == r["wday"]]
    gaps = [r for r in read(OLD/"gaps.csv") if r["t"][0]=="B" and r["keep"]==r["q"]=="1"]
    wrong = []
    for split in (False, True):
        group = [r for r in gaps if (day(r["t"]) != day(r["w"])) == split]
        scores = [error(ints(r, ["w"+k for k in "PAMBN"]), ints(r,"pabn")) for r in group]
        assert all((a,c)==ints(r,["drift","flat"]) for (a,_,c),r in zip(scores,group))
        print("previous", "wrong" if split else "simultaneous", len(group),
              "D16 F22 F16", *np.sum(scores,axis=0))
        if split:
            wrong = group
    margins = []
    for drop in ("384", "705", *sorted(set(day(r["t"]) for r in flow))):
        def keep(r):
            if len(drop)==3:
                return r["t"].endswith(drop)
            return day(r["t"]) != drop and ("w" not in r or day(r["w"]) != drop)
        f = list(filter(keep, flow))
        w = list(filter(keep, wrong))
        a, b = [sum(int(r[k]) for r in f) for k in ("time_flat","time_q")]
        c, n = sum(int(r["flat"]) for r in w), len(w)
        margins.append((round(100*(a/b-c/n), 5), drop, a, b, c, n))
    print("F16 minimum, group omitted or device, retained and total in each arm", *min(margins))


def clock(flow, links):
    for cross in (False, True):
        src = [r for r in flow if (day(r["t"]) != r["wday"]) == cross]
        keys = "files trains trials unique repeat crowded visible gaps".split()
        counts = [sum(int(r[k]) for r in src) for k in keys]
        print("different dates" if cross else "simultaneous", *keys)
        print(*counts)
        assert counts[0] == (6460 if cross else 124)
        assert counts[3] == sum(counts[4:])
        for is_gap in (False, True):
            group = [r for r in links.values() if (day(r["t"]) != day(r["w"])) == cross
                     and (r["m"]=="0") == is_gap]
            assert len(group) == counts[6+is_gap]
            kept = [r for r in group if int(r["hit"])]
            results = np.array([rules(r,ints(r,"pabn")) for r in kept], dtype=int).reshape(-1,3)
            print("gap hits" if is_gap else "visible timed", len(kept), "/", len(group),
                  "D16 F22 F16", *results.sum(0), "D16 and F22", sum(results[:,0]*results[:,1]))


def common(row):
    return [side for side in ("left","right")
            if all(int(row[k+"_"+side]) for k in "tsd")]


def scores(row, link):
    sides = common(row)
    def one(witness, key):
        d, f, _ = rules(witness, ints(link,"pabn"))
        gaps = [int(row["t_"+k])-int(row[key+"_"+k]) for k in sides]
        o, early, late = [int(any(abs(z-x) <= 96 for z in gaps)) for x in (0, -1920, 1920)]
        return np.array([o,d,f,early,late,d*o,f*o])
    return np.stack((one(link,"s"), one(row,"d")))


def stats(values):
    # A case contributes two flags on the same target. Keep ties in the denominator.
    a = np.array([p[2] for p in values]).reshape(-1,2,len(NAMES))
    u, v = a[:,0,:], a[:,1,:]
    return np.stack([u.sum(0), v.sum(0), (u*(1-v)).sum(0), ((1-u)*v).sum(0),
                     (u*v).sum(0), ((1-u)*(1-v)).sum(0)], axis=1)


def short(label, subset):
    a = stats(subset)
    print(label, len(subset), "simultaneous / other for E D16 F22", *a[:3,:2].ravel())


def thin(values):
    limit, result = {}, []
    for tri in sorted(values, key=lambda r:(r[0]["t"],int(r[0]["sample"]))):
        r, _, _ = tri
        if int(r["p"])-38400 > limit.get(r["t"], -1):
            result.append(tri)
            limit[r["t"]] = int(r["n"])+38400
    return result


def calc(counts):
    with np.errstate(invalid="ignore", divide="ignore"):
        s = counts[:,1:] / counts[:,0:1]
        real, wrong, drift, flat, early, late = s.T
        net = real-wrong
        return 100*np.column_stack((real, wrong, net, drift, flat,
                                    net-np.maximum(early,late), net-np.maximum(drift,flat)))


def support(enough, passed):
    return "inconclusive" if not enough else "supported" if passed else "failed"


def decision(values):
    n = len(DAYS)
    grid = np.zeros((n,n,7),dtype=float)
    for l, r, a in values:
        i, j = DAYS.index(day(l["t"])), DAYS.index(day(r["w"]))
        assert i != j
        grid[i,j] += [1, *a[:,0], *(a[0,1:5]-a[1,1:5])]
    print("date n simultaneous E, replacement E, net counts D16 F22 early late")
    for d, row in zip(DAYS,grid.sum(1)):
        print(d, *row.astype(int))
    def draw(w):
        mult = (w[:,:,None]*w[:,None,:]).reshape(len(w),-1)
        return calc(mult @ grid.reshape(-1,7))

    total = draw(np.ones((1,n)))[0]
    removed = draw(1-np.eye(n))
    idx = np.random.default_rng(4968).integers(n, size=(20000,n))
    boot = draw(np.column_stack([(idx==i).sum(1) for i in range(n)]))
    valid = np.isfinite(boot[:,0])
    interval = np.full((2,7), np.nan)
    if valid.any():
        interval = np.quantile(boot[valid], [.025,.975], axis=0)
    print("empty draws", sum(~valid))
    print("measure %, estimate, delete min/max, interval low/high")
    for i, name in enumerate("retain false E D16 F22 E-v-shift E-v-inner".split()):
        print(name, *np.round([total[i],removed[:,i].min(),removed[:,i].max(),
                              *interval[:,i]],3))
    subsets = [[v for v in values if v[0]["t"].endswith(k)] for k in ("384","705")]
    for k, sub in zip(("384","705"),subsets):
        short(k,sub)
    dev = [stats(v)[:,0]-stats(v)[:,1] for v in subsets]
    files = {v[0]["t"] for v in values}
    print("target files, target dates, decoy dates", len(files),
          np.count_nonzero(grid[:,:,0].sum(1)), np.count_nonzero(grid[:,:,0].sum(0)))
    enough = (len(values)>=100 and min(map(len,subsets))>=15 and len(files)>=5
              and min(np.count_nonzero(grid[:,:,0].sum(i)) for i in (0,1))>=3)
    ok = (total[0]>=50 and total[2]>=20 and total[5]>=10 and np.all(removed[:,2]>0)
          and all(z[0]>0 for z in dev) and interval[0,2]>0)
    better = (ok and total[6]>=5 and all(z[0]>max(z[1:3]) for z in dev)
              and np.all(removed[:,6]>0) and interval[0,6]>0)
    print("outside timing",support(enough,ok),"/ beats fixed inner screens",support(enough,better))
    for side in ("left","right"):
        chosen = [p for p in values if side in common(p[1])]
        print(side,"eligible, simultaneous, wrong",len(chosen),
              *[sum(abs(int(p["t_"+side])-int(p[k+"_"+side]))<=96 for l,p,a in chosen)
                for k in ("s","d")])
    def flag(v, field):
        return any(int(META[k][field]) for k in (v[0]["t"], v[1]["w"]))
    short("drop #3326 and #4350", [v for v in values
          if not flag(v,"prior3326") and not flag(v,"prior4350")])
    short("new dates in both roles",[v for v in values if not flag(v,"panel_day")])
    short("nonoverlap", thin(values))


def disagreements(values, label):
    # After scoring, describe the joint outcomes. No rule chooses between methods.
    def split(flag):
        rows = [(l,r,a) for l,r,a in values if a[0,2] == a[1,2] == flag]
        return rows
    neither, both = split(0), split(1)
    tied = neither+both
    print(label,"F22 ties (neither / both)", len(neither),len(both),
          "E only simultaneous / only other / both / neither",
          *stats(tied)[0,2:].astype(int), "target dates",len({day(l["t"]) for l,r,a in tied}))
    if label=="first":
        print("E alone chooses simultaneous when F22 rejects both",int(stats(neither)[0,2]))
        misses = [(l["id"],r["w"]) for l,r,a in tied if a[0,0]<a[1,0]]
        if misses:
            print("E alone chooses replacement under a tie", *misses)


def main(folder):
    compare_old()
    links = {r["id"]:r for r in read(folder/"links.csv")}
    clock(read(folder/"flow.csv"), links)
    rows = read(folder/"pairs.csv")
    print("counts for each screen are simultaneous, other, win, loss, both, neither")
    for group in "CB":
        for gap in (False,True):
            label = group+(" gap" if gap else " visible")
            pairs = [r for r in rows if r["bank"]==group and (links[r["id"]]["m"]=="0")==gap]
            first = [r for r in pairs if r["choice"]!="nearest"]
            assert len({r["id"] for r in first})==len(first)
            assert all(0<=int(r["exact"])<=int(r["timed"])<=int(r["offers"]) for r in first)
            print(label,"distinct, with donors, timed, exact, common",
                  len(first),*[sum(int(r[k])>0 for r in first) for k in ("offers","timed","exact")],
                  sum(bool(r["w"] and common(r)) for r in first))
            matched = []
            for choice in ("first","nearest"):
                values = [(links[r["id"]],r,scores(r,links[r["id"]])) for r in pairs
                          if r["choice"] in ("both",choice) and common(r)]
                disagreements(values, choice)
                if choice=="first":
                    for k, stat in zip(NAMES,stats(values)):
                        print(k,*stat)
                    matched = values
                else:
                    short("nearest",values)
            if group=="C" and not gap:
                decision(matched)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)

"""Run from any directory. Standard library, Python 3.10+."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate
from math import lcm
from pathlib import Path

table = Path(__file__).resolve().parents[1] / "runs/2026-12-20-w01-advance-warning/by-date.csv"
data = table.read_bytes().replace(b"\r\n", b"\n")
assert sha256(data).hexdigest() == "2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f"
sources = defaultdict(dict)
for row in DictReader(data.decode().splitlines()):
    key = row["date"]
    days = sources[row["source"]]
    n, a, t, e, b = [int(row[k]) for k in ("eligible","advance","terminal","early","abstain")]
    assert key not in days and n == a+t+e+b and n > 0
    days[key] = (n, a, t)


def score(days):
    return sum(Q(a,n) for n,a,t in days.values()) / len(days)


def solve(d, p, mode, show):
    scale = lcm(*(n for n,_,_ in p.values()))
    units = scale * len(p)
    gap = (score(d)-score(p))*units
    items = sorted((scale//n, day) for day,(n,_,t) in p.items() for _ in range(t))
    items.sort(key=lambda i: -i[0])
    target = sum(w for w,_ in items)-gap

    def group(day):
        return day[:4] if mode == "year" else day

    def guaranteed(seq):
        held = Counter()
        for w, day in seq:
            held[group(day)] += w
        return sum(held.values())-(max(held.values(),default=0) if mode != "none" else 0)

    def cost(order):
        return next((i for i in range(len(order)+1) if guaranteed(order[:i])>target), None)

    busy = sorted(items,key=lambda i: (-p[i[1]][0],i[1]))
    totals = Counter()
    caps = {0}
    for w, day in items:
        totals[group(day)] += w
        caps.add(totals[group(day)])
    best = [0]*(len(items)+1)
    first = {}
    for cap in sorted(caps) if mode != "none" else [0]:
        used = Counter()
        order = []
        total = 0
        for w, day in items:
            key = group(day)
            used[key] += w
            if mode != "none" and used[key] > cap:
                continue
            order.append((w,day))
            total += w
            k = len(order)
            best[k] = max(best[k],total-cap)
            if total-cap > target and k not in first:
                first[k] = order.copy()
    if not first:
        print(mode, "impossible", cost(busy), cost(items))
        return
    k = min(first)
    order = first[k]
    assert guaranteed(order)>target and best[k-1]<=target
    margin = lambda x: float(100*(x-target)/units)
    blocks = Counter()
    for w,day in order:
        blocks[group(day)] += w
    worst = sorted(h for h in blocks if blocks[h]==max(blocks.values())) if mode!="none" else []
    print(mode, k, cost(busy), cost(items), "pp at k-1 and witness",
          round(margin(best[k-1]),6), round(margin(guaranteed(order)),6),
          "worst", ",".join(worst))
    if show:
        return Counter(day for w,day in order)


def subset(days, drop):
    biggest = min(days, key=lambda x:(-days[x][0],x))
    return {k:v for k,v in days.items() if not drop or k!=biggest}


if __name__ == "__main__":
    for i,j in [(0,0),(1,0),(0,1),(1,1)]:
        d,p = subset(sources["S01"],i),subset(sources["S02"],j)
        print(len(d),len(p),"gap pp",float(100*(score(d)-score(p))))
        plans = [solve(d,p,m,not i+j) for m in ("none","date","year")]
        if not i+j:
            print("date,eligible,terminal,no_loss,date_loss,year_loss")
            for day,(n,a,t) in sorted(p.items()):
                print(day,n,t,*(plan[day] if plan is not None else "" for plan in plans),sep=",")

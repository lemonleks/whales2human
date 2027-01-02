"""Independent exact check using total and surviving credits as states."""
import csv
from hashlib import sha256
from collections import defaultdict
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path

here = Path(__file__).resolve().parent
src = here.parent / "runs/2026-12-20-w01-advance-warning/by-date.csv"
if not __debug__:
    raise RuntimeError("Run without -O so all verification checks execute")
assert sha256(src.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f")
with src.open() as handle:
    rows = list(csv.DictReader(handle))
with (here/"schedule.csv").open() as handle:
    entries = list(csv.DictReader(handle))
    plans = {r["date"]: r for r in entries}
    assert len(plans) == len(entries) == 56


def select(name, remove):
    return [r for r in rows if r["source"] == name and r["date"] != remove]


def rate(r, column):
    return F(int(r[column]), int(r["eligible"]))


def blocks(rows, mode):
    grouped = defaultdict(list)
    for r in rows:
        key = r["date"][:4] if mode == "year_loss" else r["date"]
        grouped[key].append(r)
    return grouped


def optimal(groups, mode, budget):
    # For equal cost a larger total AND larger surviving credit dominate.
    states = {0: [(F(0),F(0))]}
    for group in groups.values():
        values = [F(1,int(r["eligible"])) for r in group
                  for _ in range(int(r["terminal"]))]
        options = list(accumulate(sorted(values,reverse=True),initial=F(0)))
        candidates = defaultdict(dict)
        for k, frontier in states.items():
            for j, x in enumerate(options[:budget-k+1]):
                bucket = candidates[k+j]
                for total, safe in frontier:
                    kept = total+x if mode=="no_loss" else min(total,safe+x)
                    bucket[total+x] = max(bucket.get(total+x,-1),kept)
        states = {}
        for k, bucket in candidates.items():
            best = -1
            states[k] = []
            for total, safe in sorted(bucket.items(),reverse=True):
                if safe>best:
                    states[k].append((total,safe))
                    best = safe
    return [max(s for _,s in states[k]) for k in range(budget+1)]


def check_schedule(groups, mode, target, k):
    selected = 0
    for group in groups.values():
        for r in group:
            line = plans[r["date"]]
            assert all(line[c]==r[c] for c in ["eligible","terminal"])
            assert 0<=int(line[mode])<=int(r["terminal"])
            selected += int(line[mode])
    assert selected==k
    for lost in [None]+([] if mode=="no_loss" else list(groups)):
        possible = F(0)
        for key, group in groups.items():
            for r in group:
                unresolved = int(r["terminal"])
                if key != lost:
                    unresolved -= int(plans[r["date"]][mode])
                possible += rate(r,"advance")+F(unresolved,int(r["eligible"]))
        assert possible < target


for drop_d,drop_p,expected in [
    ("","",[16,19,28]), ("2015-03-02","",[22,26,36]),
    ("","2000-08-05",[15,18,26]), ("2015-03-02","2000-08-05",[20,24,34])]:
    d,p = select("S01",drop_d),select("S02",drop_p)
    threshold = sum(rate(r,"advance") for r in d)*len(p)/len(d)
    ceiling = sum(rate(r,"advance")+rate(r,"terminal") for r in p)
    for mode,k in zip(["no_loss","date_loss","year_loss"],expected):
        groups = blocks(p,mode)
        curve = optimal(groups,mode,k)
        assert all(ceiling-x >= threshold for x in curve[:-1])
        assert ceiling-curve[-1]<threshold
        if not drop_d and not drop_p:
            assert set(plans)=={r["date"] for r in p}
            check_schedule(groups,mode,threshold,k)
        print(len(d),len(p),mode,k,"previous margin pp",
              round(float((threshold-ceiling+curve[-2])*100/len(p)),6))


def two_year_bound(budget):
    """Relax the adversary to dropping only 2000 or 2007 plus one check."""
    groups = defaultdict(list)
    for r in select("S02", ""):
        year = r["date"][:4]
        group = year if year in {"2000","2007"} else "rest"
        groups[group].extend([F(1,int(r["eligible"]))]*int(r["terminal"]))
    a,b,c = [sorted(groups[key], reverse=True) for key in ("2000","2007","rest")]
    best = F(0)
    for i in range(min(budget,len(a))+1):
        for j in range(min(budget-i,len(b))+1):
            rest = c[:budget-i-j]
            # Removing the highest remaining credit is the worst single loss.
            after_a = sorted(b[:j]+rest,reverse=True)[1:]
            after_b = sorted(a[:i]+rest,reverse=True)[1:]
            best = max(best,min(sum(after_a),sum(after_b)))
    return best


def verify_extra_loss():
    d,p = select("S01",""),select("S02","")
    target = sum(rate(r,"advance")+rate(r,"terminal") for r in p)
    target -= sum(rate(r,"advance") for r in d)*len(p)/len(d)
    bound = two_year_bound(31)
    assert bound <= target
    with (here/"extra.csv").open() as handle:
        entries = list(csv.DictReader(handle))
    counts = {r["date"]:int(r["checks"]) for r in entries}
    assert len(counts)==len(entries) and sum(counts.values())==32
    assert counts.keys() <= set(plans)
    for day,n in counts.items():
        assert 0 < n <= int(plans[day]["terminal"])
    margins = []
    for year in {r["date"][:4] for r in p}:
        credits = [F(1,int(r["eligible"])) for r in p if r["date"][:4]!=year
                   for _ in range(counts.get(r["date"],0))]
        margins.append(sum(credits)-max(credits)-target)
    assert min(margins)>0
    print("31-check upper bound",bound,"32-check worst margin pp",
          round(float(100*min(margins)/len(p)),6))


verify_extra_loss()

"""Post hoc test of one lost year and one further unresolved check."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from math import lcm
from pathlib import Path

root = Path(__file__).resolve().parent
data = (root.parent/"runs/2026-12-20-w01-advance-warning/by-date.csv").read_bytes()
data = data.replace(b"\r\n", b"\n")
assert sha256(data).hexdigest() == "2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f"
rows = list(csv.DictReader(data.decode().splitlines()))
days = {r["date"]: r for r in rows if r["source"] == "S02"}
dom = [r for r in rows if r["source"] == "S01"]
scale = lcm(*(int(r["eligible"]) for r in days.values()))
items = sorted((scale//int(r["eligible"]), day) for day, r in days.items()
               for _ in range(int(r["terminal"])))
items.sort(key=lambda i: -i[0])
ceiling = sum(F(int(r["advance"])+int(r["terminal"]), int(r["eligible"]))
              for r in days.values())
limit = sum(F(int(r["advance"]), int(r["eligible"])) for r in dom)*len(days)/len(dom)
target = (ceiling-limit)*scale
years = sorted({d[:4] for d in days})


def optimize():
    # State: total, after one call, after one year, after both.
    states = {0: {(0, 0, 0, 0): ()}}
    for year in years:
        group = [i for i in items if i[1][:4] == year]
        options = list(accumulate((w for w, _ in group), initial=0))
        new = defaultdict(dict)
        for cost, frontier in states.items():
            for (total, call, block, both), plan in frontier.items():
                for j, x in enumerate(options[:57-cost]):
                    left = x-group[0][0] if j else 0
                    key = (total+x, min(call+x, total+left), min(block+x, total),
                           min(both+x, block+left, call))
                    new[cost+j].setdefault(key, plan+tuple(group[:j]))
        states = {}
        for cost, choices in new.items():
            keep = {}
            for key in sorted(choices, reverse=True):
                if not any(all(a >= b for a,b in zip(old,key)) for old in keep):
                    keep[key] = choices[key]
            states[cost] = keep
    for k in sorted(states):
        key = max(states[k], key=lambda s: (s[3], *s[:3]))
        if key[3] > target:
            return states[k][key], key[3]
        previous = key[3]
        print("budget", k, "best margin pp", margin(previous))
    raise ValueError("No passing allocation through 56 checks")


def margin(credit):
    return round(float(100*(credit-target)/(scale*len(days))), 6)


def worst(plan):
    # Explicitly lose each year and each separate check, including no loss.
    results = []
    for year in years + ["none"]:
        outside = [(w,d) for w,d in plan if d[:4] != year]
        total = sum(w for w,_ in outside)
        for w,d in outside + [(0,"none")]:
            results.append((total-w,year,d))
    return min(results)


if __name__ == "__main__":
    with (root/"schedule.csv").open() as handle:
        counts = {r["date"]: int(r["year_loss"]) for r in csv.DictReader(handle)}
    original = [(scale//int(days[d]["eligible"]),d) for d in days
                for _ in range(counts[d])]
    old, year, day = worst(original)
    print("original margin pp", margin(old), "lost", year, day)
    for order in (items, sorted(items, key=lambda i: (i[0],i[1]))):
        print("priority cost", next((i for i in range(len(order)+1)
                                     if worst(order[:i])[0]>target), None))
    plan, credit = optimize()
    assert worst(plan)[0] == credit > target
    print("minimum", len(plan), "margin pp", margin(credit))
    counts = Counter(d for _,d in plan)
    print("date,checks")
    for d in sorted(counts):
        print(d,counts[d],sep=",")

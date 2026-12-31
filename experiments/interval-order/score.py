"""Order prediction from the small case table. Needs only NumPy and the Python standard library."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
LOCAL = ["end", "halves", "trend", "-end", "-halves", "-trend", "later", "earlier"]


def read(p):
    with (HERE / p).open(encoding="ascii") as f:
        return list(csv.DictReader(f))


META = read("views.csv") + [r for r in read("../tie-break/views.csv") if r["view"].startswith("F")]
DAY = {r["view"]: r["date"] for r in META}


def sign(x):
    return int(x > 0)-int(x < 0)


def unpack(r, prefix):
    return tuple(int(r[prefix+"_"+x] or 0) for x in "p a m b n left right".split())


def order(t):
    return sign(t[6]-t[5])


def local(a):
    w, x, y, z = [a[j+1]-a[j] for j in range(4)]
    direct = [sign(z-w), sign(y+z-w-x), sign(3*(z-w)+y-x)]
    return direct + [-s for s in direct] + [1, -1]


def close(a, b):
    return any(abs(a[j]-b[j]) <= 96 for j in (5, 6))


def cases(table=None):
    records = read("cases.csv") if table is None else table
    for r in records:
        a, b, f = (unpack(r, k) for k in "abf")
        if not all(a[-2:]+b[-2:]):
            continue
        passes = max(abs(a[j]-b[j]-a[1]+b[1]) for j in (0, 3, 4)) <= 22
        dates = (DAY[r["a_view"]],)
        if all(f[-2:]):
            dates += (DAY[r["f_view"]],)
        yield dict(view=r["a_view"], middle=a[2], dates=dates, a=order(a), b=order(b),
                   f=order(f) if len(dates) == 2 else None, local=local(a), delay=passes,
                   near=close(a, b), rival=close(a, f) if len(dates) == 2 else None)


def select(rows, control=False, last=False):
    first = {}
    for r in sorted(rows, key=lambda z: z["middle"], reverse=last):
        if not control or r["f"] is not None:
            first.setdefault(r["view"], r)
    return [first[k] for k in sorted(first)]


def points(d, control):
    # Half-points doubled. A tie on either side therefore earns 1.
    rivals = [d["f"]] if control else d["local"]
    return np.array([1+d["a"]*x for x in [d["b"], *rivals]], dtype=np.int64)


def totals(group, control=False):
    return np.sum([points(r, control) for r in group], axis=0)/2 if group else None


def gain(means):
    return (means[:, 0]-means[:, 1:].max(1))*100


def draws():
    rng = np.random.default_rng(5213)
    weights = {}
    for prefix, n in (("A", 15), ("F", 34)):
        dates = sorted({d for k, d in DAY.items() if k.startswith(prefix)})
        assert len(dates) == n
        idx = rng.integers(n, size=(20000, n))
        for j, day in enumerate(dates):
            weights[day] = (idx == j).sum(axis=1, dtype=np.int64)
    return weights


def uncertainty(group, control, weights):
    by_block = {}
    for d in group:
        days = d["dates"][:2 if control else 1]
        by_block.setdefault(days, Counter())
        by_block[days][tuple(points(d, control))] += 1
    width = 2 if control else 9
    days = sorted({d for k, d in DAY.items() if control or k[0] == "A"})
    boot = np.zeros((20000, 1+width), dtype=np.int64)
    leave = np.zeros((len(days), 1+width), dtype=np.int64)
    for labels, hist in by_block.items():
        block = sum(np.array((2, *key))*count for key, count in hist.items())
        boot += np.prod([weights[x] for x in labels], axis=0)[:, None]*block
        leave += np.array([day not in labels for day in days])[:, None]*block
    def margins(array):
        a = array[array[:, 0] > 0]
        return gain(a[:, 1:]/a[:, :1])
    return margins(boot), margins(leave), len(days)


def describe(name, group, control):
    if not group:
        print(name, 0)
        return
    t = totals(group, control)
    print(name, len(group), "points", t, "gain", round(100*(t[0]-max(t[1:]))/len(group), 3))


def analyze(pool, weights, control):
    group = select(pool, control)
    td = sorted({r["dates"][0] for r in group})
    fd = sorted({r["dates"][1] for r in group}) if control else []
    print("B vs", "F" if control else LOCAL)
    describe("first", group, control)
    print("dates", len(td), len(fd))
    if not group:
        print("inconclusive")
        return
    describe("last", select(pool, control, True), control)
    describe("all", [r for r in pool if not control or r["f"] is not None], control)
    describe("neither B side close", [r for r in group if not r["near"]], control)
    describe("B misses delay", [r for r in group if not r["delay"]], control)
    daily = np.mean([totals(g, control)/len(g) for day in td
                     for g in [[r for r in group if r["dates"][0] == day]]], axis=0)
    print("date mean %", (daily*100).round(3), "gain", round(gain(daily[None, :])[0], 3))
    print("signs A B"+(" F" if control else ""),
          sorted(Counter((r["a"], r["b"], r["f"])[:3 if control else 2] for r in group).items()))
    if control:
        for title, choices in [
            ("order", [r["a"]*(r["b"]-r["f"]) for r in group]),
            ("length", [int(r["near"])-int(r["rival"]) for r in group])]:
            c = Counter(sign(x) for x in choices)
            print(title, "B/F/tied", c[1], c[-1], c[0], "points", c[1]+c[0]/2)
    t = totals(group, control)
    boot, leave, k = uncertainty(group, control, weights)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    print("95%", round(lo, 3), round(hi, 3), "empty", 20000-len(boot))
    print("deletions", (np.array([min(leave), max(leave)]).round(3) if len(leave) else "none"),
          "empty", k-len(leave))
    coverage = ((len(group) >= 20 and min(len(td), len(fd)) >= 4) if control
                else (len(group) >= 40 and len(td) >= 6))
    passed = (100*(t[0]-max(t[1:])) >= 15*len(group) and len(leave) == k
              and min(leave) > 0 and lo > 0)
    print("inconclusive" if not coverage else "held" if passed else "failed")


def ledger(rows):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["date", "primary", "B", *LOCAL, "control", "paired_B", "F"])
    direct, control = select(rows), select(rows, True)
    for day in sorted({d for k, d in DAY.items() if k[0] == "A"}):
        a = [r for r in direct if r["dates"][0] == day]
        b = [r for r in control if r["dates"][0] == day]
        w.writerow([day, len(a), *(totals(a) if a else [0]*9),
                    len(b), *(totals(b, True) if b else [0]*2)])


if __name__ == "__main__":
    rows = list(cases())
    if "--days" in sys.argv:
        ledger(rows)
    else:
        flow = read("flow.csv")
        print(*list(flow[0])[2:])
        print(*[sum(int(r[k]) for r in flow) for k in list(flow[0])[2:]])
        assert len(rows) == sum(int(r["complete"]) for r in flow)
        assert sum(r["f"] is not None for r in rows) == sum(int(r["both"]) for r in flow)
        weights = draws()
        for control in (False, True):
            analyze(rows, weights, control)

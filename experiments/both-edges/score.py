"""Recount only from derived timings and path margins. Requires NumPy."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import HERE, read

META = {r["view"]: r for r in read(HERE / "views.csv")}
DAY = {k: r["date"] for k, r in META.items()}
SHARED = set("""2018-11-30 2018-12-30 2019-02-06 2019-02-15 2019-03-30 2019-04-17
2019-04-24 2019-05-06 2019-05-16 2019-05-17 2019-05-21 2019-06-16 2019-08-12
2020-01-13 2020-03-17 2020-04-28 2020-05-03 2020-06-08""".split())
RULES = ("base", "old", "confirm", "both", "reverse", "reverse_confirm")


def times(r, k):
    return [int(r[k+"_"+x] or 0) for x in "p a m b n before after".split()]


def choose(a, b):
    return 0 if a == b else 1 if a else 2


def vote(t, a, b):
    def delay(v):
        return max(abs(t[j]-v[j]-t[1]+v[1]) for j in (0, 3, 4))

    ok = delay(a) <= 22, delay(b) <= 22
    base = choose(*ok)
    sides = [i for i in (5, 6) if t[i] and a[i] and b[i]]

    def test(reverse):
        def count(v):
            return sum(abs(v[11-i if reverse else i]-t[i]) <= 96 for i in sides)
        x, y = count(a), count(b)
        old = base or choose(x > 0, y > 0)
        both = base or choose(x == 2, y == 2)
        return old, old if both == old else 0, both

    old, confirm, both = test(False)
    rev, rev_confirm, _ = test(True) if len(sides) == 2 else (0, 0, 0)
    return dict(sides=len(sides), passes=sum(ok), base=base, old=old, confirm=confirm,
                both=both, reverse=rev, reverse_confirm=rev_confirm)


def cases():
    last = {}
    for r in read(HERE / "cases.csv"):
        k, a, b = (r[x+"_view"] for x in ("target", "one", "two"))
        t = times(r, "target")
        d = vote(t, times(r, "one"), times(r, "two"))
        dates = tuple(dict.fromkeys([DAY[k], DAY[a], DAY[b]]))
        v = k.startswith("V")
        if v:
            assert len(dates) == 3 and a[:4] == b[:4] == k[:4]
        else:
            assert len(dates) == 2 and k[:-1] == a[:-1] and b[0] == "V"
        key = (r["order"], k)
        disjoint = d["sides"] == 2 and t[0]-38400 > last.get(key, -1)
        if disjoint:
            last[key] = t[4]+38400
        d.update(panel="V" if v else "N", view=k, order=r["order"], dates=dates,
                 disjoint=disjoint, m=t[2], conflict=bool(r["excess_m"]) and float(r["excess_m"]) > 10,
                 third=bool(r["others"]), clear=bool(r["triple_m"]) and float(r["triple_m"]) <= 10)
        yield d


def show(label, group, norway=False, reverse=True):
    data = []
    for rule in RULES if reverse else RULES[:4]:
        c = Counter(d[rule] for d in group)
        data.append(f"{c[1]}/{c[2]}/{c[0]}" if norway else str(c[1]+c[2]))
    print(label, len(group), *data)


def subset(rows, panel, mode="first", sides=2):
    return [d for d in rows if d["panel"] == panel and d["order"] == mode and d["sides"] >= sides]


def summary(rows, panel):
    nor = panel == "N"
    print(panel, "all decisions" if not nor else "simultaneous/wrong/abstain", "n", *RULES)
    show("any-side", subset(rows, panel, sides=1), nor, False)
    first = subset(rows, panel)
    parts = {"first": first, "closest": subset(rows, panel, "closest"),
             "disjoint": [d for d in first if d["disjoint"]]}
    if nor:
        parts.update(conflict=[d for d in first if d["conflict"]],
                     third=[d for d in first if d["third"]],
                     clear=[d for d in first if d["clear"]])
    else:
        for dev in ("509", "679"):
            parts[dev] = [d for d in first if META[d["view"]]["device"] == dev]
        parts["calendar"] = [d for d in first if SHARED.isdisjoint(d["dates"])]
    for label, part in parts.items():
        show(label, part, nor)
        show("  rejected", [d for d in part if d["passes"] == 0], nor)
        if label == "first":
            show("  passed", [d for d in part if d["passes"] == 2], nor)
    return [d for d in first if d["passes"] == 0 and d["old"] and (not nor or d["old"] == 1)]


def weights():
    rng = np.random.default_rng(5142)
    boot, leave = {}, {}
    all_days = sorted(set(DAY.values()))
    for prefix, n in [("V509", 30), ("V679", 19), ("N", 20)]:
        days = sorted({v for k, v in DAY.items() if (not k.startswith("V") if prefix == "N"
                                                       else k.startswith(prefix))})
        assert len(days) == n
        index = rng.integers(n, size=(20000, n))
        for j, day in enumerate(days):
            boot[day] = (index == j).sum(1, dtype=np.int64)
            leave[day] = np.array([day != x for x in all_days], dtype=np.int64)
    return boot, leave


def fraction(data, w):
    counts = Counter((tuple(sorted(d["dates"])), bool(d["confirm"])) for d in data)
    n = np.zeros(len(next(iter(w.values()))), dtype=np.int64)
    kept = n.copy()
    for (dates, hit), size in counts.items():
        mass = np.prod([w[x] for x in dates], axis=0)*size
        n += mass
        if hit:
            kept += mass
    return np.divide(100*kept, n, out=np.full(len(n), np.nan), where=n > 0)


def bounds(label, boot, leave):
    good, valid = boot[np.isfinite(boot)], leave[np.isfinite(leave)]
    ci = np.percentile(good, [2.5, 97.5]) if len(good) else np.array([np.nan, np.nan])
    span = np.array([min(valid), max(valid)]) if len(valid) else np.array([np.nan, np.nan])
    print(label, "95%", ci.round(3), "delete", span.round(3), "empty draws/deletions",
          len(boot)-len(good), len(leave)-len(valid))
    return ci, span, bool(len(good) and len(valid) == len(leave))


def check(v, n):
    def info(label, data, minimum, days):
        target = {d["dates"][0] for d in data}
        rivals = {x for d in data for x in d["dates"][1:]}
        yes = sum(bool(d["confirm"]) for d in data)
        value = 100*yes/len(data) if data else np.nan
        print(label, yes, "of", len(data), round(value, 3), "% dates", len(target), len(rivals))
        return value, len(data) >= minimum and min(len(target), len(rivals)) >= days

    a, cv = info("V retained", v, 50, 8)
    b, cn = info("N retained", n, 20, 3)
    boot, leave = weights()
    vb, vl = fraction(v, boot), fraction(v, leave)
    nb, nl = fraction(n, boot), fraction(n, leave)
    ci, span, usable = bounds("V", vb, vl)
    bounds("N", nb, nl)
    diff, deltas, valid = bounds("N minus V", nb-vb, nl-vl)
    passed = usable and max(a, span[1], ci[1]) <= 20
    cost = valid and b >= 50 and b-a >= 20 and min(diff[0], deltas[0]) > 0
    print("V", "inconclusive" if not cv else "held" if passed else "failed")
    print("N", "inconclusive" if not cv or not cn else "held" if cost else "failed")


def by_date(rows):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("panel date both_sides double_reject old_left old_right confirm_left confirm_right".split())
    for p in ("V", "N"):
        data = subset(rows, p)
        for day in sorted({day for k, day in DAY.items() if (k[0] == "V") == (p == "V")}):
            group = [d for d in data if d["dates"][0] == day]
            r = [d for d in group if not d["passes"]]
            w.writerow([p, day, len(group), len(r)] +
                       [sum(d[rule] == i for d in r) for rule in ("old", "confirm") for i in (1, 2)])


def diagnostic(rows):
    # Descriptive checks made after scoring. No change to any test or sample.
    for panel in "VN":
        d = [r for r in subset(rows, panel) if not r["passes"]]
        selected = [r for r in d if r["old"]]
        print(panel, "old and reversed choices", sorted(Counter(
            (r["old"], r["reverse"]) for r in d).items()))
        print(panel, "new winners under two-sided only",
              sum(int(bool(r["both"]) and not r["old"]) for r in d))
        print(panel, "retained by target date",
              dict(sorted(Counter(r["dates"][0] for r in selected if r["confirm"]).items())))
        daily = [np.mean([bool(r["confirm"]) for r in selected if r["dates"][0] == day])
                 for day in sorted({r["dates"][0] for r in selected})]
        print(panel, "equal target date retention %", round(100*np.mean(daily), 3))
        if panel == "N":
            busiest = Counter(r["dates"][0] for r in selected).most_common(1)[0][0]
            show("without "+busiest, [r for r in d if r["dates"][0] != busiest], True)
            print("additional simultaneous choices with a third buoy and all pair bounds")
            table = {(x["target_view"], int(x["target_m"])): x for x in read(HERE / "cases.csv")
                     if x["order"] == "first"}
            grouped = Counter()
            for x in selected:
                if not x["clear"] or not x["confirm"]:
                    continue
                r = table[x["view"], x["m"]]
                key = tuple(sorted((r[p+"_view"], int(r[p+"_m"])) for p in ("target", "one")))
                grouped[key] += 1
                print(key, r["others"])
            print(len(grouped), "distinct unordered pairs of marks in", sum(grouped.values()), "rows")


if __name__ == "__main__":
    data = list(cases())
    if "--diagnostic" in sys.argv:
        diagnostic(data)
    elif "--days" in sys.argv:
        by_date(data)
    else:
        flow = read(HERE / "flow.csv")
        print(*flow[0])
        for p in "VN":
            group = [r for r in flow if (r["view"][0] == "V") == (p == "V")]
            print(p, *[sum(int(d[k]) for d in group) for k in list(flow[0])[1:]])
            assert len(subset(data, p)) == sum(int(r["both"]) for r in group)
        check(summary(data, "V"), summary(data, "N"))

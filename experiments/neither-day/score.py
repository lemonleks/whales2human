"""Recount the decisions from times in cases.csv. Requires only NumPy."""
from collections import Counter
import csv
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def rows(stem):
    path = HERE / (stem + ".csv")
    opener = open
    if stem == "cases":
        path = HERE / "cases.csv.gz"
        opener = gzip.open
    with opener(path, "rt", encoding="ascii") as f:
        return list(csv.DictReader(f))


DAYS = {r["view"]: r["date"] for r in rows("views")}


def times(row, prefix):
    return tuple(int(row[prefix+"_"+col] or 0) for col in "p a m b n before after".split())


def error(t, w):
    return max(abs((t[i]-t[1]) - (w[i]-w[1])) for i in (0, 3, 4))


def mask(*views):
    return tuple(i for i in (5, 6) if all(x[i] for x in views))


def choose(a, b):
    return 0 if a == b else 1 if a else 2


def vote(t, a, b, sides):
    # 1 or 2 for the selected witness, zero for abstention.
    x, y = error(t, a), error(t, b)
    base = choose(x <= 22, y <= 22)

    def extension(shift=0, require_both=False):
        def agrees(w):
            n = sum(abs(w[i]+shift-t[i]) <= 96 for i in sides)
            return n == 2 if require_both else n > 0
        return base or choose(agrees(a), agrees(b))

    combined = extension()
    return dict(base=base, combined=combined, early=extension(-1920), late=extension(1920),
                both=extension(require_both=True), smaller=choose(x < y, x > y),
                veto=0 if min(x, y) > 22 else combined, rejected=min(x, y) > 22,
                passed=max(x, y) <= 22)


def decisions(panel, order):
    end = {}
    for r in rows("cases"):
        k = r["target_view"]
        if not k.startswith(panel) or r["order"] != order:
            continue
        t, a, b, s = (times(r, prefix) for prefix in ("target", "one", "two", "sync"))
        sides = mask(t, a, b, s) if panel == "T" else mask(t, a, b)
        if not sides:
            continue
        dates = (DAYS[k], DAYS[r["one_view"]], DAYS[r["two_view"]])
        assert len(set(dates)) == 3
        keep = t[0]-38400 > end.get(k, -1)
        if keep:
            end[k] = t[4]+38400
        d = vote(t, a, b, sides)
        d.update(dates=dates, view=k, m=t[2], keep=keep, sides=len(sides))
        if panel == "T":
            d["paired"] = vote(t, s, a, sides)
        yield d


RULES = "base combined early late both smaller veto".split()


def counts(group):
    return [len(group)] + [sum(d[rule] != 0 for d in group) for rule in RULES]


def summary(panel, order, group):
    print(panel, order, "all", *counts(group))
    for label in ("rejected", "passed"):
        ties = [d for d in group if d[label]]
        print(" ", label, *counts(ties))
    thin = [d for d in group if d["keep"]]
    print("  disjoint", *counts(thin), "rejected", *counts([d for d in thin if d["rejected"]]))
    if order == "first":
        overlap = Counter((bool(d["combined"]), bool(d["both"])) for d in group if d["rejected"])
        print("  either only, both rules, stricter only", overlap[True, False],
              overlap[True, True], overlap[False, True])
    if panel == "T" and order == "first":
        for label, part in [("all", group), ("triple rejection",
                            [d for d in group if d["rejected"] and d["paired"]["rejected"]])]:
            for rule in RULES:
                cells = Counter((d["paired"][rule], bool(d[rule])) for d in part)
                print(label, rule, "S F1 abstain x neither-decided neither-abstained",
                      *[cells[i, j] for i in (1, 2, 0) for j in (True, False)])


def resample(days, rng):
    index = rng.integers(len(days), size=(20000, len(days)))
    return {day: (index == j).sum(1) for j, day in enumerate(days)}


def rates(totals):
    n, actual, early, late = totals.T
    return 100*np.column_stack([actual, actual-np.maximum(early, late)])/n[:, None]


def uncertainty(group):
    # Aggregate exact date triples first. Never sample individual marks.
    triples = {}
    for r in group:
        cell = triples.setdefault(r["dates"], np.zeros(4, dtype=np.int64))
        cell += [1] + [int(bool(r[k])) for k in ("combined", "early", "late")]
    if not triples:
        print("No double rejections. Inconclusive.")
        return
    t, a, b = map(set, zip(*triples))
    print("dates", len(t), len(a | b))
    estimate = rates(np.array([sum(triples.values())]))[0]
    leave = np.array([sum((v for k, v in triples.items() if day not in k), np.zeros(4))
                      for day in sorted({d for k, d in DAYS.items() if k[0] in 'EF'})])
    rng = np.random.default_rng(5099)
    draws = {}
    for panel in "EF":
        days = sorted({d for k, d in DAYS.items() if k.startswith(panel)})
        draws.update(resample(days, rng))
    boot = np.zeros((20000, 4), dtype=np.int64)
    for (i, j, k), v in triples.items():
        boot += (draws[i]*draws[j]*draws[k])[:, None]*v
    empty = (boot[:, 0] == 0).sum()
    deletion_ok = np.all(leave[:, 0] > 0)
    print("percent selected, excess over best shift", estimate.round(3))
    print("empty draws", empty, "empty deletions", sum(leave[:, 0] == 0))
    if deletion_ok:
        values = rates(leave)
        print("delete one range", values.min(0).round(3), values.max(0).round(3))
    if empty < len(boot):
        low, high = np.percentile(rates(boot[boot[:, 0] > 0]), [2.5, 97.5], axis=0)
        print("central 95%", low.round(3), high.round(3))
    covered = len(group) >= 100 and min(len(t), len(a | b)) >= 10
    passed = (estimate[0] >= 10 and estimate[1] >= 5 and deletion_ok and values[:, 1].min() > 0
              and empty < len(boot) and low[1] > 0)
    print("inconclusive" if not covered else "held" if passed else "failed")


def extra(group):
    # Exploratory checks after scoring. No new search or selection of rivals.
    primary = [d for d in group if d["rejected"]]
    for rule in ("combined", "both"):
        print(rule, "target dates with a false choice", len({d["dates"][0] for d in primary if d[rule]}))
    print("equal target date weight", round(100*np.mean([
        np.mean([bool(d["combined"]) for d in primary if d["dates"][0] == day])
        for day in sorted({d["dates"][0] for d in primary})]), 3))
    for arm in (group, list(decisions("T", "first"))):
        panels = [arm]
        if "paired" in arm[0]:
            panels.append([d["paired"] for d in arm])
        for part in panels:
            votes = Counter(d["combined"] if d["combined"] == d["both"] else 0 for d in part)
            print(arm[0]["view"][0], "agreement only, witness 1 / 2 / neither", votes[1], votes[2], votes[0])


def labelled(primary):
    source = HERE.parent / "whale-minutes/days.csv"
    digest = hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    assert digest == "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308"
    with source.open(encoding="utf8") as f:
        tags = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "sperm"}
    devices = ("BLE2018-384", "BLE2019-705", "BLE2019-705")
    subset = [d for d in primary if all((unit, day.replace("-", "")) in tags
                                       for unit, day in zip(devices, d["dates"]))]
    print("exploratory, all three dates tagged sperm", *counts(subset))


def by_day():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("panel date common base combined rejected added early late both agreement".split())
    for p in "ET":
        group = list(decisions(p, "first"))
        for day in sorted({d for k, d in DAYS.items() if k.startswith(p)}):
            part = [d for d in group if d["dates"][0] == day]
            ties = [d for d in part if d["rejected"]]
            writer.writerow([p, day, *counts(part)[:3], len(ties), *counts(ties)[2:6],
                             sum(bool(d["combined"]) and d["combined"] == d["both"] for d in ties)])


def main():
    flow = rows("flow")
    print(*flow[0])
    for panel in "ET":
        print(panel, *[sum(int(r[c] or 0) for r in flow if r["view"].startswith(panel))
                       for c in list(flow[0])[1:]])
    print("n", *RULES)
    for p in "ET":
        for order in ("first", "closest"):
            group = list(decisions(p, order))
            summary(p, order, group)
            if order == "first":
                assert len(group) == sum(int(r["common"]) for r in flow if r["view"].startswith(p))
    primary = [d for d in decisions("E", "first") if d["rejected"]]
    uncertainty(primary)
    extra(list(decisions("E", "first")))
    if "--labels" in sys.argv:
        labelled(primary)


if __name__ == "__main__":
    if "--days" in sys.argv:
        by_day()
    else:
        main()

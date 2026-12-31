"""Replay both comparisons and date resampling using the published tables."""
from collections import defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
METHODS = "transfer last median mean trend mirror early late reverse".split()


def read(name):
    with (HERE/name).open(encoding="ascii") as f:
        return list(csv.DictReader(f))


DAY = {r["view"]: r["date"] for r in read("views.csv")}
DATES = sorted(set(DAY.values()))


def panel():
    hits = defaultdict(dict)
    for r in read("hits.csv"):
        slot = hits[r["target"], r["t4"]]
        assert r["method"] not in slot
        slot[r["method"]] = r
    issued, abstain = [], []
    for r in read("proposals.csv"):
        searches = hits.pop((r["target"], r["t4"]))
        assert {k: r[k] for k in METHODS if r[k]} == {k: v["center"] for k, v in searches.items()}
        row = dict(key=(r["target"], r["t4"]), day=DAY[r["target"]], median=int(searches["median"]["hit"]))
        if not r["transfer"]:
            assert list(searches) == ["median"]
            abstain.append(row)
            continue
        q = searches["transfer"]
        dist = [abs(int(r[k])-int(r["transfer"])) for k in METHODS[1:6]]
        issued.append(dict(row, result=np.array([int(searches[k]["hit"]) for k in METHODS]),
                           missed=not any(int(searches[k]["near"]) for k in METHODS[:6]),
                           apart=dist[1] > 128, separate=min(dist) > 128,
                           below=int(q["below"]), impossible=float(q["excess_m"]) > 10))
    assert not hits and len(DATES) == 20
    return issued, abstain


def daily(rows):
    result = np.zeros((len(DATES), 1+len(METHODS)), dtype=int)
    for r in rows:
        i = DATES.index(r["day"])
        result[i, 0] += 1
        result[i, 1:] += r["result"]
    return result


def margin(a):
    return (a[:, 0]-a[:, 1:6].max(axis=1))*100


def compare(a):
    valid = a[a[:, 0] > 0]
    return margin(valid[:, 1:]/valid[:, :1])


def report(name, rows, weights, minimum, days):
    table = daily(rows)
    n, *hits = table.sum(axis=0)
    used = table[:, 0] > 0
    print(name, n, "dates", used.sum(), "hits", *hits)
    if not n:
        print("inconclusive")
        return
    rival = int(np.argmax(hits[1:6]))+1
    delta = hits[0]-hits[rival]
    diff = [r["result"][0]-r["result"][rival] for r in rows]
    print("vs", METHODS[rival], "gain", round(100*delta/n, 3), "wins/losses", diff.count(1), diff.count(-1))
    boot = compare(weights@table)
    leave = compare(table.sum(axis=0)-table)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    print("95%", round(lo, 3), round(hi, 3), "empty", len(weights)-len(boot))
    print("deletions", np.round([min(leave), max(leave)], 3), "empty", len(table)-len(leave))
    equal = (table[used, 1:]/table[used, :1]).mean(axis=0, keepdims=True)
    print("equal dates %", (100*equal[0]).round(2), "gain", round(margin(equal)[0], 3))
    print("below and hit", sum(r["below"]*r["result"][0] for r in rows),
          "over 10m and hit", sum(r["impossible"]*r["result"][0] for r in rows))
    for flag in ("apart", "separate"):
        a = daily([r for r in rows if r[flag]])
        print(flag, *a.sum(0))
    held = (100*delta >= 15*n and len(leave) == len(table) and min(leave) > 0
            and lo > 0 and hits[0] > max(hits[6:]))
    print("inconclusive" if n < minimum or used.sum() < days else "held" if held else "failed")


def main():
    issued, abstain = panel()
    missed = [r for r in issued if r["missed"]]
    if "--days" in sys.argv:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["date", "abstain", "median_abstain", "issued", *METHODS, "without",
                    *["without_"+k for k in METHODS]])
        for day, a, b in zip(DATES, daily(issued), daily(missed)):
            group = [r for r in abstain if r["day"] == day]
            w.writerow([day, len(group), sum(r["median"] for r in group), *a, *b])
        return
    n = len(DATES)
    samples = np.random.default_rng(5215).integers(n, size=(20000, n))
    weights = np.stack([(samples == j).sum(axis=1) for j in range(n)], axis=1)
    print("abstain", len(abstain), "median hits", sum(r["median"] for r in abstain))
    print("hits in order", *METHODS)
    report("all", issued, weights, 40, 6)
    report("without", missed, weights, 20, 4)


if __name__ == "__main__":
    main()

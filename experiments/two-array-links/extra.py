"""Descriptive only. See checks.md. Never changes the primary verdict."""
import runpy
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import median

run = runpy.run_path(str(Path(__file__).with_name("run.py")))


def windows(track):
    samples = sorted(track["channels"].get(track["site"]+"1", ()))
    rates = []
    for start in (5000, 35000):
        stamps = [t for t in samples if start <= t < start+20000]
        if len(stamps) < 5:
            return None
        rates.append(median([q-p for p, q in pairwise(stamps)]))
    return rates


def timing(records, trains):
    for row in records:
        i, j, q = (windows(trains[n]) for n in row["ids"])
        if i and j and q:
            results = [run["judge"](q[b], i[a], j[a])
                       for a, b in ((0, 0), (1, 1), (0, 1), (1, 0))]
            yield row, results


def summary(label, rows, trains):
    pairs = Counter()
    for row in rows:
        gap = row["gap"]
        rule = gap if row["local"] == "-" else row["local"]
        pairs[rule+gap] += 1
    print(label, len(rows), "combined/gap", dict(sorted(pairs.items())))
    compared = list(timing(rows, trains))
    print("windows", label, len(compared), "pulse gap EE LL EL LE",
          *(sum(row[k] == "W" for row, _ in compared) for k in ("local", "gap")),
          *(sum(order[i] == "W" for _, order in compared) for i in range(4)))


if __name__ == "__main__":
    trains, groups = run["load"]()
    rows, _, _ = run["collect"](trains, groups)
    run["describe"]("local-clear", [r for r in rows if r["local"] != "-"])
    run["describe"]("local-missing", [r for r in rows if r["local"] == "-"])
    summary("all", rows, trains)
    for night in sorted({r["night"] for r in rows}):
        summary(night, [r for r in rows if r["night"] == night], trains)
    left = {r["ids"][0] for r in rows if r["site"] == "A"}
    summary("one-way", [r for r in rows if r["site"] == "A" or r["ids"][2] not in left], trains)
    summary("confirm", [r for r in rows if r["confirm"]], trains)
    for row, order in timing(rows, trains):
        print("windows-case", *row["ids"], *order)

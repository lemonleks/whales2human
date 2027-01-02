"""Screen #3652 by group exposure records in the #3847 minute table."""
from collections import defaultdict
import csv
import gzip
import hashlib
from pathlib import Path
import sys

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E / "slow-depth-controls"), str(E / "tagged-course/norway")]
import audit
import check
import table

CSV = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
PANELS = ("original", "covered", "before", "minus60", "plus60", "pair",
          "local", "same", "after", "baseline", "baseline-flagged")


def minutes(path, depths):
    with gzip.open(path) as f:
        data = table.frame(f.read(235000000), table.AT,
                           ("Deploy", "datetime", "sfromtot", "Session",
                            "UPAS", "SON", "depth_first"))
    p = E / "tagged-course/norway/headings.csv.gz"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == CSV
    tags = set(" ".join(audit.GROUPS).split())
    result = defaultdict(list)
    names = defaultdict(set)
    base = flagged = 0
    with gzip.open(p, "rt", newline="") as f:
        for i, row in zip(range(len(data["Deploy"])), csv.DictReader(f), strict=True):
            name = str(data["Deploy"][i])
            t = round(float(data["datetime"][i])*1000)
            s = str(data["Session"][i])
            mark = (data["UPAS"][i] not in ("", "None") or data["SON"][i] > 0
                    or not (s in ("Baseline", "NSF", "NSS") or s.startswith("Post")))
            assert (name, s, bool(mark)) == (row["tag"], row["session"], row["sonar"] == "yes")
            assert int(np.datetime64(row["start_utc"], "ms").astype(int)) == t//100*100
            base += int(s == "Baseline")
            flagged += int(s == "Baseline" and mark)
            tag = name[5:]
            if tag in tags:
                names[tag].add(name)
                j = len(result[tag])
                times, z, origin = depths[tag]
                assert abs(times[j]-origin-1000*data["sfromtot"][i]) <= 1
                if np.isfinite(z[j]):
                    assert data["depth_first"][i] == z[j]
                result[tag].append((t, bool(mark), s == "Baseline"))
    print("checked rows, baseline, flagged baseline", i+1, base, flagged)
    assert set(result) == set(depths) and all(len(v) == 1 for v in names.values())
    for tag, rows in result.items():
        assert rows == sorted(rows) and len(rows) == len(depths[tag][0])
    return result


def window(rows, tags, pair, issue):
    lo, hi = issue-360000, issue+15000
    baseline = True
    for tag in pair:
        until = lo
        for t, _, base in rows[tag]:
            if t <= hi and t+60000 > lo:
                if t > until:
                    return None
                until = max(until, t+60000)
                baseline &= base
        if until <= hi:
            return None
    marked = any(m and t <= hi and t+60000 > lo for tag in tags for t, m, _ in rows[tag])
    return baseline, marked


def screens(data, rows, group, graph, classify=window, verbose=True):
    tags = group.split()

    def first(subset):
        return min((t for tag in subset for t, m, _ in rows[tag] if m), default=float("inf"))

    zero = first(tags)
    pools = {name: defaultdict(list) for name in PANELS}
    for key, candidates in graph.items():
        a, b, rank, j, y = key
        t = data[a][2][rank-1]
        runs = data[b][3]
        x = classify(rows, tags, (a, b), t)
        if verbose:
            print("case", a, rank, b, j, y, "seconds from first", (t-zero)/1000, x)
        for row in candidates:
            (_, k), z, *_ = row
            c = runs[k-1][0]+t-runs[j-1][0]
            w = classify(rows, tags, (a, b), c)
            pools["original"][key].append(row)
            if verbose and b == "199c" and j == 153:
                print("pivot control", k, z, (c-zero)/1000, w)
            if x is None or w is None:
                continue
            assert c < t
            settings = dict(covered=True, before=t+15000 < zero,
                            minus60=t+15000 < zero-60000, plus60=t+15000 < zero+60000,
                            pair=t+15000 < first((a, b)), local=not (x[1] or w[1]),
                            same=x[1] == w[1], after=c >= zero, baseline=x[0] and w[0])
            settings["baseline-flagged"] = settings["baseline"] and (x[1] or w[1])
            for name, ok in settings.items():
                if ok:
                    pools[name][key].append(row)
    return pools


def main(path):
    data, depths = audit.read(path)
    rows = minutes(path, depths)
    totals = {p: {} for p in PANELS}
    for g in audit.GROUPS:
        age = audit.graph(data, depths, g)
        graph = {k: v for k, v in dict(audit.panels(g, age))["both"].items() if v}
        print("group", g, "age, motion", len(age), len(graph))
        if not graph:
            continue
        pools = screens(data, rows, g, graph)
        for name, edges in pools.items():
            value = check.verify(edges)
            print(name, "cases, edges", len(edges), sum(map(len, edges.values())), "bounds", *value)
            totals[name][g] = value
    for name, groups in totals.items():
        print("pooled", name, *map(sum, zip(*groups.values())))
        if name == "before":
            for g in groups:
                print("omit", g, *map(sum, zip(*(v for k, v in groups.items() if k != g))))


if __name__ == "__main__":
    main(sys.argv[1])

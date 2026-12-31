"""Measure uncertainty in a single role's own-period residual on spent labels."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import sys

KEY = Path(__file__).parents[1] / "galapagos-ocean/extensions/dominica/deployments.csv"
A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
B = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
K = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"
END = dict(zip("sw061b sw078a sw085a sw090b sw106a sw106b sw114b sw119a sw119b".split(),
               (26800, 35570, 34230, 32455, 30625, 32145, 23360, 33440, 31590)))


def read(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def inventory(rows, dates):
    groups = defaultdict(list)
    exclusions = Counter()
    for i, row in enumerate(rows):
        tag = row["Tag"]
        assert D(row["Duration"]) > D(".01") and D(row["nClicks"]) >= 2
        if not row["Whale"].strip() or row["Focal"] not in ("0.0", "1.0"):
            exclusions["unlabelled"] += 1
        elif tag in END and D(row["TsTo"]) >= END[tag]:
            exclusions["release"] += 1
        else:
            groups[tag, row["REC"]].append((D(row["TsTo"]), i))
    counts = {tag: Counter() for tag in dates}
    slots = defaultdict(list)
    for (tag, rec), marks in groups.items():
        marks.sort()
        bad = {i for a, b in pairwise(marks) if b[0]-a[0] <= D(".01") for i in (a[1], b[1])}
        exclusions["tied"] += len(bad)
        runs = [[]]
        for t, i in marks:
            if runs[-1]:
                last, j = runs[-1][-1]
                if i in bad or not D(rows[j]["Duration"]) <= t-last <= 10:
                    runs.append([])
            if i not in bad:
                runs[-1].append((t, i))
        c = counts[tag]
        for run in runs:
            if len(run) < 4:
                continue
            ids = [i for t, i in run]
            labels = [rows[i]["Whale"].strip() for i in ids]
            bouts = [rows[i]["Bout"].strip() for i in ids]
            c["runs"] += 1
            c["targets"] += len(run)-3
            c["switches"] += sum(a != b for a,b in pairwise(labels[2:]))
            for j in range(len(run)-4):
                x,y = labels[j:j+2]
                if x == y or labels[j:j+5] != [x,y,x,y,x]:
                    continue
                if not bouts[j] or len(set(bouts[j:j+5])) != 1:
                    continue
                c["prefix"] += 1
                if j+5 == len(run) or bouts[j+5] != bouts[j]:
                    c["missing"] += 1
                elif labels[j+5] != y:
                    c["other"] += 1
                else:
                    c["complete"] += 1
                    slots[tag].append(tuple(ids[j+1:j+6:2]))
                break
    chosen = [max((tag for tag in dates if dates[tag] == day),
                  key=lambda tag: (counts[tag]["targets"],tag))
              for day in sorted(set(dates.values()))]
    total = sum((counts[t] for t in chosen), Counter())
    names = "runs targets switches prefix complete missing other".split()
    assert [total[k] for k in names] == [234, 848, 356, 35, 17, 11, 7]
    print("S19A inventory exclusions", sorted(exclusions.items()))
    print("selected", *[f"{k}={total[k]}" for k in names])
    return {t: slots[t] for t in chosen}


def keys(rows):
    by_key = defaultdict(dict)
    for i, r in enumerate(rows):
        n = D(r["nClicks"])
        if n < 5 or n != int(n):
            continue
        try:
            v = tuple(D(r[f"ICI{k}"]) for k in range(1, int(n)))
        except (KeyError, ArithmeticError):
            continue
        if all(x.is_finite() and x >= D(".015") for x in v):
            by_key[r["REC"][:6], n][i] = v
    return by_key


def link(a, b):
    left, right = keys(a), keys(b)
    forward, backward = defaultdict(list), defaultdict(list)
    for key, group in left.items():
        for i, v in group.items():
            for j, u in right.get(key, {}).items():
                if all(abs(x-y) <= D(".00101") for x,y in zip(v,u)):
                    forward[i].append(j)
                    backward[j].append(i)
    links = {i: js[0] for i, js in forward.items()
             if len(js) == 1 and len(backward[js[0]]) == 1}
    print("export rows excluded no_candidate ambiguous linked")
    for title, table, groups, hits in (("S19A",a,left,forward), ("S01",b,right,backward)):
        valid = sum(map(len, groups.values()))
        print(title, len(table), len(table)-valid, valid-len(hits), len(hits)-len(links), len(links))
    return links


def report(a, b, dates, slots, links):
    times = [D(r["TsTo"]) for r in a]
    ref = {i: D(b[j]["TsTo"]) for i,j in links.items()}
    corrected = {i: t - (D("7446.3355") if a[i]["Tag"] == "sw133a" else 0)
                 for i,t in ref.items()}
    print("date tag linked raw_equal corrected_equal within_0.1ms rotation_n equal_n shifted_equal")
    tallies = []
    for tag in sorted(dates, key=lambda t: (dates[t],t)):
        ids = sorted((i for i in links if a[i]["Tag"] == tag), key=lambda i:(times[i], i))
        use = ids if len(ids) >= 2 else []
        raw = sum(times[i] == ref[i] for i in ids)
        same = sum(times[i] == corrected[i] for i in ids)
        close = sum(abs(times[i]-corrected[i]) <= D(".0001") for i in ids)
        shifted = sum(times[i] == corrected[j] for i,j in zip(use,use[1:]+use[:1]))
        tallies.append((len(ids),raw,same,close,len(use),same if use else 0,shifted))
        print(dates[tag],tag,*tallies[-1])
    print("total", *map(sum,zip(*tallies)))
    print("date tag n zero unresolved_1ms unresolved_0.1ms grid_1ms grid_0.1ms linked equal min_abs_ms break_even_ms")

    def summarize(label, sequences):
        err = []
        complete = equal = 0
        grids = [0,0]
        for i,j,k in sequences:
            y = times[k]-2*times[j]+times[i]
            err.append(abs(y)*1000)
            for s, h in enumerate((D(".001"),D(".0001"))):
                grids[s] += all(times[u] % h == 0 for u in (i,j,k))
            if all(u in links for u in (i,j,k)):
                complete += 1
                equal += y == corrected[k]-2*corrected[j]+corrected[i]
        print(label,len(err),err.count(0),sum(v<=2 for v in err),sum(v<=D(".2") for v in err),
              *grids,complete,equal,min(err) if err else "-",min(err)/4 if err else "-")

    for tag, seq in slots.items():
        summarize(dates[tag]+" "+tag,seq)
    for label, drop in (("all",set()),("without_March_2",{"sw061b"}),
                        ("without_clock_gaps",{"sw078c","sw091a"})):
        summarize(label,[x for t in slots if t not in drop for x in slots[t]])


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Pass S19A.csv then S01.csv with assertions enabled")
    dates = {r["tag"]: r["date"] for r in read(KEY, K)}
    a, b = read(Path(sys.argv[1]), A), read(Path(sys.argv[2]), B)
    assert (len(a),len(b),len(dates)) == (3933,3840,23)
    assert all(r["Tag"] == r["REC"][:6] for r in a)
    report(a,b,dates,inventory(a,dates),link(a,b))

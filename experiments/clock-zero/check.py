"""Recount via adjacency edges, exact fractions and a sorted gap index."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import sys

ROOT = Path(__file__).parent
KEY = ROOT.parent / "galapagos-ocean/extensions/dominica/deployments.csv"


def load(p, pin):
    assert sha256(p.read_bytes()).hexdigest() == pin
    with p.open(encoding="utf-8-sig", newline="") as fp:
        return list(DictReader(fp))


def triples(source, dates):
    ends = {"061b": 26800, "078a": 35570, "085a": 34230, "090b": 32455,
            "106a": 30625, "106b": 32145, "114b": 23360, "119a": 33440, "119b": 31590}
    stamps = []
    skipped = Counter()
    for i, r in enumerate(source):
        t = r["Tag"]
        x = F(r["TsTo"])
        if not r["Whale"].strip() or r["Focal"] not in {"0.0", "1.0"}:
            skipped["role"] += 1
        elif t[2:] in ends and x >= ends[t[2:]]:
            skipped["late"] += 1
        else:
            stamps.append((t, r["REC"], x, i, F(r["Duration"]),
                           r["Whale"].strip(), r["Bout"].strip()))
    count = {k: [0]*7 for k in dates}
    found = defaultdict(list)
    for (tag, rec), marks in groupby(sorted(stamps), key=lambda x:x[:2]):
        s = list(marks)
        n = len(s)
        ok = [all(abs(m[2]-s[j][2]) > F(1,100) for j in (i-1,i+1) if 0 <= j < n)
              for i,m in enumerate(s)]
        skipped["close"] += n - sum(ok)
        link = [False] + [ok[j] and ok[j-1] and s[j-1][4] <= s[j][2]-s[j-1][2] <= 10
                          for j in range(1,n)]
        for j in range(3,n):
            if not all(link[j-2:j+1]):
                continue
            c = count[tag]
            c[1] += 1
            c[2] += s[j][5] != s[j-1][5]
            if not link[j-3]:
                c[0] += 1
                taken = False
                continue
            if taken:
                continue
            labels = [r[5] for r in s[j-4:j+1]]
            bouts = {r[6] for r in s[j-4:j+1]}
            if len(bouts) != 1 or "" in bouts or len(set(labels)) != 2 or labels[:3] != labels[2:]:
                continue
            taken = True
            c[3] += 1
            if j+1 == n or not link[j+1] or s[j+1][6] not in bouts:
                c[5] += 1
            elif s[j+1][5] != labels[1]:
                c[6] += 1
            else:
                c[4] += 1
                found[tag].append([s[pos][3] for pos in (j-3,j-1,j+1)])
    assert skipped == {"role":157, "late":59, "close":36}
    picked = {}
    for t, day in dates.items():
        picked[day] = max(picked.get(day,(-1,"")), (count[t][1],t))
    tags = [t for _,t in picked.values()]
    assert list(map(sum,zip(*(count[t] for t in tags)))) == [234,848,356,35,17,11,7]
    return {t:found[t] for t in tags}


def indexed(rows):
    for i,row in enumerate(rows):
        n = F(row["nClicks"])
        if n < 5 or n.denominator != 1:
            continue
        try:
            gaps = tuple(1000000 * F(row["ICI"+str(j)]) for j in range(1,int(n)))
        except (KeyError, ValueError):
            continue
        if min(gaps) >= 15000:
            yield row["REC"][:6], gaps, i


def joins(a,b):
    left = list(indexed(a))
    right = list(indexed(b))
    lookup = defaultdict(list)
    for tag,v,i in left:
        lookup[tag,len(v)].append((v[0], i, v))
    for group in lookup.values():
        group.sort()
    candidates = []
    for tag,v,j in right:
        group = lookup[tag,len(v)]
        lo = bisect_left(group, (v[0]-1010,))
        hi = bisect_right(group, (v[0]+1010,len(a)))
        for _,i,u in group[lo:hi]:
            if max(map(abs,(x-y for x,y in zip(u,v)))) <= 1010:
                candidates.append((i,j))
    cx = Counter(i for i,j in candidates)
    cy = Counter(j for i,j in candidates)
    result = {i:j for i,j in candidates if cx[i] == cy[j] == 1}
    for rows,valid,hits in ((a,left,cx),(b,right,cy)):
        print(len(rows), "excluded", len(rows)-len(valid), "unmatched",
              len(valid)-len(hits), "ambiguous", len(hits)-len(result))
    return result


def compare(a,b,dates,slots,pairs):
    # Independently calculated date and tag counts checked against the primary table.
    table = (ROOT / "audit.txt").read_text().splitlines()
    dates_out = {r[1]:r for line in table if line.startswith("201") and
                 len(r:=line.split()) == 9}
    slots_out = {r[1]:r for line in table if line.startswith("201") and
                 len(r:=line.split()) == 12}
    assert set(dates_out) == set(dates) and set(slots_out) == set(slots)
    seconds = [F(r["TsTo"]) for r in a]
    original = {i:F(b[j]["TsTo"]) for i,j in pairs.items()}
    revised = {i:t-(F(74463355,10000) if b[pairs[i]]["REC"].startswith("sw133a") else 0)
               for i,t in original.items()}
    for tag,date in dates.items():
        ix = sorted((i for i in pairs if a[i]["Tag"] == tag), key=lambda i:(seconds[i],i))
        same = sum(seconds[i]==revised[i] for i in ix)
        shift = sum(seconds[ix[j-1]]==revised[i] for j,i in enumerate(ix)) if len(ix)>1 else 0
        totals = [len(ix),sum(seconds[i]==original[i] for i in ix),same,
                  sum(10000*abs(seconds[i]-revised[i])<=1 for i in ix),
                  len(ix) if len(ix)>1 else 0, same if len(ix)>1 else 0, shift]
        assert dates_out[tag] == [date,tag,*map(str,totals)]
    print("Linkage and rotation tallies matched for",len(dates),"tags and",len(pairs),"pairs")

    def interval(t):
        return (t[2]-t[1]) - (t[1]-t[0])

    for tag, seq in slots.items():
        errors = []
        grids = [0,0]
        uncertain = [0,0]
        shared = equal = 0
        for indices in seq:
            t = [1000*seconds[i] for i in indices]
            value = interval(t)
            errors.append(abs(value))
            for j,h in enumerate((F(1),F(1,10))):
                grids[j] += all((x/h).denominator == 1 for x in t)
                corners = [interval([x+e for x,e in zip(t,changes)])
                           for changes in product((-h/2,h/2),repeat=3)]
                uncertain[j] += min(corners) <= 0 <= max(corners)
            if set(indices) <= pairs.keys():
                shared += 1
                equal += interval([1000*revised[i] for i in indices]) == value
        line = slots_out[tag]
        assert line[0] == dates[tag]
        assert list(map(int,line[2:10])) == [len(seq),errors.count(0),*uncertain,*grids,shared,equal]
        if errors:
            assert F(line[10]) == min(errors) == 4*F(line[11])
    print("Timing, grid and error-corner checks matched for",len(slots),"dates and",
          sum(map(len,slots.values())),"triples")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Pass S19A.csv then S01.csv with assertions enabled")
    a = load(Path(sys.argv[1]), "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    b = load(Path(sys.argv[2]), "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    key = load(KEY, "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    dates = {row["tag"]:row["date"] for row in key}
    compare(a,b,dates,triples(a,dates),joins(a,b))

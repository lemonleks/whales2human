"""Second reconstruction using directed edges, connected components and integer sums."""
import csv
import hashlib
import math
import random
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "own-clicks"
plans = (HERE / "plan.md").read_text() + (HERE / "reader-plan.md").read_text()


def load(name):
    content = (SRC / name).read_bytes()
    assert hashlib.sha256(content).hexdigest()+"  "+name in plans.splitlines()
    return list(csv.DictReader(content.decode().splitlines()))


def units(text):
    # Twentieths of a millisecond keep the half-unit median exact.
    return [int(20*Decimal(x)) for x in text.split()]


def view(g):
    if len(g) < 8 or any(x < 300 for x in g[:8]) or any(x > 4600 for x in g[:2]):
        return None
    j = 0 if all(x < 2000 for x in g[:2]) else g.index(max(g[:2]))+1
    pace = sum(sorted(g[j:j+6])[2:4]) // 2
    if not 600 <= pace <= 1200:
        return None
    first = next((k for k, x in enumerate(g, 2) if k >= 9 and x >= 2000), None)
    return g, pace, first


def assign(records, cells, times, mode, report=True):
    # Generate every edge independently, even ones later blocked by a prior match.
    edges = []
    for ids in cells.values():
        for i in ids:
            a, pa, k = records[i]
            if k is None or k < 12:
                continue
            for j in ids:
                b, pb, f = records[j]
                if len(b)+1 < k or (f is not None and f <= k):
                    continue
                if times and abs(times[i]-times[j]) < 2:
                    continue
                dp = abs(pa-pb)
                dt = abs(sum(a[:k-2])-sum(b[:k-2]))
                if dp > 200 or dt > 2000:
                    continue
                cost = dt+4*dp
                if mode != "basic":
                    last = abs(a[k-3]-b[k-3])
                    med = abs(sorted(a[k-6:k-3])[1]-sorted(b[k-6:k-3])[1])
                    if last > 200 or med > 200:
                        continue
                    cost += 4*(last+med)
                sign = -1 if mode == "reverse" else 1
                edges.append((k, cost, sign*i, sign*j))
    taken = {}
    for k, _, i, j in sorted(edges):
        i, j = abs(i), abs(j)
        if i not in taken and j not in taken:
            taken[i], taken[j] = (k, i, j), None
    picks = sorted(v for v in taken.values() if v)
    key = "".join("%d,%d,%d\n" % point for point in picks).encode()
    if report:
        print("pairs", len(picks), hashlib.sha256(key).hexdigest())
    return picks


def components(rows):
    # Walk the date-to-encounter graph including rows that will have no match.
    tags, members, label = {}, defaultdict(set), {}
    for i, r in rows.items():
        tags[i] = (r["utc"].split()[0], r["encounter"])
        for t in tags[i]:
            members[t].add(i)
    for i in sorted(rows):
        if i in label:
            continue
        todo = {i}
        while todo:
            u = todo.pop()
            if u not in label:
                label[u] = i
                for t in tags[u]:
                    todo.update(members.pop(t, set()))
    return label


def audit(picks, records, cluster, bootstrap):
    by = defaultdict(list)
    for k, i, j in picks:
        assert cluster[i] == cluster[j]
        by[cluster[i]].append(tuple(len(records[t][0])-k+1 for t in (i, j)))
    blocks = [by[b] for b in sorted(by)]
    n = len(blocks)
    scale = math.lcm(*(len(b) for b in blocks))
    if bootstrap:
        rng = random.Random(3250)
        draws = [[rng.randint(0, n-1) for _ in range(n)] for _ in range(10000)]
    for choices in ((1, 2), (0,), (0, 1, 2)):
        margins = [0]*4
        totals = []
        for b in blocks:
            diff = 0
            for x, y in b:
                a, c = x in choices, y in choices
                for l, bit in enumerate((a, c, a and not c, c and not a)):
                    margins[l] += bit
                diff += a-c
            totals.append(diff*(scale//len(b)))
        print(choices, *margins, "%.10f" % (sum(totals)/(scale*n)), end="")
        if bootstrap:
            samples = sorted(sum(totals[h] for h in row) for row in draws)
            print(" %.10f %.10f" % tuple(samples[l]/(scale*n) for l in (249, 9749)))
        else:
            print()


def identify(picks, labels, first, second, strict):
    # Use intervals around the two cumulative clocks, anchored at click nine.
    results = defaultdict(list)
    counts = [[0]*4, [0]*4]
    for k, i, j in picks:
        pair = []
        for side, idx in enumerate((i, j)):
            target = sum(first[idx][0][8:k-1])
            low, high = target-(k-9), target+(k-9)
            gaps = second[idx][8:]
            candidates = []
            for t, centre in enumerate(accumulate(gaps), 1):
                left, right = centre-t, centre+t
                if left <= high+32 and right >= low-32:
                    candidates.append((len(gaps)-t, right <= low+32 and left >= high-32))
            state = 3
            if len(candidates) == 1 and (candidates[0][1] or not strict):
                rem = candidates[0][0]
                state = 0 if not rem else 1 if rem <= 2 else 2
            counts[side][state] += 1
            pair.append(state)
        results[labels[i]].append(pair)
    limits = []
    for valid in ({1}, {0, 1}):
        for best in (False, True):
            signed = []
            for group in results.values():
                a = sum(x in valid or (x == 3 and best) for x, _ in group)
                b = sum(y in valid or (y == 3 and not best) for _, y in group)
                signed.append((a-b)/len(group))
            limits.append(math.fsum(signed)/len(signed))
    print("reader two", "definite" if strict else "possible", *counts)
    print("limits", *("%.10f" % x for x in limits))


def recount(sea, picks, rec, cells, times, labels):
    if sea == "gulf":
        allowed = {i for i in rec if all(t >= 300 for t in rec[i][0])}
        trimmed = {c: [i for i in ids if i in allowed] for c, ids in cells.items()}
        alt = assign(rec, trimmed, times, "full", report=False)
        print("all-gap floor (inadmissible)", len(allowed), "same full pairs", alt == picks)
    left = right = 0
    kept, sizes = [], defaultdict(int)
    for k, i, j in picks:
        x, y = (len(rec[t][0][k-1:]) for t in (i, j))
        left += x > 0
        right += y > 0
        if x and y:
            kept.append((k, i, j))
            sizes[labels[i]] += 1
    print("continuing sides", left, right)
    print("both continue", len(kept), "groups", len(sizes))
    audit(kept, rec, labels, True)
    remove = max(sorted(sizes), key=sizes.get)
    wins = [0, 0]
    hits = [0, 0]
    for k, i, j in kept:
        if labels[i] != remove:
            x, y = (len(rec[t][0]) <= k+1 for t in (i, j))
            hits[0] += x
            hits[1] += y
            wins[0] += x and not y
            wins[1] += y and not x
    print("remove", sizes[remove], "remaining hits and discordances", *hits, *wins)


def run():
    data = load("calls-1.csv")+load("calls-2.csv")
    others = load("others-1.csv")+load("others-2.csv")
    lookup = {(r["file"], r["start"]): units(r["second_gaps_ms"]) for r in others}
    assert len(lookup) == len(data) == len(others)
    for sea in ("gulf", "pacific"):
        rows = {i: r for i, r in enumerate(data, 1) if r["sea"] == sea}
        labels = components(rows)
        rec, times, second, cells = {}, {}, {}, defaultdict(list)
        for i, r in rows.items():
            value = view(units(r["gaps_ms"]))
            if not value:
                continue
            rec[i] = value
            second[i] = lookup[r["file"], r["start"]]
            assert second[i][:8] == value[0][:8]
            day, hms = r["utc"].split()
            times[i] = sum(x*int(y) for x, y in zip([3600, 60, 1], hms.split(":")))
            cells[(day, r["encounter"], r["deployment"])].append(i)
        for mode in ("full", "basic", "reverse"):
            print(sea, mode)
            pairs = assign(rec, cells, times, mode)
            audit(pairs, rec, labels, mode != "reverse")
            if mode == "full":
                for strict in (True, False):
                    identify(pairs, labels, rec, second, strict)
                recount(sea, pairs, rec, cells, times, labels)
        lot = load("made-"+sea+".csv")
        for field in ("gaps_true_ms", "gaps_ms"):
            rec = {}
            for i, row in enumerate(lot, 1):
                if row["order"] != "lot":
                    continue
                if field == "gaps_ms" and (row["found"] != "1" or Decimal(row["level"]) < 22):
                    continue
                v = view(units(row[field]))
                if v:
                    rec[i] = v
            print(sea, field)
            pairs = assign(rec, {0: list(rec)}, {}, "full")
            audit(pairs, rec, {i: 0 for i in rec}, False)


if __name__ == "__main__":
    run()

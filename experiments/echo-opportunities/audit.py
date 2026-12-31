"""Equal-fit lottery for T-5218. Offline, Python 3.11+ standard library."""
import csv
import hashlib
import io
import random
import sys
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal as Dec
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean, pvariance

GRID = [*range(-2880, -899, 180), *range(900, 3241, 180)]
PLAN = "b3f5abcd2f15bbd03b4c0c7269e144ba428519db626aeb3a7cf02d69c45b1652"
PARENT = "ba94d404755263cfad769e02a0053d0be268ef8929c17c7e055b982c3f2f23f0"


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path, digest):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, f"Version mismatch: {path}")
    return raw.decode("utf-8")


def tables():
    for plan, digest, root in [
        ("experiments/dual-echo-dive/plan.md", PARENT, Path(".")),
        ("experiments/echo-opportunities/plan.md", PLAN, Path("experiments/group-turns/known"))
    ]:
        for line in read(Path(plan), digest).splitlines():
            if line.endswith(".csv") and len(line.split()[0]) == 64:
                sha, name = line.split()
                path = root / name
                yield (path.parent.name, path.stem), list(csv.DictReader(io.StringIO(read(path, sha))))


def components(days):
    """Connected sets, including transitive links across midnight."""
    parts = []
    for key in sorted(days):
        joined = {key}
        for part in parts.copy():
            if any(days[key] & days[other] for other in part):
                joined.update(part)
                parts.remove(part)
        parts.append(joined)
    return sorted(parts, key=min)


def inputs():
    data = dict(tables())
    require(len(data) == 9, "Expected nine checked input tables")
    height = {r["deployment"]: int(r["depth_m"]) - 10 for r in data["gulf-fast-start", "deployments"]}
    height["dep01_s6"] = 675
    recorder = {r["deployment"]: r["instrument"] for r in data["deep-gulf", "positions"]}
    days, labels, rows = {}, {}, {}
    for panel, size in (("new", 73), ("known", 87)):
        cases = data[panel, "encounters"]
        require(len(cases) == size, "Wrong panel")
        for case in cases:
            key = panel, int(case["encounter"])
            dep = case["deployment"]
            require(key not in days and not case["holes"].strip() and recorder[dep], "Coverage")
            labels[key] = (dep, recorder[dep], dep.split("_")[1])
            rows[key] = []
            days[key] = {date(1970, 1, 1) + timedelta(days=(F(case["clock"]) + t) // 86400)
                         for t in (-4080, 4320)}
            require("s9" not in dep or max(days[key]) < date(2020, 4, 2), "S9 fault")
        grid = Counter((int(r["encounter"]), int(r["moment"]), r["whole"])
                       for r in data[panel, "moments"])
        require(grid == Counter((i, m, "1") for p, i in rows if p == panel for m in GRID+[0]),
                "Missing, incomplete or duplicated windows")
        for r in data[panel, "pieces"]:
            key = panel, int(r["encounter"])
            t, d, w = int(r["at"]), Dec(r["ms"]), Dec(r["way"])
            h = height[labels[key][0]]
            low, high = d - 30*w, d + 30*w
            keep = (w >= Dec(".3") and low > 3 and (high+3)*1450 < 2000*h
                    and high-3 > low+3 and 2*h*((high-3)/(low+3)).ln()*1448 > 120*1450)
            rows[key].append((t, d, w, keep))
    excluded = {i for part in components(days) if any(p == "new" for p, i in part)
                for p, i in part if p == "known"}
    require(len(excluded) == 18, "Date crosswalk")
    return rows, days, labels, excluded


def history(rows, m):
    slopes = [w for t, d, w, keep in rows if m-900 < t+30 <= m]
    net = sum((v >= Dec("0.3")) - (v <= Dec("-0.3")) for v in slopes)
    return F(net, len(slopes)+3), F(sum(m-360 < t+30 <= m for t, *_ in rows))


def nearest(features, key, scales):
    def distance(m):
        return sum((a-b)**2 / v for a, b, v in zip(features[key, 0], features[key, m], scales) if v)
    return sorted(GRID, key=lambda m: (distance(m), m))[:3]


def graphs(rows, m, prior):
    start = m - 1080 if prior else m + 360
    end = start + 720
    fits = sorted((t, d, w) for t, d, w, keep in rows if keep and start < t <= end)
    overlaps, incompatible = [], []
    for i, j in combinations(range(len(fits)), 2):
        a, d, u = fits[i]
        b, e, v = fits[j]
        l, r = max(start, b-30), min(end, a+30)
        if r-l >= 30:
            overlaps.append((i, j))
            gaps = [d + u*(x-a) - (e + v*(x-b)) for x in (l, r)]
            if min(gaps) > 28 or max(gaps) < -28:
                incompatible.append((i, j))
    return len(fits), overlaps, incompatible


def chance(n, edges, k):
    """Exact probability that a uniform k-subset of n vertices contains an edge."""
    if k < 2 or not edges:
        return F(0)
    if k == n:
        return F(1)
    adj = [0] * n
    for a, b in edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a

    @cache
    def free(mask, size):
        # Partition independent sets by exclusion or inclusion of the first vertex.
        if mask.bit_count() < size:
            return 0
        if size < 2:
            return comb(mask.bit_count(), size)
        vertex = mask & -mask
        rest = mask ^ vertex
        return free(rest, size) + free(rest & ~adj[vertex.bit_length()-1], size-1)

    answer = 1 - F(free((1 << n)-1, k), comb(n, k))
    free.cache_clear()
    return answer


def self_test():
    checked = 0
    for n in range(6):
        universe = list(combinations(range(n), 2))
        for mask in range(1 << len(universe)):
            edges = [pair for j, pair in enumerate(universe) if mask & (1 << j)]
            for k in range(n+1):
                hits = sum(any(i in s and j in s for i, j in edges)
                           for s in combinations(range(n), k))
                require(chance(n, edges, k) == F(hits, comb(n, k)), "Graph enumeration")
            checked += 1
    return checked


def lottery(graph, k, m):
    n, times, edges = graph
    return (F(bool(edges)), chance(n, edges, k), chance(n, times, k),
            F(len(edges), comb(n, 2)) if k >= 2 else F(0),
            1-F(comb(len(times)-len(edges), m), comb(len(times), m)))


def compare(left, right):
    k = min(left[0], right[0])
    m = min(len(left[1]), len(right[1]))
    a, b = lottery(left, k, m), lottery(right, k, m)
    raw, residual = a[0]-b[0], a[1]-b[1]
    short = raw if k < 2 else 0
    unsupported = timing = conditional = 0
    if not m:
        unsupported = residual
    else:
        u, v = a[1]/a[2], b[1]/b[2]
        timing = (a[2]-b[2])*(u+v)/2
        conditional = (u-v)*(a[2]+b[2])/2
    require(unsupported + timing + conditional == residual, "Decomposition")
    return a, b, (short, raw-short-residual, residual, unsupported, timing, conditional)


def interval(groups, d):
    randomizer = random.Random(43864404)
    n = len(groups)
    parts = [(sum(float(d[i]) for i in sorted(g)), len(g)) for g in groups]
    samples = []
    for _ in range(20000):
        draws = [parts[randomizer.randrange(n)] for _ in groups]
        sums, sizes = zip(*draws)
        samples.append(sum(sums) / sum(sizes))
    samples.sort()

    def quantile(p):
        i, frac = divmod(19999*p, 1)
        return samples[int(i)]*(1-frac) + samples[int(i)+1]*frac
    return quantile(.025), quantile(.975)


def points(*xs):
    return " ".join(f"{100*float(x):+.8f}" for x in xs)


def report(panel, ids, days, labels, rows, features, scales, export):
    groups = components({i:days[panel, i] for i in ids})
    group = {i:min(g) for g in groups for i in g}
    support, overlap = [], []
    stats, split, scores, votes = [], [], {}, []
    kept, edges, positives = [0, 0], [0, 0], [0, 0]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    for i in ids:
        key = panel, i
        matches = nearest(features, key, scales)
        calls = [graphs(rows[key], 0, p) for p in (False, True)]
        differences = []
        for m in matches:
            for prior, left in enumerate(calls):
                right = graphs(rows[key], m, prior)
                a, b, parts = compare(left, right)
                if export:
                    sizes = [v for n, t, e in [left, right] for v in (n, len(t), len(e))]
                    writer.writerow([panel, "prior" if prior else "after", i, m, *sizes, *a, *b])
                if prior:
                    stats[-1]["before"] = a[1]-b[1]
                    continue
                for c, (n, times, pair) in enumerate((left, right)):
                    if c or m == matches[0]:
                        kept[c] += n
                        edges[c] += len(pair)
                        positives[c] += int(bool(pair))
                if min(left[0], right[0]) >= 2:
                    support.append(i)
                if left[1] and right[1]:
                    overlap.append(i)
                stats.append(dict(a=a, b=b, m=m, i=i, ok=min(left[0],right[0])>=2,
                                  both=bool(left[1] and right[1])))
                split.append(parts)
                differences.append(a[1]-b[1])
        scores[i] = mean(differences)
        votes.append((i, group[i], labels[key][0], *matches, points(*differences, scores[i])))
    if panel == "new":
        require((kept, edges, positives, len(groups)) ==
                ([571,921], [260,213], [25,37], 59), "Parent replay failed")
    if export:
        return
    print("\n", panel, "encounters", len(ids), "groups", len(groups), "slots", len(stats))
    s9 = [i for i in ids if "s9" in labels[panel, i][0]]
    print("S9 encounters, last end", len(s9), max(max(days[panel, i]) for i in s9))
    print("fits", kept, "edges", edges, "positive windows", positives)
    print("common fits, slots and encounters", len(support), len(set(support)))
    print("common overlaps, slots and encounters", len(overlap), len(set(overlap)))
    print("call, control, difference, supported difference (percent or points)")
    for j, name in enumerate(["raw", "equal fits", "time", "two fits", "equal overlaps"]):
        a, b = [mean(r[v][j] for r in stats) for v in ["a", "b"]]
        ok = "both" if j == 4 else "ok"
        conditional = mean(r["a"][j]-r["b"][j] for r in stats if r[ok])
        print(name, points(a, b, a-b, conditional))
    print("short, count, D, no overlap, timing, conditional", points(*map(mean, zip(*split))))
    far = [r for r in stats if abs(r["m"]) >= 1260]
    print("prior", points(mean(r["before"] for r in stats)))
    print("distant slots, encounters, D", len(far), len({r["i"] for r in far}),
          points(mean(r["a"][1]-r["b"][1] for r in far)))
    d = mean(scores.values())
    low, high = interval(groups, scores)
    print("D and group interval", points(d, low, high))
    print("positive, tied, negative", *(sum((v>0)-(v<0) == s for v in scores.values())
                                     for s in (1, 0, -1)))
    omissions = []
    for j, name in enumerate(["date", "deployment", "recorder", "site"]):
        which = {i:(group[i], *labels[panel,i])[j] for i in ids}
        rest = {v:mean(scores[i] for i in ids if which[i] != v)
                for v in sorted(set(which.values())) if len(set(which.values())) > 1}
        if rest:
            print("omit", name, len(rest), points(min(rest.values()), max(rest.values())),
                  "min at", min(rest,key=rest.get))
            omissions.append(min(rest.values()))
    verdict = "INCONCLUSIVE"
    if any(r["a"][1] != r["b"][1] for r in stats) and len(omissions) == 4:
        if d <= 0:
            verdict = "FAIL"
        elif min([low, *omissions]) > 0:
            verdict = "PASS"
    print("panel", verdict)
    print("ID group deployment controls(3) differences(3) mean in points")
    for row in votes:
        print(*row)


def main(export):
    rows, days, labels, excluded = inputs()
    features = {(key, m): history(r, m) for key, r in rows.items() for m in GRID+[0]}
    scales = [pvariance(features[key,m][j] for key in rows if key[0]=="new" for m in GRID)
              for j in (0, 1)]
    if export:
        print("panel,window,id,moment,n1,m1,e1,n2,m2,e2,R1,Q1,T1,two1,edge1,R2,Q2,T2,two2,edge2")
    else:
        print("Enumerated graphs", self_test())
        print("Known IDs excluded by shared UTC dates", *sorted(excluded))
    for panel in ("new", "known"):
        ids = sorted(i for p,i in rows if p == panel and (p == "new" or i not in excluded))
        report(panel, ids, days, labels, rows, features, scales, export)


if __name__ == "__main__":
    main(sys.argv[1:] == ["--pairs"])

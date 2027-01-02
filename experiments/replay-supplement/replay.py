"""Recompute the 28 audit entries from compact derived records. Python 3.11+."""

import ast
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

root = Path(__file__).parent
d = dict(map(json.loads, (root / "evidence.jsonl").read_text().splitlines()))
report = {}


def put(i, *values):
    if i in report:
        raise ValueError(i)
    report[i] = values


def nums(s):
    return [
        float(x)
        for x in re.findall(r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?(?:e[+-]?\d+)?", s)
    ]


def check(ok):
    if not ok:
        raise ValueError("inconsistent evidence")


def score_path(rows):
    # Equal date weight in the training normal equation, zero floor on the forecast.
    groups = defaultdict(list)
    for k, _, day, z, y, p in rows:
        groups[day].append((k, z, y, p))
    cross = {t: mean(z * (y - p) for k, z, y, p in v) for t, v in groups.items()}
    norm = {t: mean(z * z for k, z, y, p in v) for t, v in groups.items()}
    gains = {}
    pred = {}
    daily = {}
    for t, v in groups.items():
        rest = groups.keys() - {t}
        beta = (
            0.8
            * sum(cross[j] for j in sorted(rest))
            / sum(norm[j] for j in sorted(rest))
        )
        for k, z, y, p in v:
            pred[k] = max(0, p + beta * z)
            gains[k] = 1000 * (abs(y - p) - abs(y - pred[k]))
        daily[t] = mean(gains[k] for k, *_ in v)
    return mean(daily.values()), daily, pred, gains


def path():
    old, new = d["path"]
    base, _, before, _ = score_path(old)
    check(abs(base - 22.285418110131) < 1e-8)
    avg, days, after, g = score_path(new)
    common = before.keys() & after.keys()
    diff = lambda x, y: sum(abs(x[k] - y[k]) > 1e-12 for k in common)
    z = lambda a: {r[0]: r[3] for r in a}
    drops = [
        score_path([r for r in new if r[0] not in omitted])[0] for omitted in d["drop"]
    ]
    put(
        1,
        len(old),
        len(new),
        len(common),
        diff(z(old), z(new)),
        diff(before, after),
        Counter(
            "win" if x > 1e-12 else "loss" if x < -1e-12 else "tie" for x in g.values()
        ),
        days,
        avg,
        mean(g.values()),
        mean([days["090"], days["091"]]),
        score_path([r for r in new if r[2] != "078"])[0],
        len(drops),
        min(drops),
        max(drops),
    )


path()


def two_back():
    estimates = {}
    for precision in ["default", "tight"]:
        for prior in ["all", "train"]:
            a = [
                (int(n), float(g))
                for t, p, day, n, g, *_ in d["two_back"]
                if (t, p) == (precision, prior)
            ]
            check(len(a) == 7 and sum(n for n, g in a) == 890)
            estimates[precision + " " + prior] = sum(n * g for n, g in a) / 890
    for tight in ["0", "1"]:
        daily = defaultdict(float)
        count = Counter()
        supported = []
        for t, day, missing, n, g in d["penalty"]:
            if t != tight:
                continue
            daily[day] += g
            count[day] += n
            if not missing:
                supported.append((n, g))
            else:
                check(n == 4 and day == "2015-03-19")
        estimates["L2 " + tight] = [
            sum(daily.values()) / sum(count.values()),
            sum(g for n, g in supported) / sum(n for n, g in supported),
            mean(daily[t] / count[t] for t in daily),
        ]
    put(2, estimates)


two_back()


def pooled(a):
    check(len(a) == 13)
    n = sum(r[1] for r in a)
    return [n, *[sum(r[j] for r in a) / n for j in (2, 3, 4)]]


def intervals(s):
    return [list(map(float, x.split())) for x in re.findall(r"\[([^]]+)\]", s)]


common = list(map(pooled, d["common"]))
for a, s in zip(common, d["ci"]):
    check(all(abs(x - ci[0]) < 0.000006 for x, ci in zip(a[1:], intervals(s))))
full = pooled(d["s01_fold"])
put(
    3,
    common,
    [intervals(s)[1] for s in d["ci"]],
    (full[0] * full[2] - sum(d["unpaired"])) / 586,
    d["unpaired"],
    nums(d["history"][0])[1],
    nums(d["history"][2])[0],
)


def agreement(s):
    n, k = map(
        int, re.search(r"decided single-credited (\d+), agree (\d+)", s).groups()
    )
    return k, n


put(
    4,
    agreement(d["clock_gate"]),
    [[agreement(x) for x in r if x.startswith("S1 ")] for r in d["clock"]],
)
reg = d["register"]
bad = [
    len(ast.literal_eval(s[s.index("[") :]))
    for s in reg
    if s.startswith("inconsistent")
]
links = []
for s in reg:
    if " removed " in s:
        before, changes = s.split(" removed ")
        lost, added = map(ast.literal_eval, changes.split(" added "))
        check(461 - len(lost) + len(added) == int(before.split()[1]))
        links.append([len(lost), len(added), 461 - len(lost) + len(added)])
put(5, bad, links)
put(6, [nums(x) for x in reg if x.startswith("calendar")])
put(
    7, [ast.literal_eval(x.split(" ", 1)[1]) for x in reg if x.startswith("recordings")]
)
u = nums(d["duration"])
put(8, u, u[3] - u[4])
roles = [ast.literal_eval(x.split(" ", 2)[2]) for x in d["roles"]]
for r in roles:
    check(r["total"] == r["agree"] + r["A_as_B"] + r["B_as_A"])
put(
    9,
    [[r["agree"], r["total"]] for r in roles],
    sum(r["agree"] for r in roles),
    sum(r["total"] for r in roles),
)
donors = [nums(x) for x in d["donor"]]
for a, b, g, lo, hi in donors:
    check(abs(b - a - g) < 1e-10)
put(10, donors)
tags, a, b, *_ = nums(d["gap"][0])
lost, extra = [
    sum(int(x.split()[-1]) for x in d["gap"] if x.startswith(v))
    for v in ["repair", "S01"]
]
check(a - lost == b - extra)
put(11, tags, a, b, a - lost, lost, extra)
window = [nums(x.split(" ", 2)[2]) for x in d["window"]]
put(12, window, window[-1][0] - window[-2][0])
raw, fixed = d["flush"]
parts = "\n".join(raw).replace("0.616066sw", "0.616066\nsw").splitlines()
check(Counter(parts) == Counter(fixed))
put(13, len(parts) - len(raw), len(fixed))


def match(a):
    n, x = a["exact"]
    m, y = a.get("near", (0, 0))
    return n, x / n, n + m, (x + y) / (n + m)


put(14, match(d["clock_sum"]), match(d["clock_s01"]))


def contrasts(name):
    n, _g10, g21, g2f = pooled(d[name + "_fold"])
    main, ep, *rows = d[name]
    estimates = [ast.literal_eval(x[x.index("[") :]) for x in rows]
    check(
        abs(g21 - intervals(main)[1][0]) < 0.000006
        and abs(g2f - estimates[1][0]) < 1e-10
    )
    event = n * estimates[2][0] - (n - 1) * estimates[5][0]
    check(abs(event - intervals(ep)[0][0]) < 1e-7)
    return n, g21, intervals(main)[1], estimates, event, intervals(ep)[1][0]


put(15, *contrasts("s01"))
put(16, [intervals(x) for x in d["rec"]], common)


def tail(cells):
    dist = {0: 1}
    hits = sum(c[-1] for c in cells)
    for n, a, b, _ in cells:
        new = Counter()
        for k in range(max(0, a + b - n), min(a, b) + 1):
            count = math.comb(b, k) * math.comb(n - b, a - k)
            for total, freq in dist.items():
                new[total + k] += freq * count
        dist = new
    return sum(v for k, v in dist.items() if k >= hits) / sum(dist.values())


tails = list(map(tail, d["cells"]))
check(all(abs(t - nums(s)[-1]) < 0.00000051 for t, s in zip(tails, d["six"])))
put(17, len(d["cells"][2]), d["cells"][0], tails)
p1, p2, ab = d["ici"]
base = intervals(p1)[0][-1]
put(
    18,
    base,
    intervals(p2)[0][-1],
    math.log2(intervals(p2)[0][-1] / base),
    nums(ab)[1],
    math.log2(nums(ab)[1] / base),
)
put(19, *contrasts("clicks"))


def decomposition(mode):
    rows = d[mode]
    b = sum(x[0] for x in rows.values())
    a = b - rows["extra"][0]
    exceptions = d[mode + "_exceptions"]
    check(len({row[0] for row in exceptions}) == len(exceptions))
    categories = Counter(
        "extra"
        if lag is None
        else "different"
        if abs(lag) > 0.001
        else "same"
        if equal
        else "class"
        for _, lag, equal in exceptions
    )
    categories["same"] += b - len(exceptions)
    check(categories == {k: v[0] for k, v in rows.items()})
    effects = {k: y / b - x / a for k, (n, x, y) in rows.items()}
    return (
        a,
        b,
        rows["same"][0] + rows["class"][0],
        rows["class"][0],
        effects["same"] + effects["class"],
        effects["different"],
        effects["extra"],
        sum(effects.values()),
    )


put(20, *decomposition("motion"))
for rows in d["dual"].values():
    check(len(rows) == 5)


def dual(rows):
    n, *mae = zip(*rows)
    return [sum(n), *[100 * (1 - mean(col) / mean(mae[0])) for col in mae[1:]]]


put(21, {v: dual(rows) for v, rows in d["dual"].items()})
depth = []
for totals, dates, primary in d["119"]:
    means = ast.literal_eval(dates.split("excess ")[1])
    check(abs(mean(means.values()) - nums(primary)[0]) < 0.00006)
    depth.append([nums(totals)[-1], means, nums(primary)[0]])
put(22, depth)
put(23, [nums(v[-1]) for v in d["angle"]])
put(24, [[int(a[0].split()[i]) for i in [1, 3, 5]] for a in d["64"]])
exclusions = []
for (x,) in d["81"]:
    counts = ast.literal_eval(x[x.index("{") : x.index("}") + 1])
    check(sum(counts.values()) == int(x.split()[1]))
    exclusions.append(
        [
            sum(counts.values()),
            counts["unusable"],
            counts["overlap"],
            counts["ok"],
            int(x.split()[-1]),
        ]
    )
put(25, exclusions)
put(26, [nums(x[0])[2:4] for x in d["109"]])
put(27, [[nums(x)[:2] for x in rows[1:]] for rows in d["137"]])
put(28, *decomposition("retrospective"))
check(set(report) == set(range(1, 29)))


def compare(x, y):
    if isinstance(y, list):
        check(isinstance(x, list) and len(x) == len(y))
        for a, b in zip(x, y):
            compare(a, b)
    elif isinstance(y, dict):
        check(x.keys() == y.keys())
        for k in y:
            compare(x[k], y[k])
    elif isinstance(y, float):
        check(math.isclose(x, y, abs_tol=1e-9, rel_tol=1e-10))
    else:
        check(x == y)


expected = dict(map(json.loads, (root / "expected.jsonl").read_text().splitlines()))
check(set(expected) == set(report))
for i in sorted(report):
    result = json.dumps(report[i], sort_keys=True, allow_nan=False)
    compare(json.loads(result), expected[i])
    print(i, result)

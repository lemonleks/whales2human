import argparse
import csv
import gzip
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
ZERO = datetime(2015, 1, 1)
TEST = (datetime(2016, 8, 1) - ZERO).days
STATIONS = (4, 5, 6, 13, 15, 16, 17, 19)
DAY = 86400
WINDOW = 11160
NAMES = ("H", "P", "R", "Q")


def source():
    digest, name = (HERE / "inputs.sha256").read_text().split()
    path = HERE.parents[1] / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    groups = defaultdict(list)
    counts = Counter()
    with gzip.open(path, "rt") as f:
        for i, x in enumerate(csv.DictReader(f), 1):
            stamp = datetime.strptime(x["file"].split(".")[-2], "%Y%m%dT%H%M%SZ")
            u = int((stamp-ZERO).total_seconds())
            part = "fit" if stamp < datetime(2016, 7, 1) else "test"
            if stamp.year == 2016 and stamp.month == 7:
                counts["July"] += 1
                continue
            if u % DAY + 64 > DAY:
                counts["midnight"] += 1
                continue
            counts[part] += 1
            r = dict(u=u, i=i, date=stamp.strftime("%Y%m%d"), file=x["file"],
                     station=int(x["recorder"].split("_stn")[1]), start=float(x["start"]),
                     spacing=int(x["spacing"].replace(".", "")), level=float(x["level"]),
                     noise=float(x["noise"]), pace=math.log(float(x["pace"])),
                     clear=float(x["peak"]) >= 2*float(x["second"]))
            groups[part, x["recorder"]].append(r)
    print("trains", counts)
    return groups


def history(values):
    return [math.log1p(len(values)), fmean(values) if values else 0., int(bool(values))]


def features(a, events):
    u = a["u"]
    angles = [math.tau*u/(days*DAY) for days in (1, 365.25)]
    p = a["spacing"]/1000
    x = [int(a["station"] == k) for k in STATIONS]
    x += [v for theta in angles for v in (math.sin(theta), math.cos(theta))]
    x += [p, p*p, a["level"], a["noise"]]
    older, recent, donors = [], [], []
    for z in events:
        lag = u-z["u"]
        if 0 < lag < DAY:
            (older if lag >= WINDOW else recent).append(z["pace"])
        if DAY <= lag < 3*DAY and min(lag % DAY, -lag % DAY) <= 5400 and abs(z["spacing"]-a["spacing"]) <= 500:
            donors.append(z)
    h = x + history(older)
    r = h + history(recent)
    return [h, h+[a["pace"]], r, r+[a["pace"]]], donors


def issues():
    sets = defaultdict(list)
    for (part, rec), trains in sorted(source().items()):
        keep = {}
        for z in sorted(trains, key=lambda x: (x["u"], x["start"], x["i"])):
            keep.setdefault(z["u"], z)
        reps = list(keep.values())
        assert len(keep) == len({z["file"] for z in trains})
        rows = []
        left = 0
        for i, a in enumerate(reps):
            u = a["u"]
            if u % DAY + WINDOW >= DAY:
                continue
            while reps[left]["u"] <= u-3*DAY:
                left += 1
            end = i+1
            while end < len(reps) and reps[end]["u"] < u+WINDOW:
                end += 1
            x, donors = features(a, reps[left:end])
            prefix = reps[left:i+1]
            assert (x, donors) == features(a, prefix)
            assert (x, donors) == features(a, prefix+[dict(a, u=u+64, pace=9.)])
            future = [z for z in reps[i+1:end] if z["u"]-u >= 1800]
            b = next((z for z in future if abs(z["spacing"]-a["spacing"]) >= 1000), None)
            rows.append(dict(part=part, rec=rec, station=a["station"], date=a["date"],
                             week=(u//DAY-TEST)//7, A=a["i"], file=a["file"], issue=u+64,
                             pulse_us=a["spacing"], log_pace=a["pace"], x=x,
                             donors=" ".join(str(z["i"]) for z in donors),
                             substitutes=[z["pace"] for z in donors], available=len(future),
                             B=b["i"] if b else None, target=b["file"] if b else None,
                             lag=b["u"]-u if b else None, strong=a["clear"] and b is not None and b["clear"],
                             y=b["pace"] if b else None))
        print(rec, "trains files issues targets", len(trains), len(reps), len(rows), sum(bool(r["B"]) for r in rows))
        sets[part].extend(rows)
    return sets


def dot(x, y):
    return math.fsum(a*b for a, b in zip(x, y))


def fit(rows, j):
    y = [r["y"] for r in rows]
    n = len(y)
    mu = fmean(y)
    columns, means, scales = [], [], []
    for col in zip(*(r["x"][j] for r in rows)):
        mean = fmean(col)
        centered = [v-mean for v in col]
        scale = math.sqrt(dot(centered, centered)/n) if min(col) != max(col) else 0
        columns.append([v/scale if scale else 0 for v in centered])
        means.append(mean)
        scales.append(scale)
    size = len(columns)
    lower = []
    coef = []
    for i, x in enumerate(columns):
        line = []
        for k in range(i):
            line.append((dot(x, columns[k])-dot(line, lower[k]))/lower[k][k])
        diag = math.sqrt(dot(x, x)+.05*n-dot(line, line))
        coef.append((dot(x, [v-mu for v in y])-dot(line, coef))/diag)
        lower.append(line+[diag])
    for i in reversed(range(size)):
        rem = sum(lower[k][i]*coef[k] for k in range(i+1, size))
        coef[i] = (coef[i]-rem)/lower[i][i]
    beta = [b/s if s else 0 for b, s in zip(coef, scales)]
    return mu-dot(beta, means), beta


def errors(r):
    return tuple((r[k]-r["y"])**2 for k in NAMES)


def total(rows):
    return list(map(math.fsum, zip(*(errors(r) for r in rows))))


def effects(sums):
    h, p, r, q = sums
    return 1-p/h, 1-q/r


def show(label, rows):
    sums = total(rows)
    gain = effects(sums)
    print(label, len(rows), len({r["B"] for r in rows}), *(round(math.sqrt(v/len(rows)), 6) for v in sums),
          *(round(v, 6) for v in gain))
    return gain[0]


def intervals(rows, length):
    groups = defaultdict(list)
    for r in rows:
        groups[r["week"]//length].append(r)
    blocks = [total(groups[k]) for k in sorted(groups)]
    rng = random.Random(4020)
    draws = [effects(list(map(sum, zip(*rng.choices(blocks, k=len(blocks)))))) for _ in range(20000)]
    bounds = [(x[499], x[19499]) for x in map(sorted, zip(*draws))]
    print("days blocks intervals", 7*length, len(blocks), bounds)
    return bounds[0][0]


def evaluate(rows):
    print("subset cases unique_B RMSE_H P R Q S recent_S")
    s = show("test", rows)
    keep = []
    for key in ("station", "week"):
        for value in sorted({r[key] for r in rows}):
            show(f"{key}{value}", [r for r in rows if r[key] == value])
            rem = effects(total([r for r in rows if r[key] != value]))[0]
            keep.append((rem, key, value))
    for key in ("station", "week"):
        values = [x for x in keep if x[1] == key]
        print("omit one", min(values), max(values))
    dates = defaultdict(list)
    first = {}
    for r in sorted(rows, key=lambda x: x["issue"]):
        dates[r["date"]].append(r)
        first.setdefault(r["B"], r)
    days = [[v/len(g) for v in total(g)] for g in dates.values()]
    print("equal dates", len(days), effects(list(map(sum, zip(*days)))))
    show("first", list(first.values()))
    show("exclude exercise", [r for r in rows if not "20160913" <= r["date"] <= "20160920"])
    show("strong", [r for r in rows if r["strong"]])
    print("MAE ms", [1000*fmean(abs(math.exp(r[k])-math.exp(r["y"])) for r in rows) for k in NAMES])
    lower = intervals(rows, 1)
    intervals(rows, 4)
    matched = [r for r in rows if r["substitutes"]]
    real = fmean(errors(r)[1] for r in matched)
    other = fmean(r["other"] for r in matched)
    print("matched P other MSE", len(matched), real, other)
    for fn in (min, max):
        case = fn(rows, key=lambda r: r["gain"])
        print(fn.__name__, *(case[k] for k in ("rec", "file", "target", "A", "B", "gain")),
              *(round(1000*math.exp(case[k]), 2) for k in ("log_pace", "H", "P", "y")))
    support = len(rows) >= 1000 and len({r["week"] for r in rows}) >= 25
    passes = s >= .01 and lower > 0 and min(keep)[0] > 0 and len(matched) >= 200 and real < other
    return support, passes, s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    path = parser.parse_args().rows
    sets = issues()
    for part, group in sets.items():
        print(part, "issues dates empty no_match observed", len(group), len({r["date"] for r in group}),
              sum(not r["available"] for r in group), sum(bool(r["available"]) and not r["B"] for r in group),
              sum(bool(r["B"]) for r in group))
    fit_rows = [r for r in sets["fit"] if r["B"]]
    test = sets["test"]
    models = [fit(fit_rows, j) for j in range(4)]
    slope = models[1][1][-1]
    print("pace slopes", slope, models[3][1][-1])
    for r in test:
        for name, x, (base, beta) in zip(NAMES, r["x"], models):
            r[name] = base+dot(x, beta)
        r["other"] = None
        r["gain"] = None
        if r["B"]:
            h, p, _, _ = errors(r)
            r["gain"] = h-p
            if r["substitutes"]:
                r["other"] = fmean((r["P"]-r["y"]+slope*(v-r["log_pace"]))**2 for v in r["substitutes"])
    support, passes, s = evaluate([r for r in test if r["B"]])
    print("lead" if support and passes and slope > 0 else "retire" if support and s <= 0 else "inconclusive")
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, [k for k in test[0] if k not in ("x", "substitutes")], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(test)


if __name__ == "__main__":
    main()

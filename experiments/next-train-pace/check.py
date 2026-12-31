import argparse
import csv
import gzip
import math
import random
from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent


def read():
    digest, filename = (HERE / "inputs.sha256").read_text().split()
    path = HERE.parents[1] / filename
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(filename)
    files = defaultdict(list)
    with gzip.open(path, "rt") as stream:
        for i, row in enumerate(csv.DictReader(stream), 1):
            t = datetime.strptime(row["file"][-21:], "%Y%m%dT%H%M%SZ.flac")
            if t.strftime("%Y%m") == "201607" or t.strftime("%H%M%S") > "235856":
                continue
            row.update(t=t, i=i, gap=math.log(float(row["pace"])), us=int(Decimal(row["spacing"])*1000))
            files[row["recorder"], t].append(row)
    groups = defaultdict(list)
    for (rec, t), rows in sorted(files.items()):
        groups[rec].append(min(rows, key=lambda x: float(x["start"])))
    return groups


def background(rows):
    return [int(bool(rows)), math.log(1+len(rows)), fmean(x["gap"] for x in rows) if rows else 0.]


def rebuild():
    for rec, files in read().items():
        station = int(rec.partition("stn")[2])
        times = [r["t"] for r in files]
        for j, a in enumerate(files):
            t = times[j]
            if t.hour*3600+t.minute*60+t.second >= 86400-186*60:
                continue
            def span(lo, hi):
                return files[bisect_left(times, t+timedelta(minutes=lo)):bisect_left(times, t+timedelta(minutes=hi))]
            later = span(30, 186)
            b = next((r for r in later if abs(a["us"]-r["us"]) >= 1000), None)
            old = bisect_right(times, t-timedelta(days=1))
            split = bisect_right(times, t-timedelta(minutes=186))
            p = a["us"]/1000
            h = [1., float(a["noise"]), float(a["level"]), p*p, p]
            h.extend(int(station == k) for k in (4, 5, 6, 13, 15, 16, 17, 19))
            for period in (31557600, 86400):
                phase = (t-datetime(2015, 1, 1)).total_seconds() % period
                h.extend([math.cos(2*math.pi*phase/period), math.sin(2*math.pi*phase/period)])
            h += background(files[old:split])
            r = h + background(files[split:j])
            item = dict(station=station, week=(t-datetime(2016, 8, 1)).days//7,
                        A=a["i"], B=b["i"] if b else None, y=b["gap"] if b else None,
                        H=h, P=h+[a["gap"]], R=r, Q=r+[a["gap"]], first=b is not None and b is later[0],
                        other=[], same=[], n=len(later), pace=a["gap"], date=t.strftime("%Y%m%d"))
            for d in files[bisect_right(times, t-timedelta(hours=72)):j]:
                if abs(a["us"]-d["us"]) > 500:
                    continue
                delta = t-d["t"]
                if delta.days and abs(delta.total_seconds()/3600-round(delta.total_seconds()/86400)*24) <= 1.5:
                    item["other"].append(d)
                if t.date() == d["t"].date() and delta.total_seconds() >= 21600:
                    item["same"].append(d)
            yield item


def regress(rows, key):
    n = len(rows[0][key])
    data = list(zip(*(r[key]+[r["y"]] for r in rows)))
    gram = [[math.fsum(a*b for a, b in zip(col, other)) for other in data] for col in data[:n]]
    for i in range(1, n):
        gram[i][i] += .05*(gram[i][i]-gram[0][i]**2/len(rows))
    for j in range(n):
        best = max(range(j, n), key=lambda k: abs(gram[k][j]))
        gram[j], gram[best] = gram[best], gram[j]
        pivot = [v/gram[j][j] for v in gram[j]]
        for k, row in enumerate(gram):
            gram[k] = pivot if k == j else [v-row[j]*p for v, p in zip(row, pivot)]
    return [row[-1] for row in gram]


def compare(rows, kind):
    weeks = defaultdict(list)
    for r in rows:
        if r[kind]:
            weeks[r["week"]].append((r["lossP"], r[kind+"_mse"]))
    blocks = [tuple(map(sum, zip(*group))) for _, group in sorted(weeks.items())]
    p, d = map(sum, zip(*blocks))
    n = sum(map(len, weeks.values()))
    rng = random.Random(4020)
    draws = []
    for _ in range(20000):
        real, fake = map(sum, zip(*rng.choices(blocks, k=len(blocks))))
        draws.append(1-real/fake)
    draws.sort()
    print(kind, n, len(blocks), p/n, d/n, 1-p/d, draws[499], draws[19499])


def summarize(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append((r["lossH"], r["lossP"]))
    return {k: tuple(map(fmean, zip(*v))) for k, v in groups.items()}


def savings(rows):
    h, p, r, q = (fmean(row["loss"+k] for row in rows) for k in "HPRQ")
    return len(rows), 1-p/h, 1-q/r


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    with args.rows.open() as stream:
        raw = list(csv.DictReader(stream))
    saved = {int(r["A"]): r for r in raw}
    train, test = [], []
    for r in rebuild():
        (train if r["date"] < "20160701" else test).append(r)
    fit = [r for r in train if r["B"]]
    scored = [r for r in test if r["B"]]
    print("fit and test", len(train), len(fit), len(test), len(scored))
    assert len(raw) == len(saved) == len(test) and set(saved) == {r["A"] for r in test}
    models = {k: regress(fit, k) for k in "HPRQ"}
    differences = []
    for r in test:
        s = saved[r["A"]]
        assert s["B"] == str(r["B"] or "") and int(s["available"]) == r["n"]
        assert s["date"] == r["date"] and int(s["week"]) == r["week"]
        assert list(map(int, s["donors"].split())) == [d["i"] for d in r["other"]]
        for k, coef in models.items():
            value = math.fsum(v*c for v, c in zip(r[k], coef))
            differences.append(abs(value-float(s[k])))
            if r["B"]:
                assert float(s["y"]) == r["y"]
                r["loss"+k] = (value-r["y"])**2
        if not r["B"]:
            assert not s["y"] and not s["gain"]
            continue
        r["gain"] = r["lossH"]-r["lossP"]
        assert abs(r["gain"]-float(s["gain"])) < 1e-8
        for kind in ("other", "same"):
            if not r[kind]:
                continue
            fixed = sum(v*c for v, c in zip(r["H"], models["P"]))
            r[kind+"_mse"] = fmean((fixed+models["P"][-1]*d["gap"]-r["y"])**2 for d in r[kind])
        if r["other"]:
            assert abs(float(s["other"])-r["other_mse"]) < 1e-8
    print("max difference", max(differences))
    assert max(differences) < 1e-8
    print("recount", savings(scored), "slope", models["P"][-1])
    compare(scored, "other")
    compare(scored, "same")
    print("first eligible without skipping", savings([r for r in scored if r["first"]]))
    by_station = summarize(scored, "station")
    h, p = map(sum, zip(*by_station.values()))
    print("equal stations", 1-p/h)
    by_week = summarize(scored, "week")
    print("weeks lost", [k for k, (h, p) in sorted(by_week.items()) if p > h])
    groups = defaultdict(list)
    for r in scored:
        groups[r["B"]].append(r["gain"])
    remaining = math.fsum(r["gain"] for r in scored)
    removed = 0
    for i, b in enumerate(sorted(groups, key=lambda x: (-sum(groups[x]), x)), 1):
        previous = remaining
        remaining -= sum(groups[b])
        removed += len(groups[b])
        if remaining <= 0:
            print("erase files rows before after", i, removed, previous, remaining)
            break


if __name__ == "__main__":
    main()

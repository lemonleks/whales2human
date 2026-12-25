"""Second program for one more dose of error. Shares no code with measure.py and dose.py, and scores with the second
programs of the pages (recount.py of T-2418 and T-2496), which share no code with the first ones.

  python3 -I check.py REPO INPUTS WORKDIR [TABLES]      WORKDIR takes three temporary tables

Simpler than the plan in two points: an Argos position gets an error of its class from GPS within 15 minutes, no line
between fixes, and GPS positions get no error.
"""
import csv, glob, random, re, statistics, subprocess, sys
from collections import defaultdict
from datetime import datetime
from math import cos, radians

repo, folder, work = (a.rstrip("/") for a in sys.argv[1:4])
tables = int(sys.argv[4]) if len(sys.argv) > 4 else 60
paths = folder + "/swss-obis/swss.csv", glob.glob(folder + "/irvine-gom*/*GPS_data.csv")[0], glob.glob(folder + "/irvine-gom*/*Argos_data.csv")[0]
rows = [list(csv.DictReader(open(p))) for p in paths]
when = lambda r: datetime.fromisoformat(r["timestamp"])
fine = lambda r: r["visible"] == "true" and r["manually-marked-outlier"] != "true" and r["location-lat"]

gps = defaultdict(list)
for r in rows[1]:
    if fine(r) and int(r["gps:satellite-count"]) >= 5:
        gps[r["individual-local-identifier"], when(r).year].append((when(r), float(r["location-lat"]), float(r["location-long"])))
off = defaultdict(list)                                # class -> [(degrees north, km east)]
for r in rows[2]:
    if fine(r) and r["argos:lc"] in "0123":
        t, lat, lon = when(r), float(r["location-lat"]), float(r["location-long"])
        near = min(gps.get((r["individual-local-identifier"], t.year), []), key=lambda g: abs((g[0] - t).total_seconds()), default=None)
        if near and abs((near[0] - t).total_seconds()) <= 900:
            off[r["argos:lc"]].append(((lat - near[1]) * 111.2, (lon - near[2]) * 111.2 * cos(radians(lat))))
size = lambda e: (e[0] ** 2 + e[1] ** 2) ** .5
for c in "3210":
    print("class", c, "positions with GPS", len(off[c]), "median error %.1f km" % statistics.median(map(size, off[c])))
good = [e for c in "123" for e in off[c] if size(e) < 100]


def moved(lat, lon, e):
    return "%.6f" % (lat + e[0] / 111.2), "%.6f" % (lon + e[1] / 111.2 / cos(radians(lat)))


def run(files):
    a = subprocess.run([sys.executable, "-I", repo + "/experiments/lost-and-found/recount.py", *files], capture_output=True, text=True).stdout
    b = subprocess.run([sys.executable, "-I", repo + "/experiments/passing-strangers/recount.py", *files], capture_output=True, text=True).stdout
    return a, b


def numbers(out):
    a, b = out
    first = [int(x) for x in re.findall(r"\d+", a.splitlines()[0])]
    second = [float(x) for x in re.findall(r"[+-]\d\.\d+", b)][:2]
    return first, second


if __name__ == "__main__":
    out = run(paths)
    if tables == 0:                                    # shows the format of the two programs and stops
        sys.exit(print(*out, sep="\n"))
    print("as published", *numbers(out))
    rng, got = random.Random(5), []
    for _ in range(tables):
        files = [work + "/%s.csv" % n for n in ("a", "b", "c")]
        for n, (R, f) in enumerate(zip(rows, files)):
            with open(f, "w", newline="") as h:
                w = csv.DictWriter(h, fieldnames=list(R[0]))
                w.writeheader()
                for r in R:
                    r = dict(r)
                    if n == 0:
                        r["lat"], r["lon"] = moved(float(r["lat"]), float(r["lon"]), rng.choice(good if rng.random() < .5 else off["0"]))
                    if n == 2 and r["location-lat"] and r["argos:lc"] in "0123":
                        r["location-lat"], r["location-long"] = moved(float(r["location-lat"]), float(r["location-long"]), rng.choice(off[r["argos:lc"]]))
                    w.writerow(r)
        got.append(numbers(run(files)))
    for i, name in enumerate(("T-2418", "T-2496")):
        print(name, "one more dose, mean of %d tables:" % tables, ["%.2f" % statistics.mean(c) for c in zip(*(g[i] for g in got))])

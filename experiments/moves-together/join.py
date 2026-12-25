"""One row per whale for elsewhere.py: way across the line of sight and click pace.    python3 join.py SET out.csv tracks.csv.gz pace.csv [tracks.csv.gz pace.csv ...]

Tracks from far.py write, paces from pace.py table. Joined by recording and whale, and checked by bearing. The rate is a straight line through the bearings of a
whale, in degrees a minute, with its error. Whales with fewer than four bearings or without a pace are left out."""
import csv
import gzip
import sys

import numpy as np

name, out, *files = sys.argv[1:]
rows, lost, short, off = [], 0, 0, 0
for tracks, paces in zip(files[::2], files[1::2]):
    whale, pace = {}, {(r["recording"], r["whale"]): r for r in csv.DictReader(open(paces))}
    for r in csv.DictReader(gzip.open(tracks, "rt")):
        if r["tilt"] == "0":
            whale.setdefault((r["recording"], r["whale"]), (r["station_day"], []))[1].append((float(r["second"]), float(r["bearing"])))
    for k, (day, x) in sorted(whale.items()):
        x = np.array(x)
        if k not in pace:
            lost += 1
            continue
        if len(x) < 4:
            short += 1
            continue
        p = pace[k]
        off += abs((float(p["bearing"]) - x[:, 1].mean() + 180) % 360 - 180) > .2 or p["station_day"] != day
        s, b = x[:, 0] / 60, np.degrees(np.unwrap(np.radians(x[:, 1])))
        a = np.polyfit(s, b, 1)
        error = np.sqrt(((b - np.polyval(a, s)) ** 2).sum() / (len(s) - 2) / ((s - s.mean()) ** 2).sum())
        rows.append((name, k[0], day, k[1], p["hour"], f"{(b.mean() + 180) % 360 - 180:.1f}", f"{a[0]:.4f}", f"{error:.4f}", f"{np.log(float(p['pace'])):.4f}", p["start"], p["end"]))
csv.writer(open(out, "w", newline=""), lineterminator="\n").writerows([("set", "recording", "station_day", "whale", "hour", "bearing", "rate", "error", "log_pace", "start", "end"), *rows])
print(f"{len(rows)} whales. Without a pace {lost}, too short {short}, bearings that do not match {off}")

"""Did the whale on the bearing change, or its spacing? After the score. Needs the click tables of pull.py's WORK folders.

    python3 follow.py NAME=WORK [...] > follow.csv      direction and pace in the first and the last third of every planned track clear in both"""
import csv
import pickle
import sys
from pathlib import Path

import numpy as np
import turned as T

import lander  # noqa: E402  found by turned.py
import pace as P  # noqa: E402

work = dict(x.split("=") for x in sys.argv[1:])
D, free, few, parts = T.table(list(work))
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow("season recording whale read_as turn climb jump pace_first pace_last".split())
for name, folder in work.items():
    far = pickle.load(open(Path(folder) / "far.pkl", "rb"))
    for r in csv.DictReader(open(T.HERE.parent / "aeon" / T.W.PACE[name][0])):
        n = int(float(r["whale"]))
        k = name, r["recording"], str(n)
        if r["station_day"][:-8] != T.W.PACE[name][1] or k not in parts or not (free[k][0] and few[k]):
            continue
        a, b = parts[k]["time"]
        kd = T.kind(a[0], b[0])
        if kd is None:
            continue
        with np.load(Path(folder) / "clicks" / (r["recording"] + ".npz")) as z:
            d, u = lander.directions(z["d"], far["cal"], 11.8)
        d, u = d[d[:, 8] < P.KHZ], u[d[:, 8] < P.KHZ]
        az, el = lander.azel(u, far["cal"]["up"])
        t, *more = P.clicks(d, u, az, far["found"][0][r["recording"], r["station_day"]][n])
        i = np.searchsorted(d[:, 0], t).clip(0, len(d) - 1)                                   # the click table is sorted by time
        i = np.where(abs(d[i, 0] - t) < abs(d[(i - 1).clip(0), 0] - t), i, (i - 1).clip(0))
        m = len(t) // 3
        x = np.degrees(np.unwrap(np.radians(az[i])))
        e = el[i]
        mid = np.array([np.median(x[max(q - 8, 0):q]) - np.median(x[q:q + 8]) for q in range(8, len(x) - 8)])       # largest step of the bearing between eight clicks and the next eight
        g = np.diff(t)
        g = np.where(g < 2.5, g, np.nan)
        out.writerow([*k, {1: "one", 0: "neither", -1: "two"}[kd], f"{np.median(x[-m:]) - np.median(x[:m]):.2f}", f"{np.median(e[-m:]) - np.median(e[:m]):.2f}", f"{abs(mid).max():.2f}",
                      f"{np.nanmedian(g[:m]):.3f}", f"{np.nanmedian(g[-m:]):.3f}"])

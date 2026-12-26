"""The table of distances: python3 where.py OUT.csv BEARINGS.csv DISTANCE.csv ... Joins what distance.py and bearings.py found, and puts right that the floor is not level

distance.py takes the floor for level. In truth the paths touch the floor more often where the water is shallower: what the arrivals tell is the sum of the way divided by the square of
the depth. With the depths of GEBCO 2020 along the bearing of the whale that gives the distance. Without a bearing from true north the middle of all sides is taken."""

import math
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

HERE = pathlib.Path(__file__).resolve().parent
SITE = {
    "AEON4-504": "jordan",
    "AEON4JOB-929": "jordan",
    "AEON2ECS-507": "second",
    "AE22023-705": "second",
    "AEON2-507": "second",
    "AEON5WIB-696": "wilkinson",
    "2022": "channel",
    "2023": "channel",
    "2024": "channel",
}
PLACE = {"jordan": (43.80627, -67.68012), "second": (42.84087, -66.7313), "channel": (42.30367, -65.9881), "wilkinson": (42.86637, -70.0636)}
WAY = np.arange(0, 45001, 100.0)
GEBCO = pd.read_csv(HERE / "water" / "floor.csv.gz")


def sea(site):
    """For every 5 degrees from true north: how far a level floor would seem at each distance"""
    v = GEBCO[GEBCO.place == site]
    a, b = np.unique(v.latitude), np.unique(v.longitude)
    deep = RegularGridInterpolator((a, b), v.depth_m.to_numpy(float).reshape(len(a), len(b)), bounds_error=False, fill_value=None)
    lat, lon = PLACE[site]
    here, out = float(deep((lat, lon))), []
    for c in range(0, 360, 5):
        north, east = WAY * math.cos(math.radians(c)) / 111200, WAY * math.sin(math.radians(c)) / 111200 / math.cos(math.radians(lat))
        h = np.maximum(deep(np.column_stack([lat + north, lon + east])), 30)
        out.append(np.r_[0, np.cumsum((here / ((h[1:] + h[:-1]) / 2)) ** 2 * 100)])
    return np.array(out)


SEA = {s: sea(s) for s in PLACE}


def true(site, compass, flat):
    if not flat or np.isnan(flat):
        return np.nan
    way = SEA[site]
    if np.isnan(compass):
        return float(np.median([np.interp(flat, w, WAY) for w in way]))
    return float(np.interp(flat, way[round(compass / 5) % 72], WAY))


if __name__ == "__main__":
    d = pd.concat([pd.read_csv(f, dtype={"recorder": str}) for f in sys.argv[3:]])
    b = pd.read_csv(sys.argv[2], dtype={"recorder": str})
    t = d.merge(b.drop(columns="clicks"), on=["recorder", "recording", "whale"], how="left")
    for k in ("distance", "low", "high", "first", "last"):
        t[k] = [true(SITE[r], c, v) for r, c, v in zip(t.recorder, t.compass, t[k])]
        t[k] = t[k].round(-1)
    t.sort_values(["recorder", "recording", "whale"]).to_csv(sys.argv[1], index=False)
    print(len(t), "whales,", t.distance.notna().sum(), "with arrivals,", t.compass.notna().sum(), "with a bearing from true north")
    for s in SEA:
        print(s, "a level floor says 5 km, true by side:", [round(true(s, c, 5000) / 1000, 1) for c in range(0, 360, 45)])

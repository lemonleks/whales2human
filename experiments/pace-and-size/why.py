"""Why do large whales click more slowly in Jordan Basin? Three looks after the count, none of them planned: the noise of the sea, what the echo sounder of the same lander sees, day and night

    python3 why.py SEEN.csv INSIDE.csv LOTS.csv [NEC2022.zip JOB2023.zip]

The noise: recordings/*.csv.gz of T-2986, noise-inside.csv.gz for the recorders inside the Gulf. The sounder: hourly backscatter at 38 kHz in layers of 5 m, O'Shea and others 2026,
https://doi.org/10.6084/m9.figshare.31348129 (file 61937773, entrance, 2022) and https://doi.org/10.6084/m9.figshare.29247113 (file 61937266, Jordan Basin, 2023)"""

import collections
import csv
import datetime
import gzip
import io
import pathlib
import sys
import zipfile

import numpy as np
from scipy.stats import spearmanr

import after as A

HERE = pathlib.Path(__file__).resolve().parent
PLACES = {"entrance": ("2022", "2023", "2024"), "Jordan Basin": ("AEON4-504", "AEON4JOB-929"), "85 km inside": ("AEON2-507", "AEON2ECS-507"), "Virginia Canyons": ("VAC2018-510", "VAC2019-510")}


def when(recording):
    return datetime.datetime.strptime(recording, "%Y%m%dT%H%M%SZ")


def sun(recording):
    """Height of the sun in degrees at 43 N, 67 W"""
    t = when(recording)
    d = np.radians(-23.44 * np.cos(2 * np.pi * (t.timetuple().tm_yday + 10) / 365.25))
    h = np.radians(15 * (t.hour + t.minute / 60 - 12) - 67)
    return np.degrees(np.arcsin(np.sin(np.radians(43)) * np.sin(d) + np.cos(np.radians(43)) * np.cos(d) * np.cos(h)))


def go_together(name, x, pace, day):
    """Rank correlation by whales, by days, and within a day"""
    x, pace, day = np.array(x), np.array(pace), np.array(day)
    of = [np.flatnonzero(day == d) for d in np.unique(day)]
    xd, pd = (np.array([np.median(v[k]) for k in of]) for v in (x, pace))
    more = [k for k in of if len(k) >= 3]
    xi, pi = (np.concatenate([v[k] - np.median(v[k]) for k in more]) for v in (x, pace))
    print(f"  {name}: {len(x)} whales, middle {np.median(x):.1f}. With the pace: whales {spearmanr(x, pace)[0]:+.2f}, {len(of)} days {spearmanr(xd, pd)[0]:+.2f}, within a day {spearmanr(xi, pi)[0]:+.2f}")


rows = {(r[0], r[1], r[3]): r for path in sys.argv[1:4] for r in A.rows(path)}.values()
noise = {}
for path in (HERE.parent / "whale-minutes" / "recordings").glob("*.csv.gz"):
    for r in csv.DictReader(gzip.open(path, "rt")):
        noise[path.name[:-7], r["recording"]] = float(r["noise"])
for r in csv.DictReader(gzip.open(HERE / "noise-inside.csv.gz", "rt")):
    noise[r["recorder"], r["recording"]] = float(r["noise"])
print("Noise of the recording, 2 to 7.6 kHz, dB, one gain for all recorders taken for granted")
for place, recorders in PLACES.items():
    for q in recorders:
        w = [(noise[q, r[1]], np.log(r[2]), r[1][:8]) for r in rows if r[0] == q and (q, r[1]) in noise]
        go_together(f"{place}, {q}", *zip(*w))
print("Day (sun over 10 degrees) against night (under -10) of one UTC day, pace of large whales")
for place, recorders in PLACES.items():
    g = collections.defaultdict(lambda: ([], []))
    for r in rows:
        if r[0] in recorders and abs(sun(r[1])) > 10:
            g[r[0], r[1][:8]][int(sun(r[1]) < 0)].append(np.log(r[2]))
    both = {k: np.mean(a) - np.mean(b) for k, (a, b) in g.items() if a and b}
    week = np.unique([f"{k[0]} {when(k[1] + 'T000000Z').toordinal() // 7}" for k in both], return_inverse=True)[1]
    v, draw = np.array(list(both.values())), np.random.default_rng(27)
    b = [np.mean(np.concatenate([v[week == k] for k in draw.integers(week.max() + 1, size=week.max() + 1)])) for _ in range(4000)]
    print(f"  {place}: {np.exp(v.mean()):.2f} times ({np.exp(np.percentile(b, 2.5)):.2f} to {np.exp(np.percentile(b, 97.5)):.2f}), {len(v)} days")
if sys.argv[4:]:
    print("Echo sounder, 38 kHz, m2 per square nautical mile between 10 and 215 m, two kinds of instrument")
    for (place, recorder, word), path in zip((("entrance", "2022", "f38."), ("Jordan Basin", "AEON4JOB-929", "_038_")), sys.argv[4:6]):
        seen, z = collections.defaultdict(float), zipfile.ZipFile(path)
        for n in z.namelist():
            if word in n and "/_" not in n and "FullDepth" not in n and not n.endswith("_Partition.csv") and z.getinfo(n).file_size > 1000:
                for r in csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig"), skipinitialspace=True):
                    r = {k.strip(): v for k, v in r.items() if k}
                    if 10 <= float(r["Layer_depth_min"]) and float(r["Layer_depth_max"]) <= 215 and float(r["Sv_mean"]) > -900 and 0 <= float(r["NASC"]) < 1e5:
                        d, t = (r.get("Date_S") or r["Date_M"]).strip(), (r.get("Time_S") or r["Time_M"]).strip()
                        seen[datetime.datetime.strptime(d + t[:8], "%Y%m%d%H:%M:%S")] += float(r["NASC"])
        hours = np.array(sorted(seen))
        w = []
        for r in rows:
            if r[0] == recorder:
                near = hours[abs(hours - when(r[1])).argmin()]
                if abs(near - when(r[1])) < datetime.timedelta(minutes=40):
                    w.append((seen[near], np.log(r[2]), r[1][:8]))
        print(f"  {place}: {len(hours)} hours, middle {np.median(list(seen.values())):.0f}")
        go_together(f"{place}, {recorder}", *zip(*w))

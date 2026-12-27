"""Looked at after both counts, without a vote: is it one recorder, a few males, the month, the loudness, the length?

    python3 after.py SEEN.csv INSIDE.csv LOTS.csv RECORDINGS.csv.gz        rows from rows.py: all nine places, the five recorders of plan.md, the lots of plan-places.md"""

import collections
import csv
import datetime
import gzip
import sys

import numpy as np

import count as C
import places

ENTRANCE, JORDAN = places.PLACES["entrance"], places.PLACES["jordan"]


def paced(path):
    """All whales with an even pace, 60 steady intervals or more: the row, and whether the strict reading gave a spacing"""
    for r in csv.DictReader(open(path)):
        if r["recorder"] == "BLE2019-705" and r["recording"] < "20191113":  # until then BLE2018-384 lay 89 m away and heard the same whales
            continue
        if r["fit"] and float(r["fit"]) >= 70 and float(r["steady"] or 0) >= 60 and r["uneven"] and 0.5 <= float(r["uneven"]) < 10:
            v = [float(r[k] or "nan") for k in ("pulses", "upper", "level", "beyond")]
            yield r, abs(v[1] - v[0]) <= 0.12 and abs(v[2] - v[0]) <= 0.08 and v[3] < 1


def rows(path):
    """Large whales of the strict reading: recorder, time, pace, spacing, loudness"""
    for r in csv.DictReader(open(path)):
        try:
            v = [float(r[k]) for k in ("interval", "steady", "uneven", "pulses", "fit", "upper", "level", "beyond", "loud")]
        except ValueError:
            continue
        if v[4] >= 70 and v[1] >= 60 and 0.5 <= v[2] < 10 and v[3] >= C.LARGE and abs(v[5] - v[3]) <= 0.12 and abs(v[6] - v[3]) <= 0.08 and v[7] < 1:
            yield r["recorder"], r["recording"], v[0], v[3], v[8]


def say(name, x):
    print(f"  {name}: {len(x)}, middle {np.median(x):.2f} s, 10 to 90% {np.percentile(x, 10):.2f} to {np.percentile(x, 90):.2f}, at 0.6 s or less {np.mean(np.array(x) <= 0.6):.0%}, at 0.8 or more {np.mean(np.array(x) >= 0.8):.0%}")


if __name__ == "__main__":
    chosen = {(r["recorder"], r["recording"]): r["source"] for r in csv.DictReader(gzip.open(sys.argv[4], "rt"))}
    every = [r for p in sys.argv[1:3] for r in rows(p) if r[0] in ENTRANCE + JORDAN]
    lots = [r for r in rows(sys.argv[3]) if chosen.get(r[:2]) == "drawn by lot" and r[0] in ENTRANCE + JORDAN]
    print("Large whales by recorder, recordings picked for their clicks")
    for k in ENTRANCE + JORDAN:
        say(k, [r[2] for r in every if r[0] == k])
    print("Drawn by lot")
    for k in ENTRANCE + JORDAN:
        say(k, [r[2] for r in lots if r[0] == k])
    print("Each spacing once: middle pace of all whales in a class of 0.1 ms, then these classes alike. A few males that come often count no more than one")
    for name, place in (("entrance", ENTRANCE), ("Jordan Basin", JORDAN)):
        g = collections.defaultdict(list)
        for r in every + lots:
            if r[0] in place:
                g[r[0], round(r[3], 1)].append(r[2])
        say(name + ", recorder and spacing", [np.median(v) for v in g.values()])
    print("By length")
    for a, b in ((5, 6), (6, 7), (7, 9)):
        x, y = ([r[2] for r in every + lots if r[0] in place and a <= r[3] < b] for place in (ENTRANCE, JORDAN))
        print(f"  {a} to {b} ms: entrance {np.median(x):.2f} s ({len(x)}), Jordan Basin {np.median(y):.2f} ({len(y)})")
    print("By loudness over the noise")
    for a, b in ((0, 16), (16, 18), (18, 21), (21, 25), (25, 70)):
        x, y = ([r[2] for r in every + lots if r[0] in place and a <= r[4] < b] for place in (ENTRANCE, JORDAN))
        print(f"  {a} to {b} dB: entrance {np.median(x):.2f} s ({len(x)}), Jordan Basin {np.median(y):.2f} ({len(y)})")
    print("By month")
    for m in range(1, 13):
        x, y = ([r[2] for r in every + lots if r[0] in place and int(r[1][4:6]) == m] for place in (ENTRANCE, JORDAN))
        print(f"  {m:2d}: entrance " + (f"{np.median(x):.2f} s ({len(x)})" if len(x) > 4 else f"({len(x)})") + ", Jordan Basin " + (f"{np.median(y):.2f} ({len(y)})" if len(y) > 4 else f"({len(y)})"))
    week = lambda r: datetime.datetime.strptime(r[1][:8], "%Y%m%d").date().isocalendar()[:2]
    x, y = (collections.defaultdict(list), collections.defaultdict(list))
    for r in every + lots:
        (x if r[0] in ENTRANCE else y)[week(r)].append(r[2])
    both = sorted(set(x) & set(y))
    d = [np.median(y[k]) / np.median(x[k]) for k in both]
    print(f"The same weeks: {len(both)} weeks with large whales at both, slower in Jordan Basin in {sum(v > 1 for v in d)}, middle of the ratios {np.median(d):.2f}")
    print("Every whale at 0.6 s or less, not only those whose spacing came back")
    for name, place, path, by_lot in (
        ("entrance, drawn by lot", ENTRANCE, sys.argv[3], True),
        ("Jordan Basin, drawn by lot", JORDAN, sys.argv[3], True),
        ("entrance", ENTRANCE, sys.argv[1], False),
        ("Virginia Canyons", ("VAC2018-510", "VAC2019-510"), sys.argv[1], False),
        ("inside the Gulf, five recorders of plan.md", tuple(places.PLACES["jordan"] + places.PLACES["second"]) + ("AEON5WIB-696",), sys.argv[2], False),
        ("Blake Escarpment", ("BLE2018-384", "BLE2019-705"), sys.argv[1], False),
        ("Savannah, Jacksonville, Hatteras, Wilmington", ("SAV2018-509", "SAV2019-679", "JAX2018-511", "JAX2020-495", "HAT2018-501", "HAT2019-378", "WIL2018-504", "WIL2019-532", "WIL2020-371"), sys.argv[1], False),
    ):
        v = [(ok, ok and float(r["pulses"]) >= C.LARGE) for r, ok in paced(path) if r["recorder"] in place and float(r["interval"]) <= C.FAST and (not by_lot or chosen.get((r["recorder"], r["recording"])) == "drawn by lot")]
        read, large = sum(a for a, _ in v), sum(b for _, b in v)
        print(f"  {name}: {len(v)}, spacing read once in {read}, 12 m or longer {large}: {large / max(read, 1):.0%} of those read, {large / max(len(v), 1):.0%} of all")

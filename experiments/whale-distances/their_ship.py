"""Is the ship where its own GPS says? python3 their_ship.py ANSWERS.csv RECORDER=TRACK.json[=HOURS] ... The rules are in their-ship/plan.md

ANSWERS.csv: from ships_unseen.py. TRACK.json: [time, latitude, longitude] of the survey ship, as in the tables of the owners. HOURS: to be added to these times for UTC, 0 if left out"""

import csv
import datetime
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
NEAR, FAR = 300, 3000  # m, nearer a small error of place turns the bearing, farther the ship is seldom heard over others
RIGHT = 5.0  # degrees


def turn(a):
    return (np.asarray(a) + 180) % 360 - 180


def places(track, site, seconds):
    """Bearing and distance (m) of the ship at these times, nan where the GPS has no point within a minute"""
    t = np.array([datetime.datetime.fromisoformat(p[0] + "+00:00").timestamp() for p in track])
    lat, lon = np.array([p[1:] for p in track]).T
    y = np.interp(seconds, t, lat) - float(site["latitude"])
    x = (np.interp(seconds, t, lon) - float(site["longitude"])) * np.cos(np.radians(float(site["latitude"])))
    k = np.searchsorted(t, seconds).clip(1, len(t) - 1)
    gone = np.minimum(abs(seconds - t[k - 1]), abs(seconds - t[k])) > 60
    far = 111200 * np.hypot(x, y)
    return np.where(gone, np.nan, np.degrees(np.arctan2(x, y)) % 360), np.where(gone, np.nan, far)


def number(rows, k):
    return np.array([float(r[k] or "nan") for r in rows])


def middle(x):
    return f"{np.median(x):.2f} in the middle, quarters {np.percentile(x, 25):.2f} to {np.percentile(x, 75):.2f}" if len(x) else "none"


if __name__ == "__main__":
    sites = {r["recorder"]: r for r in csv.DictReader((HERE / "recorders.csv").read_text().splitlines())}
    answers = list(csv.DictReader(pathlib.Path(sys.argv[1]).read_text().splitlines()))
    for recorder, file, *late in (a.split("=") for a in sys.argv[2:]):
        rows, track = [r for r in answers if r["recorder"] == recorder], json.loads(pathlib.Path(file).read_text())
        start = np.array([datetime.datetime.strptime(r["recording"] + "+0000", "%Y%m%dT%H%M%SZ%z").timestamp() for r in rows])
        seconds, heard = start + number(rows, "second"), number(rows, "compass")
        for hours in (0, 1, 2, -1, -2):  # with the way of the ship some hours off it must not fit
            side, far = places(track, sites[recorder], seconds + 3600 * (hours - float((late or [0])[0])))
            k = np.isfinite(heard) & (far >= NEAR) & (far <= FAR)
            off = turn(heard - side)[k]
            line = f"{recorder} {f'{hours:+d} hours' if hours else 'GPS as it is'}: {k.sum()} steps with a side and the ship {NEAR} to {FAR} m away"
            if k.any():
                line += f"; within {RIGHT:.0f} degrees {np.mean(abs(off) <= RIGHT):.0%}, within 15 {np.mean(abs(off) <= 15):.0%}; heard minus GPS {np.median(off):+.1f} in the middle"
                line += f", quarters {np.percentile(off, 25):+.1f} to {np.percentile(off, 75):+.1f}"
            print(line)
            if hours:
                continue
            print(
                f"  the ship is {np.nanmin(far):.0f} to {np.nanmax(far):.0f} m away; all steps with a side: within 15 degrees {np.mean(abs(turn(heard - side)[np.isfinite(heard) & np.isfinite(side)]) <= 15):.0%}"
            )
            true = np.isfinite(heard) & (abs(turn(heard - side)) <= 15)
            for name, some in (("steepness", true & np.isfinite(number(rows, "by_steepness"))), ("echoes", true & (number(rows, "echoes_found") == 1))):
                ratio = number(rows, "by_" + name)[some] / far[some]
                print(f"  distance by {name} over GPS: {middle(ratio)}, {some.sum()} steps")
                for a, b in ((0, 500), (500, 1000), (1000, 1500), (1500, 9000)):
                    q = ratio[(far[some] >= a) & (far[some] < b)]
                    if len(q):
                        print(f"    {a} to {b} m: {middle(q)}, {len(q)} steps")

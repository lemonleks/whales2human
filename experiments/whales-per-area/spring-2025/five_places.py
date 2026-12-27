"""Seen after the score: days with sperm whales at the five places of the Gulf of Maine, month by month, and the map there. python3 five_places.py > five-places.txt (and five-places.png)

NOAA's table, 2022 to April 2026: analyses of the University of New Hampshire and of JASCO, one minute in five or in nine. Only the numbers of days are kept. 48 days at AEON2 after the end
of the recorder (21 February 2024) stand there as days without whales and are left out here. The map as in ../map.py, with places of Georges and Wilkinson Basin as well"""

import collections
import csv
import datetime
import io
import pathlib
import urllib.request

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DAYS = "https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv"
MAP = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/ECMM_Sperm_whale.csv?density[(2008-01-16T00:00:00Z):1:(2008-12-16T00:00:00Z)][({}):1:({})][({}):1:({})]"
PLACES = {
    "AEON1": ("Entrance (Northeast Channel)", 42.3037, -65.9878),
    "AEON2": ("85 km inside", 42.8409, -66.7313),
    "AEON3": ("Georges Basin, west", 42.6214, -68.1435),
    "AEON4": ("Jordan Basin", 43.8063, -67.6801),
    "AEON5": ("Wilkinson Basin", 42.8664, -70.0636),
}
NEAR = 5.0  # km


def get(url):
    return urllib.request.urlopen(url.replace("[", "%5B").replace("]", "%5D"), timeout=120)


def chart(lat, lon):
    """The map within NEAR of a place, whales per 100 km2 for each month, as in ../map.py"""
    with get(MAP.format(lat - 0.1, lat + 0.1, lon - 0.13, lon + 0.13)) as f:
        rows = list(csv.DictReader(line for i, line in enumerate(io.TextIOWrapper(f)) if i != 1))
    lats, lons = (np.array(sorted({float(r[k]) for r in rows})) for k in ("latitude", "longitude"))
    value = {(int(r["time"][5:7]), float(r["latitude"]), float(r["longitude"])): float(r["density"]) for r in rows}
    x, y = np.meshgrid(np.linspace(-NEAR, NEAR, 201), np.linspace(-NEAR, NEAR, 201))
    inside = np.hypot(x, y) <= NEAR
    i = np.abs(lats[:, None] - (lat + y[inside] / 111.2)).argmin(0)
    j = np.abs(lons[:, None] - (lon + x[inside] / 111.2 / np.cos(np.radians(lat)))).argmin(0)
    return [np.mean([value[m, lats[a], lons[b]] for a, b in zip(i, j)]) for m in range(1, 13)]


if __name__ == "__main__":
    n, every = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(dict)
    with get(DAYS) as f:
        for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            place = next((p for p in PLACES if p in r["deployment_id"]), None)
            if place and r["species"] == "SPWH" and r["presence"] in "yn":
                d = datetime.date.fromisoformat(r["date"])
                if "2022-12_AEON2" in r["deployment_id"] and d > datetime.date(2024, 2, 21):
                    continue
                every[place][d] = max(every[place].get(d, False), r["presence"] == "y")
                for key in ((place, d.year, d.month), (place, 0, d.month)):
                    n[key][0] += r["presence"] == "y"
                    n[key][1] += 1
    early, late = (2, 3, 4, 5), (7, 8, 9, 10)
    both = set.intersection(*map(set, every.values()))
    print("Days with sperm whales, February to May and July to October")
    for p, (name, *_) in PLACES.items():
        say = lambda days, months: f"{sum(every[p][d] for d in days if d.month in months)} of {sum(d.month in months for d in days)}"
        years = "; ".join(f"{y}: {say([d for d in every[p] if d.year == y], early)} and {say([d for d in every[p] if d.year == y], late)}" for y in range(2022, 2027))
        print(f"  {name}: all {say(every[p], early)} and {say(every[p], late)}; on the days that all five have ({min(both)} to {max(both)}) {say(both, early)} and {say(both, late)} | {years}")
    fig, axes = plt.subplots(1, 5, figsize=(17, 3.7), sharex=True, gridspec_kw={"wspace": 0.5})
    for ax, (p, (name, lat, lon)) in zip(axes, PLACES.items()):
        c = chart(lat, lon)
        share = [n[p, 0, m][0] / n[p, 0, m][1] if n[p, 0, m][1] else np.nan for m in range(1, 13)]
        print(f"\n{name}: days with sperm whales of days listened to, by month. Last line: the map, whales per 100 km2")
        for year in sorted({k[1] for k in n if k[0] == p and k[1]}):
            print(f"  {year}  " + " ".join(f"{'/'.join(map(str, n[p, year, m])) if n[p, year, m][1] else '-':>6s}" for m in range(1, 13)))
        print("  all   " + " ".join(f"{'/'.join(map(str, n[p, 0, m])):>6s}" for m in range(1, 13)))
        print("  map   " + " ".join(f"{v:6.3f}" for v in c))
        print(f"  most on the map in month {int(np.argmax(c)) + 1}, fewest in {int(np.argmin(c)) + 1}; most days with whales in {int(np.nanargmax(share)) + 1}")
        ax.bar(range(1, 13), [100 * s for s in share], color="#d1495b", alpha=0.75)
        ax.set(title=name, xticks=range(1, 13), xticklabels="JFMAMJJASOND", ylim=(0, None))
        ax.tick_params(axis="y", colors="#d1495b")
        b = ax.twinx()
        b.plot(range(1, 13), c, color="#00798c", lw=2.2, marker="o", ms=3)
        b.set_ylim(0, None)
        b.tick_params(axis="y", colors="#00798c")
    fig.text(0.095, 0.5, "% of days with sperm whales heard (bars)", color="#d1495b", rotation=90, va="center", ha="right")
    fig.text(0.94, 0.5, "whales per 100 km² on the map (line)", color="#00798c", rotation=270, va="center", ha="left")
    fig.savefig(pathlib.Path(__file__).with_name("five-places.png"), dpi=100, bbox_inches="tight")

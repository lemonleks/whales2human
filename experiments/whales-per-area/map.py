"""The map of sperm whales used in the USA for permits, at our three places: whales per 100 km2 in a circle of 5 km around the recorder, by month, with its lower and upper limit (5 and 95%).
python3 map.py > map.csv

Roberts and others 2022, Density Model for Sperm Whale for the U.S. East Coast, version 8.1, Duke University, CC BY 4.0, https://seamap.env.duke.edu/models/Duke/EC/. A mean of 1998 to 2019. Read from
NOAA's copy, https://coastwatch.pfeg.noaa.gov/erddap/info/ECMM_Sperm_whale/index.html"""

import csv
import io
import urllib.request

import numpy as np

URL = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/ECMM_Sperm_whale.csv?"
PLACES = {"entrance": (42.3037, -65.9878), "85 km inside": (42.8409, -66.7313), "Jordan Basin": (43.8050, -67.6785)}
KINDS = ("density", "a_5_percent", "a_95_percent")
NEAR = 5.0  # km

if __name__ == "__main__":
    print("place,month,density,lower,upper")
    box = "[(2008-01-16T00:00:00Z):1:(2008-12-16T00:00:00Z)][(42.20):1:(43.90)][(-67.80):1:(-65.86)]"  # one request for all three, the server minds many
    with urllib.request.urlopen(URL + ",".join(k + box for k in KINDS).replace("[", "%5B").replace("]", "%5D"), timeout=120) as f:
        rows = list(csv.DictReader(line for i, line in enumerate(io.TextIOWrapper(f)) if i != 1))
    lats, lons = (np.array(sorted({float(r[k]) for r in rows})) for k in ("latitude", "longitude"))
    value = {(int(r["time"][5:7]), float(r["latitude"]), float(r["longitude"])): [float(r[k]) for k in KINDS] for r in rows}
    for place, (lat, lon) in PLACES.items():
        x, y = np.meshgrid(np.linspace(-NEAR, NEAR, 201), np.linspace(-NEAR, NEAR, 201))
        inside = np.hypot(x, y) <= NEAR
        i = np.abs(lats[:, None] - (lat + y[inside] / 111.2)).argmin(0)
        j = np.abs(lons[:, None] - (lon + x[inside] / 111.2 / np.cos(np.radians(lat)))).argmin(0)
        for month in range(1, 13):
            print(place, month, *(f"{v:.5f}" for v in np.mean([value[month, lats[a], lons[b]] for a, b in zip(i, j)], 0)), sep=",")

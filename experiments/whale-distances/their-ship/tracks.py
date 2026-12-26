"""The way of the survey ship, out of AEON's tables: python3 tracks.py FOLDER. Prints first and last time only, no place"""

import csv
import datetime
import hashlib
import io
import json
import pathlib
import sys
import urllib.request
import zipfile

FILES = {"JOB-Dec2022": 55316069, "NEC-Apr2025": 57810916}  # https://ndownloader.figshare.com/files/...


def points(rows):
    for r in rows:
        r = {k.strip(): v for k, v in r.items() if k}
        try:
            t = datetime.datetime.strptime(r["Date_M"].strip() + " " + r["Time_M"].strip().split(".")[0], "%Y%m%d %H:%M:%S")
            lat, lon = float(r["Lat_M"]), float(r["Lon_M"])
        except (KeyError, ValueError, AttributeError):  # cells without a place
            continue
        if 1 < lat < 90 and abs(lon) < 180:
            yield t, (lat, lon)


if __name__ == "__main__":
    for name, number in FILES.items():
        ask = urllib.request.Request(f"https://ndownloader.figshare.com/files/{number}", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(ask, timeout=120) as f, zipfile.ZipFile(io.BytesIO(f.read())) as z:
            way = {}
            for n in z.namelist():
                if n.lower().endswith(".csv") and "__MACOSX" not in n:
                    way.update(points(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig"))))
        times, target = sorted(way), pathlib.Path(sys.argv[1]) / f"{name}.json"
        target.write_text(json.dumps([[t.isoformat(), *way[t]] for t in times]))
        print(name, len(times), "points,", times[0], "to", times[-1], hashlib.sha256(target.read_bytes()).hexdigest())

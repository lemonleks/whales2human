"""On how many days were sperm whales detected at the two places inside the Gulf? python3 noaa_days.py > noaa-days.txt

A check from outside: another program (JASCO, University of New Hampshire), the same recorders. Their table by day is what NOAA's Passive Acoustic Cetacean Map shows (S-PACM in SOURCES.md:
counts only, no rows). It misses days: at the entrance it says "n" on 47 of the 78 days from 2022 to February 2024 on which #1675 found click trains. Days to 14 April 2025, as in draw.py"""

import csv
import io
import urllib.request

URL = "https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv"
PLACE = {"AEON2": "85 km inside", "AEON4": "Jordan Basin"}

if __name__ == "__main__":
    with urllib.request.urlopen(URL, timeout=120) as f:
        rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")))
    days = {}
    for r in rows:
        place = next((v for k, v in PLACE.items() if k in r["deployment_id"]), None)
        if place and r["species"] == "SPWH" and r["date"] < "2025-04-15" and r["presence"] in "yn":
            season = "June to November" if 6 <= int(r["date"][5:7]) <= 11 else "December to May"
            for key in ((place, season), (place, "all year")):
                days.setdefault(key, []).append(r["presence"] == "y")
    for (place, season), d in sorted(days.items()):
        print(f"{place}, {season}: {sum(d)} of {len(d)} days, {sum(d) / len(d):.1%}")

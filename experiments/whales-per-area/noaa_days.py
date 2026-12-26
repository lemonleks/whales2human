"""On how many days were sperm whales detected at the two places inside the Gulf? python3 noaa_days.py > noaa-days.txt
With `months` behind it: by month and by year, looked at after the count (noaa-months.txt)

A check from outside: another program (JASCO, University of New Hampshire), the same recorders. Their table by day is what NOAA's Passive Acoustic Cetacean Map shows (S-PACM in SOURCES.md:
counts only, no rows). It misses days: at the entrance it says "n" on 47 of the 78 days from 2022 to February 2024 on which #1675 found click trains. Days to 14 April 2025, as in draw.py"""

import csv
import io
import sys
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
            month = int(r["date"][5:7])
            spring = "April to June" if 4 <= month <= 6 else "July to March"
            after = ((place, f"month {month:2d}"), (place, spring), (place, f"{r['date'][:4]}, {spring}"))
            for key in after if "months" in sys.argv else ((place, season), (place, "all year")):
                days.setdefault(key, []).append(r["presence"] == "y")
    for (place, season), d in sorted(days.items()):
        print(f"{place}, {season}: {sum(d)} of {len(d)} days, {sum(d) / len(d):.1%}")
    if "months" in sys.argv:  # only days on which both places are in this table and in our comparison
        import pandas as pd
        from count import NO_WHALE
        from draw import STAY

        ours, said = {}, {}
        for place, recorders in (("85 km inside", ("AEON2-507", "AE22023-705", "AEON2ECS-507")), ("Jordan Basin", ("AEON4-504", "AEON4JOB-929"))):
            ours[place] = {f"{d:%Y-%m-%d}" for r in recorders for d in pd.date_range(*STAY[r][1:]) if f"{d:%Y%m%d}" not in NO_WHALE.get(r, ())}
            said[place] = {r["date"]: r["presence"] == "y" for r in rows if r["species"] == "SPWH" and r["presence"] in "yn" and PLACE.get(next((k for k in PLACE if k in r["deployment_id"]), "")) == place}
        both = set.intersection(*ours.values(), *map(set, said.values()))
        for name, some in (("all", both), ("April and May", {d for d in both if d[5:7] in ("04", "05")}), ("April to June", {d for d in both if d[5:7] in ("04", "05", "06")})):
            print(f"days that both places have here and in our comparison, {name}: {len(some)}, " + ", ".join(f"{place} {sum(said[place][d] for d in some)}" for place in said))

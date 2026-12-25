"""The hourly wind behind this study, as one small table. Added after the score, at the reviewer's request.

python3 -I wind_table.py unpack WIND     writes HZ.json ... HAT.json into the folder WIND, ready for the other programs
python3 -I wind_table.py compare WIND    compares the table with downloaded files (request: notes in plan.md)
python3 -I wind_table.py pack WIND       how wind.csv.gz was made from the seven downloaded files
Table: hour in UTC, then wind 10 m above the sea at each recorder, m/s, as delivered. ERA5, Hersbach and others,
Copernicus Climate Change Service, through Open-Meteo, CC BY 4.0. Only the layout was changed."""
import csv
import gzip
import io
import json
import os
import sys

SITES = "HZ OC NC BC WC NFC HAT".split()
TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wind.csv.gz")


def downloaded(folder):
    files = []
    for s in SITES:
        with open(os.path.join(folder, s + ".json")) as f:
            files.append(json.load(f)["hourly"])
    assert all(f["time"] == files[0]["time"] for f in files)
    return files[0]["time"], [f["wind_speed_10m"] for f in files]


def table():
    with gzip.open(TABLE, "rt", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["hour_utc"] + SITES
    return [r[0] for r in rows[1:]], [[float(r[j]) for r in rows[1:]] for j in range(1, 8)]


def main(what, folder):
    if what == "pack":
        hours, wind = downloaded(folder)
        text = io.StringIO()
        w = csv.writer(text, lineterminator="\n")
        w.writerow(["hour_utc"] + SITES)
        w.writerows([t, *(f"{v:.2f}" for v in row)] for t, *row in zip(hours, *wind))
        with open(TABLE, "wb") as f:
            f.write(gzip.compress(text.getvalue().encode(), 9, mtime=0))
    hours, wind = table()
    if what == "unpack":
        os.makedirs(folder, exist_ok=True)
        for s, v in zip(SITES, wind):
            with open(os.path.join(folder, s + ".json"), "x") as f:
                json.dump({"hourly": {"time": hours, "wind_speed_10m": v}}, f)
    print(f"{len(hours)} hours, {hours[0]} to {hours[-1]} UTC, {len(SITES)} recorders")
    if what != "unpack":
        t, down = downloaded(folder)
        for s, a, b in zip(SITES, wind, down):
            print(f"{s:4s}values that differ from the file: {sum(x != y for x, y in zip(a, b)) if t == hours else 'other hours'}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

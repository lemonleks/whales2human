"""Draws three-hunts.png for buzzes.md: python3 buzzes_picture.py [FOLDER with the recordings, else they are fetched]"""

import csv
import pathlib
import sys

import hunt
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
NAMES = "AEON4JOB-929_20230623T032100Z_184.77_+85.2", "BLE2018-384_20190208T062618Z_227.34_-52.1", "SAV2018-509_20190731T200141Z_519.08_-146.8"
rows = {r["buzz"]: r for r in csv.DictReader(open(HERE / "buzzes.csv"))}
f, ax = plt.subplots(3, 1, figsize=(13, 9.6), layout="constrained")
for a, name in zip(ax, NAMES):
    r = dict(rows[name])
    if len(sys.argv) > 1:
        r["recording"] = str(pathlib.Path(sys.argv[1]) / r["recording"].rsplit("/", 1)[1])
    hunt.draw(a, *hunt.beam(r, before=15, after=15))
    a.set(title=f"{r['place']}, {r['start_utc'][:10]}, {float(r['lasts_s']):.0f} s", ylabel="Hz", xlabel="" if a is not ax[-1] else "seconds from the start of the buzz")
f.savefig(HERE / "three-hunts.png", dpi=75)

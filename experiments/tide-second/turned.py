"""The ship rows of the Northeast Channel with the two level hydrophones exchanged, for the program of @abarsegov, which takes the bearings as growing clockwise.

  python3 turned.py FOLDER
  python3 ship_drift.py FOLDER stretches.csv      # https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/ship_drift.py"""

import csv
import gzip
import pathlib
import sys

OURS, OUT, THREE = pathlib.Path(__file__).resolve().parents[1] / "whale-minutes" / "gulf" / "ours", pathlib.Path(sys.argv[1]), {"2022", "2023", "2024"}
OUT.mkdir(exist_ok=True)
for name in ("ships-heard", "ships-passed"):
    with gzip.open(OURS / f"{name}.csv.gz", "rt") as f, gzip.open(OUT / f"{name}.csv.gz", "wt", newline="") as g:
        rows = csv.DictReader(f)
        out = csv.DictWriter(g, rows.fieldnames)
        out.writeheader()
        for r in rows:
            if r["recorder"] in THREE:
                out.writerow(r | ({"x": r["y"], "y": r["x"]} if name == "ships-heard" else {}))
rows = [r for r in csv.DictReader((OURS / "recorders.csv").open()) if r["recorder"] in THREE]
with (OUT / "recorders.csv").open("w", newline="") as f:
    out = csv.DictWriter(f, rows[0])
    out.writeheader()
    out.writerows(r | {"swapped": "yes", "x_cm": r["y_cm"], "y_cm": r["x_cm"], "toward": (90 - int(r["toward"])) % 360} for r in rows)

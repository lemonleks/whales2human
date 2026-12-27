"""The arms of the two recorders of Georges Basin by the rule of plan.md, written into the copy of the programs: python3 shape_georges.py WORK FOUND. No whale is looked at"""

import csv
import pathlib
import re
import sys

from draw_georges import STAY

MISS, APART, LEAST = 3.0, 3.5, 8  # %; cm between the two halves; recordings with loud clicks

if __name__ == "__main__":
    work, found = (pathlib.Path(x).resolve() for x in sys.argv[1:3])
    sys.path.insert(0, str(work / "whale-distances"))
    from places import listen  # noqa: F401  first, so that the two recorders are known

    import place

    table = work / "whale-distances/recorders.csv"
    with table.open(newline="") as f:
        rows = list(csv.DictReader(f))
    for r in STAY:
        said = place.arms((found, r))
        print(said)
        many = int(re.search(r"(\d+) recordings", said)[1])
        arms, good = [50.0] * 3, False
        if many >= LEAST:
            arms, odd, even = ([float(x) for x in re.findall(r"\d+\.\d", part)[:3]] for part in (said[12:].split(":")[0], *said.split("halves ")[1].split(";")[0].split(" and ")))
            good = float(re.search(r"([\d.]+)% now", said)[1]) <= MISS and max(abs(x - y) for x, y in zip(odd, even)) <= APART
        if not good:
            arms = [50.0] * 3
        print("  by the rule:", *arms, "cm" if good else "cm, because the fit is not good enough")
        for x in rows:
            if x["recorder"] == r:
                x["x_cm"], x["y_cm"], x["up_cm"] = arms
    with table.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

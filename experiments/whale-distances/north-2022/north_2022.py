"""Which way does the recorder look that lay 85 km inside the Gulf of Maine in 2022 (aeon2, AMAR507)? python3 north_2022.py

Rules and steps are those of ../../whale-minutes/ships.py (#3158), the numbers of the recorder those of recorders.csv: place and depth from the archive, arms from the clicks of whales in
160 recordings. Ship positions of 399 days, 7 January 2022 to 9 February 2023, all days that Marine Cadastre has. In 100 recordings one ship passed and no other was near. Of these the
two nearest of each ship and day were heard, 60 in all."""

import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "whale-minutes"))
import listen

with (HERE / "recorders.csv").open() as f:
    ROWS = {r["recorder"]: r for r in csv.DictReader(f)}
listen.recorders = lambda: ROWS
listen.ARRAYS = listen.arrays()
import ships

if __name__ == "__main__":
    ships.HERE = HERE
    ((name, some),) = ships.load().items()
    for how, mirrored in (("level hydrophones as at the recorders further south", False), ("the other way round", True)):
        row = ships.score(name, [p | {"bearing": ships.turn(90 - p["bearing"])} for p in some] if mirrored else some)
        print(
            f"{how}: "
            + " ".join(f"{k} {v}" for k, v in row.items() if v != "" and k != "recorder")
            + f" | north {'given' if ships.sure(row) else 'not given'} by the rule of ships.py",
            flush=True,
        )

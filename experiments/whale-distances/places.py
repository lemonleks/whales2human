"""The nine recorders of this folder take the place of the table of ../whale-minutes/listen.py. Import listen and ships from here: from places import listen, ships"""

import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "whale-minutes"))
import listen

with (HERE / "recorders.csv").open() as f:
    ROWS = {r["recorder"]: r for r in csv.DictReader(f)}
listen.recorders = lambda: ROWS
listen.ARRAYS = listen.arrays()
import ships  # noqa: F401

sys.path.insert(0, str(HERE))  # ../adeon has a rays.py too

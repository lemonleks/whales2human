"""Rebuild both the superseded and corrected joins from exported score rows."""

import hashlib
import sys
from pathlib import Path

import pandas as pd


def merge(mode, prefix):
    def read(v):
        a = pd.read_csv(Path(sys.argv[1]) / "compare" / v / mode / "cases.csv")
        assert not a.duplicated(["tag", "t"]).any()
        return a

    a, b = read("S19"), read("S01")
    if prefix:
        b = b.iloc[:399]
    z = a.merge(b, on=["tag", "t"], how="outer", suffixes=["19", "01"], indicator=True)
    z["paired"] = abs(z.start19 - z.start01) <= 0.001
    z["diff"] = z.g2101.fillna(0) - z.g2119.fillna(0)
    z["contrib"] = z.g2101.fillna(0) / len(b) - z.g2119.fillna(0) / len(a)
    z = z.sort_values("contrib", key=abs, ascending=False)
    payload = z.to_csv(index=False).encode()
    label = "obsolete" if prefix else mode
    print(label, len(z), z.contrib.sum(), hashlib.sha256(payload).hexdigest())
    if len(sys.argv) > 2:
        with (Path(sys.argv[2]) / (label + ".csv")).open("xb") as f:
            f.write(payload)


for name in ["motion", "strict", "output", "retrospective"]:
    merge(name, False)
merge("retrospective", True)

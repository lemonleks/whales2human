"""Compare rows, including identities. Allow small numeric solver differences."""

import csv
import math
import sys
import re
from pathlib import Path


def check(a, b):
    if a == b:
        return
    if not math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-10):
        raise ValueError((a, b))


def tokens(path):
    return re.findall(
        r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][+-]?\d+)?|[^\s\d.+-]+|\S", path.read_text()
    )


files = sorted(Path(sys.argv[1]).glob("*"))
assert len(files) == 16
for ref in files:
    name = ref.name
    actual = Path(name)
    if name.endswith("-nested.csv"):
        actual = Path(name.split("-")[0]) / "S19-nested.csv"
    if name.endswith(".csv"):
        with ref.open() as a, actual.open() as b:
            for x, y in zip(csv.reader(a), csv.reader(b), strict=True):
                for i, j in zip(x, y, strict=True):
                    check(i, j)
    else:
        for i, j in zip(tokens(ref), tokens(actual), strict=True):
            check(i, j)
    print("OK", name)

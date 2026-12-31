"""Check edge cases without any recorded target outcomes."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import propose as p


def view(seq):
    u = np.tile([1., 0., 0.], (len(seq), 1))
    return p.links.Marks(np.array(seq), u, u)


def trial(extra=(), d=11000, shift=0, start=0):
    t = [90000, 100000, 110000, 120000, 130000]
    w = [n+shift for n in t]
    w[0] += start
    marks = {"A": view(t+list(extra)), "B": view(w+[w[-1]+d])}
    _, chosen = p.select(marks)
    return [dict(zip(p.COLUMNS.split(), p.propose(item, marks), strict=True)) for item in chosen]


def main():
    row, = trial()
    assert row == trial([141000, 151000])[0] == trial([142000])[0]
    assert row["transfer"] == 141000 and row["mirror"] == 139000
    assert row["median"] == row["trend"] == row["last"] == row["mean"] == 140000
    assert trial(d=12000)[0]["transfer"] == 142000
    assert trial(d=12001)[0]["transfer"] == trial(d=7000)[0]["transfer"] == ""
    assert trial(start=96) and not trial(start=97)
    assert trial(shift=32000) and not trial(shift=32001)
    assert p.centers((0, 10000, 21000, 33000, 46000), 13500)[4] == 60000
    t = [90000, 100000, 110000, 120000, 130000]
    for delay in (191999, 192000):
        marks = {k: view(t+[n+delay for n in t]) for k in "AB"}
        _, accepted = p.select(marks)
        assert len(accepted) == 1+(delay == 192000) and accepted[0][2:4] == ("A", "B")
    print("Clock offsets, future target marks, timing and non-overlap checks passed")


if __name__ == "__main__":
    main()

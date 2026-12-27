"""One line for each whale that was followed, with its pace and the spacing of its pulses, from what listen.py kept. No sound is needed.

    python3 rows.py FOUND OUT.csv [PROCESSES]        FOUND/RECORDER/*.npz from ../whale-minutes/listen.py, recorders of the Gulf of Maine as in recorders.csv
    python3 rows.py published OUT.csv                the same columns from the tables of T-2986, ../whale-minutes"""

import csv
import glob
import gzip
import multiprocessing
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = ["recorder", "recording", "whale", "bearing", "interval", "steady", "uneven", "loud", "pulses", "fit"]
MORE = ["upper", "level", "beyond"]


def published():
    minutes = HERE.parent / "whale-minutes"
    for p in sorted(glob.glob(str(minutes / "whales" / "*.csv.gz"))):
        name = pathlib.Path(p).name.removesuffix(".csv.gz")
        fit = {r["recording"]: r["fit"] for r in csv.DictReader(gzip.open(minutes / "recordings" / f"{name}.csv.gz", "rt"))}
        for r in csv.DictReader(gzip.open(p, "rt")):
            yield [name, *(r[k] for k in OUT[1:-1]), fit[r["recording"]], "", "", ""]


def closer(z, spacing):
    """The same print read again: from the upper hydrophone alone, from the three level ones, and the highest peak from 9 to 12.4 ms as a share of that at the spacing"""
    q = length.LAG[length.KEEP] * 1e3
    wide = int(1.2 / (q[1] - q[0])) | 1

    def lift(m):
        return m - length.median_filter(m, wide)

    for k in z.files:
        if k.startswith("pulses"):
            c = z[k].astype(float)
            c = c / np.median(c[..., q > 5], axis=-1, keepdims=True)
            s, _, clear = length.spacing(c)
            if clear and abs(s - spacing) < 0.006:
                m = lift(c.mean((0, 1)))
                far = m[(q > 9) & (q < 12.4)].max() / m[abs(q - s) < 0.1].max()
                return [f"{length.peak(lift(c.mean(0)[0]))[0]:.2f}", f"{length.peak(lift(c.mean(0)[1:].mean(0)))[0]:.2f}", f"{far:.2f}"]
    return ["", "", ""]


def one(path):
    out, *_ = tables.one((path.parent.name, path.name.removesuffix(".npz"), path))
    fit = dict(zip(tables.COLUMNS["recordings"], out["recordings"][0].split(",")))["fit"]
    rows = [dict(zip(tables.COLUMNS["whales"], r.split(","))) for r in out["whales"]]
    with np.load(path) as z:
        return [[path.parent.name, *(r[k] for k in OUT[1:-1]), fit, *(closer(z, float(r["pulses"])) if r["pulses"] else ["", "", ""])] for r in rows]


if sys.argv[1:] and sys.argv[1] != "published":
    sys.path.insert(0, str(HERE.parent / "whale-minutes"))
    import listen

    with (HERE / "recorders.csv").open() as f:
        ROWS = listen.recorders() | {r["recorder"]: r for r in csv.DictReader(f)}
    listen.recorders = lambda: ROWS
    listen.ARRAYS = listen.arrays()
    import length
    import numpy as np
    import tables

if __name__ == "__main__":
    if sys.argv[1] == "published":
        rows = list(published())
    else:
        with multiprocessing.Pool(int(sys.argv[3]) if sys.argv[3:] else 2) as pool:
            rows = [r for some in pool.imap(one, sorted(pathlib.Path(sys.argv[1]).glob("*/*Z.npz")), chunksize=8) for r in some]
    with open(sys.argv[2], "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([OUT + MORE, *rows])
    print(len(rows), "whales")

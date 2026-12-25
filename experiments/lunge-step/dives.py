"""The dives of the 15 tags as a small table, so that the scores can be counted from the lunge archive alone (319 KB, not 6 GB).
Asked for by @DenisSergeevitch in review of #2749.

python3 dives.py write FOLDER dives.csv            # from the depth files of depth.py, by the rule of rows.py
python3 dives.py same  FOLDER dives.csv            # does the table give exactly the rows that the depth files give?
python3 dives.py read  LUNGES dives.csv [WORLDS]   # the planned count of again.py, part 3, without any depth file

LUNGES is a folder with the unpacked AntarcticfeedingIndices.zip. A dive lasts from the first sample below 2 m to the first above it and
reaches 5 m or more. record_start is the first moment of the tag's record as a Matlab day number (days, by the tag's own clock). start_s
and end_s count from there, on the grid of 0.1 s; a lunge LungeI of the archive lies at (LungeI - 1) / 10. start and end are the same
moments as clock time, for reading only."""
import csv
import datetime as dt
import glob
import os
import sys

import numpy as np
import scipy.io as sio

import rows as R

CREDIT = ("# Dives derived from the depth records of Cade, Kahane-Rapport, Gough, Bierlich, Linsky, Calambokidis, Johnston, Goldbogen and Friedlaender (2022), Minke data, version 6, "
          "Stanford Digital Repository, https://purl.stanford.edu/pm378wm1385 (S2749M). Changed: only starts and ends of dives are kept. This table: CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/")
TAGS = sorted({n for e in R.EVENTS for n in e[3].split()})


def clock(day, s):
    return (dt.datetime.fromordinal(int(day) - 366) + dt.timedelta(seconds=(day % 1) * 86400 + s)).isoformat(sep=" ", timespec="milliseconds")


def write(folder, path):
    n = 0
    with open(path, "w", newline="") as f:
        f.write(CREDIT + "\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow("tag record_start start_s end_s start end".split())
        for name in TAGS:
            day = float(np.load(os.path.join(folder, "depth", name + ".npz"))["t0"])
            for a, b in R.whale(folder, name)["dives"]:
                a, b = (round(float(v) - day * 86400, 1) for v in (a, b))
                w.writerow([name, repr(day), a, b, clock(day, a), clock(day, b)])
                n += 1
    print(n, "dives of", len(TAGS), "tags")


def from_table(path):
    """a stand-in for rows.whale: the same lunges and dives without a depth file. Depths of lunges are not known"""
    with open(path, newline="") as f:
        f.readline()
        table = list(csv.DictReader(f))

    def whale(folder, name):
        m = sio.loadmat(glob.glob(os.path.join(folder, "**", name + "_lunges.mat"), recursive=True)[0], squeeze_me=True)
        q = [r for r in table if r["tag"] == name]
        t0 = float(q[0]["record_start"]) * 86400
        at = lambda s: t0 + np.round(np.array(s, float) * 10) / 10.0
        t = at((np.sort(np.atleast_1d(m["LungeI"]).astype(int)) - 1) / 10.0)
        return dict(t=t, d=np.full(len(t), np.nan), dives=np.c_[at([r["start_s"] for r in q]), at([r["end_s"] for r in q])], file=np.sort(np.atleast_1d(m["LungeDN"]).astype(float)) * 86400)
    return whale


if __name__ == "__main__":
    what, folder, path = sys.argv[1:4]
    if what == "write":
        write(folder, path)
    elif what == "same":
        old, cache = R.load(folder)
        R.whale = from_table(path)
        new, again = R.load(folder)
        ok = all(np.array_equal(cache[k][v], again[k][v]) for k in cache for v in ("t", "dives"))
        pairs = [(p, q) for e, f in zip(old, new) for p, q in zip(e["rows"], f["rows"])]
        ok &= [len(e["rows"]) for e in old] == [len(e["rows"]) for e in new] and all(np.array_equal(p[k], q[k]) for p, q in pairs for k in ("a", "b"))
        print("identical lunges and dives of", len(cache), "tags and", len(pairs), "common dives:", bool(ok))
        print("lunge times of the archive's own column LungeDN differ by at most %.6f s" % max(np.abs(w["t"] - w["file"]).max() for w in again.values()))
    else:
        from step import LAGS, groups, test
        R.whale = from_table(path)
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 4999
        data, _ = R.load(folder)
        print("best shift up to 5 s, a gap of exactly 2.0 s counts;", n, "worlds")
        for g, p in sorted(groups(data).items()):
            if g in "3456":
                o = test(p, n, np.random.default_rng(2749), 2.001, LAGS)
                print("  group %s dives %3d inner %4d real %.3f |" % (g, o["dives"], o["total"], o["real"]), " | ".join("%s %.3f tied %+.4f p %.4f" % (k, o[k]["chance"], o[k]["tied"], o[k]["p"]) for k in ("order", "shape")), flush=True)

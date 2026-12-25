"""Asked after the score: the score without tracks at whose delay clicks go on after the end, at half the rate of the last minute or more. Such an
end may be a cut by the program, or a second whale at the same angle.

    python3 silent.py count FOLDER OUT     from the click tables: ends.csv, clicks at the delay of every track before and after its end
    python3 silent.py score OUT            silent.txt, from OUT.csv, OUT-moments.csv.gz and ends.csv alone, no sound"""

import csv
import sys
from multiprocessing import Pool

import numpy as np

import score

HERE = score.os.path.dirname(score.os.path.abspath(__file__))
COLUMNS = ["before_120_60", "before_60_0", "after_1_60", "after_60_120", "after_120_180"]


def count(folder, out):
    import seam

    seam.FOLDER = folder
    F = score.load(out)
    with Pool(4) as p:
        R = dict(p.map(seam.f, [f[0] for f in F], chunksize=1))
    with open(HERE + "/ends.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "last", "delay", *COLUMNS])
        for r in csv.DictReader(open(out + ".csv")):
            o = next(o for o in R[r["date"]] if abs(o[-1] - float(r["last"])) < 0.06 and abs(o[6] - float(r["delay"])) < 0.5)
            w.writerow([r["date"], r["last"], r["delay"], *(int(v) for v in o[1:6])])


def main(out):
    # score.load() keeps the order of rows within a day and sorts the days, as here
    E = {}
    for r in csv.DictReader(open(HERE + "/ends.csv")):
        E.setdefault(r["date"], []).append((float(r["last"]), int(r["after_1_60"]) / max(int(r["before_60_0"]), 1)))
    for most in (0.7, 0.5, 0.3):
        G, n = [], 0
        for d, s, x, y, z, f, b, w in score.load(out):
            assert [e[0] for e in E[d]] == list(y)
            k = np.array([e[1] for e in E[d]]) < most
            n += (~k).sum()
            if k.any():
                G.append((d, s, x[k], y[k], z[k], f[k], score.blocks(x[k]), w))
        print(
            f"clicks go on at {most:.0%} of the rate or more: {n} tracks left out.", score.text(score.result(*score.tables(G), [g[1] for g in G])), flush=True
        )


if __name__ == "__main__":
    count(*sys.argv[2:4]) if sys.argv[1] == "count" else main(sys.argv[2])

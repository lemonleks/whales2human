"""Are the three humps in the intervals between clicks three kinds of whales, or the rule that picks the clicks?

    python3 humps.py TABLES [PICTURE.png] [PROCESSES]

presence.R rounds every interval to a quarter of a second and keeps rows of six that round to the same. So a interval near 0.625 s, on the border between two quarters, is lost more easily than one near 0.5 or 0.75 s. Here the same rule runs on all the authors' tables, then once more with its borders moved by an eighth of a second, and then a rule without borders: six intervals in a row that differ by less than a quarter of a second between the shortest and the longest. TABLES is the folder data/BLED of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4.
"""

import pathlib
import sys
from multiprocessing import Pool

import numpy as np

LEAST, LOW, HIGH = 6, 0.4, 2.125
STRIP = np.arange(0.4, 2.151, 0.025)


def table(path):
    return np.array([float(r.split("\t")[3]) for r in path.read_text().splitlines() if "\tSpectrogram 1\t" in r])


def same_quarter(g, move):
    """Rows of six or more in one quarter of a second. With move 0 the quarters stand round 0.5, 0.75, ... as in presence.R"""
    q = np.where(g >= LOW, np.rint((g + move) / 0.25), -1)
    q[(q < round((0.5 + move) / 0.25)) | (q > round((2 + move) / 0.25))] = -1
    a = np.flatnonzero(np.r_[True, q[1:] != q[:-1]])
    long = np.diff(np.r_[a, len(q)])
    return g[(np.repeat(long, long) >= LEAST) & (q >= 0)]


def close(g):
    """Rows of six within a quarter of a second, wherever it lies"""
    if len(g) < LEAST:
        return g[:0]
    w = np.lib.stride_tricks.sliding_window_view(np.where((g >= LOW) & (g <= HIGH), g, np.nan), LEAST)
    ok = w.max(axis=1) - w.min(axis=1) < 0.25
    keep = np.zeros(len(g), bool)
    for i in range(LEAST):
        keep[i : i + len(ok)] |= ok
    return g[keep]


def one(path):
    g = np.diff(table(path))
    return [np.histogram(x, STRIP)[0] for x in (same_quarter(g, 0), same_quarter(g, 0.125), close(g))]


if __name__ == "__main__":
    files = sorted(pathlib.Path(sys.argv[1]).rglob("MARS-*.txt"))
    with Pool(int(sys.argv[-1]) if sys.argv[-1].isdigit() else 3) as pool:
        h = np.array(pool.map(one, files, chunksize=20)).sum(axis=0)
    print(len(files), "days. Intervals within 25 ms of")
    print("rule                      0.500    0.625    0.750    0.875    1.000    1.125 s     all")
    for name, x in zip(("as in presence.R", "borders moved by 0.125 s", "no borders"), h):
        print(f"{name:24}", *(f"{x[(i := int(round((c - 0.4) / 0.025))) - 1 : i + 1].sum():8,}" for c in (0.5, 0.625, 0.75, 0.875, 1, 1.125)), f"{x.sum():10,}")
    if len(sys.argv) > 2 and sys.argv[2].endswith(".png"):
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
        for x, name, colour, line in zip(
            h,
            ("the rule of the paper: quarters round 0.5, 0.75, 1 s", "the same rule, its borders moved by an eighth of a second", "six intervals within a quarter of a second, no borders"),
            ("#2b6cb0", "#c05621", "0.35"),
            ("-", "-", "--"),
        ):
            ax.plot(STRIP[:-1] + 0.0125, x / 1000, color=colour, ls=line, lw=1.8, label=name)
        ax.set(xlabel="from one click to the next, s", ylabel="thousand intervals in 25 ms", xlim=(0.4, 1.6), ylim=(0, None))
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False)
        fig.savefig(sys.argv[2], dpi=110)

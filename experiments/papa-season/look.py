"""Pictures of marked and of other pieces for readers who are not told which is which

python3 look.py draw NAME WORK N        WORK/NAME/01.png and so on: of each of the two seasons in pieces-NAME.csv.gz N marked pieces and N others with like noise. The key goes to WORK/NAME-key.csv, beside the folder
python3 look.py told NAME WORK          the answers of the readers, WORK/NAME/*.csv with the head number,answer, against the key: looks-NAME.csv
"""

import pathlib
import sys
import zlib

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# isort: split
import read
import season

# isort: split
import ear5

LONG = 20  # seconds in a picture


def choose(name, n):
    """For spring and autumn, or summer and winter: n marked pieces of n files by the checksum of their names, and for each the other piece of the season with the nearest noise, out of 40 n by the same rule. Then all in one shuffled row"""
    q, _ = season.pieces(name)
    q["key"] = [zlib.crc32(f"look/{b}/{p}".encode()) for b, p in zip(q.begin, q.piece)]
    q["half"] = np.where(q["at"].dt.month.isin((3, 4, 5, 6, 7, 8)), "warm", "cold")
    taken = []
    for _, g in q[q.season != season.SHORT].sort_values("key").groupby("half"):
        a = g[g.mark == 1].drop_duplicates("begin").head(n)
        rest = g[(g.mark == 0) & ~g.begin.isin(a.begin)].drop_duplicates("begin").head(40 * n)
        taken.append(a)
        for noise in a.noise:
            k = (rest.noise - noise).abs().idxmin()
            taken.append(rest.loc[[k]])
            rest = rest.drop(k)
    both = pd.concat(taken).sort_values("key", key=lambda k: k % 9973, ignore_index=True)
    both["number"] = np.arange(1, len(both) + 1)
    return both


def picture(x, start, out):
    """20 s of sound: its spectrum over time, and the 24 loudest sounds of it one under the other"""
    fs = ear5.FS
    y = ear5.ear.signal.sosfiltfilt(ear5.ear.signal.butter(4, 100, "high", fs=fs, output="sos"), x)
    y = y[int(start * fs) : int((start + LONG) * fs)]
    fig, a = plt.subplot_mosaic("AAA;BBC", figsize=(11, 7), layout="constrained", height_ratios=(1.3, 1))
    f, t, S = ear5.ear.signal.spectrogram(y, fs, nperseg=64, noverlap=48, nfft=128)
    S = 10 * np.log10(S + 1e-6)
    S -= np.median(S, axis=1, keepdims=True)
    a["A"].imshow(S, origin="lower", aspect="auto", extent=(0, LONG, 0, fs / 2), cmap="magma", vmin=0, vmax=18)
    a["A"].set(xlabel="seconds", ylabel="Hz")
    e = ear5.ear.loud(y, ms=1)
    peaks, h = ear5.ear.signal.find_peaks(ear5.ear.loud(y), height=0, distance=int(0.05 * fs))
    k = np.sort(peaks[np.argsort(h["peak_heights"])[::-1][:24]])
    k = k[(k > 60) & (k < len(e) - 160)]
    m = np.array([e[i - 40 : i + 130] / e[i - 40 : i + 130].max() for i in k])
    a["B"].imshow(m, aspect="auto", extent=(-8, 26, len(m), 0), cmap="magma", vmin=0, vmax=1)
    a["B"].set(xlabel="milliseconds from the loudest moment", ylabel="sounds, in the order of time")
    a["C"].plot(np.linspace(-8, 26, 170), m.mean(0), color="#334155")
    a["C"].set(xlabel="milliseconds", ylabel="their mean", ylim=(0, 1))
    fig.savefig(out, dpi=80)
    plt.close(fig)


def draw(name, work, n):
    q, folder = choose(name, int(n)), read.outside(pathlib.Path(work) / name)
    files = read.listed(name[:2]).set_index("begin")
    for r in q.itertuples():
        x = read.sound(files.name[r.begin], files.generation[r.begin], files.bytes[r.begin]).astype(float)[r.piece * 200 * read.FS : (r.piece + 1) * 200 * read.FS]
        x -= np.median(x)
        rng = np.random.default_rng(r.key)
        start = rng.uniform(0, 200 - LONG)
        if r.mark:
            t, h, _, rows = ear5.ear.trains(x)
            k = max((k for s, k in rows if len(k) == r.clicks and abs(s - r.score) < 0.06), key=len)
            many = [((t[k] >= s) & (t[k] < s + LONG)).sum() for s in np.arange(0, 181)]
            start = float(np.argmax(many))
        picture(x, start, folder / f"{r.number:02d}.png")
        q.loc[q.number == r.number, "from_s"] = round(start, 1)
    q[["number", "begin", "piece", "from_s", "half", "mark", "noise", "score", "clicks", "interval", "over", "level"]].to_csv(pathlib.Path(work) / f"{name}-key.csv", index=False)
    print(len(q), "pictures")


def told(name, work):
    key = pd.read_csv(pathlib.Path(work) / f"{name}-key.csv")
    for f in sorted((pathlib.Path(work) / name).glob("*.csv")):
        a = pd.read_csv(f).set_index("number").answer
        key[f.stem] = key.number.map(a)
        print(f.stem, pd.crosstab([key.half, key.mark.map({1: "marked", 0: "other"})], key[f.stem]).to_string(), sep="\n")
    key.to_csv(HERE / f"looks-{name}.csv", index=False)


HERE = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    {"draw": draw, "told": told}[sys.argv[1]](*sys.argv[2:])

"""Pictures of minutes with and without a loud whale, for readers who are not told which is which.

python3 look.py draw FOLDER N [development]   FOLDER/01.png and so on: N minutes of different starts with a whale that counts, N without any, half of each before the
                                              shots and half with them. The key goes beside the folder, to FOLDER-key.csv
                                              N is 24 for the trial stations and 48 for the test stations, fixed before the count
python3 look.py told FOLDER [development]     the answers of the readers, FOLDER/*.csv with the head number,answer, against the key: looks.csv
"""

import csv
import gzip
import pathlib
import sys

import matplotlib
import numpy as np
from scipy import signal

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# isort: split
import loud
import starts as s

g = s.g
LONG = 20.0  # s in a picture


def choose(name, n):
    """By lot: for each of the two sides n/2 minutes with a whale that counts and n/2 without a whale, all of different starts."""
    with gzip.open(s.HERE / f"minutes{name}.csv.gz", "rt") as f:
        rows = list(csv.DictReader(f))
    rng, out, used = np.random.default_rng([s.SEED, 3]), [], set()
    order = [rows[i] for i in rng.permutation(len(rows))]
    for after in (False, True):
        for mark in (True, False):
            some = 0
            for r in order:
                start = r["station"], r["day"], r["clock"]
                strong = r["whale"] != "" and float(r["whale"]) >= float(r["sea"]) + s.LOUD
                if some < n // 2 and start not in used and (int(r["place"]) >= 0) == after and (strong if mark else r["whale"] == ""):
                    out.append(r | {"mark": int(mark)})
                    used.add(start)
                    some += 1
    return [out[i] for i in rng.permutation(len(out))]


def files(stations):
    """The name of each recording of each start."""
    where, loud.donors = {}, lambda folder: [()]  # no whale is laid here
    for head, names, *_ in (job for _, job in loud.jobs(stations, None)):
        where |= {(head["station"], head["day"], head["clock"], place - s.SIDE): n for place, n in enumerate(names)}
    return where


def picture(x, rate, begin, out):
    """The sound over time, and its 24 loudest moments one under the other."""
    y = signal.sosfiltfilt(signal.butter(4, 300, "high", fs=rate, output="sos"), x)[int(begin * rate) : int((begin + LONG) * rate)]
    fig, a = plt.subplot_mosaic("AAA;BBC", figsize=(11, 7), layout="constrained", height_ratios=(1.3, 1))
    f, t, p = signal.spectrogram(y, rate, nperseg=96, noverlap=72, nfft=192)
    p = 10 * np.log10(p + 1e-14)
    a["A"].imshow(p - np.median(p, axis=1, keepdims=True), origin="lower", aspect="auto", extent=(0, LONG, 0, rate / 2), cmap="magma", vmin=0, vmax=18)
    a["A"].set(xlabel="seconds", ylabel="Hz", ylim=(1000, rate / 2))  # below that the shots would tell the side
    z = np.abs(signal.hilbert(signal.sosfiltfilt(signal.butter(4, (2000, 3800), "band", fs=rate, output="sos"), y)))
    z = np.convolve(z, np.ones(8) / 8, "same")
    left, right = int(0.008 * rate), int(0.026 * rate)
    peaks, h = signal.find_peaks(z, height=0, distance=int(0.05 * rate))
    keep = (peaks > left) & (peaks < len(z) - right)
    k = np.sort(peaks[keep][np.argsort(h["peak_heights"][keep])[::-1][:24]])
    m = np.array([z[i - left : i + right] / z[i] for i in k])
    a["B"].imshow(m, aspect="auto", extent=(-8, 26, len(m), 0), cmap="magma", vmin=0, vmax=1)
    a["B"].set(xlabel="milliseconds from the loudest moment", ylabel="sounds, in the order of time")
    a["C"].plot(np.linspace(-8, 26, m.shape[1]), m.mean(axis=0), color="#334155")
    a["C"].set(xlabel="milliseconds", ylabel="their mean", ylim=(0, 1))
    fig.savefig(out, dpi=80)
    plt.close(fig)


def draw(folder, n, name):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True)
    where, key = files(s.DEVELOPMENT if name else s.STATIONS), []
    for number, r in enumerate(choose(name, int(n)), 1):
        file, i = where[r["station"], r["day"], r["clock"], int(r["place"])], int(r["minute"])
        x, rate = g.read(file)
        _, (t, env) = g.levels(x, rate)
        w = g.pieces(t)[i]
        begin = np.random.default_rng([s.SEED, 4, number]).uniform(0, t[w][-1] - t[w][0] - LONG)
        if r["mark"]:
            tc = loud.whale(t[w], env[w], g.number(file) + i)[0] - t[w][0]
            first = np.arange(0, t[w][-1] - t[w][0] - LONG)
            begin = float(first[np.argmax([((tc >= a) & (tc < a + LONG)).sum() for a in first])])
        picture(np.asarray(x, float), rate, t[w][0] + begin, folder / f"{number:02d}.png")
        key.append([number, r["mark"], r["station"], r["day"], r["clock"], r["place"], i, round(begin, 1), r["sea"], r["background"], r["whale"], file])
    with open(f"{folder}-key.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("number mark station day clock place minute from_s sea background whale file".split())
        w.writerows(key)
    print(len(key), "pictures")


def told(folder, name):
    rows = list(csv.DictReader(open(f"{folder}-key.csv")))
    for f in sorted(pathlib.Path(folder).glob("*.csv")):
        answers = {int(r["number"]): r["answer"].strip() for r in csv.DictReader(open(f))}
        for r in rows:
            r[f.stem] = answers[int(r["number"])]
        for mark, words in (("1", "with a loud whale"), ("0", "without a whale")):
            for after, side in ((False, "before the shots"), (True, "with shots")):
                some = [r[f.stem] for r in rows if r["mark"] == mark and (int(r["place"]) >= 0) == after]
                print(f"{f.stem}, {words}, {side}: " + ", ".join(f"{some.count(a)} {a}" for a in ("row", "none", "cannot tell")))
    with open(s.HERE / f"looks{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    name = "-development" if rest[-1:] == ["development"] else ""
    rest = rest[:-1] if name else rest
    if step == "draw" and len(rest) == 2:
        draw(*rest, name)
    elif step == "told" and len(rest) == 1:
        told(*rest, name)
    else:
        raise SystemExit(__doc__)

"""Is it louder in the minute before one with a buzz, if one has a single hydrophone and does not know which clicks are whose? Blake Escarpment, after the counts, so exploratory

    python3 louder.py SOUND     SOUND: the recordings that have a buzz for both readers

Loudness of a minute at one hydrophone: 2.5 to 7.4 kHz, energy in each millisecond, the highest one in each half second, the middle of these 120 over the middle of all, in dB. Compared are the
minutes of one and the same recording, in pairs, none used twice: the first of two without a buzz in the second against the first of two with one"""

import collections
import multiprocessing
import pathlib
import sys

import numpy as np
import soundfile
from scipy.signal import butter, sosfiltfilt

from far import HERE, drawn, table

FS, RECORDERS = 16000, ("BLE2018-384", "BLE2019-705")
BAND = butter(4, (2500, 7400), "band", fs=FS, output="sos")


def loudness(path):
    """For each minute and each hydrophone"""
    x, rate = soundfile.read(path, always_2d=True, dtype="float32")
    assert rate == FS
    out = []
    for m in range(len(x) // (60 * FS)):
        e = (sosfiltfilt(BAND, x[m * 60 * FS:(m + 1) * 60 * FS], axis=0) ** 2).reshape(-1, 16, 4).mean(1)
        out.append(10 * np.log10(np.median(e.reshape(120, -1, 4).max(1), axis=0) / np.median(e, axis=0)))
    return np.array(out)


def main(sound):
    links = {r["buzz"].rsplit("_", 2)[0]: r["recording"].rsplit("/", 1)[1] for r in table(HERE / "buzzes.csv") if r["recorder"] in RECORDERS and r["both_say_buzz"] == "yes"}
    buzz = {(r["buzz"].rsplit("_", 2)[0], int(float(r["second_in_recording"]) // 60)) for r in table(HERE / "buzzes.csv") if r["both_say_buzz"] == "yes"}
    names = sorted(links)
    with multiprocessing.Pool(6) as pool:
        got = pool.map(loudness, [pathlib.Path(sound) / links[n] for n in names])
    crowd = collections.defaultdict(set)
    for rec in RECORDERS:
        side = {(r["recording"], r["whale"]): r["bearing"] for r in table(HERE.parent / "whale-minutes" / "whales" / f"{rec}.csv.gz")}
        for r in table(HERE.parent / "whale-minutes" / "minutes" / f"{rec}.csv.gz"):
            if int(r["clicks"]):
                crowd[f"{rec}_{r['recording']}", int(r["minute"])].add(side[r["recording"], r["whale"]])
    rows = [(n, m, v[m], (n, m + 1) in buzz, len(crowd[n, m]), (n, m) in buzz) for n, v in zip(names, got) for m in range(0, len(v) - 1, 2)]

    def tell(text, use, ok=lambda r: True):
        d, day = [], []
        for n in names:
            a, b = ([use(r) for r in rows if r[0] == n and r[3] is q and ok(r)] for q in (True, False))
            if a and b:
                d.append(np.mean(a, axis=0) - np.mean(b, axis=0))
                day.append(n.split("_")[1][:8])
        d, take = np.array(d).reshape(len(d), -1), drawn(np.array(day))
        m = (take[:, :, None] * d[:, None]).sum(0) / take.sum(0)[:, None]
        each = m.mean(1)
        print(f"   {text}: {each[0]:+.2f} ({np.percentile(each[1:], 2.5):+.2f} to {np.percentile(each[1:], 97.5):+.2f}), {len(d)} recordings on {len(set(day))} dates, more in {np.sum(d.mean(1) > 0)} of them" + (", each hydrophone " + ", ".join(f"{q:+.2f}" for q in m[0]) if d.shape[1] > 1 else ""))
    print("Loudness of the minute before one with a buzz less that of the other minutes of the same recording")
    tell("dB at one hydrophone, mean of the four taken singly", lambda r: r[2])
    tell("the same, only minutes that have no buzz themselves", lambda r: r[2], lambda r: not r[5])
    print("Number of whales followed in that minute, the same way")
    tell("whales", lambda r: float(r[4]))


if __name__ == "__main__":
    main(*sys.argv[1:])

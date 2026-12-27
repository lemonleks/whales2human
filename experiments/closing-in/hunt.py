"""Hear a hunt: python3 hunt.py 208                                                  numbers of pictures from gulf-buzzes.csv, one or more
             python3 hunt.py BLE2018-384_20190208T062618Z_227.34_-52.1            or names from buzzes.csv

Fetches the recording from NOAA's public archive (some 50 MB), adds up its four hydrophones as the sound of this whale reaches them, and writes hunt-208.wav and hunt-208.png, from 20 s before the buzz
to 15 s after it. On a single hydrophone most of these buzzes drown in the noise. Loud clicks are cut off, or the buzz could not be heard beside them. Needs numpy, soundfile and matplotlib"""
import csv
import io
import pathlib
import sys
import urllib.request

import matplotlib
import numpy as np
import soundfile

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import mlab  # noqa: E402

FS = 16000


def beam(row, before=20, after=15, one=None):
    """The sum of the four hydrophones, 2.5 to 7.6 kHz, in units of its noise. one: a single hydrophone instead"""
    data = row["recording"]
    data = pathlib.Path(data).read_bytes() if pathlib.Path(data).exists() else urllib.request.urlopen(data, timeout=300).read()
    start, lasts = float(row["second_in_recording"]), float(row["lasts_s"] or 2)
    first = max(int((start - before) * FS), 0)
    x, rate = soundfile.read(io.BytesIO(data), start=first, frames=int((before + lasts + after) * FS), always_2d=True)
    assert rate == FS and x.shape[1] == 4, (rate, x.shape)
    f = np.fft.rfftfreq(len(x), 1 / FS)
    band = 1 / np.sqrt((1 + (2500 / np.maximum(f, 1)) ** 8) * (1 + (f / 7600) ** 8))
    late = np.array([float(row[f"late{k}_us"]) for k in range(1, 5)]) * 1e-6
    y = np.fft.rfft(x.T) * band * np.exp(2j * np.pi * f * late[:, None])
    y = np.fft.irfft(y.sum(0) if one is None else y[one], len(x))
    return y / (np.median(np.abs(y)) / .6745), first / FS - start


def draw(a, y, begins):
    """A spectrogram: how much louder each point is than the middle of its frequency. Each is the mean of 24 ms: a buzz is many faint clicks, and a picture that shows only one of them would lose it"""
    p = mlab.specgram(y, NFFT=128, Fs=FS, noverlap=96)[0]
    p = 10 * np.log10(p[:, :p.shape[1] // 12 * 12].reshape(len(p), -1, 12).mean(2) + 1e-12)
    a.imshow(p - np.median(p, axis=1, keepdims=True), origin="lower", aspect="auto", cmap="magma", vmin=0, vmax=14, extent=(begins, begins + len(y) / FS, 0, FS / 2), interpolation="antialiased")
    a.set(ylim=(2500, 7600), xlabel="seconds from the start of the buzz", ylabel="Hz")


def main(numbers):
    rows = {}
    for file, name in (("gulf-buzzes.csv", "picture"), ("buzzes.csv", "buzz")):
        path = pathlib.Path(__file__).with_name(file)
        if path.exists():
            rows |= {r[name]: r for r in csv.DictReader(open(path))}
    for n in numbers:
        r = rows[n]
        y, begins = beam(r)
        soundfile.write(f"hunt-{n}.wav", np.clip(y * .05, -.9, .9), FS)
        f, a = plt.subplots(figsize=(14, 4), layout="constrained")
        draw(a, y, begins)
        a.set_title(f"{r['start_utc']}, {r['place']}, buzz of {float(r['lasts_s'] or 2):.0f} s" + (f", whale of {r['whale_m']} m" if r.get("whale_m") else ""))
        plt.savefig(f"hunt-{n}.png", dpi=100)
        plt.close(f)
        print(f"hunt-{n}.wav, hunt-{n}.png: the buzz begins at {-begins:.1f} s and lasts {r['lasts_s']} s")


if __name__ == "__main__":
    main(sys.argv[1:] or ["208"])

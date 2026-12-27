"""Cuts the sounds that people judge by ear, and makes the pages on which they do it

    python3 listen.py clips FOLDER            12 s for every row of ../buzzes.csv and of empty.csv, for draw.py. Fetches 801 recordings from NOAA's archive
    python3 listen.py pages FOLDER 1 2 3      FOLDER/set-1.html and so on: by-ear.html with the 30 sounds of a set inside. Fetches what is not in FOLDER yet

Each sound is the sum of the four hydrophones towards the place, 2.5 to 7.6 kHz, from 5 s before the mark to 7 s after it. Its noise is made equally loud at all frequencies and in all sounds, so nobody can tell a
recording by its hiss. Clicks are cut off at 9 times the noise. Needs numpy and soundfile"""

import base64
import collections
import csv
import io
import json
import pathlib
import struct
import sys
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile

HERE = pathlib.Path(__file__).resolve().parent
FS, BEFORE, AFTER = 16000, 5, 7
NOISE, MOST = 0.05, 0.45  # of full scale
EXAMPLES = {"Usual clicks, no buzz": "BLE2018-384_20191105T170618Z_127.07_+93.9", "A clear buzz": "BLE2018-384_20190208T062618Z_227.34_-52.1", "A faint buzz": "BLE2018-384_20191105T170618Z_232.21_+93.9"}
TRIAL = [  # what both models say, why, and the sound: from recordings of dates that no set has at that place, nor the day before or after
    ("a buzz", "Loud clicks one by one, then from about second 5 they run together into a rattle that grows louder to the end.", "AEON4-504_20220412T082110Z_211.71_+126.9"),
    ("no buzz", "Several whales click at the same time, each at its own pace. It is busy, but nowhere does one row of clicks turn into a rattle.", "BLE2018-384_20190517T120618Z_41.14_+70.1"),
    ("a buzz", "It is faint: the loud clicks stop, and from about second 5 a quick, even rattle comes up out of the hiss and fades before second 8.", "HAT2018-501_20190624T230105Z_403.48_-40.2"),
    ("no buzz", "One loud whale at an even pace. Its clicks crackle, but each stands alone with a clear gap after it.", "AEON2-507_20220714T112110Z_272.74_-3.4")]


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def fetch(url, first=None, last=None):
    for wait in (5, 20, 60, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={first}-{last}"} if last else {}), timeout=120) as r:
                return r.read()
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)


def pieces(url, wants):
    """The wanted (first sample, number of samples) of a recording. Of a WAV file only these bytes are fetched"""
    if url.endswith(".wav"):
        head, at = fetch(url, 0, 65535), 12
        while head[at:at + 4] != b"data":
            size = struct.unpack("<I", head[at + 4:at + 8])[0]
            if head[at:at + 4] == b"fmt ":
                channels, rate, _, _, bits = struct.unpack("<HIIHH", head[at + 10:at + 24])
            at += 8 + size + size % 2
        end, wide = at + 8 + struct.unpack("<I", head[at + 4:at + 8])[0], channels * bits // 8
        assert (rate, channels) == (FS, 4), url
        for first, many in wants:
            raw = fetch(url, at + 8 + first * wide, min(at + 8 + (first + many) * wide, end) - 1)
            yield soundfile.read(io.BytesIO(raw), samplerate=FS, channels=4, format="RAW", subtype=f"PCM_{bits}", endian="LITTLE", always_2d=True)[0]
    else:
        whole = io.BytesIO(fetch(url))
        for first, many in wants:
            whole.seek(0)
            x, rate = soundfile.read(whole, start=first, frames=many, always_2d=True)
            assert (rate, x.shape[1]) == (FS, 4), url
            yield x


def level(x):
    """The noise at each frequency of a sound: the middle over time, smooth over 300 Hz so that the filter made of it stays shorter than 10 ms"""
    n = 512
    windows = np.lib.stride_tricks.sliding_window_view(x, n)[:: n // 2] * np.hanning(n)
    middle = np.median(np.abs(np.fft.rfft(windows)), 0)
    return np.convolve(np.pad(middle, 5, "edge"), np.hanning(11) / np.hanning(11).sum(), "valid")


def cut(job):
    folder, url, rows = job
    wants = [(max(int((float(r["second_in_recording"]) - BEFORE) * FS), 0), int((float(r["second_in_recording"]) + AFTER) * FS)) for r in rows]
    for r, x in zip(rows, pieces(url, [(a, b - a) for a, b in wants])):
        f = np.fft.rfftfreq(len(x), 1 / FS)
        late = np.array([float(r[f"late{k}_us"]) for k in range(1, 5)]) * 1e-6
        whole = (np.fft.rfft(x.T) * np.exp(2j * np.pi * f * late[:, None])).sum(0)
        noise = np.interp(f, np.linspace(0, FS / 2, 257), level(np.fft.irfft(whole, len(x))))
        edge = lambda q: 0.5 + 0.5 * np.sin(np.pi * np.clip(q, -0.5, 0.5))
        y = np.fft.irfft(whole / np.maximum(noise, 1e-12) * edge((f - 2500) / 200) * edge((7600 - f) / 200), len(x))
        y = np.clip(y / (np.median(np.abs(y)) / 0.6745) * NOISE, -MOST, MOST)
        part = folder / f"{r['buzz']}.part"
        soundfile.write(part, (np.round(y * 512) * 64).astype(np.int16), FS, format="FLAC", subtype="PCM_16")  # in steps of 1/26 of the noise: a third of the size, not to be heard
        part.rename(folder / f"{r['buzz']}.flac")


def clips(folder, rows):
    folder.mkdir(parents=True, exist_ok=True)
    jobs = collections.defaultdict(list)
    for r in rows:
        if not (folder / f"{r['buzz']}.flac").exists():
            jobs[r["recording"]].append(r)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(cut, [(folder, *j) for j in jobs.items()]))


def pages(folder, sets):
    rows = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv") + table(HERE / "empty.csv")}
    chosen = {n: [r for r in table(HERE / "sets.csv") if r["set"] == n] for n in sets}
    clips(folder, [rows[b] for b in [*EXAMPLES.values(), *(b for _, _, b in TRIAL)]] + [r for k in chosen.values() for r in k])
    inside = lambda name: base64.b64encode((folder / f"{name}.flac").read_bytes()).decode()
    page = (HERE / "by-ear.html").read_text()
    for n, k in chosen.items():
        fill = {"SET": n, "EXAMPLES": [[words, inside(b)] for words, b in EXAMPLES.items()], "TRIAL": [[models, why, inside(b)] for models, why, b in TRIAL], "SOUNDS": [[int(r["sound"]), inside(r["buzz"])] for r in k],
                "LOCK": "".join((HERE / "key.pub").read_text().split("\n")[1:-2])}
        out = page
        for word, value in fill.items():
            assert out.count(f"/*{word}*/") == 1, word
            out = out.replace(f"/*{word}*/", json.dumps(value))
        (folder / f"set-{n}.html").write_text(out)
        print(folder / f"set-{n}.html", f"{len(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["clips"]:
        clips(pathlib.Path(sys.argv[2]), table(HERE.parent / "buzzes.csv") + table(HERE / "empty.csv"))
    elif sys.argv[1:2] == ["pages"] and len(sys.argv) > 3:
        pages(pathlib.Path(sys.argv[2]), sys.argv[3:])
    else:
        sys.exit(__doc__)

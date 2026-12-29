"""Do MBARI's original recordings, 256,000 samples a second, give the same spacing? Added after the count

    python3 original.py TABLES OUT   one train of each of the days that lengths.py pulses takes, 46 MB each. Writes original.csv
    python3 original.py              what original.csv says, no download

Another sound and another way: the method of T-2222 by @rskvazh, ../adeon_wideband_ipi_extract.py. Of the minute around the middle of the train the loudest clicks, up to 150, not only those of the train, 1.8 to 32 kHz: mean cepstrum plus half the mean autocorrelation of the envelope. Told are the highest peak of all between 2 and 10 ms and the highest between 7 and 9.6 ms.
"""

import hashlib
import pathlib
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode

import numpy as np
import pandas as pd
from scipy.signal import butter, find_peaks, hilbert, resample_poly, sosfiltfilt

import lengths as l

HERE = pathlib.Path(__file__).resolve().parent
HOST = "https://pacific-sound-256khz-{}.s3.us-west-2.amazonaws.com/"
FS, SR = 256000, 64000
LOW, HIGH = (butter(4, b, "band", fs=SR, output="sos") for b in ([2000, 15000], [20000, 30000]))
WIDE, ALL = butter(4, [2000, 26000], "band", fs=SR, output="sos"), butter(4, 1800, "high", fs=SR, output="sos")
PRE, POST, N = 128, 1152, 2048  # 2 ms before the click, 18 after it
LAG = np.arange(128, 640)
MS = LAG / 64


def get(url, a=None, b=None):
    for last in (False, False, False, True):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={} if a is None else {"Range": f"bytes={a}-{b}"}), timeout=120).read()
        except OSError:
            if last:
                raise
            time.sleep(3)


def minute(date, second):
    """A minute of a day at 64,000 samples a second, and where it lies. The files are ten minutes long"""
    y, m, d = date.split("-")
    names = re.findall(r"<Key>(.*?)</Key>", get(HOST.format(y) + "?" + urlencode({"list-type": 2, "prefix": f"{m}/MARS_{y}{m}{d}_"})).decode())
    starts = [int(n[-10:-8]) * 3600 + int(n[-8:-6]) * 60 + int(n[-6:-4]) for n in names]
    k = max(i for i, s in enumerate(starts) if s <= second)
    url = HOST.format(y) + names[k]
    head, at = get(url, 0, 4095), 12
    while head[at : at + 4] != b"data":
        at += 8 + int.from_bytes(head[at + 4 : at + 8], "little")
    n = int.from_bytes(head[at + 4 : at + 8], "little") // 3
    i = min(int((second - starts[k]) * FS), n - 60 * FS)
    a, b = at + 8 + 3 * i, at + 7 + 3 * (i + 60 * FS)
    piece = get(url, a, b)
    raw = np.frombuffer(piece, np.uint8).reshape(-1, 3).astype(np.int32)
    x = (((raw[:, 0] | raw[:, 1] << 8 | raw[:, 2] << 16) ^ 0x800000) - 0x800000).astype(np.float32)
    return resample_poly(x, 1, 4).astype(float), (names[k], a, b, hashlib.sha256(piece).hexdigest())


def scaled(curves):
    m = np.mean(curves, axis=0)
    d = m - np.polyval(np.polyfit(MS, m, 2), MS)
    return (d - np.median(d)) / (1.4826 * np.median(np.abs(d - np.median(d))))


def curve(x):
    """The curve of the loudest clicks of a minute and their number"""
    low, high, wide, whole = (sosfiltfilt(s, x) for s in (LOW, HIGH, WIDE, ALL))
    n = len(low) // 16
    a, b = ((v[: n * 16].reshape(n, 16) ** 2).mean(axis=1) for v in (low, high))
    quiet = np.median(a)
    k = np.flatnonzero((a[1:-1] > 40 * quiet) & (a[1:-1] >= a[:-2]) & (a[1:-1] > a[2:]) & (a[1:-1] > 3 * b[1:-1])) + 1
    keep, last = [], -(10**6)
    for i in k:
        if i - last > 320:
            keep.append(i)
            last = i
    at = np.array([i * 16 + 8 for i in keep if a[i] > quiet * 10**1.8 and PRE <= i * 16 + 8 < len(low) - POST], int)
    at = at[np.argsort(-a[at // 16])][:150]
    if len(at) < 8:
        return None, len(at)
    cep = [np.fft.irfft(np.log(np.abs(np.fft.rfft(whole[i - PRE : i + POST] * np.hanning(PRE + POST), N)) ** 2 + 1e-12))[LAG] for i in at]
    env = []
    for i in at:
        e = np.abs(hilbert(wide[i - PRE : i + POST]))
        c = np.fft.irfft(np.abs(np.fft.rfft(e - e.mean(), N)) ** 2)
        env.append((c / c[0])[LAG])
    return scaled(cep) + scaled(env) / 2, len(at)


def highest(v, a, b):
    k, _ = find_peaks(v, distance=25)
    k = k[(MS[k] >= a) & (MS[k] < b)]
    return round(float(MS[k[v[k].argmax()]]), 2)


def one(row):
    x, piece = minute(row.date, max(0, (row.begin + row.end) / 2 - 30))
    v, n = curve(x)
    return row.date, round(row.begin, 2), round(row.spacing, 2), n, *((np.nan, np.nan) if v is None else (highest(v, 2, 10), highest(v, 7, 9.6))), *piece


def tell():
    o = pd.read_csv(HERE / "original.csv")
    g = o[o.highest_ms.notna()]
    at, own = g["highest_7_to_9.6_ms"].to_numpy(), g.spacing_ms.to_numpy()
    near = np.abs(at[:, None] - own[None]) < 0.105  # both have two digits
    n, same = len(g), int(np.trace(near))
    print(f"{len(o)} minutes, {n} with 8 loud clicks or more. The highest peak between 7 and 9.6 ms lies within 0.1 ms of the spacing at 16,000 samples a second in {same}. Against the spacings of the other days it would in {(near.sum() - same) / (n - 1):.1f}")
    print(f"the highest peak of all lies there in {(np.abs(g.highest_ms - own) < 0.105).sum()}, and at 2 to 5 ms in {g.highest_ms.between(2, 5).sum()}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        q = l.read(l.listed(pathlib.Path(sys.argv[1]), "2015-08-01", "2018-12-09"), pathlib.Path(sys.argv[2]))
        s = l.best(q).sort_values("loud", ascending=False).groupby("date").head(1).sort_values("date")
        with ThreadPoolExecutor(2) as pool:
            o = pd.DataFrame(pool.map(one, s.itertuples()), columns=["date", "begin_s", "spacing_ms", "loud_clicks", "highest_ms", "highest_7_to_9.6_ms", "file", "first_byte", "last_byte", "sha256"])
        o.to_csv(HERE / "original.csv", index=False)
    tell()

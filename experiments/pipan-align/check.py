"""Compare two PIPAN releases in memory. Linux, libsndfile 1 and NumPy."""
import base64
import csv
import ctypes as c
import hashlib
import os
from pathlib import Path
import re
import sys
import urllib.request

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/pifsc/audio/"
lib = c.CDLL("libsndfile.so.1")
lib.sf_open_fd.argtypes = [c.c_int, c.c_int, c.c_void_p, c.c_int]
lib.sf_open_fd.restype = c.c_void_p
lib.sf_readf_double.argtypes = [c.c_void_p, c.c_void_p, c.c_longlong]
lib.sf_readf_double.restype = c.c_longlong
lib.sf_close.argtypes = [c.c_void_p]


def inventory(folder, digest):
    data = (ROOT / folder / "recordings.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(folder)
    return list(csv.DictReader(data.decode().splitlines()))


def samples(path, row, rate):
    req = urllib.request.Request(URL + path, headers={"Range": "bytes=0-2097151"})
    with urllib.request.urlopen(req, timeout=60) as response:
        md5 = row["md5"] if rate == 10000 else base64.b64decode(row["md5"]).hex()
        if (response.status != 206 or response.headers["ETag"].strip('"') != md5
                or response.headers["Content-Range"] != "bytes 0-2097151/" + row["bytes"]):
            raise ValueError((path, response.headers["ETag"], md5, response.headers["Content-Range"]))
        data = response.read(2097152)
    if len(data) != 2097152:
        raise IOError(path)
    fd = os.memfd_create("prefix")
    try:
        os.write(fd, data)
        os.lseek(fd, 0, 0)
        info = (c.c_int * 8)()  # SF_INFO starts with int64 frames, int rate, int channels
        handle = lib.sf_open_fd(fd, 0x10, info, 0)
        if not handle:
            raise IOError(path)
        try:
            x = np.empty(rate * 32 // 10)
            if info[2:4] != [rate, 1] or lib.sf_readf_double(handle, x.ctypes.data, x.size) != x.size:
                raise ValueError(path)
        finally:
            lib.sf_close(handle)
    finally:
        os.close(fd)
    return x, hashlib.sha256(data).hexdigest()


def peak(low, high, start):
    a = low[start:start+10000]
    b = high[start-1000:start+11000]
    a = a - a.mean()

    def sums(x):
        s = np.r_[0., x.cumsum()]
        return s[10000:] - s[:-10000]

    den = np.linalg.norm(a) * np.sqrt(sums(b*b) - sums(b)**2 / len(a))
    cross = np.fft.irfft(np.fft.rfft(b) * np.fft.rfft(a, len(b)).conj())[:2001]
    corr = cross / den
    if not np.isfinite(corr).all():
        raise ValueError("undefined correlation")
    i = corr.argmax()
    # Independent direct calculation with explicit centering on each shift.
    direct = np.array([np.corrcoef(a, b[j:j+10000])[0, 1] for j in range(2001)])
    np.testing.assert_allclose(corr, direct, atol=1e-9, rtol=0)
    assert i == direct.argmax()
    rival = corr[np.abs(np.arange(2001)-i) >= 20].max()
    return i-1000, corr[i], rival, corr[1000]


def filtered(y, taps):
    d = np.arange(taps) - (taps - 1) / 2
    kernel = np.hanning(taps) * np.sinc(.04 * d)
    # valid convolution starts 190 samples before 20i for the late filter
    pad = 190 if taps == 400 else 200
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(y, (pad, 200)), taps)
    result = frames[::20][:len(y)//20] @ (kernel / kernel.sum())
    reference = np.convolve(y, kernel / kernel.sum())[taps-1-pad::20]
    np.testing.assert_allclose(result, reference[:len(result)], atol=1e-12, rtol=0)
    return result


def main():
    full = inventory("seabed-copy", "c0ee6ee37d6b584a6c2e7b065108547d070d99f1b63add8dbf4cbe5d784123bb")
    copies = inventory("pacific-fast-start", "9eb08d58fd6dd8356e674192ffbb476e97b0078581eace97ebe8ceb0737a1e38")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("method,deployment,copy,lag1,r1,rival1,zero1,lag2,r2,rival2,zero2,decision,sha10,sha200".split(","))
    selected = {}
    matched = 0
    for row in full:
        name = Path(row["file"]).name
        if not re.search(r"_\d{6}_\d{6}\.x\.flac$", name):
            continue
        hits = [r for r in copies if re.sub(r"(\.d20|\.df20|_df20)(?=\.x\.flac$)", "", r["recording"]) == name]
        if len(hits) == 1:
            matched += 1
            selected.setdefault(row["deployment"], (row, hits[0]))
    print(len(full), matched, len(selected), file=sys.stderr)
    for deployment, (row, copy) in selected.items():
        dep = copy["recorder"]
        path = f"pipan_10/{dep.rsplit('_', 1)[0]}/pipan_{dep}/audio/" + copy["recording"]
        x, hx = samples(path, copy, 10000)
        y, hy = samples("pipan_200/" + row["file"], row, 200000)
        for method, signal in (("box", y.reshape(-1, 20).mean(1)),
                               ("late", filtered(y, 400)), ("center", filtered(y, 401))):
            peaks = [peak(np.diff(x), np.diff(signal), t) for t in (10000, 20000)]
            lags = [p[0] for p in peaks]
            decision = "abstain"
            if max(lags)-min(lags) <= 1 and all(r >= .7 and r-s >= .2 for _, r, s, _ in peaks):
                decision = "border"
                if max(map(abs, lags)) <= 1:
                    decision = "inside"
                elif min(lags) > 1 or max(lags) < -1:
                    decision = "outside"
            out.writerow([method, deployment, copy["recording"], *[v for p in peaks for v in p], decision, hx, hy])
            sys.stdout.flush()


if __name__ == "__main__":
    main()

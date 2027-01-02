"""Compare PIPAN waveforms across one header-defined pause."""
import ctypes as c
from datetime import datetime
import hashlib
import os
from pathlib import Path
import runpy
import struct
from urllib.request import Request, urlopen

import numpy as np

parent = Path(__file__).resolve().parents[1] / "pipan-align/check.py"
if hashlib.sha256(parent.read_bytes()).hexdigest() != "30337f4f926ee0cd68b0071ee0f7d4eacbd3f3f8ab612d4ee778d2ddcb387f32":
    raise ValueError("Check parent scorer")
score = runpy.run_path(str(parent))
lib = score["lib"]
name = "Cross_A_02_051211_001000"


def fetch(path, tag, size):
    req = Request(score["URL"] + path, headers={"Range": f"bytes=0-{size-1}"})
    with urlopen(req, timeout=90) as response:
        if (response.status != 206 or response.headers["ETag"] != f'"{tag}"'
                or not response.headers["Content-Range"].startswith(f"bytes 0-{size-1}/")):
            raise ValueError(path)
        data = response.read(size)
    if len(data) != size:
        raise IOError(path)
    print(path, size, hashlib.sha256(data).hexdigest())
    return data


def pause(data, rate):
    i = data.index(b"harp") + 8
    count, = struct.unpack_from("<H", data, i+36)
    pieces = []
    for j in range(count):
        y, m, d, h, minute, s, ms, length = struct.unpack_from("<6BH4xI", data, i+56+32*j)
        pieces.append((datetime(2000+y, m, d, h, minute, s, ms*1000), length/(2*rate)))
    boundary = 0
    for (start, duration), (end, following) in zip(pieces, pieces[1:]):
        boundary += duration
        gap = (end-start).total_seconds() - duration
        if gap > .05:
            print(rate, count, start, duration, end, following, boundary, gap)
            if boundary.is_integer() and boundary <= 400 and min(duration, following) >= 4:
                return int(boundary)
            break
    return None


def decode(data, rate, boundary):
    fd = os.memfd_create("prefix")
    try:
        if os.write(fd, data) != len(data):
            raise IOError("short write")
        os.lseek(fd, 0, 0)
        info = (c.c_int * 8)()
        handle = lib.sf_open_fd(fd, 0x10, info, 0)
        if not handle:
            raise IOError("open")
        try:
            x = np.empty((boundary+4)*rate)
            if info[2:4] != [rate, 1] or lib.sf_readf_double(handle, x.ctypes.data, x.size) != x.size:
                raise IOError("decode")
            return x[-8*rate:].copy()
        finally:
            lib.sf_close(handle)
    finally:
        os.close(fd)


def main():
    high = (f"pipan_200/cross_a/pipan_cross_a_02_200/audio/{name}.x.flac",
            "002f04968aa173bdabd8951e16bd09fa")
    low = (f"pipan_10/crosssm/pipan_crosssm_02/audio/{name}.d20.x.flac",
           "7a4e94ff9224a08e88cdb0a5798abe1f")
    boundary = pause(fetch(*high, 8192), 200000)
    print("copy boundary", pause(fetch(*low, 8192), 10000))
    if boundary is None:
        print("inconclusive")
        return
    x = decode(fetch(*low, (boundary+6)*22000), 10000, boundary)
    y = decode(fetch(*high, (boundary+6)*410000), 200000, boundary)
    print("second lag peak zero plus_one distant margin clear")
    for t, a, b in zip((boundary-4, boundary), np.split(x, 2), np.split(y, 2)):
        a = np.diff(a)
        b = np.diff(score["filtered"](b, 401))
        for i in (10000, 20000):
            lag, peak, rival, zero = score["peak"](a, b, i)
            plus = np.corrcoef(a[i:i+10000], b[i+1:i+10001])[0, 1]
            print(t+i//10000, lag, *(f"{v:.6f}" for v in
                  (peak, zero, plus, rival, peak-rival)), peak >= .7 and peak-rival >= .2)


if __name__ == "__main__":
    main()

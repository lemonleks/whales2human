"""Replay T-5278 at Cross Seamount with two in-memory FLAC ranges per view."""
import ctypes as c
import hashlib
import os
from pathlib import Path
import runpy
from urllib.request import Request, urlopen

import numpy as np

parent = Path(__file__).resolve().parents[1] / "pipan-align/check.py"
if hashlib.sha256(parent.read_bytes()).hexdigest() != "30337f4f926ee0cd68b0071ee0f7d4eacbd3f3f8ab612d4ee778d2ddcb387f32":
    raise ValueError("Check parent scorer version")
score = runpy.run_path(str(parent))
lib = score["lib"]
lib.sf_seek.argtypes = [c.c_void_p, c.c_longlong, c.c_int]
lib.sf_seek.restype = c.c_longlong
SIZE = 2**21


def ends(path, size, tag, rate):
    fd = os.memfd_create("ranges")
    try:
        for start in (0, size-SIZE):
            stop = start + SIZE - 1
            request = Request(score["URL"] + path, headers={"Range": f"bytes={start}-{stop}"})
            with urlopen(request, timeout=60) as response:
                if (response.status != 206 or response.headers["ETag"] != f'"{tag}"'
                        or response.headers["Content-Range"] != f"bytes {start}-{stop}/{size}"):
                    raise ValueError(path)
                data = response.read(SIZE)
            if len(data) != SIZE or os.pwrite(fd, data, start) != SIZE:
                raise IOError(path)
            print(rate, start, hashlib.sha256(data).hexdigest())
        info = (c.c_int * 8)()
        handle = lib.sf_open_fd(fd, 0x10, info, 0)
        if not handle:
            raise IOError(path)
        try:
            if info[:4] != [2250*rate, 0, rate, 1]:
                raise ValueError(info[:4])
            return [read(handle, rate, t) for t in (0, 2246)]
        finally:
            lib.sf_close(handle)
    finally:
        os.close(fd)


def read(handle, rate, t):
    x = np.empty(4*rate)
    if t and lib.sf_seek(handle, t*rate, 0) != t*rate:
        raise IOError(("seek", rate))
    if lib.sf_readf_double(handle, x.ctypes.data, x.size) != x.size:
        raise IOError(("decode", rate))
    # Verify the same interior samples from a separate seek.
    pos = (t+1)*rate
    z = np.empty(2*rate)
    if (lib.sf_seek(handle, pos, 0) != pos
            or lib.sf_readf_double(handle, z.ctypes.data, z.size) != z.size):
        raise IOError(("interior", rate))
    np.testing.assert_array_equal(z, x[rate:3*rate])
    return x


def main():
    name = "Cross_A_02_051123_062000"
    low = ends(f"pipan_10/crosssm/pipan_crosssm_02/audio/{name}.d20.x.flac",
               7561257, "1e63019a4a28e72fd3edaa7ca2e127cb", 10000)
    high = ends(f"pipan_200/cross_a/pipan_cross_a_02_200/audio/{name}.x.flac",
                315199013, "da0137d362a1d0c01f25ff5786253e3c", 200000)
    print("second lag peak zero plus_one distant margin clear")
    for offset, x, y in zip((0, 2246), low, high):
        a = np.diff(x)
        b = np.diff(score["filtered"](y, 401))
        for t in (1, 2):
            i = t*10000
            lag, peak, rival, zero = score["peak"](a, b, i)
            plus = np.corrcoef(a[i:i+10000], b[i+1:i+10001])[0, 1]
            clear = peak >= .7 and peak-rival >= .2
            print(offset+t, lag, *(f"{v:.6f}" for v in
                  (peak, zero, plus, rival, peak-rival)), clear)


if __name__ == "__main__":
    main()

"""Read the three T-5046 cuts and their navigation. Use a private cache."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
import io
from pathlib import Path
import re
import sys
import threading
import time

import h5py
import numpy as np
import requests

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/"
MANIFEST = "d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699"
# T-2110, its first minute per selected date
FILES = [
    ("2023-12-29--17-12-53--01-55-12.hdf5", 120, "98d05915c2fcf7a8b3009b1f43d43b21946e02bae41fc8f48a12221f4fa289a0"),
    ("2024-01-02--18-17-17--01-06-01.hdf5", 660, "4b3cdc976c4c9f83cc0bb6ebad4c5b9fcbf97b8a536cc4a4817cd00485c0d8bf"),
    ("2024-01-11--08-00-48--04-35-27.hdf5", 600, "862dba21b0255a67903fda393c3476dba6085be47cfb3baa6aaa453fe20adbc9"),
]
# T-4242, all seven allowed digests (four recorders x xyz, little endian)
PINS = set("""
950a6348cab0af74e117443d32bb5422ec3a0be277cf73293b1f54c9e481b9ea
fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af
2dad46043da161e7ca2d76a38a968fdb2ebcc236c6213161142ace69b483980d
4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d
71583bbe186b9085e0658c490379927eda4d20c49e6657d62bced378922180e1
d7a7b90e3295e07d74d4146934344a7eecfac9f81a5911b5c0be966a673f7cb9
403058329075f5789fc6203a1370e55d5db23ab8b22eac96429aa50089736a46
""".split())
CHANNELS = ("Top", "A", "B", "C")
RATE = 100000
PAGE = 131072


class Archive(io.RawIOBase):
    """Cache index pages, navigation and the requested compressed seconds."""

    def __init__(self, name, folder):
        self.url = URL + "Recordings/" + name
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.size = None
        self.pos = 0
        self.local = threading.local()
        self.lock = threading.Lock()
        self.spent = sum(p.stat().st_size for p in folder.glob("*.bin"))
        self.part(0, PAGE)

    def part(self, a, n):
        file = self.folder / f"{a}-{n}.bin"
        sizefile = self.folder / "size"
        if self.size is None and sizefile.exists():
            self.size = int(sizefile.read_text())
        if file.exists():
            data = file.read_bytes()
            assert len(data) == min(n, self.size - a)
            return data
        if not hasattr(self.local, "conn"):
            self.local.conn = requests.Session()
        b = a + n - 1
        with self.lock:
            self.spent += n
            if self.spent > 230_000_000:
                raise ValueError("per-file byte limit exceeded")
        for i in range(5):
            try:
                with self.local.conn.get(self.url, headers={
                    "Range": f"bytes={a}-{b}", "Accept-Encoding": "identity"
                }, stream=True, timeout=55) as res:
                    if res.status_code != 206:
                        raise OSError(f"HTTP {res.status_code}")
                    m = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", res.headers["Content-Range"])
                    start, end, size = map(int, m.groups())
                    assert start == a and end == min(b, size - 1)
                    assert self.size in (None, size)
                    if self.size is None:
                        self.size = size
                        sizefile.write_text(str(size))
                    data = res.content
                    assert len(data) == end - a + 1
                file.write_bytes(data)
                return data
            except (OSError, requests.RequestException) as exc:
                print("Range retry", i + 1, type(exc).__name__, file.name, flush=True)
                if i == 4:
                    raise
                time.sleep(2 ** i)

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.size][whence] + int(offset)
        assert self.pos >= 0
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, buf):
        n = min(len(buf), self.size - self.pos)
        if n >= 65536:
            buf[:n] = self.part(self.pos, n)
            self.pos += n
            return n
        done = 0
        while done < n:
            page, offset = divmod(self.pos, PAGE)
            data = self.part(page * PAGE, PAGE)[offset:offset + n - done]
            assert data
            buf[done:done + len(data)] = data
            done += len(data)
            self.pos += len(data)
        return done


def get(folder, index):
    name, start, _ = FILES[index]
    day = name[:10]
    dest = folder / day
    with Archive(name, dest / "ranges") as raw, h5py.File(raw, "r") as src:
        assert raw.size == (28211313439, 15729961068, 70239762752)[index]
        rec = [src["recorders/Rec-" + s] for s in "ABCD"]
        assert [r.attrs["array_depth_m"] for r in rec[:2]] == [10.2, 19.1]
        nav = [r["track/" + k][:] for r in rec for k in "xyz"]
        n = min(map(len, nav))
        data = np.column_stack([c[:n] for c in nav]).astype("<f8")
        digest = sha256(data.tobytes()).hexdigest()
        assert digest in PINS and n > start + 60
        assert np.all(np.isfinite(data[start:start+61, :6]))
        data.tofile(dest / "nav.f64")
        print(day, "navigation checked", digest, raw.size, raw.spent, flush=True)
        with ThreadPoolExecutor(max_workers=3) as pool:
            for letter, r in zip("AB", rec):
                serials = set()
                for channel in CHANNELS:
                    ds = r["channels/Tetra-" + channel]
                    assert ds.attrs["sample_rate"] == RATE and ds.attrs["signal_unit"] == "Pa"
                    assert datetime.fromisoformat(ds.attrs["start_time"]) == datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S")
                    serial = ds.attrs["hydrophone_serial_number"]
                    assert serial not in serials
                    serials.add(serial)
                    assert ds.chunks == (RATE,) and ds.ndim == 1
                    futures = []
                    for sec in range(start, start + 60):
                        info = ds.id.get_chunk_info_by_coord((sec * RATE,))
                        assert info.size >= 65536 and info.byte_offset is not None
                        futures.append(pool.submit(raw.part, info.byte_offset, info.size))
                    for future in futures:
                        future.result()
                    audio = ds[start * RATE:(start + 60) * RATE].astype("<f4")
                    assert len(audio) == RATE * 60 and np.isfinite(audio).all()
                    assert audio.std(dtype=np.float64) >= 1e-9
                    audio.tofile(dest / f"{letter}-{channel}.f32")
                    print(day, letter, channel, raw.spent, flush=True)


def check_manifest(folder):
    table = folder / "sums"
    if not table.exists():
        res = requests.get(URL + "SHA256SUMS.txt", timeout=45)
        res.raise_for_status()
        assert len(res.content) < 10_000_000
        table.write_bytes(res.content)
    assert sha256(table.read_bytes()).hexdigest() == MANIFEST
    lines = table.read_text().splitlines()
    for name, _, digest in FILES:
        assert f"{digest}  Recordings/{name}" in lines


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable input checks")
    cache = Path(sys.argv[1]).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    check_manifest(cache)
    get(cache, int(sys.argv[2]))

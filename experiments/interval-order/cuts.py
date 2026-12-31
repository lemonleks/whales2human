"""Recover 18 seconds of paired audio after the earlier cuts, using complete FLAC frames."""
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timedelta
from pathlib import Path
import re
import struct
import sys
import time
from urllib.request import Request, urlopen

import numpy as np

HERE = Path(__file__).resolve().parent
E = HERE.parent
sys.path.insert(0, str(E / "across-the-gap"))
import audio
sys.path.pop(0)
FS = 16000
HEADERS = audio.hashes(E / "ble-label-coverage/headers.sha256")


def save(path, fields, data):
    with path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(data)


def roster():
    pairs = sorted({(r["A"], r["B"]) for r in audio.rows(E / "ble-label-coverage/coverage.csv")})
    assert len(pairs) == len({a for a, b in pairs}) == len({b for a, b in pairs}) == 190
    for j, (a, b) in enumerate(pairs, 1):
        ta, tb = (datetime.strptime(s, "%Y%m%dT%H%M%SZ") for s in (a, b))
        ta -= timedelta(seconds=51)
        delta = int((ta-tb).total_seconds())
        assert delta in (329, 330, 331)
        for role, unit, stamp, start in [("A", "384", a, 188), ("B", "705", b, 188+delta)]:
            assert (ta+timedelta(seconds=188)).date() == (ta+timedelta(seconds=206)).date()
            file = f"AMAR{unit}.{stamp}.flac"
            yield [f"{role}{j:03}", str(ta.date()), unit, file, str(start), "18", HEADERS[file+".head"]]


def inputs():
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        expected, name = line.split()
        data = (E / name).read_bytes()
        if not name.endswith(".gz"):
            data = data.replace(b"\r\n", b"\n")
        assert audio.digest(data) == expected, name
    rows = audio.rows(HERE / "views.csv")
    assert [list(r.values()) for r in rows] == list(roster())
    return {r["view"]: r for r in rows}


def span(h, row):
    assert audio.digest(h[:42]) == row["header"]
    assert h[:4] == b"fLaC" and int.from_bytes(h[18:21], "big") == 0x03e807
    size = int.from_bytes(h[18:26], "big") % 2**36
    i = 4
    while True:
        kind = h[i]
        j = i+4+int.from_bytes(h[i+1:i+4], "big")
        if kind & 127 == 3:
            table = list(struct.iter_unpack(">QQH", h[i+4:j]))
        i = j
        if kind & 128:
            break
    a = FS*int(row["start"])
    b = a+int(row["seconds"])*FS
    assert b <= size
    lo, pos, _ = max(r for r in table if r[0] <= a)
    hi, end, _ = min((r for r in table if r[0] >= b), default=(size, None, 0))
    assert 0 <= lo <= a and hi-lo <= FS*(int(row["seconds"])+22)
    return i, i+pos, None if end is None else i+end, hi-lo, slice(a-lo, b-lo)


def request(url, start, stop):
    # The final seek point on AMAR705 precedes the end of our cut.
    last = str(stop-1) if stop is not None else ""
    req = Request(url, headers={"Range": f"bytes={start}-{last}", "Accept-Encoding": "identity"})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=100) as r:
                assert r.status == 206
                x, y, n = map(int, re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", r.headers["Content-Range"]).groups())
                assert x == start and y+1 == (stop if stop is not None else n)
                assert 0 < y-x+1 < 25000000
                data = r.read(y-x+2)
                if len(data) != y-x+1:
                    raise OSError("short read")
                return data
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def fetch(folder, row):
    path = folder / (row["view"]+".clip")
    if path.exists():
        return path.stat().st_size
    url = audio.BASE + f"adeon_ble_amar{row['device']}.1-2-3-4.16/audio/{row['file']}"
    header = folder / (row["view"]+".head")
    h = header.read_bytes() if header.exists() else request(url, 0, 16384)
    i, start, stop, _, _ = span(h, row)
    frames = request(url, start, stop)
    temp = path.with_suffix(".part")
    temp.write_bytes(h[:i]+frames)
    temp.replace(path)
    return path.stat().st_size


def pcm(folder, row):
    path = folder / (row["view"]+".clip")
    with path.open("rb") as f:
        _, _, _, n, cut = span(f.read(16384), row)
    x = audio.decode(path, n)[cut].astype("<i4", copy=False)
    assert x.shape == (int(row["seconds"])*FS, 4)
    return x


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    assert __debug__ and not folder.is_relative_to(E.parent)
    folder.mkdir(exist_ok=True, parents=True)
    data = inputs()
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as pool:
        total = 0
        for j, length in enumerate(pool.map(lambda r: fetch(folder, r), data.values()), 1):
            total += length
            if j % 40 == 0 or j == len(data):
                print(j, "clips", total, "bytes", flush=True)

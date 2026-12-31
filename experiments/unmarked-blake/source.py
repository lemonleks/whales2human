"""Rebuild the 16 kHz Blake views and verify PCM, reusing T-5142 decoding."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import struct
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import E, HERE, OLD, read, validate
sys.path.insert(1, str(OLD))
import rebuild as prior
from rebuild import flac, links
sys.path.insert(1, str(E/"across-the-gap"))
import probe

VIEWS = {}
for row in validate():
    for role in ("target", "witness"):
        VIEWS[row[role]] = row
RECEIPTS = {r["view"]: r for r in read(OLD/"audio.csv")}
EXPECTED = {r["view"]: r for r in read(HERE/"marks.csv")} if (HERE/"marks.csv").exists() else {}


def write(out, name, header, rows):
    path = out/name
    import csv
    with path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)
    if (HERE/name).is_file():
        assert read(path) == read(HERE/name), name
    print(name, len(rows), "rows")


def span(h, a, b):
    assert h[:4] == b"fLaC" and int.from_bytes(h[18:21],"big") == 0x03e807
    i = 4
    while True:
        kind = h[i]
        j = i+4+int.from_bytes(h[i+1:i+4],"big")
        if kind & 127 == 3:
            table = list(struct.iter_unpack(">QQH", h[i+4:j]))
        i = j
        if kind & 128:
            break
    lo, start, _ = max(t for t in table if t[0] <= a*16000)
    hi, end, _ = min(t for t in table if t[0] >= b*16000)
    assert 0 <= lo < hi and 0 < end-start < 25000000
    return i, i+start, i+end, hi-lo, slice(a*16000-lo, b*16000-lo)


def decode(out, k, fetch=False):
    row = VIEWS[k]
    side = k[-1].lower()
    file = row["file_"+side]
    sha = row["header_"+side]
    a, b = (0, 180) if side == "a" else (325, 516)
    path = out/"clips"/(file[:-5]+".clip")
    if not path.exists() and k.startswith("R") and os.getenv("BLAKE_CLIPS"):
        cached = Path(os.environ["BLAKE_CLIPS"])/path.name
        if cached.exists():
            path = cached
    if fetch and not path.exists():
        url = flac.BASE + f"adeon_ble_amar{file[4:7]}.1-2-3-4.16/audio/{file}"
        h = prior.get(url, 0, 16384)
        assert flac.digest(h[:42]) == sha
        i, start, end, _, _ = span(h, a, b)
        temp = path.with_suffix(".part")
        temp.write_bytes(h[:i]+prior.get(url, start, end-start))
        temp.replace(path)
    with path.open("rb") as f:
        h = f.read(16384)
    assert flac.digest(h[:42]) == sha
    i, start, end, n, part = span(h, a, b)
    assert path.stat().st_size == i+end-start
    pcm = flac.decode(path, n)[part].astype("<i4", copy=False)
    assert pcm.shape == ((b-a)*16000, 4)
    raw = flac.digest(pcm)
    if k.startswith("R"):
        check = RECEIPTS[("T" if side == "a" else "S")+k[1:4]]
        assert (sha, raw) == (check["header"], check["raw"])
    if EXPECTED:
        assert raw == EXPECTED[k]["raw"], k
    return pcm.T.astype("<f4", order="C")*np.float32(2**-31), raw


def wave(out, k):
    return decode(out, k)[0]


def measure(arg):
    out, k = arg
    x, raw = decode(out, k, True)
    origin = 0 if k[-1] == "A" else (325-int(VIEWS[k]["delta"]))*16000
    cal = prior.CAL["384" if k[-1] == "A" else "705"]
    m = links.detect(x, cal, origin)
    assert np.all(np.diff(m.t) > 0)
    np.savez(out/(k+".npz"), t=m.t, u=m.u, v=m.v)
    return k, raw, len(m.t), flac.digest(m.t.astype("<i8"))


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    assert __debug__ and sys.byteorder == "little" and not out.is_relative_to(E.parent)
    (out/"clips").mkdir(parents=True, exist_ok=True)
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    keys = sorted(VIEWS, key=lambda k: (k[0] == "F", k))
    panel = sys.argv[3] if len(sys.argv) > 3 else "both"
    assert panel in ("both", "R", "F")
    if panel != "both":
        keys = [k for k in keys if k[0] == panel]
    rows = []
    with ProcessPoolExecutor(jobs) as pool:
        for row in pool.map(measure, ((out, key) for key in keys)):
            rows.append(row)
            if len(rows) % 100 == 0:
                print(len(rows), "measured", flush=True)
    name = "marks.csv" if panel == "both" else panel+".csv"
    write(out, name, "view raw count times_sha256", sorted(rows))

"""Detect each verified cut. Optional cached files live outside the repository."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import E, HERE, NOR, SAV, TIE, panel, read, save

sys.path.insert(1, str(TIE))
import rebuild as previous  # T-5099's FLAC seek table and HDF5 stream
from rebuild import digest, flac, links, pulse, ranges
import paths  # third-buoy

VIEWS = panel()
CAL = {r["recorder"][-3:]: links.calibration(r) for r in read(E / "whale-minutes/recorders.csv")
       if r["recorder"] in SAV}
GPS = {r["view"]: r for r in read(TIE / "tracks.csv")}
GPS.update({"U"+r["date"].replace("-", "")+r["device"]: r
            for r in read(NOR / "supplement/tracks.csv")})
FIELDS = "view header raw converted marks".split()


def savannah(out, r):
    name = r["file"]
    path = out / "clips" / (name[:-5]+".clip")
    if not path.exists():
        root = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/sav/"
        url = root + f"adeon_sav_amar{r['device']}.1-2-3-4.16/audio/{name}"
        head = ranges.request(url, 0, 16384)
        i, width, _ = previous.span(head)
        temp = path.with_suffix(".part")
        temp.write_bytes(head[:i] + ranges.request(url, i, width))
        temp.replace(path)
    with path.open("rb") as f:
        head = f.read(16384)
    i, width, n = previous.span(head)
    assert path.stat().st_size == i + width
    pcm = flac.decode(path, n)[:180*16000].astype("<i4", copy=False)
    return pcm.T.astype("<f4", order="C") * np.float32(2**-31), digest(head[:42]), digest(pcm)


def norway(out, k, r):
    path = out / (k+".npy")
    if not path.exists():
        stream = previous.Stream(out, r["file"])
        raw = np.array([stream.read(root, int(r["start"])) for root in stream.channels(r["device"])],
                       dtype="<f4")
        assert raw.shape == (4, 24000000) and digest(raw) == r["raw"]
        wave = np.empty((4, 3840000), "<f4")
        for i in range(4):
            wave[i] = resample_poly(raw[(i+1)%4].astype(float), 4, 25, window=("kaiser", 5.0),
                                    padtype="constant", cval=0)/512
        assert digest(wave) == r["converted"]
        np.save(path, wave, allow_pickle=False)
    x = np.load(path, allow_pickle=False)
    assert x.shape == (4, 3840000) and x.dtype == "<f4" and digest(x) == r["converted"], k
    return x, "", r["raw"]


@lru_cache(maxsize=1)
def rounded():
    return paths.positions()


def position(out, k, fetch=False):
    r = VIEWS[k]
    if k.startswith("P"):
        table = rounded()[r["date"], r["device"]]
        assert np.array_equal(table[:, 0], np.arange(240))
        return table[:, 1:].T
    g = GPS[k]
    path = out / (k+"-xyz.npy")
    if fetch and not path.exists():
        pos = [int(g[a]) for a in "xyz"]
        start = min(pos)
        width = max(pos)+8*240-start
        assert 0 < width < 2000000
        block = ranges.request(ranges.ROOT+"Recordings/"+r["file"], start, width)
        xyz = np.stack([np.frombuffer(block, "<f8", 240, i-start) for i in pos])
        assert digest(xyz) == g["sha256"]
        np.save(path, xyz, allow_pickle=False)
    xyz = np.load(path, allow_pickle=False)
    assert xyz.shape == (3, 240) and np.isfinite(xyz).all() and digest(xyz) == g["sha256"], k
    return xyz


def one(args):
    out, key, check = args
    r = VIEWS[key]
    if key[0] == "V":
        x, h, raw = savannah(out, r)
        marks = links.detect(x, CAL[r["device"]], 0)
    else:
        position(out, key, fetch=True)
        x, h, raw = norway(out, key, r)
        marks = pulse.detect(x)
    assert np.all(np.diff(marks.t) > 0)
    row = [key, h, raw, digest(x), str(len(marks.t))]
    if check is not None:
        assert row == check, key
    np.savez(out / (key+".npz"), t=marks.t, u=marks.u)
    return row


def main(out, group, jobs):
    assert __debug__ and sys.byteorder == "little" and not out.is_relative_to(E.parent)
    assert group in ("V", "N") and (group == "V" or jobs == 1)
    (out / "clips").mkdir(parents=True, exist_ok=True)
    keys = [k for k in VIEWS if (k[0] == "V") == (group == "V")]
    name = group.lower()+"-audio.csv"
    ref = HERE / name
    expected = {r["view"]: list(r.values()) for r in read(ref)} if ref.exists() else {}
    if ref.exists():
        assert list(expected) == keys
    rows = []
    with ProcessPoolExecutor(jobs) as pool:
        for row in pool.map(one, ((out, k, expected.get(k)) for k in keys)):
            rows.append(row)
            if len(rows) % 40 == 0 or len(rows) == len(keys):
                print(group, len(rows), "verified", flush=True)
    save(out / name, FIELDS, rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)

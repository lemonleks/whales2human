"""Verify S09 cuts, recover the 1 Hz tracks and measure each buoy. Adapted from T-5213."""
import csv
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
E = HERE.parent
TIE, NOR = E / "tie-break", E / "third-buoy"
sys.path.insert(1, str(TIE))
import rebuild as previous
from rebuild import digest, pulse, ranges
import paths


def read(path):
    with path.open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def write(out, name, header, rows):
    with (out / name).open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)
    if (HERE / name).is_file():
        assert read(out / name) == read(HERE / name), name
    print(name, len(rows), "rows")


def roster():
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        expected, name = line.split()
        data = (E / name).read_bytes()
        assert digest(data if name.endswith(".gz") else data.replace(b"\r\n", b"\n")) == expected, name
    expected = {}
    for label, folder in [("P", NOR), ("U", NOR / "supplement")]:
        for r in read(folder / "slices.csv"):
            key = label+r["date"].replace("-", "")+r["device"]
            expected[key] = [r["file"], r["start"], "4664", r["source"], r["raw"], r["converted"]]
    receipts = {r["view"]: r for r in read(TIE / "audio.csv")}
    for r in read(TIE / "views.csv"):
        if r["source"] == "S09":
            a = receipts[r["view"]]
            expected[r["view"]] = [r["file"], r["start"], "5099", r["archive"], a["raw"], a["wave"]]
    rows = read(HERE / "views.csv")
    assert len(rows) == len(expected) == 121 and len(set(r["date"] for r in rows)) == 20
    seen = {}
    for r in rows:
        k = r["view"]
        assert [r[c] for c in "file start prior archive raw converted".split()] == expected.pop(k)
        assert (r["source"], r["device"], r["seconds"]) == ("S09", k[-1], "240")
        t = datetime.strptime(r["file"][:20], "%Y-%m-%d--%H-%M-%S") + timedelta(seconds=int(r["start"]))
        end = t+timedelta(seconds=240)
        assert str(t.date()) == r["date"] == str(end.date())
        same = seen.setdefault(k[-1], [])
        assert all(end <= a or b <= t for a, b in same)
        same.append((t, end))
    return {r["view"]: r for r in rows}


VIEWS = roster()
GPS = {r["view"]: r for r in read(TIE / "tracks.csv")}
GPS.update({"U"+r["date"].replace("-", "")+r["device"]: r
            for r in read(NOR / "supplement/tracks.csv")})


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


def main(folder, out):
    assert __debug__ and sys.byteorder == "little" and not out.is_relative_to(E.parent)
    assert not folder.is_relative_to(E.parent) and folder != out
    folder.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for k, r in VIEWS.items():
        x, _, _ = norway(folder, k, r)
        xyz = position(folder, k, fetch=True)
        m = pulse.detect(x)
        assert np.all(np.diff(m.t) > 0)
        rows.append([k, len(m.t), digest(m.t.astype("<i8"))])
        np.savez(out / (k+".npz"), t=m.t, u=m.u, v=m.v, xyz=xyz)
        if len(rows) % 40 == 0:
            print(len(rows), "views verified", flush=True)
    write(out, "marks.csv", "view count times_sha256", rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())

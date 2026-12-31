"""Replay T-5087's tie question on a disjoint roster. All audio stays outside Git."""
import csv
from datetime import datetime, timedelta
from hashlib import sha256
import io
from pathlib import Path
import struct
import sys
from urllib.request import urlopen

import numpy as np
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
E = HERE.parent
sys.path[1:1] = [str(E/"across-the-gap"), str(E/"third-buoy")]
import audio as flac
import links
import pulse
import ranges

CATALOG = "d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699"
OVERVIEW = "813576277097ad2489b29be07b93de081e599902fb86f7b4f4fd67e232e7726d"


def digest(x):
    return sha256(x).hexdigest()


def save(path, fields, rows):
    with path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def manifest(file):
    return {r["view"]: r for r in flac.rows(HERE/file)}


VIEWS = manifest("views.csv")
CAL = links.calibration(next(r for r in flac.rows(E/"whale-minutes/recorders.csv")
                             if r["recorder"] == "BLE2019-705"))


def inputs():
    for name, h in flac.hashes(HERE/"inputs.sha256").items():
        data = (E/name).read_bytes()
        assert digest(data if name.endswith(".gz") else data.replace(b"\r\n", b"\n")) == h, name
    old = {r["date"] for r in flac.rows(E/"wrong-day/views.csv")}
    source = flac.rows(E/"whale-minutes/recordings/BLE2019-705.csv.gz")
    names = sorted("AMAR705."+r["recording"]+".flac" for r in source
                   if r["recording"][:4]=="2020" and r["recording"][9:11]!="23"
                   and int(r["seconds"]) >= 500 and int(r["fit"] or 0) >= 70 and int(r["whales"] or 0) >= 2)
    assert names == [r["file"] for k,r in VIEWS.items() if k.startswith("F")]
    assert len(VIEWS) == 226 and len(names) == len(set(names)) == 181
    spans = {}
    for k,r in VIEWS.items():
        if k.startswith("F"):
            t = datetime.strptime(r["file"][8:24], "%Y%m%dT%H%M%SZ")
        else:
            t = datetime.strptime(r["file"][:20], "%Y-%m-%d--%H-%M-%S")
            assert k[-1] == r["device"]
        t += timedelta(seconds=int(r["start"]))
        end = t+timedelta(seconds=int(r["seconds"]))
        assert str(t.date()) == str(end.date()) == r["date"] and r["date"] not in old
        assert spans.setdefault(k[:3] if k[0]=="T" else k, (t,end)) == (t,end)
    times = sorted(spans.values())
    assert len(times)==194 and all(x[1] <= y[0] for x,y in zip(times,times[1:]))


def index(out):
    for name,h in (("SHA256SUMS.txt", CATALOG), ("Recordings/recording_overview.xlsx", OVERVIEW)):
        path = out/Path(name).name
        if not path.exists():
            with urlopen(ranges.ROOT+name, timeout=120) as resp:
                data = resp.read(4_000_000)
            assert digest(data)==h
            path.write_bytes(data)
        assert digest(path.read_bytes()) == h
    catalog = {r.split("  ")[1]:r[:64] for r in (out/"SHA256SUMS.txt").read_text(
        encoding="utf8").splitlines() if "  Recordings/" in r}
    for r in VIEWS.values():
        if r["source"]=="S09":
            assert r["archive"] == catalog["Recordings/"+r["file"]]


class Stream(ranges.Recording):
    def get(self, start, length, name):
        if name.endswith(".data"):
            return ranges.request(self.url, start, length)
        return super().get(start, length, name)


def norway(out, k, receipt):
    r = VIEWS[k]
    src = Stream(out, r["file"])
    raw = np.array([src.read(root, int(r["start"])) for root in src.channels(k[-1])], dtype="<f4")
    assert raw.shape == (4,24_000_000) and np.isfinite(raw).all()
    assert digest(raw) == receipt["raw"]
    if k[:3] in ("T01","T13"):
        buf = io.BytesIO()
        np.save(buf, raw if k[-1]=="B" else raw[0], allow_pickle=False)
        token = "B_4ch" if k[-1]=="B" else k[-1]+"_top"
        assert digest(buf.getbuffer())==flac.hashes(E/"s09-wideband-slices.sha256")[
            r["date"]+"/Rec-"+token+".npy"]
    wave = np.empty((4,240*16000), "<f4")
    for i in range(4):
        wave[i] = resample_poly(raw[(i+1)%4].astype(float), 4, 25,
                                window=("kaiser",5.0), padtype="constant", cval=0)/512
    return wave


def span(header):
    assert header[:4] == b"fLaC" and int.from_bytes(header[18:21], "big") == 0x03e807
    i = 4
    while True:
        kind = header[i]
        end = i+4+int.from_bytes(header[i+1:i+4], "big")
        if kind & 127 == 3:
            table = list(struct.iter_unpack(">QQH", header[i+4:end]))
        i = end
        if kind & 128:
            break
    n, width, _ = min(row for row in table if row[0] >= 180*16000)
    assert 0 < width < 25_000_000
    return i, width, n


def blake(path, name):
    if not path.exists():
        url = flac.BASE + "adeon_ble_amar705.1-2-3-4.16/audio/" + name
        h = ranges.request(url, 0, 16384)
        i, width, _ = span(h)
        path.write_bytes(h[:i]+ranges.request(url, i, width))
    with path.open("rb") as f:
        h = f.read(16384)
    i, width, n = span(h)
    assert path.stat().st_size == i+width
    raw = flac.decode(path, n)[:180*16000].astype("<i4", copy=False)
    return raw.T.astype("<f4", order="C")*np.float32(2**-31), digest(h[:42]), digest(raw)


def track(out, k, row):
    path = out/(k+"-xyz.npy")
    pos = [int(row[a]) for a in "xyz"]
    if not path.exists():
        lo = min(pos)
        size = max(pos)+8*240-lo
        assert 0 < size < 2_000_000
        data = ranges.request(ranges.ROOT+"Recordings/"+VIEWS[k]["file"], lo, size)
        xyz = np.stack([np.frombuffer(data, "<f8", 240, p-lo) for p in pos])
        assert digest(xyz) == row["sha256"]
        np.save(path, xyz, allow_pickle=False)
    xyz = np.load(path, allow_pickle=False)
    assert xyz.shape == (3,240) and np.isfinite(xyz).all() and digest(xyz) == row["sha256"]
    return xyz


def detect(k, wave):
    return pulse.detect(wave) if k[0]=="T" else links.detect(wave, CAL, 0)


def marks(out, k, wave):
    m = detect(k, wave)
    assert np.all(np.diff(m.t)>0)
    np.savez(out/(k+".npz"), t=m.t, u=m.u, v=m.v, wave=digest(wave))


def folder():
    assert __debug__ and sys.byteorder == "little"
    out = Path(sys.argv[1]).resolve()
    assert not out.is_relative_to(E.parent)
    out.mkdir(exist_ok=True, parents=True)
    inputs()
    return out


def main(out):
    index(out)
    receipts, tracks = manifest("audio.csv"), manifest("tracks.csv")
    for k,r in VIEWS.items():
        v = receipts[k]
        if k[0]=="T":
            track(out, k, tracks[k])
            path = out/(k+".npy")
            if not path.exists():
                wave = norway(out,k,v)
                assert digest(wave)==v["wave"]
                np.save(path,wave,allow_pickle=False)
            wave = np.load(path,allow_pickle=False)
        else:
            wave,h,raw = blake(out/(k+".clip"), r["file"])
            assert (h,raw)==(v["header"],v["raw"])
        assert digest(wave)==v["wave"], k
        marks(out,k,wave)
        print(k, flush=True)


if __name__ == "__main__":
    main(folder())

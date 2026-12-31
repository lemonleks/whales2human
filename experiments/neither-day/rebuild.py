"""Read only seek-aligned ranges. Check the exact waveform before matching."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import datetime, timedelta
from pathlib import Path
import struct
import sys
import time
from urllib.request import Request, urlopen

import numpy as np

HERE = Path(__file__).resolve().parent
E = HERE.parent
sys.path.insert(0, str(E / "across-the-gap"))
import audio as flac
import links
sys.path.pop(0)

VIEWS = {r["view"]: r for r in flac.rows(HERE / "views.csv")}
CAL = {r["recorder"][-3:]: links.calibration(r)
       for r in flac.rows(E / "whale-minutes/recorders.csv")
       if r["recorder"] in flac.UNITS}


def roster():
    active = defaultdict(list)
    for r in flac.rows(flac.INDEX / "recordings/BLE2018-384.csv.gz"):
        t = r["recording"]
        if (t[:8] < "20191001" and t[9:11] not in ("00", "23") and int(r["seconds"] or 0) >= 500
                and int(r["fit"] or 0) >= 70 and int(r["whales"] or 0) >= 1):
            active[t[:8]].append((-int(r["clicks"]), t))
    assert sum(map(len, active.values())) == 367
    for j, day in enumerate(sorted(active), 1):
        yield f"E{j:03}", "384", min(active[day])[1], 0, 180, 0, "inventory"
    names = sorted(r["recording"] for r in flac.rows(flac.INDEX / "recordings/BLE2019-705.csv.gz")
                   if r["recording"].startswith("2020") and r["recording"][9:11] != "23"
                   and int(r["seconds"]) >= 500 and int(r["fit"] or 0) >= 70 and int(r["whales"] or 0) >= 2)
    for j, t in enumerate(names, 1):
        yield f"F{j:03}", "705", t, 0, 180, 0, "5099"
    old = {r["file"] for r in flac.rows(E / "wrong-day/views.csv") if r["source"] == "SADEON"}
    pairs = {(r["A"], r["B"]) for r in flac.rows(E / "ble-label-coverage/coverage.csv")}
    for j, (a, b) in enumerate(sorted(pairs), 1):
        ta, tb = (datetime.strptime(t, "%Y%m%dT%H%M%SZ") for t in (a, b))
        delta = int((ta - timedelta(seconds=51) - tb).total_seconds())
        assert 329 <= delta <= 331
        prior = "4624+4968+5087" if "AMAR384." + a + ".flac" in old else "5087"
        yield f"T{j:03}", "384", a, 0, 180, 0, prior
        yield f"S{j:03}", "705", b, 325, 191, (325-delta)*16000, prior


def inputs():
    for name, expected in flac.hashes(HERE / "inputs.sha256").items():
        data = (E / name).read_bytes()
        if not name.endswith(".gz"):
            data = data.replace(b"\r\n", b"\n")
        assert flac.digest(data) == expected, name
    keys = []
    for key, device, t, start, seconds, origin, prior in roster():
        keys.append(key)
        nominal = datetime.strptime(t, "%Y%m%dT%H%M%SZ") - timedelta(seconds=51 if device == "384" else 0)
        day = str((nominal + timedelta(seconds=start)).date())
        assert str((nominal + timedelta(seconds=start+seconds)).date()) == day
        assert list(VIEWS[key].values()) == [
            key, day, device, f"AMAR{device}.{t}.flac", str(start), str(seconds), str(origin), prior]
    assert keys == list(VIEWS) and len({r["file"] for r in VIEWS.values()}) == 624
    assert len({r["date"] for r in VIEWS.values()}) == 63 + 34 + 15


def get(url, start, size):
    end = start + size - 1
    req = Request(url, headers={"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=100) as r:
                assert r.status == 206 and r.headers["Content-Range"].startswith(f"bytes {start}-{end}/")
                data = r.read(size+1)
                if len(data) != size:
                    raise OSError("short range")
                return data
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def span(key, name, h):
    if key[0] in "TS":
        return flac.span(name, h)
    assert h[:4] == b"fLaC" and int.from_bytes(h[18:21], "big") == 0x03e807
    i = 4
    while True:
        kind = h[i]
        end = i + 4 + int.from_bytes(h[i+1:i+4], "big")
        if kind & 127 == 3:
            table = list(struct.iter_unpack(">QQH", h[i+4:end]))
        i = end
        if kind & 128:
            break
    n, width, _ = min(row for row in table if row[0] >= 180*16000)
    assert 0 < width < 25_000_000
    return i, i, i+width, n, slice(0, 180*16000)


def process(args):
    out, key, expected = args
    r = VIEWS[key]
    name = r["file"][:-5]
    path = out / "clips" / (name + ".clip")
    if not path.exists():
        url = flac.BASE + f"adeon_ble_amar{r['device']}.1-2-3-4.16/audio/{r['file']}"
        h = get(url, 0, 16384)
        i, a, b, _, _ = span(key, name, h)
        temp = path.with_suffix(".part")
        temp.write_bytes(h[:i] + get(url, a, b-a))
        temp.replace(path)
    with path.open("rb") as f:
        h = f.read(16384)
    i, a, b, n, cut = span(key, name, h)
    assert path.stat().st_size == i+b-a
    raw = flac.decode(path, n)[cut].astype("<i4", copy=False)
    assert raw.shape == (int(r["seconds"])*16000, 4)
    receipt = [key, flac.digest(h[:42]), flac.digest(raw)]
    if expected:
        assert receipt == expected[:3], key
    wave = raw.T.astype("<f4", order="C") * np.float32(2**-31)
    m = links.detect(wave, CAL[r["device"]], int(r["origin"]))
    assert np.all(np.diff(m.t) > 0)
    receipt.append(str(len(m.t)))
    if expected:
        assert receipt == expected, key
    np.savez(out / (key + ".npz"), t=m.t, u=m.u, v=m.v)
    return receipt


def main(out, jobs):
    inputs()
    assert not out.is_relative_to(E.parent)
    (out / "clips").mkdir(parents=True, exist_ok=True)
    ref = HERE / "audio.csv"
    expected = {r["view"]: list(r.values()) for r in flac.rows(ref)} if ref.exists() else {}
    if ref.exists():
        assert list(expected) == list(VIEWS)
    with ProcessPoolExecutor(jobs) as pool, (out / "audio.csv").open("w", newline="", encoding="ascii") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["view", "header", "raw", "marks"])
        results = pool.map(process, ((out, k, expected.get(k)) for k in VIEWS))
        for j, row in enumerate(results, 1):
            writer.writerow(row)
            if j % 50 == 0 or j == len(VIEWS):
                print(j, "decoded and detected", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv) > 2 else 1)

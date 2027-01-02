"""Audit stored time against HARP piece clocks without retaining audio."""
from bisect import bisect_right
from collections import Counter
import csv
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import struct
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1] / "pacific-fast-start"
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/pifsc/audio/pipan_10/crosssm/"


def rows(name, digest):
    path = ROOT / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    with path.open() as f:
        return [r for r in csv.DictReader(f) if r["recorder"] in ("crosssm_01", "crosssm_02")]


def header(row):
    url = URL + "pipan_" + row["recorder"] + "/audio/" + row["recording"]
    with urlopen(Request(url, headers={"Range": "bytes=0-65535"}), timeout=60) as r:
        if (r.status != 206 or r.headers["Content-Range"] != "bytes 0-65535/" + row["bytes"]
                or r.headers["ETag"].strip('"') != row["md5"]):
            raise ValueError(url)
        data = r.read(65536)
    info = int.from_bytes(data[18:26], "big")
    if len(data) != 65536 or data[:4] != b"fLaC" or info >> 41 != 10000 << 3:
        raise ValueError(url)
    h = data.index(b"riffharp") + 12
    count, = struct.unpack_from("<H", data, h+36)
    pieces = []
    for j in range(count):
        p = h + 56 + j*32
        y, *date, ms, size, rate = struct.unpack_from("<6BH4xI4xI8x", data, p)
        if rate != 10000 or not size or size % 2 or ms >= 1000:
            raise ValueError((url, j, rate, size))
        stamp = datetime(2000+y, *date, tzinfo=timezone.utc)
        pieces.append((int(stamp.timestamp())*1000 + ms, size//2))
    if sum(n for _, n in pieces) != info % (1 << 36):
        raise ValueError((url, count, sum(n for _, n in pieces), info % (1 << 36)))
    return pieces, sha256(data).hexdigest()


def audit(pieces, call):
    starts, clocks, steps = [], [], []
    elapsed = Decimal(0)
    for ms, samples in pieces:
        clock = Decimal(ms)/1000
        if clocks and abs(clock - clocks[-1] - (elapsed - starts[-1])) > Decimal(".05"):
            steps.append(elapsed)
        starts.append(elapsed)
        clocks.append(clock)
        elapsed += Decimal(samples)/10000
    t, utc, opening = (Decimal(call[k]) for k in ("at_s", "utc", "opening_ms"))
    if not 0 <= t < elapsed:
        raise ValueError(call)
    j = bisect_right(starts, t)-1
    err = abs(clocks[j]+t-starts[j]-utc)*1000
    naive = abs(clocks[0]+t-utc)*1000
    split = any(-1 <= (s-t)*1000 <= opening+1 for s in steps)
    near = any(abs(s-t) <= 60 for s in steps)

    # Independent scan in samples, comparing offsets from stored time.
    pos = 0
    offsets = []
    tick = int(t*10000)
    for ms, n in pieces:
        offsets.append((pos, 10*ms-pos))
        if pos <= tick < pos+n:
            delta = abs(tick+10*ms-pos-int(utc*10000))
        pos += n
    jumps = [p-tick for (_, a), (p, b) in zip(offsets, offsets[1:]) if abs(b-a)>500]
    assert delta == err*10 and abs(tick+offsets[0][1]-int(utc*10000)) == naive*10
    assert split == any(-10 <= d <= opening*10+10 for d in jumps)
    assert near == any(abs(d) <= 600000 for d in jumps)
    return err, naive, split, near, len(steps)


files = rows("recordings.csv", "9eb08d58fd6dd8356e674192ffbb476e97b0078581eace97ebe8ceb0737a1e38")
calls = rows("calls.csv", "d3bd65afdd09a06cc2a58aec93f205ba53b7772e3e18ae5b8b7e981acf3c0e92")
assert len(files) == len({f["recording"] for f in files}) == 32
print("file pieces steps calls fast misses naive_misses split near max_ms naive_max_ms prefix_sha256")
dates = {}
for f in files:
    name = f["recording"].split(".")[0]
    pieces, digest = header(f)
    counts = Counter(calls=0, fast=0, misses=0, naive=0, split=0, near=0)
    worst = baseline = 0
    for c in calls:
        if c["file"] != name:
            continue
        err, naive, split, near, steps = audit(pieces, c)
        worst, baseline = max(worst, err), max(baseline, naive)
        counts.update(calls=1, fast=int(float(c["opening_ms"]) < 500),
                      misses=int(err > 1), naive=int(naive > 1), split=int(split), near=int(near))
        if err > 1 or split:
            print("check", name, c["at_s"], err, split)
    if not counts["calls"]:
        steps = sum(abs(10*(b-a)-n)>500 for (a,n),(b,_) in zip(pieces, pieces[1:]))
        worst = baseline = "nan"
    dates.setdefault(name.split("_")[3], Counter()).update(counts)
    print(name, len(pieces), steps, *counts.values(), float(worst), float(baseline), digest)
total = sum(dates.values(), Counter())
assert total["calls"] == len(calls)
largest = max(dates, key=lambda d: dates[d]["calls"])
print(len(dates), "dates,", sum(d["calls"] > 0 for d in dates.values()), "with calls", dict(total))
print("without", largest, dict(total - dates[largest]))

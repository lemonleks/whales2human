"""List SB02 files and measure nominal coverage in integer samples."""
import csv
import hashlib
import json
import sys
import time
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = "https://storage.googleapis.com/"
BUCKET = "noaa-passive-bioacoustic"
PREFIX = "sanctsound/audio/sb02/sanctsound_sb02_09/audio/"
RATE = 48000
HERE = Path(__file__).resolve().parent


def fetch(req):
    for attempt in range(4):
        try:
            with urlopen(req, timeout=45) as r:
                if isinstance(req, str):
                    return json.load(r)
                data = r.read(43)
                if r.status != 206 or len(data) != 42:
                    raise ValueError("expected a 42-byte range")
                return data, r.headers["x-goog-generation"]
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def stamp(file):
    return datetime.strptime(file.split("_")[-1], "%y%m%d%H%M%S.flac")


def listing():
    params = dict(prefix=PREFIX, fields="nextPageToken,items(name,generation)")
    files = {}
    while True:
        page = fetch(f"{ROOT}storage/v1/b/{BUCKET}/o?" + urlencode(params))
        for item in page["items"]:
            name = item["name"].removeprefix(PREFIX)
            if not name.lower().endswith(".flac"):
                continue
            t = stamp(name)
            if t in files:
                raise ValueError(name)
            files[t] = name, item["generation"]
        if "nextPageToken" not in page:
            return files
        params["pageToken"] = page["nextPageToken"]


def header(pair):
    name, gen = pair
    url = f"{ROOT}{BUCKET}/{PREFIX}{name}?generation={gen}"
    data, version = fetch(Request(url, headers={"Range": "bytes=0-41"}))
    if version != gen or data[:4] != b"fLaC" or data[4] & 127 or data[5:8] != b"\0\0\x22":
        raise ValueError(name)
    word = int.from_bytes(data[18:26], "big")
    count = word & ((1 << 36) - 1)
    if word >> 36 != (RATE << 8) + 15 or not count:
        raise ValueError(name)
    return count, hashlib.sha256(data).hexdigest()


def missing(intervals, margin, trim):
    cursor = -margin * RATE
    stop = (48 + margin) * RATE
    gap = 0
    for a, b in intervals:
        gap += max(0, min(stop, a + trim * RATE) - cursor)
        cursor = max(cursor, b - trim * RATE)
    return gap + max(0, stop - cursor)


def main():
    source = HERE.parent / "train-loss/inputs.csv"
    if hashlib.sha256(source.read_bytes()).hexdigest() != (
        "8ab06102ba7081b663f4844413559520fab7a5c91074626a6b9f3a19b9416c9b"
    ):
        raise ValueError(source)
    rows = [r for r in csv.DictReader(source.read_text().splitlines()) if "_SB01_09_" in r["file"]]
    files = listing()
    starts = sorted(files)
    print(len(starts), "SB02 files", file=sys.stderr)
    windows = {}
    for row in rows:
        t = stamp(row["file"])
        offsets = [int((s - t).total_seconds()) for s in starts]
        first = bisect_right(offsets, -300) - 1
        if first < 0:
            raise ValueError(t)
        windows[t] = starts[first:bisect_right(offsets, 347)]
    used = sorted(set().union(*windows.values()))
    with ThreadPoolExecutor(4) as pool:
        info = dict(zip(used, pool.map(header, [files[s] for s in used])))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("target,file,generation,samples,sha256,core_gap,wide_gap,trim_core_gap,trim_wide_gap,single".split(","))
    for t, group in windows.items():
        spans = []
        for s in group:
            a = int((s - t).total_seconds()) * RATE
            spans.append((a, a + info[s][0]))
        gaps = [missing(spans, m, k) for k in (0, 1) for m in (0, 300)]
        single = any(missing([span], 300, 0) == 0 for span in spans)
        for s in group:
            out.writerow([t, *files[s], *info[s], *gaps, int(single)])


if __name__ == "__main__":
    main()

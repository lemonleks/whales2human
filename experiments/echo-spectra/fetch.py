"""Fetch only the preselected Rockhopper intervals into a private cache.

Run from the project root. Without --fetch, print the schedule and do no I/O
on the network. Method adapted from T-2871 gulf-fast-start/whale.py.
"""
import argparse
import base64
import hashlib
import json
import runpy
import urllib.request
from fractions import Fraction as F
from pathlib import Path

ROOT = "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/"
RATE = 197368
LIMIT = 300_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Budget:
    """Count reserved response bytes even across restarts and failed attempts."""
    def __init__(self, directory):
        self.journal = directory / "ranges.jsonl"
        self.used = 0
        if self.journal.exists():
            for line in self.journal.read_text(encoding="utf8").splitlines():
                self.used += json.loads(line)["length"]

    def reserve(self, key, start, length):
        if not 0 < length <= LIMIT - self.used:
            raise ValueError("300 MB cap would be exceeded")
        self.used += length
        with self.journal.open("a", encoding="utf8") as log:
            print(json.dumps(dict(encounter=key, start=start, length=length)), file=log)


class Source:
    def __init__(self, row, budget):
        self.row = row
        self.url = ROOT + row["file"]
        self.size = int(row["bytes"])
        self.budget = budget
        self.version = None
        self.queries = []

    def get(self, a, b):
        if not 0 <= a < b <= self.size:
            raise ValueError("range outside the published object")
        self.budget.reserve(self.row["encounter"], a, b-a)
        tag = '"' + base64.b64decode(self.row["md5"]).hex() + '"'
        headers = {"Range": f"bytes={a}-{b-1}", "If-Match": tag, "Accept-Encoding": "identity"}
        request = urllib.request.Request(self.url, headers=headers)
        with urllib.request.urlopen(request, timeout=90) as response:
            h = response.headers
            generation = h.get("x-goog-generation")
            if (response.status != 206 or h.get("Content-Range") != f"bytes {a}-{b-1}/{self.size}"
                    or h.get("Content-Length") != str(b-a) or h.get("ETag") != tag
                    or h.get("Content-Encoding", "identity") != "identity"
                    or not generation or (self.version and generation != self.version)):
                raise OSError("non-range response or unverified version, stopped before reading body")
            self.version = generation
            raw = response.read(b-a)
        if len(raw) != b-a:
            raise OSError("truncated range")
        self.queries.append(dict(start=a, stop=b, sha256=digest(raw)))
        return raw


def metadata(header):
    if header[:4] != b"fLaC":
        raise ValueError("not native FLAC")
    pos = 4
    while True:
        tag = header[pos]
        n = int.from_bytes(header[pos+1:pos+4], "big")
        if tag & 127 == 0:
            info = header[pos+4:pos+4+n]
        pos += 4+n
        if tag & 128:
            break
    width = int.from_bytes(info[:2], "big")
    word = int.from_bytes(info[10:18], "big")
    samples = word & ((1 << 36)-1)
    marker = header[pos:pos+4]
    if (len(info) != 34 or not width or info[:2] != info[2:4] or not samples
            or word >> 44 != RATE or (word >> 41) & 7 or (word >> 36) & 31 != 23
            or marker[:2] != b"\xff\xf8" or marker[2] & 15 != 0 or marker[2] >> 4 in (0, 6, 7)):
        raise ValueError("unexpected fixed-block mono 24-bit format")
    return info, pos, width, samples, marker


def frames(data, marker):
    """Frame numbers are UTF-8 coded unsigned integers with a header CRC-8."""
    pos = -1
    while (pos := data.find(marker, pos+1)) >= 0:
        if len(data)-pos < 10:
            return
        lead = data[pos+4]
        n = next((i for i in range(8) if (lead << i) & 128 == 0), 8)
        if n == 1 or n > 4:
            continue
        n = max(1, n)
        tail = data[pos+5:pos+4+n]
        if any(x & 192 != 128 for x in tail):
            continue
        k = lead if n == 1 else lead & (127 >> n)
        for x in tail:
            k = 64*k + (x & 63)
        crc = 0
        for x in data[pos:pos+5+n]:
            crc ^= x
            for _ in range(8):
                crc = (crc*2 ^ (7 if crc >= 128 else 0)) & 255
        if not crc:
            yield k, pos


def clip(row, source):
    header = source.get(0, 20000)
    info, pos, width, samples, marker = metadata(header)
    begin = (F(row["origin"]) + int(row["start"]) - 3)*RATE
    end = (F(row["origin"]) + int(row["end"]) + 3)*RATE
    first, stop = begin // width, -(-end // width)
    if first < 0 or stop*width >= samples:
        raise ValueError("insufficient context")
    index = {0: pos, (samples+width-1)//width: source.size}
    for need in (first, stop):
        for _ in range(8):
            if need in index:
                break
            i = max(k for k in index if k < need)
            j = min(k for k in index if k > need)
            pred = index[i] + (need-i)*(index[j]-index[i])//(j-i)
            offset = max(0, min(source.size-32000, pred-16000))
            hits = list(frames(source.get(offset, offset+32000), marker))
            if len(hits) < 2 or any(b != a+1 for (a, _), (b, _) in zip(hits, hits[1:])):
                raise ValueError("frame sequence not verified")
            index.update({k: off+offset for k, off in hits})
        if need not in index:
            raise ValueError("exact boundary not found")
    raw = source.get(index[first], index[stop])
    # Retain each complete compressed frame. Declare only the sample count
    # actually returned. The whole-track decoded MD5 cannot cover a subset.
    info = bytearray(info)
    word = int.from_bytes(info[10:18], "big") >> 36
    count = (stop-first)*width
    info[10:18] = (word << 36 | count).to_bytes(8, "big")
    info[18:34] = bytes(16)
    flac = b"fLaC\x80\x00\x00\x22" + info + raw
    meta = dict(row, url=source.url, generation=source.version, ranges=source.queries,
                first_sample=first*width, samples=count, fs=RATE, block=width,
                frame_start=first, frame_stop=stop, clip_sha256=digest(flac))
    return meta, flac


def save(row, dest, budget):
    path = dest / f"{row['encounter']:02d}.flac"
    note = path.with_suffix(".json")
    if path.exists() and note.exists():
        old = json.loads(note.read_text(encoding="utf8"))
        if not all(old[k] == v for k, v in row.items()) or digest(path.read_bytes()) != old["clip_sha256"]:
            raise ValueError("cache mismatch")
        return old
    if path.exists() or note.exists():
        raise ValueError("incomplete cache")
    meta, flac = clip(row, Source(row, budget))
    with path.open("xb") as f:
        f.write(flac)
    with note.open("x", encoding="utf8") as f:
        json.dump(meta, f, indent=2)
    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private", type=Path, nargs="?")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--older", action="store_true", help="use the separate T-2886 panel")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run without optimization")
    if args.fetch:
        if args.private is None or args.private.resolve().is_relative_to(Path.cwd().resolve()):
            parser.error("supply a directory outside the repository")
        args.private.mkdir(parents=True, exist_ok=True)
        budget = Budget(args.private)
    rows = runpy.run_path(str(Path(__file__).with_name("older.py" if args.older else "candidates.py")))["selected"]
    for item in rows():
        row = json.loads(json.dumps(item, default=str))
        if not args.fetch:
            print(row["encounter"], row["start"], row["end"], row["file"])
            continue
        meta = save(row, args.private, budget)
        print(row["encounter"], meta["samples"], meta["clip_sha256"], budget.used, flush=True)


if __name__ == "__main__":
    main()

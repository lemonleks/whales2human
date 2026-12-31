"""Independent offline verification of the 24 Rockhopper excerpts.

Run at repository root with caches made by fetch.py:
    python3 -I -B experiments/echo-spectra/check_ranges.py FIRST OLDER
All manifest stops are exclusive. To verify unwrapped archive slices instead,
add --raw and supply the same two directories containing NN.bin range bodies.
No audio is fetched. No complete-file hash is recomputed from a partial file.
"""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
RATE, BLOCK = 197368, 1152
PINS = {
    "plan.md": "2ff057bb98e9690fbce7747e85c82bbd2a287f61224a70700f3b9940ae0c3c67",
    "transfer.md": "1cd4639e633161597bde3da37f38cd7c4f8acdc0c79af9364cce882fb6c5787e",
    "candidates.py": "683c636c6da10b987899be765f3f0e13074bff7e23332c91d83fbb31d8b2fb34",
    "older.py": "add3c905d5167706bc3f890bc58472794a0358efb6f6b0865abe78bb65186a8c",
    "ranges.csv": "6778dbea631d0df5890ff5a9042e6c2e95c5bbb51d2afbb45d9300be95f74a80",
}


def crc8(c):
    for _ in range(8):
        c = ((c << 1) ^ (7 if c & 128 else 0)) & 255
    return c


CRC = list(map(crc8, range(256)))


def check_frames(data, first, end):
    # Read every FLAC frame header, not just the two seek boundaries.
    marker = bytes.fromhex("ff f8 30 0c")
    assert data.startswith(marker)
    start, expected = 0, first
    while start >= 0:
        lead = data[start + 4]
        n = (1 if lead < 128 else 2 if lead >> 5 == 6 else
             3 if lead >> 4 == 14 else 4 if lead >> 3 == 30 else 0)
        if n:
            q = data[start:start + 4 + n]
            crc = 0
            for x in q:
                crc = CRC[x ^ crc]
            if crc == data[start + 4 + n]:
                k = lead & (255 >> (1+n)) if n > 1 else lead
                for x in q[5:]:
                    assert x >> 6 == 2
                    k = k*64 + (x & 63)
                assert k == expected, (k, expected)
                expected += 1
        start = data.find(marker, start + 4)
    assert expected == end


def check_clip(directory, row, pin, raw):
    stem = directory / f"{row['encounter']:02d}"
    first, end = int(pin["sample_start"]), int(pin["sample_stop"])
    start, stop = int(pin["byte_start"]), int(pin["byte_stop"])
    left = (Fraction(row["origin"]) + row["start"] - 3) * RATE
    right = (Fraction(row["origin"]) + row["end"] + 3) * RATE
    assert left // BLOCK * BLOCK == first and -(-right // BLOCK)*BLOCK == end
    assert 0 <= start < stop <= int(row["bytes"])
    if raw:
        payload = stem.with_suffix(".bin").read_bytes()
    else:
        meta = json.loads(stem.with_suffix(".json").read_bytes())
        assert all(meta[k] == v for k, v in row.items()), stem.name
        assert meta["generation"] == pin["generation"]
        assert meta["first_sample"] == first and meta["samples"] == end - first
        assert meta["fs"] == RATE and meta["block"] == BLOCK
        assert meta["frame_start"]*BLOCK == first and meta["frame_stop"]*BLOCK == end
        assert meta["ranges"][-1] == dict(start=start, stop=stop, sha256=pin["body_sha256"])
        clip = stem.with_suffix(".flac").read_bytes()
        assert sha256(clip).hexdigest() == pin["clip_sha256"] == meta["clip_sha256"]
        assert clip[:8] == bytes.fromhex("66 4c 61 43 80 00 00 22")
        assert int.from_bytes(clip[18:26], "big") == ((RATE << 44) | (23 << 36) | (end-first))
        payload = clip[42:]
    assert len(payload) == stop - start
    assert sha256(payload).hexdigest() == pin["body_sha256"], stem.name
    check_frames(payload, first // BLOCK, end // BLOCK)
    return dict(row, first_sample=first, samples=end-first)


def verify(first, older, raw=False):
    if not __debug__:
        raise SystemExit("Run without Python optimization")
    for name, expected in PINS.items():
        assert sha256((HERE / name).read_bytes()).hexdigest() == expected, name
    with (HERE / "ranges.csv").open(encoding="ascii", newline="") as f:
        pins = list(csv.DictReader(f))
    assert len(pins) == 24
    caches = {}
    for panel, script, root in [("first", "candidates.py", first), ("older", "older.py", older)]:
        select = runpy.run_path(str(HERE / script))["selected"]
        rows = [json.loads(json.dumps(r, default=str)) for r in select()]
        parts = [p for p in pins if p["panel"] == panel]
        assert len(rows) == len(parts) == 12
        assert [r["encounter"] for r in rows] == [int(p["id"]) for p in parts]
        checked = [check_clip(root, r, p, raw) for r, p in zip(rows, parts)]
        frames = sum(r["samples"] for r in checked) // BLOCK
        size = sum(int(p["byte_stop"])-int(p["byte_start"]) for p in parts)
        print(panel, len(checked), "intervals,", frames, "frames,", size, "archive bytes")
        caches[panel] = (root, checked)
    return caches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("older", type=Path)
    parser.add_argument("--raw", action="store_true")
    args = parser.parse_args()
    verify(args.first, args.older, args.raw)

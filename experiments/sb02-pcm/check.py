"""Exact PCM overlaps in pinned SB02 FLAC ranges. Audio stays in memory."""
import csv
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/sb02/sanctsound_sb02_09/audio/"
MANIFEST = Path(__file__).resolve().parents[1] / "stellwagen-flanks/windows.csv"


def fetch(url, span, size):
    data = subprocess.check_output(["curl", "-fsS", "--retry", "3", "--max-time",
                                    "60", "--max-filesize", str(size), "-r", span, url])
    assert len(data) == size
    return data


def decode(data, count):
    pcm = subprocess.check_output(["flac", "-d", "--totally-silent", "--force-raw-format", "--endian=little",
                                   "--sign=signed", "--until=" + str(count), "-c", "-"],
                                  input=data)
    assert len(pcm) == 2 * count
    return pcm


def edge(item):
    i, row = item
    url = URL + row["file"] + "?generation=" + row["generation"]
    header = fetch(url, "0-41", 42)
    assert hashlib.sha256(header).hexdigest() == row["sha256"]
    assert header[8:12] == bytes.fromhex("10001000")
    bits = int.from_bytes(header[18:26], "big")
    n = int(row["samples"])
    assert bits == (48000 << 44) + (15 << 36) + n
    size = 131072
    while True:
        if i % 2:
            data = fetch(url, f"0-{size-1}", size)
            # Skip metadata and require room for twelve maximum-sized frames.
            pos = 4
            while pos + 4 <= size:
                last = data[pos] & 128
                pos += 4 + int.from_bytes(data[pos+1:pos+4], "big")
                if last:
                    break
            if size - pos >= 12 * int.from_bytes(header[15:18], "big"):
                pcm = decode(data, 48000)
                break
        else:
            data = fetch(url, f"-{size}", size)
            # Fixed 4096-sample frames. Locate the frame containing sample n-48000.
            frame = (n - 48000) // 4096
            marker = bytes.fromhex("fff8ca08") + chr(frame).encode("utf8")
            pos = data.find(marker)
            if pos >= 0:
                assert data.count(marker) == 1
                count = n - frame * 4096
                stream = header[:4] + b"\x80" + header[5:21] + ((15 << 36) + count).to_bytes(5, "big") + bytes(16)
                pcm = decode(stream + data[pos:], count)[-96000:]
                break
        size *= 2
        if size > 2097152:
            raise ValueError(row["file"])
    return pcm, size, hashlib.sha256(data).hexdigest()


def variable(data):
    return data != data[:2] * (len(data) // 2)


def match(a, b):
    # Search for the first sample at every eligible earlier offset.
    best = next((96000 - p for p in range(0, 86401, 2)
                 if a.startswith(b[:2], p) and a[p:] == b[:96000-p]
                 and variable(a[p:])), 0)
    # Independently enumerate candidate endpoints on the later side.
    end = b.rfind(a[-9600:])
    while end >= 0:
        length = end + 9600
        if end % 2 == 0 and a.endswith(b[:length]) and variable(b[:length]):
            break
        end = b.rfind(a[-9600:], 0, end + 9599)
    assert best == (end + 9600 if end >= 0 else 0)
    return best // 2


def start(row):
    return datetime.strptime(row["file"][-17:-5], "%y%m%d%H%M%S")


def main():
    with MANIFEST.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 112
    with ThreadPoolExecutor(4) as pool:
        edges = list(pool.map(edge, enumerate(rows)))
    print("date,nominal,exact_nominal,longest,rotated,injected,constant_edges,tail_bytes,head_bytes,tail_sha256,head_sha256")
    for i in range(0, 112, 2):
        x, y = rows[i:i+2]
        assert x["target"] == y["target"]
        k = int(x["samples"]) - 48000 * int((start(y) - start(x)).total_seconds())
        assert 4800 <= k <= 48000
        (a, sa, ha), (b, sb, hb) = edges[i:i+2]
        injected = match(a, a[-2*k:] + b[2*k:])
        assert injected >= k
        nominal = a[-2*k:] == b[:2*k] and variable(b[:2*k])
        print(x["target"][:10], k, int(nominal), match(a, b),
              match(a, edges[(i+3) % 112][0]), injected,
              2 - variable(a) - variable(b), sa, sb, ha, hb, sep=",")


if __name__ == "__main__":
    main()

"""The first bytes of an archive file, checked against the SHA-256 in ranges.tsv before anything reads them.

ranges.tsv: archive name, last byte asked for (the range is 0 to this byte, both included), bytes received, SHA-256 of these bytes.
The ranges were cut from whole files whose MD5 matched the archive's listing."""
import csv
import hashlib
import os
import subprocess
from pathlib import Path

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
NAME = "boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_{}/audio/SHRU_{}.flac"
with open(Path(__file__).with_name("ranges.tsv"), newline="") as f:
    PINS = {(q["name"], int(q["last"])): (int(q["bytes"]), q["sha256"]) for q in csv.DictReader(f, delimiter="\t")}


def right(path, pin):
    h, size = hashlib.sha256(), 0
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
            size += len(b)
    return (size, h.hexdigest()) == pin


def get(path, site, name, last):
    """Fetches bytes 0 to last into path if it is not there. Stops if the bytes, fetched now or found there, are not the pinned ones."""
    name = NAME.format(site, name)
    pin = PINS[name, last]
    if not os.path.exists(path):
        part = f"{path}.part"
        subprocess.run(["curl", "-sSf", "--retry", "3", "-r", f"0-{last}", "-o", part, URL + name], check=True)
        if not right(part, pin):
            raise SystemExit(f"SHA-256 differs from ranges.tsv: {part}")
        os.replace(part, path)
    elif not right(path, pin):
        raise SystemExit(f"SHA-256 differs from ranges.tsv: {path}")

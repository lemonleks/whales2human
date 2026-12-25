"""Verify the fixed cross-date panel, optionally fetching the pinned originals."""

from pathlib import Path
import sys
from hashlib import sha256
import csv
import subprocess
import soundfile

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/"


def inventory():
    p = Path(__file__).with_name("dates.csv")
    assert (
        sha256(p.read_bytes()).hexdigest()
        == "9851ebb002f5e15a83700821bbcc1ffd379266d9eafbe3d244589f50f39a53a6"
    )
    with p.open() as f:
        yield from csv.DictReader(f)


def verify(file, r):
    assert file.stat().st_size == int(r["size"])
    assert sha256(file.read_bytes()).hexdigest() == r["sha256"]
    meta = soundfile.info(file)
    assert meta.channels == 4 and meta.samplerate == 16000


def get(folder, r):
    target = folder / r["file"]
    if not target.exists():
        amar = target.name[:7].lower()
        site = "ble" if amar in ("amar384", "amar705") else "sav"
        url = f"{BASE}{site}/adeon_{site}_{amar}.1-2-3-4.16/audio/{target.name}"
        tmp = target.with_suffix(".partial")
        subprocess.run(
            ["curl", "-fSs", "--max-time", "120", "--retry", "2", "-o", str(tmp), url],
            check=True,
        )
        verify(tmp, r)
        tmp.rename(target)
    verify(target, r)
    return target


def main(folder):
    folder.mkdir(exist_ok=True)
    for index, r in enumerate(inventory(), 1):
        try:
            target = get(folder, r)
            print(index, target.name, "verified", flush=True)
        except (OSError, subprocess.CalledProcessError, AssertionError):
            print(index, r["file"], "unavailable or different", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

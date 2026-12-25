"""Download the recordings named in a list and check their checksums.

    python fetch.py LIST.csv AUDIO_DIR --match ble/adeon_ble_amar705

LIST.csv has the columns file, bytes and sha256 (or md5, as the bucket gives it
for recordings outside the published lists). A file that is already there and
passes the check is not loaded again. Any mismatch stops the program.
"""
import argparse, csv, hashlib, pathlib, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/"


def digest(path, row):
    h = hashlib.new("sha256" if "sha256" in row else "md5")
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest() == (row.get("sha256") or row["md5"])


def get(row, out):
    path = out / row["file"].split("/")[-1]
    if path.exists() and digest(path, row):
        return path
    part = path.with_suffix(".part")
    for attempt in range(6):
        try:
            with urllib.request.urlopen(BASE + row["file"], timeout=120) as r, open(part, "wb") as f:
                while block := r.read(1 << 20):
                    f.write(block)
            if part.stat().st_size == int(row["bytes"]):
                break
        except OSError as error:
            print("again", path.name, type(error).__name__, flush=True)
        time.sleep(2 ** attempt)
    if not digest(part, row):
        raise SystemExit(f"checksum does not match: {path.name}")
    part.rename(path)                       # only complete, checked files get the final name
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("list"); p.add_argument("audio"); p.add_argument("--match", default="")
    a = p.parse_args()
    out = pathlib.Path(a.audio); out.mkdir(parents=True, exist_ok=True)
    rows = [r for r in csv.DictReader(open(a.list)) if a.match in r["file"]]
    with ThreadPoolExecutor(6) as pool:
        done = [str(x) for x in pool.map(lambda r: get(r, out), rows)]
    print(f"{len(done)} of {len(rows)} files present, every checksum correct")

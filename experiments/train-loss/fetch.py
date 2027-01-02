"""Fetch the first 6 MiB of each pinned public object outside the repo."""

import csv
import hashlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = "https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio"
SIZE = 6 * 1024**2


def fetch(row):
    name = row["file"]
    path = folder / name
    site, deployment = name.lower().split("_")[1:3]
    url = f"{ROOT}/{site}/sanctsound_{site}_{deployment}/audio/{name}"
    req = urllib.request.Request(
        f"{url}?generation={row['generation']}", headers={"Range": f"bytes=0-{SIZE - 1}"}
    )
    if not path.exists():
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=90) as response:
                    data = response.read(SIZE + 1)
                    if (
                        response.status != 206
                        or len(data) != SIZE
                        or response.headers.get("x-goog-generation") != row["generation"]
                    ):
                        raise OSError(f"Wrong version or range for {name}")
                path.write_bytes(data)
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2**attempt)
    return f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {name}\n"


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise SystemExit("Use a directory outside the checkout")
    folder.mkdir(parents=True, exist_ok=True)
    with (HERE / "inputs.csv").open() as source, ThreadPoolExecutor(8) as pool:
        manifest = "".join(pool.map(fetch, csv.DictReader(source)))
    (folder / "prefix.sha256").write_text(manifest)
    pin = HERE / "prefix.sha256"
    if pin.exists() and manifest != pin.read_text():
        raise SystemExit("Prefix hash mismatch")
    print("Checked", len(manifest.splitlines()), "prefixes")

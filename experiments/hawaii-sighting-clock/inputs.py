"""Read the pinned HICEAS inputs. Keep the NOAA files outside the repository."""

import csv
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BUCKET = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/"
# T-1539 key -> cruise, detection, sighting, field encounter
CASES = {
    "2017-07-16": (1706, 53, 23, "1706-41"),
    "2017-09-18": (1706, 291, 137, "1706-285"),
    "2017-12-01-420": (1705, 420, 160, "1705-420"),
}
HEADERS = "e7e98cb6ac5789aac678327cddf520025e26986bcf6c5b633239d12f85d1b86d"
LOCAL = {
    "hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "hawaii-codas-minutes.csv": "f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8",
    "hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "pacific-arrival.sha256": "1f2e9986a72bca9d73f9695dad097b8a8780933140a42bfd28c44ed7dce84348",
}
REMOTE = {
    "dclde.xlsx": ("DCLDE2020%20DetectionData.xlsx", "ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c"),
    "Sette.csv": ("DCLDE_SetteGPS.csv", "0c27a3c7333ede017bd360696229c64d2264fd8c2fb8bd138a30d6249b4a6f11"),
    "Lasker.csv": ("DCLDE_LaskerGPS.csv", "7cac76094921717bf2f19be5219b5919faf06e9009bd5ed1758c816cb8d646cb"),
}


def check(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")


def selected(name):
    with (ROOT / name).open(newline="") as src:
        return [r for r in csv.DictReader(src) if r["encounter"] in CASES]


def inputs(cache):
    if cache.resolve().is_relative_to(ROOT.parent):
        raise ValueError("Use a cache outside the checkout")
    for name, digest in LOCAL.items():
        check(ROOT / name, digest)
    cache.mkdir(parents=True, exist_ok=True)
    for name, (url, digest) in REMOTE.items():
        path = cache / name
        if not path.exists():
            with urlopen(BUCKET + "metadata/" + url, timeout=30) as r:
                path.write_bytes(r.read())
        check(path, digest)

    def header(stem):
        path = cache / (stem + ".head")
        if not path.exists():
            url = f"{BUCKET}{stem[:4]}_FLAC/{stem}.flac"
            with urlopen(Request(url, headers={"Range": "bytes=0-41"}), timeout=30) as r:
                data = r.read(43)
                if r.status != 206 or len(data) != 42 or not data.startswith(b"fLaC"):
                    raise ValueError(f"Expected a FLAC range for {stem}")
                path.write_bytes(data)
        return path.read_bytes()

    minutes = selected("hawaii-codas-minutes.csv")
    stems = sorted({m["file"] for m in minutes})
    with ThreadPoolExecutor(max_workers=5) as pool:
        headers = dict(zip(stems, pool.map(header, stems), strict=True))
    digest = sha256(b"".join(headers.values())).hexdigest()
    if digest != HEADERS:
        raise ValueError("Unexpected FLAC headers")
    print(f"{len(headers)} FLAC headers verified")
    return minutes, headers

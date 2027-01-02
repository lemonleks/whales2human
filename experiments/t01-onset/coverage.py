"""Check potential pairs. Do not output raw tracks or locations."""

import argparse
from collections import Counter
import csv
from datetime import datetime
from itertools import combinations
import hashlib
import io
import json
import wave
import zipfile
from pathlib import Path
import urllib.request

NAVY = (
    "https://docs.google.com/spreadsheets/d/"
    "1IgBFqlqTelROvpP_A80RUciuMJS1JlKmsekRcAHiD7U/export?format=csv"
)
NOAA = (
    "https://services2.arcgis.com/C8EMgrsFcRFL6LrL/arcgis/rest/services/"
    "passive_acoustic_data_230911/FeatureServer"
)
FIELDS = "OID,TYPE,PROJECT_NAME,PLATFORM_NAME,INSTRUMENT_NAME,DATA_COLLECTION_NAME"


def get(name, url, cache):
    if cache is not None:
        return (cache / (name + ".dat")).read_bytes()
    with urllib.request.urlopen(url, timeout=90) as response:
        return response.read()


def navy(cache):
    raw = get("navylist0", NAVY, cache)
    print("Navy CSV sha256", hashlib.sha256(raw).hexdigest())
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    whales = [r for r in rows if r["Species"] == "Sperm whale"]
    dates = Counter(
        datetime.strptime(r["Deployment Date"], "%m/%d/%Y").date() for r in whales
    )
    print(
        "Navy total sperm_whale dates repeated_dates",
        len(rows),
        len(whales),
        len(dates),
        sum(n > 1 for n in dates.values()),
    )
    print("tag_types", sorted(Counter(r["Tag Type"] for r in whales).items()))
    print(
        "2025-05-07",
        sorted(
            (r["Tag ID"], r["Tag Type"])
            for r in whales
            if r["Deployment Date"] in {"5/7/2025", "05/07/2025"}
        ),
    )


def noaa(layer, cache):
    base = f"{NOAA}/{layer}/query?where=1%3D1&"
    expected = json.loads(
        get(f"padc{layer}", base + "returnCountOnly=true&f=json", cache)
    )["count"]
    rows = []
    for i in range(0, expected, 500):
        url = (
            base + f"outFields={FIELDS}&returnGeometry=false&orderByFields=OID"
            f"&resultOffset={i}&resultRecordCount=500&f=json"
        )
        batch = json.loads(get(f"platform_{layer}_{i}", url, cache))
        rows.extend(item["attributes"] for item in batch["features"])
    if len(rows) != expected or len({r["OID"] for r in rows}) != expected:
        raise ValueError("Incomplete or duplicated pages")
    rows.sort(key=lambda r: r["OID"])
    projection = json.dumps(
        [[r[k] for k in FIELDS.split(",")] for r in rows],
        separators=(",", ":"),
        ensure_ascii=True,
    )
    raw = [r for r in rows if r["TYPE"] == "Raw"]
    print("NCEI layer rows raw", layer, expected, len(raw))
    print("fields sha256", hashlib.sha256(projection.encode()).hexdigest())
    print(
        "raw platforms", sorted(Counter(str(r["PLATFORM_NAME"]) for r in raw).items())
    )


def japan(root):
    pins = Path(__file__).resolve().parents[1] / "dive-transfer/inputs.sha256"
    files = {}
    for line in pins.read_text().splitlines():
        sha, name = line.split()
        path = root / "S2870J" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(name)
        with path.open(newline="") as f:
            data = csv.DictReader(f)
            fields = sorted(data.fieldnames)
            times = [
                (datetime.fromisoformat(r["time"]), float(r["depth"])) for r in data
            ]
        if any((v[0] - u[0]).total_seconds() != 1 for u, v in zip(times, times[1:])):
            raise ValueError("unexpected time spacing")
        print(name[:8], len(times), *fields)
        files[name[:8]] = times
    for a, b in combinations(files, 2):
        x, y = files[a], files[b]
        start = max(x[0][0], y[0][0])
        stop = min(x[-1][0], y[-1][0])
        if stop < start:
            continue
        print("common UTC samples", a, b, int((stop - start).total_seconds()) + 1)
        for limit in (5, 10, 20, 50, 100):
            deep_a = [t for t, z in x if z > limit]
            deep_b = [t for t, z in y if z > limit]
            gap = max(deep_a[0], deep_b[0]) - min(deep_a[-1], deep_b[-1])
            print("threshold_m gap_between_spans_s", limit, int(gap.total_seconds()))


def duplicate(root):
    path = root / "S5529A/codas.zip"
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "46096d006cfa99fdddd9d4461f5c3399ecad69672a8bb4cb0c183d3e11999512"
    ):
        raise ValueError("unexpected archive")
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError("bad CRC")
        print("WAV count", sum(n.endswith(".wav") for n in z.namelist()))
        blobs = [z.read("sperm whale coda" + suffix + ".wav") for suffix in ("", "2")]
    print("identical files", blobs[0] == blobs[1])
    audio = []
    for raw in blobs:
        with wave.open(io.BytesIO(raw), "rb") as f:
            meta = (
                f.getnchannels(),
                f.getsampwidth(),
                f.getframerate(),
                f.getnframes(),
            )
            pcm = f.readframes(meta[-1])
            audio.append((meta, pcm))
            print(
                "channels bytes Hz frames SHA256",
                *meta,
                hashlib.sha256(pcm).hexdigest(),
            )
    print("identical audio", audio[0] == audio[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument(
        "--catalogues",
        action="store_true",
        help="also check the US Navy and NOAA inventories",
    )
    parser.add_argument(
        "--cache",
        type=Path,
        help="read local catalogue snapshots instead of live retrieval",
    )
    args = parser.parse_args()
    japan(args.root)
    duplicate(args.root)
    if args.catalogues:
        navy(args.cache)
        for layer in (0, 1):
            noaa(layer, args.cache)

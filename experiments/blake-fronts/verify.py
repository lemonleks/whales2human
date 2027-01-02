"""Verify the frozen overlap tables, a single local waveform, a pair, or the full census."""

import argparse
import hashlib
import os
import re
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with assertions enabled")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for k in (
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "OMP_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ[k] = "1"


def integrity():
    rows = (HERE / "manifest.sha256").read_text(encoding="ascii").splitlines()
    for line in rows:
        digest, f = line.split("  ")
        if hashlib.sha256((HERE / f).read_bytes()).hexdigest() != digest:
            raise ValueError(f + " does not match manifest")
    print("Local files verified", len(rows))


def require(path, meta):
    if path.stat().st_size != int(meta["bytes"]):
        raise ValueError("Wrong size " + path.name)
    with path.open("rb") as f:
        h = hashlib.file_digest(f, "sha256").hexdigest()
    if h != meta["sha256"]:
        raise ValueError("Checksum mismatch " + path.name)


def url(name):
    if not re.fullmatch(r"AMAR(384|705)\.20191[01][0-9]{2}T[0-9]{6}Z\.flac", name):
        raise ValueError(name)
    return (
        "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_"
        + name[:7].lower()
        + ".1-2-3-4.16/audio/"
        + name
    )


def file_for(meta, folder, online, temp):
    name = meta["name"]
    address = url(name)
    assert meta["sha256"] != "-"
    path = folder / name
    if path.exists():
        require(path, meta)
        return path
    if not online:
        raise FileNotFoundError(f"{path} missing. Obtain {address} or add --fetch.")
    final = temp / name
    for step in range(4):
        try:
            with (
                urllib.request.urlopen(address, timeout=100) as src,
                final.open("wb") as out,
            ):
                data = src.read(int(meta["bytes"]) + 1)
                if len(data) != int(meta["bytes"]):
                    raise OSError("Wrong byte count " + name)
                out.write(data)
            require(final, meta)
            return final
        except Exception:
            if step == 3:
                raise


def exact(path, row):
    import certify

    cert = (
        row["name"],
        row["sha256"],
        int(row["peak"]),
        *[tuple(int(row[p + str(j)]) for j in range(1, 5)) for p in "ab"],
    )
    ref = [
        int(row[k])
        for k in ["single_lower", "two_upper", "subset_lower", "subset_gain"]
    ]
    result = certify.run(path, cert)[2:]
    assert result == ref and result[0] > result[1] and result[-1] > 0, (
        row["id"],
        result,
        ref,
    )
    return f"{row['id']}  one >= {ref[0] / 10000:.4f}%  two <= {ref[1] / 10000:.4f}%  minimum three-channel gain >= {ref[3] / 10000:.4f}%"


def run(data, args):
    v = data.events.get(args.case)
    if not v:
        raise SystemExit("Specify an event in tables/events.tsv")
    if args.mode in ("single", "pair"):
        todo = [int(v["file"])]
    elif args.mode == "events":
        todo = sorted({int(r["file"]) for r in data.events.values()})
    elif args.mode == "eligible":
        todo = sorted({int(r["file"]) for r in data.counts.values()})
    elif args.mode == "parent":
        todo = sorted({i for i, s in data.meta if i < 572})
    else:
        todo = sorted({i for i, s in data.meta})
    folder = args.audio.resolve()
    if not folder.is_dir() and not args.fetch:
        raise NotADirectoryError(folder)
    import certify

    certify.check_constants()
    if args.mode != "single":
        import native

    def job(i):
        verified = {}
        with tempfile.TemporaryDirectory() as work:

            def access(q, s):
                assert i == q
                if s not in verified:
                    verified[s] = file_for(
                        data.meta[i, s], folder, args.fetch, Path(work)
                    )
                return verified[s]

            if args.mode == "single":
                names = [args.case]
                qty = 1
                ready = triggers = 0
            else:
                qty, ready, triggers, names = native.verify_pair(data, i, access)
            results = [exact(access(i, k[0]), data.events[k]) for k in names]
            assert len(verified) == qty
            return qty, ready, triggers, results

    totals = [0, 0, 0, 0]
    with ThreadPoolExecutor(args.jobs) as executor:
        for j, (qty, blocks, n, lines) in enumerate(executor.map(job, todo), 1):
            totals = [x + y for x, y in zip(totals, [qty, blocks, n, len(lines)])]
            if lines or j % 20 == 0 or j == len(todo):
                print(
                    f"{j}/{len(todo)} units. Cumulative files, eligible blocks, triggers, integer tests:",
                    *totals,
                    flush=True,
                )
                for line in lines:
                    print(" ", line, flush=True)
    if args.mode in ("pair", "single"):
        assert totals[-1] >= 1
    else:
        assert totals[-1] == 29
    if args.mode in ("eligible", "parent", "survey"):
        assert totals[1:] == [196, 53890, 29]
        assert totals[0] == {"eligible": 80, "parent": 380, "survey": 1112}[args.mode]
    print("PASS raw replay", args.mode, *totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode",
        choices=["tables", "single", "pair", "events", "eligible", "parent", "survey"],
        default="tables",
    )
    parser.add_argument(
        "--case", default="A3180409", help="event id for single or pair mode"
    )
    parser.add_argument(
        "--audio",
        type=Path,
        default=HERE / "audio",
        help="read-only folder of original FLAC files",
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="fetch missing inputs temporarily from the NOAA public mirror",
    )
    parser.add_argument("--jobs", type=int, choices=[1, 2, 3, 4], default=1)
    args = parser.parse_args()
    integrity()
    import catalog

    data = catalog.Catalog()
    data.audit()
    if args.mode == "tables":
        print("PASS supplied results only. No raw pressure was read.")
    else:
        run(data, args)


if __name__ == "__main__":
    main()

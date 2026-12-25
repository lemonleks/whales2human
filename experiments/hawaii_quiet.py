"""Use both dates outside the pilot. Keep the original and added windows separate."""

from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hawaii_center import measure, read, check, manifest  # noqa:E402
from hawaii_center_report import evaluate, checks  # noqa:E402

KEY = "f1ae2c88e958a424ece4bba94b7ce8ce67718b933255b97b568936bf9113818f"
RATE = 500000
FILTERS = {
    k: butter(3, band, btype="bandpass", fs=RATE, output="sos")
    for k, band in [("low", [3000, 20000]), ("high", [22000, 45000])]
}


def rows():
    data = Path(__file__).with_name("hawaii-center-next.tsv").read_bytes()
    if sha256(data).hexdigest() != KEY:
        raise ValueError("Wrong manifest")
    items = list(csv.DictReader(StringIO(data.decode()), delimiter="\t"))
    assert Counter(q["filename"][5:13] for q in items) == {"20170714": 12, "20170715": 12}
    assert len({q["filename"] for q in items + manifest()}) == 46
    return items


def stream(p, band):
    # Exact filter state across chunk boundaries, including for shifted controls.
    state = np.zeros((3, 6, 2))
    with sf.SoundFile(p) as f:
        for i in range(60):
            x = f.read(RATE, dtype="float64").T
            assert x.shape == (6, RATE)
            y, state = sosfilt(FILTERS[band], x, zi=state)
            yield y


def cells(p, anchors):
    power = np.empty((5800, 4))
    for second, x in enumerate(stream(p, "low")):
        if 1 <= second < 59:
            r = x[[0, 1, 3, 5]].reshape(4, 100, 5000)
            power[(second - 1) * 100 : second * 100, :] = np.mean(r * r, axis=2).T
    keep = (power <= np.median(power, axis=0)).all(axis=1)
    centers = np.arange(5800) * 1000 + 100500  # ticks at 100 kHz
    for row in anchors:
        keep[abs(centers - row[0]) <= 10000] = False
    return keep.reshape(58, 100)


def triples(x, y):
    return np.array((x @ x, y @ y, x @ y))


def norm(stats):
    if any(v[0] <= 0 or v[1] <= 0 for v in stats):
        return {}
    ans = [float(s / np.sqrt(u * v)) for u, v, s in stats]
    a, b, c, d = map(abs, ans)
    return dict(corr=ans, warning=a >= 0.20 and a - max(b, c, d) >= 0.10)


def quiet(p, keep):
    out = {"cells": int(keep.sum())}
    if out["cells"] < 50:
        return out
    for band in FILTERS:
        samples = stream(p, band)
        before, current = next(samples), next(samples)
        sums = np.zeros((4, 3))
        for mask, after in zip(keep, samples, strict=True):
            padded = np.concatenate([before[2, -25000:], current[2], after[2, :25000]])

            def pick(row):
                return row.reshape(100, 5000)[mask].ravel()

            u, v, a, b = (pick(current[i]) for i in (1, 2, 4, 5))
            sums[0] += triples(u, v)
            sums[1] += triples(a, b)
            sums[2] += triples(u, pick(padded[:RATE]))
            sums[3] += triples(u, pick(padded[50000:]))
            before, current = current, after
        out[band] = norm(sums)
    return out


def decision(values):
    print("Additional July dates only:", evaluate(values, "extension"))
    for band in FILTERS:
        for date in ("20170714", "20170715"):
            kept = [q["quiet"][band] for q in values if q["day"] == date and q["quiet"].get(band)]
            warnings = sum(v["warning"] for v in kept)
            label = (
                "unknown"
                if len(kept) < 6
                else "warning"
                if warnings * 2 >= len(kept)
                else "below threshold"
            )
            print(date, band, len(kept), warnings, label)


def tests():
    z = np.arange(10, dtype=float)
    same = triples(z, z)
    distinct = triples(z, z[::-1])
    assert norm([same, distinct, distinct, distinct])["warning"]
    assert not norm([same, same, distinct, distinct])["warning"]
    assert not norm([triples(z, z * 0)] * 4)


def main(folder, output):
    if output.exists():
        raise FileExistsError("Supply a new output filename")
    files = []
    for item in rows():
        p = folder / item["filename"]
        digest = check(p, item)
        result = measure(read(p), item, True)
        result["sha256"] = digest
        result["quiet"] = quiet(p, cells(p, result["calls"]))
        print(p.name, result["flow"].get("issued", 0), result["quiet"], flush=True)
        files.append(result)
    with output.open("x") as f:
        json.dump(files, f, sort_keys=True)
    decision(files)


def retrospective(folder, source):
    # Extra diagnostic on the July 16 pilot day and the October pilot.
    # These records never enter the two-date decision.
    subjects = [
        r
        for r in json.loads(source.read_bytes())
        if r["group"] == "pilot" or (r["group"] == "july" and r["day"] == "20170716")
    ]
    pinned = [
        v
        for v in manifest()
        if v["group"] == "pilot" or (v["group"] == "july" and v["filename"][5:13] == "20170716")
    ]
    assert len(subjects) == len(pinned) == 4
    for r, v in zip(subjects, pinned):
        p = folder / v["filename"]
        assert r["file"] == p.name and check(p, v) == r["sha256"]
        print("Secondary", p.name, quiet(p, cells(p, r["calls"])), flush=True)


if __name__ == "__main__":
    a = ArgumentParser(description=__doc__)
    a.add_argument("folder", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument(
        "--earlier", type=Path, help="also check July 16 and pilot quiet cells using original details"
    )
    args = a.parse_args()
    checks()
    tests()
    if not __debug__:
        raise RuntimeError("Run without optimization")
    main(args.folder, args.output)
    if args.earlier:
        retrospective(args.folder, args.earlier)

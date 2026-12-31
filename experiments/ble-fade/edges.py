"""Post hoc. Check assignment time against the longest track of each file."""

import csv
import gzip
import hashlib
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run


def support():
    pins = (run.BASE / "plan.md").read_text().split("SHA-256\n\n")[1]
    result = []
    for site, shift in zip(run.ble.IDS, [51, 0]):

        def rows(kind, site=site):
            file = HERE.parent / "whale-minutes" / kind / (site + ".csv.gz")
            assert hashlib.sha256(file.read_bytes()).hexdigest() in pins
            with gzip.open(file, "rt") as f:
                yield from csv.DictReader(f)

        ends = Counter()
        for row in rows("whales"):
            name = row["recording"]
            ends[name] = max(ends[name], int(row["last"]) + 30)
        files = []
        for row in rows("recordings"):
            name = row["recording"]
            start = datetime.strptime(name, "%Y%m%dT%H%M%SZ") - timedelta(seconds=shift)
            files.append((start, int(row["seconds"]), ends[name]))
        result.append(files)
    return result


def compare(folder):
    table = folder / "discordant.csv"
    assert (
        hashlib.sha256(table.read_bytes()).hexdigest()
        == "2ec1db997c50622508454e6e0d66e7d3ecb55800c0a2ca879fffc387e1857653"
    )
    files = support()
    counts = Counter()
    print("utc status seconds of label support left 384 705")
    with table.open() as f:
        for row in csv.DictReader(f):
            if row["status"] == "inactive":
                continue
            t = datetime.fromisoformat(row["utc"])
            left = []
            for site in files:
                (room,) = [
                    end - int((t - start).total_seconds()) - 60
                    for start, n, end in site
                    if 0 <= (t - start).total_seconds() <= n - 70
                ]
                left.append(room)
            print(row["utc"], row["status"], *left)
            counts[row["status"], *(r < 10 for r in left)] += 1
    print("short at 384, 705", dict(counts))


def blocks(folder):
    cuts, _ = run.verified(folder)
    print("file, flat seconds all, some, background change dB")
    for name, (lo, x) in cuts.items():
        t = len(x) - 13 * run.HZ
        pre, post = x[t - 160000 : t].astype(float), x[t : t + 160000].astype(float)
        flat = (np.ptp(post.reshape(10, 16000, 4), axis=1) == 0).sum(axis=1)

        def noise(y):
            chunks = y[: len(y) // 48 * 48].reshape(-1, 48, 4)
            return np.median(np.linalg.norm(np.diff(chunks, axis=1), axis=(1, 2)))

        print(
            name,
            sum(flat == 4),
            sum((flat > 0) & (flat < 4)),
            f"{20 * np.log10(noise(post) / noise(pre)):.2f}",
        )


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
    blocks(Path(sys.argv[1]))

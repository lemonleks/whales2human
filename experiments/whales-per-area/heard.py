"""How long is each recording, how loud was the sea, how many whales are followed in it? python3 heard.py heard.csv.gz SAMPLE.csv.gz AGAIN.csv FOUND ..., FOUND as in ../whale-distances/hear.py"""

import csv
import gzip
import multiprocessing
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "whale-distances"))
from places import listen, tables


def one(job):
    recorder, stamp, path = job
    with np.load(path) as z:
        d, noise = z["d"], z["noise"]
    fine = noise[np.isfinite(noise)]
    whales = tables.alone(listen.whales(d, listen.array(recorder, stamp), len(noise)))
    return recorder, stamp, len(noise), f"{np.median(fine):.1f}" if len(fine) else "", len(d), len(whales)


if __name__ == "__main__":
    out, sample, again, *folders = sys.argv[1:]
    with gzip.open(sample, "rt") as f:
        want = {(r["recorder"], r["recording"]) for r in csv.DictReader(f)}
    with open(again) as f:
        want |= {(r["recorder"], r["other"]) for r in csv.DictReader(f)}
    paths = {}
    for folder in folders:
        for p in pathlib.Path(folder).glob("*/*Z.npz"):
            paths.setdefault((p.parent.name, p.name.split(".")[1]), p)
    jobs = [(*k, paths[k]) for k in sorted(want) if k in paths]
    with multiprocessing.Pool(6) as pool, open(out, "wb") as raw, gzip.GzipFile("", "wb", 9, raw, 0) as f:
        f.write(b"recorder,recording,seconds,noise,clicks,whales\n")
        for row in pool.imap(one, jobs, chunksize=32):
            f.write((",".join(map(str, row)) + "\n").encode())
    print(len(want), "wanted,", len(jobs), "heard")

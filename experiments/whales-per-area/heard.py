"""How long is each recording, how loud was the sea, how many whales are followed in it? And which of them have clicks with clear pulses, as only sperm whales have?
python3 heard.py HEARD.csv.gz PULSES.csv.gz FOUND ..., FOUND as in ../whale-distances/hear.py"""

import gzip
import multiprocessing
import pathlib
import sys

import numpy as np
from draw import STAY

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "whale-distances"))
from places import listen, tables


def one(path):
    recorder, stamp = path.parent.name, path.name.split(".")[1]
    with np.load(path) as z:
        d, noise = z["d"], z["noise"]
        whales = tables.alone(listen.whales(d, listen.array(recorder, stamp), len(noise)))
        clear = [(i, tables.pulses(z, t)) for i, (*_, t) in enumerate(whales)]
    fine = noise[np.isfinite(noise)]
    line = (recorder, stamp, len(noise), f"{np.median(fine):.1f}" if len(fine) else "", len(d), len(whales))
    return line, [(recorder, stamp, i, f"{p:.2f}") for i, p in clear if np.isfinite(p)]


def save(path, head, rows):
    with open(path, "wb") as raw, gzip.GzipFile("", "wb", 9, raw, 0) as f:
        f.write("\n".join([head, *(",".join(map(str, r)) for r in rows)]).encode() + b"\n")


if __name__ == "__main__":
    paths = {}
    for folder in sys.argv[3:]:
        for p in pathlib.Path(folder).glob("*/*Z.npz"):
            if p.parent.name in STAY:
                paths.setdefault((p.parent.name, p.name.split(".")[1]), p)
    with multiprocessing.Pool(6) as pool:
        got = pool.map(one, [paths[k] for k in sorted(paths)], chunksize=32)
    save(sys.argv[1], "recorder,recording,seconds,noise,clicks,whales", [a for a, _ in got])
    save(sys.argv[2], "recorder,recording,whale,pulses", [r for _, b in got for r in b])
    print(len(got), "recordings,", sum(a[5] for a, _ in got), "whales,", sum(len(b) for _, b in got), "with clear pulses")

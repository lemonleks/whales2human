"""The bearing of each followed whale every half minute, degrees from true north: python3 tracks.py OUT.csv.gz FOLDER ... FOLDER and numbers of the whales as in bearings.py"""

import gzip
import multiprocessing
import pathlib
import sys

import numpy as np
from places import lander, listen, tables


def one(path):
    recorder, stamp = path.parent.name, path.name.split(".")[1]
    cal, north = listen.array(recorder, stamp), listen.recorders()[recorder]["north"]
    if not north:
        return []
    with np.load(path) as z:
        found = tables.alone(listen.whales(z["d"], cal, len(z["noise"])))
    out = []
    for i, (s, g, _) in enumerate(found):
        side = (tables.compass(np.unwrap(lander.azel(g, cal["up"])[0], period=360)) - float(north)) % 360
        out += [f"{recorder},{stamp},{i},{t:.0f},{b:.2f}" for t, b in zip(s, side)]
    return out


if __name__ == "__main__":
    paths = {}
    for folder in sys.argv[2:]:
        for p in pathlib.Path(folder).glob("*/*Z.npz"):
            if p.parent.name in listen.ARRAYS:
                paths.setdefault((p.parent.name, p.name), p)
    with multiprocessing.Pool(6) as pool:
        rows = [r for some in pool.imap(one, [paths[k] for k in sorted(paths)], chunksize=16) for r in some]
    with open(sys.argv[1], "wb") as raw, gzip.GzipFile("", "wb", 9, raw, 0) as f:
        f.write("\n".join(["recorder,recording,whale,second,compass", *rows]).encode() + b"\n")
    print(len(paths), "recordings,", len({r.rsplit(",", 2)[0] for r in rows}), "whales")

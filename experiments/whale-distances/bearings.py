"""From which side, and how loud: python3 bearings.py OUT.csv FOLDER ... One row for each followed whale in FOLDER/RECORDER/*.npz, as stack.py numbers them. Bearings in degrees from true
north (recorders.csv); own: as the recorder counts them"""

import csv
import multiprocessing
import pathlib
import sys

import numpy as np
from places import lander, listen, tables


def one(path):
    recorder, stamp = path.parent.name, path.name.split(".")[1]
    cal, north = listen.array(recorder, stamp), listen.recorders()[recorder]["north"]
    with np.load(path) as z:
        d, noise = z["d"], z["noise"]
    out = []
    for i, (s, g, t) in enumerate(tables.alone(listen.whales(d, cal, len(noise)))):
        own = d[np.searchsorted(d[:, 0], t.astype("f4")).clip(0, len(d) - 1)]
        side = np.unwrap(lander.azel(g, cal["up"])[0], period=360)
        b = tables.compass(side.mean())
        steady = tables.pace.pace(t)[0]
        out.append(
            (
                recorder,
                stamp,
                i,
                f"{s[0] / 60:.1f}",
                f"{s[-1] / 60:.1f}",
                f"{b:.1f}",
                f"{(b - float(north)) % 360:.0f}" if north else "",
                f"{np.polyfit(s / 60, side, 1)[0]:.2f}",
                len(t),
                f"{np.median(own[:, 1]):.1f}",
                f"{np.median(own[:, 5]):.1f}",
                f"{np.median(steady):.3f}" if len(steady) else "",
            )
        )
    return out


if __name__ == "__main__":
    paths = sorted(p for f in sys.argv[2:] for p in pathlib.Path(f).glob("*/*Z.npz") if p.parent.name in listen.ARRAYS)
    with multiprocessing.Pool(6) as pool, open(sys.argv[1], "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["recorder", "recording", "whale", "from", "to", "own", "compass", "turn", "clicks", "loud", "noise", "interval"])
        for rows in pool.imap(one, paths, chunksize=8):
            out.writerows(rows)
    print(len(paths), "recordings")

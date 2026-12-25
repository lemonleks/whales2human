"""Keep the cepstrum of every single click of every whale, so that a track can be split afterwards. Nothing is scored here.

    python3 pull.py OUT WORK NAME [--jobs 4]      WORK holds clicks/, far.pkl and index.json of far.py, NAME is a season of who.py. Streams the recordings

One file per recording: for every whale n the times t (s), loudness s (dB over the noise) and c, the cepstrum of each click up to 12.5 ms, mean of the four
hydrophones, each divided by its own middle value above 5 ms as in who.py. At most 600 clicks of a whale, evenly spread, as in length.py."""
import argparse
import csv
import json
import os
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.signal import sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "who"), str(HERE.parent / "adeon")]
import lander
import length
import pace as P
import who as W

LATE = length.LAG[length.KEEP] > 5e-3


def one(a):
    out, name, path, cal, trains = a
    if out.exists():
        return
    with np.load(path) as z:
        d = z["d"]
    d, u = lander.directions(d, cal, 11.8)
    d, u = d[d[:, 8] < P.KHZ], u[d[:, 8] < P.KHZ]
    az = lander.azel(u, cal["up"])[0]
    try:
        x = sosfiltfilt(length.SOS, lander.load(name), axis=1).astype("f4")
    except (OSError, RuntimeError, ValueError) as e:
        return f"{name} {e!r}"
    r = {}
    for n, w in trains:
        t, s = P.clicks(d, u, az, w)
        k = np.linspace(0, len(t) - 1, min(len(t), length.MOST)).astype(int)
        t, s = t[k], s[k]
        k = np.round(t * lander.FS)
        k = (k > 110) & (k < x.shape[1] - 400)
        t, s = t[k], s[k]
        c = length.cepstra(x, t)
        assert len(c) == len(t)
        c = (c / np.median(c.mean(0)[:, LATE], axis=1)[None, :, None]).mean(1)
        r[f"t{n}"], r[f"s{n}"], r[f"c{n}"] = t.astype("f4"), s.astype("f4"), c.astype("f2")
    part = out.with_suffix(".part.npz")
    np.savez(part, **r)
    os.replace(part, out)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out", type=Path)
    a.add_argument("work", type=Path)
    a.add_argument("name")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    rows = [r for r in csv.DictReader(open(HERE.parent / "aeon" / W.PACE[a.name][0])) if r["station_day"][:-8] == W.PACE[a.name][1]]
    far = pickle.load(open(a.work / "far.pkl", "rb"))
    full = {Path(x[0]).stem: x[0] for x in json.loads((a.work / "index.json").read_text())["files"]}
    want = {}
    for r in rows:                       # also those without a clear spacing: a whale read in two ways within one track is among them
        want.setdefault((r["recording"], r["station_day"]), []).append(int(float(r["whale"])))
    a.out.mkdir(parents=True, exist_ok=True)
    todo = [(a.out / (r + ".npz"), full[r], a.work / "clicks" / (r + ".npz"), far["cal"], [(n, far["found"][0][r, s][n]) for n in v]) for (r, s), v in sorted(want.items())]
    print(a.name, len(todo), "recordings,", sum(map(len, want.values())), "whales", flush=True)
    with Pool(a.jobs) as pool:
        for i, r in enumerate(pool.imap_unordered(one, todo)):
            if r:
                print(r, flush=True)
            if i % 100 == 99:
                print(i + 1, flush=True)
    print("done", a.name, flush=True)

"""Would the reader find whales on the Slope array if they were there? Two hours of the Canyon array with many whales are added to two hours of Slope sound.

    python plant.py TMP      fetches the first 420 MB of five files into TMP, checks their SHA-256 (ranges.tsv) and keeps them"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "gulf-pace")]
import pinned
import tracks
import vla

WHALES, SECONDS = ("canyon", "2018_0707_065929"), 7200
SLOPE = "2018_0525_052229", "2018_0614_022158", "2018_0615_163237", "2018_0717_034026"


def path(tmp, site, name):
    return f"{tmp}/plant_{site}_{name}.flac"


def fetch(a):
    pinned.get(path(*a), *a[1:], 420_000_000)


def run(a):
    """tracks of Slope sound (or none) with the whales of Canyon at a gain in dB (or none)"""
    tmp, name, gain = a
    D = []
    for t in range(0, SECONDS, 60):
        x = np.zeros((60 * 9766, 4), np.float32)
        if name:
            x += vla.read(path(tmp, "slope", name), t, 60)
        if gain is not None:
            x += vla.read(path(tmp, *WHALES), t, 60) * 10 ** (gain / 20)
        d = vla.clicks(x)[0]
        d[:, 0] += t
        D.append(d)
    d = np.concatenate(D)
    d = d[d[:, 11] > d[:, 13]]
    return name, gain, tracks.link(tracks.beams(d[:, 0], tracks.sine(d), SECONDS)) if len(d) > 100 else []


def share(T, U):
    """share of the time of the tracks T at which a track of U lies within 0.02 in sine"""
    hit = n = 0
    for w in T:
        for t, s in w[:, :2]:
            n += 1
            hit += any(u[0, 0] <= t <= u[-1, 0] and abs(np.interp(t, u[:, 0], u[:, 1]) - s) < 0.02 for u in U)
    return hit / max(n, 1)


if __name__ == "__main__":
    tmp = sys.argv[1]
    with ProcessPoolExecutor(6) as pool:
        list(pool.map(fetch, [(tmp, *WHALES)] + [(tmp, "slope", n) for n in SLOPE]))
        R = list(pool.map(run, [(tmp, None, 0)] + [(tmp, n, g) for n in SLOPE for g in (None, 0, -6)]))
    T = R[0][2]
    print(f"Canyon alone: {len(T)} tracks in two hours")
    for n, g, U in R[1:]:
        print(n, "Slope alone" if g is None else f"with the Canyon sound at {g} dB", f"{len(U)} tracks, {share(T, U):.0%} of the whale time of Canyon found")

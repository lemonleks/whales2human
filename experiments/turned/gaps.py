"""How often do two clicks on the bearing of a whale follow each other faster than one hunting whale clicks? Then two whales share the bearing.

    python3 gaps.py NAME=WORK [...] > gaps.csv        WORK as in pull.py. Needs no sound

For every track the number of clicks, and the share of the gaps between clicks shorter than 0.2, 0.25, 0.3 and 0.35 s."""
import csv
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "who"), str(HERE.parent / "adeon")]
import lander
import pace as P
import who as W

SHORT = 0.2, 0.25, 0.3, 0.35

if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["season", "recording", "whale", "clicks", *(f"under_{x}" for x in SHORT)])
    for name, work in (x.split("=") for x in sys.argv[1:]):
        far = pickle.load(open(Path(work) / "far.pkl", "rb"))
        for r in csv.DictReader(open(HERE.parent / "aeon" / W.PACE[name][0])):
            if r["station_day"][:-8] != W.PACE[name][1]:
                continue
            with np.load(Path(work) / "clicks" / (r["recording"] + ".npz")) as z:
                d, u = lander.directions(z["d"], far["cal"], 11.8)
            d, u = d[d[:, 8] < P.KHZ], u[d[:, 8] < P.KHZ]
            n = int(float(r["whale"]))
            t = P.clicks(d, u, lander.azel(u, far["cal"]["up"])[0], far["found"][0][r["recording"], r["station_day"]][n])[0]
            g = np.diff(t)
            w.writerow([name, r["recording"], n, len(t), *(f"{(g < x).mean():.4f}" for x in SHORT)])

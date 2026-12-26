"""Looked at after table and score were final: how far can the distances be trusted? python3 after.py [IMAGES] > after.txt. IMAGES as in ships_echo.py, for the second question only

1. Ships, near and far. A ship's first echo touches the floor once. Drawn with straight lines it comes 4 h^2 / (R c) after the first sound (h: depth, R: distance, c: speed of sound).
   ships_echo.py uses no echo that comes less than 20 ms after it. Do the distances fail from there on?
2. Is the lost first echo the reason? The same passes without it.
3. Whales: distance from late and steep alone. For straight sound R = c t / (1/cos(echo) - 1/cos(first)), by whatever way the echo came. The same echoes, so no independent check"""

import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

import ships_echo as echo
import water

HERE, SPEED, CLOSE = pathlib.Path(__file__).resolve().parent, 1490, 20  # m/s, ms
SHALLOW = "AEON5WIB-696"


def fits(times):
    return abs(np.log(np.asarray(times, float))) < np.log(1.1)


def near_and_far():
    d = pd.read_csv(HERE / "ships.csv", dtype={"recorder": str})
    d = d[d.score >= echo.HEARD]
    until = 4 * d.recorder.map(water.FLOOR) ** 2 / (SPEED * CLOSE / 1000)  # m
    far = np.sqrt(d.nearest * d.farthest)
    print("1. Ships with an echo, distance within a factor of 1.1")
    for name, k in (("Wilkinson Basin, 136 m", d.recorder == SHALLOW), ("the other recorders, 224 to 241 m", d.recorder != SHALLOW)):
        a, b = fits(d.times[k & (far <= until)]), fits(d.times[k & (far > until)])
        print(
            f"   {name}: first echo {CLOSE} ms late or more (up to {until[k].min():.0f} to {until[k].max():.0f} m) {a.sum()} of {len(a)}, less {b.sum()} of {len(b)}"
        )


def without_first(images):
    passes, rows = {(p["recorder"], p["recording"]): p for p in echo.read(str(HERE / "ships.json.gz"))}, []

    for f in sorted(pathlib.Path(images).glob("*Z.npz")):
        p = passes.get(tuple(f.name.split(".")[:2]))
        z = dict(np.load(f))
        late = echo.lag(p, z) if p else None
        if late is None or late[3] > 8:
            continue
        tab = echo.table(water.several(p["recording"][:6], p["recorder"])[0], water.FLOOR[p["recorder"]], echo.BELOW.get(p["recorder"], 0))
        g, lags = echo.ridge(z), np.arange(late[1] - 6, late[2] + 7, 4.0)
        for name, used in (("all echoes", range(echo.MOST)), ("without the first", range(1, echo.MOST))):
            echo.USED = used
            s, times, *_ = echo.best(g, z["pick"], p, tab, lags)
            rows.append((name, p["recorder"] == SHALLOW, s, times))
    print("2. The same passes with and without the first echo")
    for name in ("all echoes", "without the first"):
        a, b = (fits([t for n, w, s, t in rows if n == name and w == k and s >= echo.HEARD]) for k in (True, False))
        print(f"   {name}: Wilkinson Basin {a.sum()} of {len(a)} within 1.1, the other recorders {b.sum()} of {len(b)}")


def late_and_steep():
    key = ["recorder", "recording", "whale"]
    a, w = pd.read_csv(HERE / "arrivals.csv.gz", dtype={"recorder": str}), pd.read_csv(HERE / "distances.csv", dtype={"recorder": str})
    first = a[a.agreement > 0.25].sort_values("ms").groupby([*key, "minute"]).first()[["ms", "steepness"]].rename(columns={"ms": "t0", "steepness": "s0"})
    a = a.join(first, on=[*key, "minute"])
    a = a[(a.steepness >= 12) & (a.steepness < 58) & (a.ms - a.t0 >= 15)]
    longer = 1 / np.cos(np.radians(a.steepness)) - 1 / np.cos(np.radians(a.s0.clip(-20, 40)))
    a = a.assign(r=SPEED * (a.ms - a.t0) / 1000 / longer)[longer > 0]
    w = w[(w.sure == "yes")].merge(a.groupby(key).r.agg(["median", "size"]).reset_index(), on=key)
    w = w[w["size"] >= 5]
    times = w["median"] / w.distance
    print(f"3. {len(w)} whales with sure = yes and five echoes or more from 12 degrees on: distance from late and steep over that of the table")
    print(f"   {times.median():.2f} in the middle, half of them {times.quantile(0.25):.2f} to {times.quantile(0.75):.2f}")
    edges = (0, 2000, 4000, 6000, 8000, 10000, 14000)
    print(
        "   "
        + ", ".join(f"{a / 1000:.0f} to {b / 1000:.0f} km {times[(w.distance >= a) & (w.distance < b)].median():.2f}" for a, b in itertools.pairwise(edges))
    )


if __name__ == "__main__":
    near_and_far()
    if sys.argv[1:]:
        without_first(sys.argv[1])
    late_and_steep()

"""Where is a ship of which nothing is known but its noise? python3 ships_unseen.py IMAGES ANSWERS.csv

IMAGES: what ships_near.py kept. For every ten seconds: from which side the ship is heard (degrees from true north), how far away it is by the steepness of its direct sound (a ship is at the
surface, the depth is known), and how far by its echoes (as in ships_blind.py). No place of the ship is read here."""

import csv
import pathlib
import sys

import numpy as np
import ships_blind as blind
import ships_echo as echo
import water

SURE = 0.65  # of the phases, from here on a direction is taken
STEEP = 7.0  # degrees above the horizon, below it the steepness says too little
DEEP = 4.0  # m, a propeller below the surface


def one(path):
    recorder, stamp = path.name.split(".")[:2]
    z = dict(np.load(path))
    pick, north, floor = z["pick"], float(echo.listen.recorders()[recorder]["north"]), water.FLOOR[recorder]
    g = echo.ridge(z)
    g = np.clip(g - np.median(g, 0), -5, None)
    level = echo.level(recorder, np.repeat(blind.FAR[:, None], len(pick), 1), pick[:, 1] - north).T
    tab = echo.table(water.several(stamp[:6], recorder)[0], floor, echo.BELOW.get(recorder, 0))
    every, rng = [blind.fits(g, pick, level, tab, e) for e in echo.ENDS], np.random.default_rng(0)
    got, total = max((blind.way(s) for s in every), key=lambda v: v[1])
    chance = [max(blind.way(s[k])[1] for s in every) for k in (rng.permutation(len(g)) for _ in range(blind.TRIES))]
    found = not any(c >= total for c in chance)
    for s, side, high, agree, far in zip(*pick.T, got):
        sure = agree > SURE
        yield (
            recorder,
            stamp,
            round(s),
            f"{(side - north) % 360:.1f}" if sure else "",
            f"{agree:.2f}",
            f"{high:.1f}",
            round((floor - DEEP) / np.tan(np.radians(high))) if sure and high >= STEEP else "",
            round(far),
            int(found),
        )


if __name__ == "__main__":
    files = sorted(pathlib.Path(sys.argv[1]).glob("*Z.npz"))
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["recorder", "recording", "second", "compass", "agreement", "steepness", "by_steepness", "by_echoes", "echoes_found"])
        for p in files:
            w.writerows(one(p))
    print(len(files), "recordings")

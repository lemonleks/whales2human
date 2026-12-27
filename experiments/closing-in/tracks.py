"""Which of the whales that hear.py aimed at are one and the same? A track can be the echo of a whale off the surface, or a second track of it. Writes tracks.csv

    python3 tracks.py FOLDER     FOLDER: what hear.py keeps

The rule is that of ../whale-minutes/tables.py: of two tracks at the same time of which a quarter of the clicks or more agree after one shift in time, the longer steady one stays"""

import csv
import pathlib
import sys

import numpy as np

import buzz_sides

HERE = pathlib.Path(__file__).resolve().parent
tables = buzz_sides.tables
SAME = .25


def originals(whales):
    """For each track the track that stays for its whale, and the share of clicks that agree. As tables.alone, which keeps the same ones"""
    kept, out = [], {}
    for n, (*_, t) in sorted(enumerate(whales), key=lambda v: (len(tables.pace.pace(v[1][2])[0]) < tables.pace.LEAST, -len(v[1][2]))):
        alike = [(max(tables.copy_share(t, x), tables.copy_share(x, t)), k) for k in kept for x in (whales[k][2],) if x[0] < t[-1] and t[0] < x[-1]] if len(t) > 3 else []
        best = max(alike, default=(0, None))
        if len(t) <= 3:
            out[n] = None, 0
        elif best[0] >= SAME:
            out[n] = best[1], best[0]
        else:
            kept.append(n)
            out[n] = n, best[0]
    return out


def main(folder):
    rows = []
    for path in sorted(pathlib.Path(folder).glob("*/*.npz")):
        rec, stamp = path.parent.name, path.name.split(".")[1]
        cal = buzz_sides.listen.array(rec, stamp)
        with np.load(path) as z:
            where, clicks = z["where"], z["clicks"]
        names = [buzz_sides.bearing({"where": where}, k, cal) for k in np.unique(where[:, 0])]
        whales = [(where[where[:, 0] == k][:, 1], where[where[:, 0] == k][:, 2:], clicks[clicks[:, 0] == k, 1]) for k in np.unique(where[:, 0])]
        height = [np.degrees(np.arcsin(np.clip((g / np.linalg.norm(g, axis=1, keepdims=True)) @ cal["up"], -1, 1))).mean() for _, g, _ in whales]
        for n, (k, share) in sorted(originals(whales).items()):
            rows.append([rec, stamp, names[n], f"{height[n]:.1f}", len(whales[n][2]), "" if k == n or k is None else names[k], "" if k == n or k is None else f"{height[k]:.1f}", f"{share:.2f}"])
    with open(HERE / "tracks.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("recorder recording bearing height clicks same_whale_as its_height share".split())
        o.writerows(rows)
    print(len(rows), "tracks,", sum(bool(r[5]) for r in rows), "of them an echo or a second track of another")


if __name__ == "__main__":
    main(sys.argv[1])

"""Which whale of the original is each whale of a copy? By the clicks that both have in the same minute

    python3 fainter_whose.py COPIES ORIGINALS       folders with the outputs of hear.py. Reads minutes.csv and copies.csv beside COPIES, writes minutes.csv.gz into fainter/ with a column more: original,
                                                    the side of the track of the original that has at least half of the clicks, if there is only one such"""

import csv
import gzip
import pathlib
import sys

import numpy as np

import fainter

HERE = pathlib.Path(__file__).resolve().parent
SAME, HALF = .002, .5  # s, share of the clicks


def tracks(path, rec):
    """Side and click times of every track"""
    cal = fainter.listen.array(rec, path.name.split(".")[1])
    with np.load(path) as z:
        where, clicks = z["where"], z["clicks"]
    return {int(k): (fainter.buzz_sides.bearing({"where": where}, k, cal), np.sort(clicks[clicks[:, 0] == k, 1])) for k in np.unique(where[:, 0])}


def shared(t, other):
    if not len(t) or not len(other):
        return 0.
    i = np.clip(np.searchsorted(other, t), 1, len(other) - 1) if len(other) > 1 else np.zeros(len(t), int)
    return float(np.mean(np.minimum(np.abs(other[i] - t), np.abs(other[i - 1] - t)) <= SAME))


def main(copies, originals):
    copies, originals, seen = pathlib.Path(copies), pathlib.Path(originals), {}
    name = {(r["recorder"], fainter.later(r["recording"], int(r["db_taken"])).split(".")[1]): r["recording"] for r in csv.DictReader(open(copies.parent / "copies.csv"))}
    rows = list(csv.DictReader(open(copies.parent / "minutes.csv")))
    for r in rows:
        key = r["recorder"], r["recording"]
        if key not in seen:
            device = name[key].split(".")[0]
            seen.clear()
            seen[key] = tracks(copies / key[0] / f"{device}.{key[1]}.npz", key[0]), tracks(originals / key[0] / f"{name[key]}.npz", key[0])
        mine, old = seen[key]
        t = mine[int(r["whale"])][1]
        t = t[(t >= 60 * int(r["minute"])) & (t < 60 * int(r["minute"]) + 60)]
        good = [side for side, clicks in old.values() if shared(t, clicks) >= HALF]
        r["original"] = good[0] if len(good) == 1 else ""
    (HERE / "fainter").mkdir(exist_ok=True)
    with gzip.GzipFile(HERE / "fainter" / "minutes.csv.gz", "wb", mtime=0) as z:
        lines = [",".join(rows[0]), *(",".join(map(str, r.values())) for r in rows)]
        z.write(("\n".join(lines) + "\n").encode())
    known = [r for r in rows if int(r["clicks"])]
    print(f"{len(rows)} minutes of the copies, {len(known)} with clicks, of which {sum(bool(r['original']) for r in known)} belong to one track of the original")


if __name__ == "__main__":
    main(*sys.argv[1:])

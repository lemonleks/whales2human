"""Looked at after the counts, without a vote: in which pauses is a buzz heard, by depth of the recorder, and does a whale only click more weakly in the others?

    python3 after.py FOLDER [FOLDER ...]     outputs of hear.py, first those of all recordings, then those of the 173 recordings of T-3287"""

import collections
import csv
import pathlib
import sys

import numpy as np

import pauses
import way

HERE = pathlib.Path(__file__).resolve().parent
OF = {"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705", "AMAR509": "SAV2018-509", "AMAR679": "SAV2019-679"}  # recorders of T-3287


def listed():
    out = set()
    for name in ("series.csv", "second/series.csv"):
        for r in csv.DictReader(open(HERE.parent / "buzz-ends-in-sound" / name)):
            unit, stamp = r["recording"].split(".")[:2]
            out.add((OF[unit], stamp))
    return out


def depths():
    depth = {r["recorder"]: float(r["depth_m"]) for p in ("whale-minutes", "pace-and-size") for r in csv.DictReader(open(HERE.parent / p / "recorders.csv"))}
    rows = [r for r in csv.DictReader(open(HERE / "pauses.csv")) if float(r["loud"]) >= way.LOUD]
    chosen, rng = listed(), np.random.default_rng(1)
    print(f"Pauses of whales with usual clicks of {way.LOUD:.0f} dB or more, all days")
    for name, low, high in (("212 to 460 m", 0, 500), ("790 and 868 m", 500, 1000)):
        for words, keep in (("", lambda r: True), (", without the recordings that T-3287 lists for a buzz", lambda r: (r["recorder"], r["recording"]) not in chosen)):
            days = collections.defaultdict(lambda: np.zeros(2))
            for r in rows:
                if low < depth[r["recorder"]] < high and keep(r):
                    days[r["recorder"], r["recording"][:8]] += int(r["buzz"]), 1
            v = np.array(list(days.values()))
            b = v[rng.integers(len(v), size=(10000, len(v)))].sum(1)
            a = np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])
            print(f"   {name}{words}: a buzz heard in {v[:, 0].sum():.0f} of {v[:, 1].sum():.0f}, {v[:, 0].sum() / v[:, 1].sum():.0%} ({a[0]:.0%} to {a[1]:.0%}) on {len(v)} days")


def weaker(folder, fresh):
    used, found = way.used() if fresh else set(), []
    for path in sorted(pathlib.Path(folder).glob("*/*.npz")):
        if (path.parent.name, path.name.split(".")[1][:8]) in used:
            continue
        with np.load(path) as z:
            for k, (whale, side, first, last) in enumerate(z["aims"]):
                usual = z["clicks"][z["clicks"][:, 0] == whale, 1]
                if side:
                    continue
                at, loud = way.loudness(z, k, usual, first, last)
                fine = np.isfinite(loud)
                if not fine.any():
                    continue
                t, v, _ = way.beam(z, k, usual)
                level = np.interp(t, at[fine], loud[fine])
                starts = np.array([t[i] for i, _ in way.buzzes(t)])
                u = t[v >= level - 8]
                for a, b in pauses.pauses(u):
                    if level[np.searchsorted(t, a)] < way.LOUD:
                        continue
                    gap = np.median(np.diff(u[(u > a - 20) & (u <= a)]))
                    d = np.diff(np.r_[a, t[(t > a + .3) & (t < b - .3)], b])
                    on = np.sum(np.abs(np.log(np.maximum(d, 1e-3) / gap)) < .3) * gap / (b - a)
                    found.append((bool(np.any((starts >= a - 1) & (starts <= b))), on))
    v = np.array(found, float)
    none = v[v[:, 0] == 0]
    print(f"{'Days not used before' if fresh else 'Recordings that T-3287 lists'}: {len(v)} pauses, a buzz heard in {v[:, 0].mean():.0%}. Of those without, the whale goes on at its usual pace for half of the pause or more, only more weakly, in {np.mean(none[:, 1] >= .5):.0%}")


if __name__ == "__main__":
    depths()
    for n, folder in enumerate(sys.argv[1:]):
        weaker(folder, n == 0)

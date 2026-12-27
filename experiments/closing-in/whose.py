"""Whose buzz is it? The side from which its own clicks come, against the whales that were followed at that time. Checks the choice of into.py, made after its count

    python3 whose.py SOUND HEARD OUT whose.csv     SOUND: the 173 recordings of T-3287 (FLAC, 3.5 GB), HEARD: what hear.py keeps of them, OUT: click lists of ../whale-minutes/listen.py

The clicks of a buzz are those whose shape comes most often in the middle third of the listed buzz (../buzz-ends-in-sound/clicks.py). Their mean over all four hydrophones gives the delays and
these the side. A side is sure if it has six clicks or more, passes the array at the speed of sound within 15%, and both halves of its clicks agree to 4 degrees. The check: a whale that buzzes
stops its loud usual clicks, that is those no more than 8 dB weaker than the middle one of the 12 s before"""

import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "whale-minutes"), str(HERE.parent / "buzz-ends-in-sound")]
import clicks as shapes  # noqa: E402
import into  # noqa: E402
import listen  # noqa: E402
import soundfile  # noqa: E402
import tables  # noqa: E402

lander = listen.lander
NEAR = 4  # degrees
STATIONS = {"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705", "AMAR509": "SAV2018-509", "AMAR679": "SAV2019-679"}


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def direction(shape, cal):
    """Unit vector, length of the slowness (1: 1500 m/s) and misfit in samples of a click on four hydrophones"""
    late = []
    for i, j in lander.PAIRS:
        c = np.correlate(shape[j], shape[i], "full")[shape.shape[1] - 46 : shape.shape[1] + 45]
        k = int(np.clip(c.argmax(), 1, 89))
        a, b, d = c[k - 1 : k + 2]
        late.append((k - 45 + 0.5 * (a - d) / (a - 2 * b + d)) / shapes.Sound.rate)
    s = -np.array(late) @ lander.PINV.T
    v = s * lander.C @ cal["T"].T
    n = np.linalg.norm(v)
    return v / n, n, np.sqrt(((np.array(late) + s @ lander.DELTA.T) ** 2).mean()) * lander.FS


def side(x, start, end, gap, cal):
    """The side of the buzz and how many of its clicks were found, or None if it is not sure"""
    a = max(int((start - 1) * lander.FS), 0)
    share, least, most = shapes.DEAF
    s = shapes.Sound(shapes.fine(x[:, a : int((end + 1) * lander.FS)]), int(np.clip(share * gap, least, most) * shapes.Sound.rate))
    third = [int((start - a / lander.FS + k * (end - start) / 3) * s.rate) for k in (1, 2)]
    found = s.first(*third)
    if len(found) < 6:
        return None
    w = np.array([shapes.unit(s.window(k)) for k, *_ in found])
    g, n, miss = direction(w.sum(0), cal)
    halves = [direction(h.sum(0), cal)[0] for h in (w[::2], w[1::2])]
    return (g, len(found)) if abs(n - 1) < 0.15 and miss < 0.3 and angle(*halves) < NEAR else None


def goes_on(h, usual, start, end):
    """The loud usual clicks of a whale in the buzz against those before, a second each"""
    c = usual[(usual >= start - 12) & (usual < end + 1)]
    if not len(c) or not len(h):
        return np.nan
    k = np.abs(h[:, 1].astype(float)[:, None] - c[None]).argmin(0)
    v = np.where(np.abs(h[k, 1] - c) < 0.004, h[k, 2], np.nan)
    before, during = c < start - 1, end - start - 0.8
    if np.isfinite(v[before]).sum() < 5 or during < 1:
        return np.nan
    loud = v >= np.nanmedian(v[before]) - 8
    return np.sum(loud & (c >= start + 0.5) & (c < end - 0.3)) / during / (np.sum(loud & before) / 11)


def main(sound, heard, out, target):
    listed = {}
    for name in ("series.csv", "second/series.csv"):
        with open(HERE.parent / "buzz-ends-in-sound" / name) as f:
            for b in csv.DictReader(f):
                listed.setdefault(b["recording"], []).append(b)
    with open(HERE / "into.csv") as f:
        first = {r["id"]: r for r in csv.DictReader(f)}
    rows, stops = [], {"nearest": {}, "others": []}
    for name, some in sorted(listed.items()):
        recorder = STATIONS[name.split(".")[0]]
        cal = listen.array(recorder, name.split(".")[1])
        x = soundfile.read(pathlib.Path(sound) / f"{name}.flac", dtype="float32", always_2d=True)[0].T
        with np.load(pathlib.Path(heard) / recorder / f"{name}.npz") as z:
            where, clicks, aims, beams = z["where"], z["clicks"], z["aims"], z["heard"]
        for b in some:
            start, end = float(b["start_s"]), float(b["end_s"])
            got = side(x, start, end, float(b["middle_gap_ms"]) / 1000, cal)
            row = dict(id=b["id"], date=b["date"], clicks=got[1] if got else "", nearest="", stops="", first_count="")
            if got:
                near = []
                for i in np.unique(where[:, 0]):
                    w = where[where[:, 0] == i]
                    if w[0, 1] - 45 <= start <= w[-1, 1] + 45:
                        v = np.array([np.interp(start, w[:, 1], w[:, k]) for k in (2, 3, 4)])
                        beam = beams[beams[:, 0] == np.flatnonzero((aims[:, 0] == i) & (aims[:, 1] == 0))[0]]
                        near.append((angle(v / np.linalg.norm(v), got[0]), goes_on(beam, clicks[clicks[:, 0] == i, 1], start, end)))
                near.sort()
                if near:
                    row["nearest"], row["stops"] = f"{near[0][0]:.1f}", "" if np.isnan(near[0][1]) else int(near[0][1] <= 0.25)
                    stops["others"] += [int(g <= 0.25) for a, g in near[1:] if a > 15 and np.isfinite(g)]
                if b["id"] in first:  # the whale that into.py took: the one that falls silent
                    path = next((pathlib.Path(out) / recorder).glob(f"{name}*.npz"))
                    with np.load(path) as z:
                        whales = tables.alone(listen.whales(z["d"], cal, len(z["noise"])))
                    s, g, _ = next(w for w in whales if into.falls_silent(np.unique(w[2]), start, end) is not None)
                    v = np.array([np.interp(start, s, g[:, k]) for k in range(3)])
                    row["first_count"] = f"{angle(v / np.linalg.norm(v), got[0]):.1f}"
            rows.append(row)
    with open(target, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    sure = [r for r in rows if r["clicks"] != ""]
    print(f"{len(rows)} buzzes, {len(sure)} with a sure side")
    for low, high in ((0, 2), (2, 4), (4, 8), (8, 20), (20, 180)):
        g = [r for r in sure if r["nearest"] and low <= float(r["nearest"]) < high]
        s = [r["stops"] for r in g if r["stops"] != ""]
        print(f"   nearest whale {low} to {high} degrees off: {len(g)}. Its loud usual clicks stop in {np.mean(s):.0%} of {len(s)}")
    print(f"   whales more than 15 degrees off: they stop in {np.mean(stops['others']):.0%} of {len(stops['others'])}")
    print("The 53 buzzes of the first count, whose whale was the one that fell silent")
    for name, keep in (("under 11 m", lambda p: p and float(p) < into.SMALL), ("11 m or longer", lambda p: p and float(p) >= into.SMALL), ("length not read", lambda p: not p)):
        g = [r for r in rows if r["id"] in first and keep(first[r["id"]]["pulses"])]
        right = [r for r in g if r["first_count"] and float(r["first_count"]) < NEAR]
        ran = sum(int(first[r["id"]]["short"]) >= 2 for r in right)
        print(f"   {name}: {len(g)}, the right whale in {len(right)}, no sure side in {sum(not r['first_count'] for r in g)}. Of the right ones {ran} ran into it")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])

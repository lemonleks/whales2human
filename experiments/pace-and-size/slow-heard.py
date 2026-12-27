"""The rule of slow rows (slow.py) asked of whales that recorders on the sea floor heard, and whose length is known by the pulses of their clicks. plan-heard.md

    python3 slow-heard.py read FOUND OUT.csv RECORDER,RECORDER ...      FOUND/RECORDER/*.npz from ../whale-minutes/listen.py. One line for each whale that was followed
    python3 slow-heard.py count SEEN.csv INSIDE.csv LOTS.csv HEARD.csv  lengths from rows.py, and the lines from read"""

import csv
import sys

import after as A
import numpy as np
from slow import LEAST, slow_share

if sys.argv[1:2] == ["read"]:
    import multiprocessing
    import pathlib

    from rows import listen, tables  # knows the recorders inside the Gulf as well

    lander = listen.lander

GAPS = 100  # a whale counts with so many gaps or more from 0.3 to 2.5 s
SMALL, LARGE = 4.2, 5.4  # ms between the pulses: under 11 m, and 12.5 m or longer, which no female is
PLACES = {
    "Blake Escarpment": ("BLE2018-384", "BLE2019-705"),
    "Savannah, Jacksonville, Hatteras, Wilmington": ("SAV2018-509", "SAV2019-679", "JAX2018-511", "JAX2020-495", "HAT2018-501", "HAT2019-378", "WIL2018-504", "WIL2019-532", "WIL2020-371"),
    "Virginia Canyons": ("VAC2018-510", "VAC2019-510"),
    "Entrance of the Gulf of Maine": ("2022", "2023", "2024"),
    "85 km inside": ("AEON2-507", "AEON2ECS-507", "AE22023-705"),
    "Jordan Basin": ("AEON4-504", "AEON4JOB-929"),
}


def usual(t):
    """The class of the usual gap: the fullest step of 0.1 s"""
    step = np.histogram(np.diff(t), np.arange(3, 21) / 10)[0].argmax()
    return 0 if step <= 2 else 1 if step <= 4 else 2


def one(path):
    recorder, recording = path.parent.name, path.name.split(".")[1]
    with np.load(path) as z:
        d, seconds = z["d"], len(z["noise"])
    cal, out = listen.array(recorder, recording), []
    for s, g, t in tables.alone(listen.whales(d, cal, seconds)):
        gap = np.diff(t := np.unique(t))
        n = int(np.sum((gap >= 0.3) & (gap < 2.5)))
        if n >= GAPS:
            to = tables.compass(np.unwrap(lander.azel(g, cal["up"])[0], period=360).mean())
            out.append([recorder, recording, f"{to:.1f}", n, f"{slow_share(t):.4f}", usual(t)])
    return out


def count(paths, heard):
    known = {}
    for path in paths:
        for r, ok in A.paced(path):
            if ok:
                known.setdefault((r["recorder"], r["recording"]), []).append((float(r["bearing"]), float(r["pulses"])))
    rows = []
    for r in csv.DictReader(open(heard)):
        near = [ms for b, ms in known.get((r["recorder"], r["recording"]), []) if abs((b - float(r["bearing"]) + 180) % 360 - 180) <= 3]
        if len(near) == 1:
            rows.append((r["recorder"], r["recording"][:8], near[0], float(r["slow_share"]) >= LEAST, int(r["usual"])))
    draw = np.random.default_rng(1)
    v = {}

    def tell(name, k):
        k = [r for r in rows if k(r)]
        if not k:
            return print(f"   {name}: none")
        days = {}
        for r in k:
            days.setdefault(r[:2], []).append((r[3], r[4] == 2, r[4] == 0))
        m = np.array([np.mean(d, axis=0) for d in days.values()])  # each day of a recorder one vote: some males come for weeks
        b = np.array([m[draw.integers(len(m), size=len(m))].mean(0) for _ in range(10000)])
        low, high = np.percentile(b, [2.5, 97.5], axis=0)
        v[name] = m.mean(0), low, high, np.percentile(b[:, 0] - 2 * b[:, 1], [2.5, 97.5])
        print(f"   {name}: {len(k)} whales on {len(m)} days. Slow rows say male in {m[:, 0].mean():.0%} ({low[0]:.0%} to {high[0]:.0%}). By the usual gap: adult male {m[:, 1].mean():.0%} ({low[1]:.0%} to {high[1]:.0%}), social group {m[:, 2].mean():.0%}")

    print(len(rows), "whales with a length and 100 gaps or more")
    for place, recorders in PLACES.items():
        print(place)
        tell(f"12.5 m or longer, {place}", lambda r: r[0] in recorders and r[2] >= LARGE)
        tell(f"under 11 m, {place}", lambda r: r[0] in recorders and r[2] < SMALL)
    print("VERDICT")
    (_, low, high, _), (_, _, _, more) = v["under 11 m, Blake Escarpment"], v["12.5 m or longer, Entrance of the Gulf of Maine"]
    print("   1. Does the rule leave the small ones at Blake Escarpment alone, fewer than one in five?:", "yes" if high[0] < 0.2 else "no" if low[0] > 0.2 else "cannot tell")
    print("   2. Does it find more than twice as many of the large ones at the entrance as the usual gap?:", "yes" if more[0] > 0 else "no" if more[1] < 0 else "cannot tell")


if __name__ == "__main__":
    if sys.argv[1] == "count":
        count(sys.argv[2:5], sys.argv[5])
        sys.exit()
    files = [p for r in sys.argv[4].split(",") for p in sorted((pathlib.Path(sys.argv[2]) / r).glob("*Z.npz"))]
    with multiprocessing.Pool(int((sys.argv[5:] or [1])[0])) as pool, open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder recording bearing gaps slow_share usual".split())
        n = sum(bool(w.writerows(some)) or len(some) for some in pool.imap(one, files, chunksize=16))
    print(len(files), "recordings,", n, "whales with 100 gaps or more")

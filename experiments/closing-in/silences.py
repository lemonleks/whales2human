"""Do large whales run into their silences and small ones jump? Whales on the sea floor whose clicks are loud and whose length was read from the pulses. plan-silences.md

    python3 silences.py tags clall.txt ListOfTagsUsed.txt                 tagged whales read in the same way
    python3 silences.py read FOUND ... SEEN.csv INSIDE.csv LOTS.csv OUT.csv    FOUND/RECORDER/*.npz from ../whale-minutes/listen.py. One line for each loud whale whose length is known
    python3 silences.py count OUT.csv                                     the answer, once, after the plan is public"""

import csv
import pathlib
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pace-and-size")]
import after  # noqa: E402  before into.py, whose folder has another one
from into import FIRST, LAST, as_heard, buzz_starts, last_gaps  # noqa: E402

SILENCE = 5.0, 40.0  # s
LOUD, LOST, MIXED = 25.0, 0.1, 10.0  # dB over the noise; share of gaps twice as long as those around, one click lost; unevenness in %, more is two whales in one row (T-2986)
SMALL, LARGE = 4.2, 5.4  # ms between the pulses: under 11 m, and 12.5 m or longer
PLACES = {
    "Blake Escarpment": ("BLE2018-384", "BLE2019-705"),
    "Savannah, Jacksonville, Hatteras, Wilmington": ("SAV2018-509", "SAV2019-679", "JAX2018-511", "JAX2020-495", "HAT2018-501", "HAT2019-378", "WIL2018-504", "WIL2019-532", "WIL2020-371"),
    "Virginia Canyons": ("VAC2018-510", "VAC2019-510"),
    "Entrance of the Gulf of Maine": ("2022", "2023", "2024"),
    "85 km inside the Gulf of Maine": ("AEON2-507", "AEON2ECS-507", "AE22023-705"),
    "Jordan Basin": ("AEON4-504", "AEON4JOB-929"),
}


def silences(t):
    """The silences with 34 gaps before them of which both halves can be read: how many, how many were run into, and how many would be if the whale had fallen silent 17 clicks earlier. The two
    halves share no gap. Read closer to the silence, the comparison would take gaps that were just chosen for being steady"""
    gap, whole, n = np.diff(t), FIRST + LAST, np.zeros(3, int)
    for i in np.flatnonzero((gap >= SILENCE[0]) & (gap < SILENCE[1])):
        near, far = (last_gaps(t[max(k - whole, 0) : k + 1]) for k in (i, i - whole))
        if near and far:
            n += 1, near[1] >= 2, far[1] >= 2
    return tuple(int(x) for x in n)


def lost(t):
    """Share of the gaps that lie between 1.7 and 2.3 of the middle one of the eleven around them"""
    gap = np.diff(t)
    if len(gap) < 11:
        return 1.0
    around = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(gap, 5, mode="edge"), 11), axis=1)
    return np.mean((gap > 1.7 * around) & (gap < 2.3 * around))


def lengths(paths):
    """The spacing of the pulses, by recorder, recording and side, where the sound gave a clear one (../pace-and-size/after.py)"""
    known = defaultdict(set)
    for path in paths:
        for r, ok in after.paced(path):
            if ok:
                known[r["recorder"], r["recording"], f"{float(r['bearing']):.1f}"].add(float(r["pulses"]))
    return {k: min(v) for k, v in known.items() if len(v) == 1}


def read(*given):
    *found, seen, inside, lots, target = given
    from rows import listen, tables  # knows the recorders inside the Gulf of Maine as well

    known = {k: v for k, v in lengths((seen, inside, lots)).items() if any(k[0] in recorders for recorders in PLACES.values())}
    wanted, rows = {k[:2] for k in known}, []
    for path in sorted(p for x in found for p in pathlib.Path(x).glob("*/*.npz")):
        recorder, recording = path.parent.name, path.name.split(".")[1]
        if (recorder, recording) not in wanted:
            continue
        with np.load(path) as z:
            d, seconds = z["d"], len(z["noise"])
        cal = listen.array(recorder, recording)
        for _, g, t in tables.alone(listen.whales(d, cal, seconds)):
            side = f"{tables.compass(np.unwrap(listen.lander.azel(g, cal['up'])[0], period=360).mean()):.1f}"
            loud = np.median(d[np.searchsorted(d[:, 0], t.astype("f4")).clip(0, len(d) - 1), 1])
            if (recorder, recording, side) in known and loud >= LOUD:
                t = np.unique(t)
                steady = tables.pace.pace(t)[0]
                uneven = tables.uneven(t, np.median(steady)) if len(steady) else np.nan
                rows.append([recorder, recording, side, known[recorder, recording, side], f"{loud:.0f}", f"{np.median(np.diff(t)):.2f}", f"{lost(t):.3f}", f"{uneven:.1f}", *silences(t)])
    once = Counter(tuple(r[:3]) for r in rows)
    with open(target, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("recorder recording bearing pulses loud usual lost uneven silences run earlier".split())
        out.writerows(r for r in rows if once[tuple(r[:3])] == 1 and float(r[6]) <= LOST and float(r[7]) < MIXED)


def heard_before():
    """The days of the first count, at the recorders where the buzzes were heard"""
    with open(HERE / "into.csv") as a:
        done = {(r["recorder"], r["date"].replace("-", "")) for r in csv.DictReader(a)}
    for name in ("series.csv", "second/series.csv"):
        with open(HERE.parent / "buzz-ends-in-sound" / name) as f:
            done |= {(place, r["date"].replace("-", "")) for r in csv.DictReader(f) for place in (*PLACES["Blake Escarpment"], "SAV2018-509", "SAV2019-679")}
    return done


def share(rows, draw):
    """Silences run into, the same 17 clicks earlier, and the first less the second. Every day at a recorder one vote, 95% by drawing days"""
    days = defaultdict(lambda: np.zeros(3))
    for r in rows:
        days[r["recorder"], r["recording"][:8]] += [float(r[k]) for k in ("run", "earlier", "silences")]
    v = np.array([[a / n, b / n, (a - b) / n] for a, b, n in days.values() if n])
    if len(v) < 3:
        return None
    return v.mean(0), v[draw.integers(len(v), size=(10000, len(v)))].mean(1), int(sum(x[2] for x in days.values())), len(v)


def say(name, s):
    if s is None:
        return print(f"   {name}: fewer than three days")
    low, high = np.percentile(s[1][:, 2], [2.5, 97.5])
    print(f"   {name}: {s[2]} silences on {s[3]} days, run into {s[0][0]:.0%}, 17 clicks earlier {s[0][1]:.0%}, {100 * s[0][2]:+.0f} points ({100 * low:+.0f} to {100 * high:+.0f})")


def count(path):
    done, draw = heard_before(), np.random.default_rng(1)
    rows = [r for r in csv.DictReader(open(path)) if (r["recorder"], r["recording"][:8]) not in done]
    size, usual = (lambda r: float(r["pulses"])), (lambda r: float(r["usual"]))
    sizes = (("12.5 m or longer", lambda r: size(r) >= LARGE), ("under 11 m", lambda r: size(r) < SMALL))
    print(f"{len(rows)} times a loud whale was followed, on days without a buzz of the first count")
    for name, keep in sizes:
        say(name, share([r for r in rows if keep(r)], draw))
    print("By length, ms between the pulses")
    for low, high in ((0, 2.7), (2.7, 3.2), (3.2, 3.7), (3.7, 4.2), (4.2, 4.8), (4.8, 5.4), (5.4, 6.2), (6.2, 7.0), (7.0, 12)):
        say(f"{low} to {high}", share([r for r in rows if low <= size(r) < high], draw))
    print("By the usual gap")
    for low, high in ((0.4, 0.6), (0.6, 0.9), (0.9, 1.5)):
        for name, keep in sizes:
            say(f"{low} to {high} s, {name}", share([r for r in rows if low <= usual(r) < high and keep(r)], draw))
    for place, recorders in PLACES.items():
        print(place)
        for name, keep in sizes:
            say(name, share([r for r in rows if r["recorder"] in recorders and keep(r)], draw))


def tags(clicks, names):
    import pandas as pd

    sex = pd.read_csv(names, sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
    table = pd.read_csv(clicks, sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
    draw, groups = np.random.default_rng(1), defaultdict(list)
    for tag, t in table.groupby("tag").t:
        t = np.unique(t)
        if tag in ("sw19_243a", "sw19_248a", "sw19_253c") or len(buzz_starts(t)[0]) < 8:
            continue
        place = sex.place.get(tag, "Norway") if tag != "sw17_119c" else "Dominica, 13.7 m"
        for k, part in enumerate((0, 0.1)):
            groups[place, k].append(silences(as_heard(t, part, draw)))
    print("Tags whose click lists hold buzzes. Share of the silences that were run into, less the same 17 clicks earlier, mean of the tags; the same with a tenth of the clicks lost")
    for place in sorted({p for p, _ in groups}):
        v, w = (np.array([x for x in groups[place, k] if x[0]], float) for k in (0, 1))
        r = (v[:, 1] - v[:, 2]) / v[:, 0]
        print(f"   {place}: {len(v)} tags, {v[:, 0].sum():.0f} silences, {np.mean(v[:, 1] / v[:, 0]):.0%} less {np.mean(v[:, 2] / v[:, 0]):.0%}, {100 * r.mean():+.0f} points ({100 * r.min():+.0f} to {100 * r.max():+.0f}); {100 * np.mean((w[:, 1] - w[:, 2]) / w[:, 0]):+.0f} points")


if __name__ == "__main__":
    mode, *given = sys.argv[1:] or [""]
    if mode not in ("tags", "read", "count"):
        sys.exit(__doc__)
    dict(tags=tags, read=read, count=count)[mode](*given)

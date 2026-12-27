"""How does a sperm whale come to its buzz: at once or step by step? Click by click, from the beams of hear.py. plan-way.md

    python3 way.py find HEARD SEEN.csv INSIDE.csv LOTS.csv whales.csv ways.csv     one line for each time a whale was followed, and one for each buzz. HEARD: what hear.py keeps. The tables
                                                                                   give the length of the whales (../pace-and-size/after.py)
    python3 way.py count whales.csv ways.csv                                       the answer, once, after the plan is public

THE BUZZ is found by its rhythm alone. No level is looked at: a row of clicks from the side of the whale with no gap over 0.22 s (the limit of Teloni 2008 and Fais 2016), and somewhere in it
twelve clicks whose middle gap is 0.15 s or less and seven in ten of whose gaps are much like the one before.
THE WAY THERE: from the first click of that row back in time, each time the nearest click that is not weaker than the last three taken by more than 5 dB. Of two within 0.1 s the louder one.
THE FALL: usual is the middle level of the nine clicks before the last eight. From the last click less than 4 dB under it to the first one 12 dB or more under it, after which it stays there:
how many clicks lie between, how many seconds pass"""

import csv
import pathlib
import sys
from collections import defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ALIKE, LEAST = 0.7, 7.0  # of a click in the beam: likeness of the four hydrophones, dB over the noise
GAP, CORE, LIKE, NEXT, MIDDLE = 0.22, 12, 0.7, 0.3, 0.15  # s; clicks; share of the gaps; difference of the logarithms of two gaps; s
JOIN = 2.0  # s
WEAKER, SAME, LATE = 5.0, 0.1, 0.3  # dB, s, s: no echo is later
FIRST, LAST = 17, 8  # gaps before the buzz: the first give the usual one, the last belong to the way
HIGH, DEEP, HOLD, REACH = 4.0, 12.0, 0.7, 6.0  # dB, dB, s, s before the buzz at most
LOUD = 36  # dB over the noise of the usual clicks in the beam. From there on plant.py finds nine in ten buzzes that are 15 to 23 dB weaker
SMALL = 4.2  # ms between the pulses: a whale of 11 m
LEVELS = 30, 33, 36, 39, 42  # dB over the noise
STEP, AROUND, ENOUGH = 10, 20, 5  # s, s, clicks: every ten seconds the middle level of the usual clicks 20 s around, if there are five or more


def beam(z, k, usual):
    """Clicks of one beam: second, dB, noise in dB. Without the echoes of the usual clicks. An echo comes after its click at the same distance, to 3 ms, as after three or more of the six usual
    clicks around it. No level is asked"""
    h = z["heard"]
    h = h[(h[:, 0] == k) & (h[:, 4] >= ALIKE) & (h[:, 2] >= LEAST)]
    t, v, n = (h[:, c].astype(float) for c in (1, 2, 3))
    keep = np.ones(len(t), bool)
    if len(t) and len(usual):
        own = np.abs(t[:, None] - usual[None]).argmin(0)
        own = np.unique(own[np.abs(t[own] - usual) < 0.004])
        own = apart(t, own)
        for q, i in enumerate(own):
            around = t[np.r_[own[max(q - 3, 0) : q], own[q + 1 : q + 4]]]
            for j in range(i + 1, np.searchsorted(t, t[i] + LATE)):
                keep[j] &= sum(np.abs(t - (a + t[j] - t[i])).min() < 0.003 for a in around if abs(a - t[i]) < 10) < 3
    return t[keep], v[keep], n[keep]


def apart(t, own):
    """Of the clicks that listen.py knows those that come more than 0.3 s after the last one taken. It may have taken a strong echo for a click"""
    out = []
    for i in own:
        if not out or t[i] - t[out[-1]] > LATE:
            out.append(i)
    return np.array(out, int)


def goes_on(t, v, usual, i, j):
    """Do the loud usual clicks go on in a buzz? Those no more than 6 dB weaker than the middle one of the 20 s before, from half a second after its first click on, as a share of what the usual gap
    before it would give"""
    c = usual[(usual > t[i] - AROUND) & (usual < t[i] - 0.5)]
    if len(c) < ENOUGH or t[j] - t[i] < 1:
        return np.nan
    known = np.abs(t[:, None] - c[None]).argmin(0)
    known = apart(t, np.unique(known[np.abs(t[known] - c) < 0.004]))
    if len(known) < ENOUGH:
        return np.nan
    loud = np.flatnonzero((v >= np.median(v[known]) - 6) & (t > t[i] + 0.5) & (t <= t[j]))
    return len(apart(t, loud)) * np.median(np.diff(t[known])) / (t[j] - t[i] - 0.5)


def loudness(z, k, usual, first, last):
    """How loud the usual clicks of the whale are in its beam, dB over the noise, every ten seconds"""
    h = z["heard"]
    h = h[(h[:, 0] == k) & (h[:, 4] >= ALIKE)]
    at = np.arange(first + STEP / 2, last, STEP)
    if not len(h) or not len(usual):
        return at, np.full(len(at), np.nan)
    own = np.abs(h[:, 1].astype(float)[:, None] - usual[None]).argmin(0)
    good = np.abs(h[own, 1] - usual) < 0.004
    t, v = usual[good], h[own[good], 2]
    out = [v[np.abs(t - a) <= AROUND] for a in at]
    return at, np.array([np.median(x) if len(x) >= ENOUGH else np.nan for x in out])


def buzzes(t):
    """First and last click of each quick row. Two rows less than 2 s from each other are one buzz"""
    if len(t) < CORE:
        return []
    out = []
    cut = np.flatnonzero(np.diff(t) > GAP)
    for i, j in zip(np.r_[0, cut + 1], np.r_[cut, len(t) - 1]):
        gap = np.diff(t[i : j + 1])
        if len(gap) < CORE - 1:
            continue
        alike = np.convolve(np.abs(np.diff(np.log(gap))) < NEXT, np.ones(CORE - 2), "valid") / (CORE - 2)
        middle = np.median(np.lib.stride_tricks.sliding_window_view(gap, CORE - 1), axis=1)
        if np.any((alike >= LIKE) & (middle <= MIDDLE)):
            if out and t[i] - t[out[-1][1]] < JOIN:
                out[-1] = out[-1][0], int(j)
            else:
                out.append((int(i), int(j)))
    return out


def back(t, v, i):
    """The clicks of the whale before click i"""
    got, k = [i], i - 1
    while k >= 0 and len(got) <= FIRST + LAST and t[got[-1]] - t[k] < 4:
        if v[k] >= max(v[got[-3:]]) - WEAKER:
            best = k
            while k > 0 and t[best] - t[k - 1] < SAME:
                k -= 1
                if v[k] > v[best]:
                    best = k
            if t[got[-1]] - t[best] >= SAME or len(got) == 1:
                got.append(best)
            elif v[best] > v[got[-1]]:
                got[-1] = best
        k -= 1
    return got[::-1]


def usual_gap(t):
    """The usual gap of a whale from the first 17 of 25, or None if they are not steady"""
    gap = np.diff(t)
    if len(gap) < FIRST + LAST:
        return None
    u = np.median(gap[:FIRST])
    if not 0.3 < u < 2 or np.mean(np.abs(np.log(gap[:FIRST] / u)) < 0.25) < 0.7 or gap.max() > max(3, 3 * u):
        return None
    return u


def fall(t, v, start):
    """v: dB against the usual level. Seconds and clicks between the last click over -4 dB and the first at -12 dB or less after which it stays there, and when that last click came"""
    for k in np.flatnonzero((v <= -DEEP) & (t >= start - REACH)):
        n = (t >= t[k]) & (t <= t[k] + HOLD)
        if n.sum() >= 3 and np.median(v[n]) <= -DEEP:
            up = np.flatnonzero(v[:k] > -HIGH)
            return (t[k] - t[up[-1]], int(k - up[-1] - 1), t[up[-1]]) if len(up) else (np.nan, np.nan, np.nan)
    return np.inf, np.inf, np.nan


def ways(t, v, n):
    """For each buzz of a beam: its start, clicks, the usual gap and level over the noise (nan if there is no steady row before), short gaps in a row before the start, how many clicks and seconds the
    fall takes, the gap before the first click after the last loud one against the usual, the level half a second to 1.5 s into the buzz"""
    for i, j in buzzes(t):
        q = back(t, v, i)
        u = usual_gap(t[q])
        if u is None:
            yield t[i], j - i + 1, *[np.nan] * 7
            continue
        level = np.median(v[q[-FIRST:-LAST]] + n[q[-FIRST:-LAST]])
        x = np.r_[q[:-1], np.arange(i, j + 1)]
        w, d = t[x], v[x] + n[x] - level
        gap = np.diff(t[q])
        short = int(np.argmax(np.r_[gap[::-1] >= 0.8 * u, True]))
        seconds, between, last = fall(w, d, t[i])
        inside = (w >= t[i] + 0.5) & (w <= t[i] + 1.5)
        after = w[np.searchsorted(w, last) + 1] - last if np.isfinite(last) and last < w[-1] else np.nan
        yield t[i], j - i + 1, u, level - np.median(n[q[-FIRST:-LAST]]), short, between, seconds, after / u, np.median(d[inside]) if inside.any() else np.nan


COLUMNS = "recorder recording bearing pulses here goes_on second clicks usual loud short between seconds next inside".split()


def find(heard, *given):
    sys.path[:0] = [str(HERE), str(HERE.parent / "pace-and-size")]
    from silences import lengths
    from rows import listen, tables

    *tables_of_lengths, target_whales, target = given
    known, rows, whales, twice = defaultdict(list), [], [], 0
    for (recorder, recording, side), ms in lengths(tables_of_lengths).items():
        known[recorder, recording].append((float(side), ms))
    for path in sorted(pathlib.Path(heard).glob("*/*.npz")):
        recorder, recording = path.parent.name, path.name.split(".")[1]
        here, mine = [], {}
        with np.load(path) as z:
            up = listen.array(recorder, recording)["up"]
            for k, (whale, side, first, last) in enumerate(z["aims"]):
                usual = z["clicks"][z["clicks"][:, 0] == whale, 1]
                if not side:
                    way = z["where"][z["where"][:, 0] == whale]
                    bearing = tables.compass(np.unwrap(listen.lander.azel(way[:, 2:], up)[0], period=360).mean())
                    ms = [m for b, m in known[recorder, recording] if abs((b - bearing + 180) % 360 - 180) < 0.11]
                    at, loud = loudness(z, k, usual, first, last)
                    mine[whale] = [[recorder, recording, f"{bearing:.1f}", ms[0] if len(ms) == 1 else "", f"{last - first:.0f}", *(int(STEP * np.sum(loud >= x)) for x in LEVELS)], at, loud, 0, 0]
                w = mine[whale]
                w[3] += bool(side)
                t, v, n = beam(z, k, usual)
                for (i, j), r in zip(buzzes(t), ways(t, v, n)):
                    here.append((np.median(v[i : j + 1]), t[i : j + 1], whale, side, w[2][np.abs(w[1] - r[0]).argmin()], goes_on(t, v, usual, i, j), r))
        kept = []  # a buzz that several beams have heard stays with the one in which it is loudest
        for _, t, whale, side, loud, on, r in sorted(here, key=lambda x: -x[0]):
            if any(np.mean(np.abs(t[:, None] - x[None]).min(1) < 0.002) > 0.3 for x in kept):
                twice += 1
                continue
            kept.append(t)
            if side:
                mine[whale][4] += loud >= LOUD
            else:
                rows.append([*mine[whale][0][:4], f"{loud:.2f}", f"{on:.2f}", *(f"{x:.5g}" for x in r)])
        whales += [[*w[0], w[3], w[4]] for w in mine.values()]
    for file, head, lines in ((target_whales, ["recorder", "recording", "bearing", "pulses", "followed", *(f"over{x}" for x in LEVELS), "beams_aside", "buzzes_aside"], whales), (target, COLUMNS, rows)):
        with open(file, "w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(head)
            out.writerows(lines)
    print(f"{len(rows)} buzzes, a whale was followed {len(whales)} times, {sum(float(w[4]) for w in whales) / 3600:.0f} hours. {twice} more were heard in a second beam")


GULF = "Jordan Basin", "85 km inside the Gulf of Maine", "Entrance of the Gulf of Maine"
MARK, HOURS, DAYS, TWICE = 10, 2, 10, 10000  # buzzes an hour; hours of loud time and days without which nothing is said; drawings


def used():
    """The days on which T-3287 has listed buzzes or searched for them, at their recorders. The rules were made on them"""
    recorder = {"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705", "AMAR509": "SAV2018-509", "AMAR679": "SAV2019-679"}
    days = set()
    for name in ("series.csv", "second/series.csv", "second/recordings.csv"):
        with open(HERE.parent / "buzz-ends-in-sound" / name) as f:
            for r in csv.DictReader(f):
                amar, stamp, *_ = r["recording"].split(".")
                if r.get("searched", "yes") and amar in recorder:
                    days.add((recorder[amar], stamp[:8]))
    return days


def drawn(days, draw):
    """days: day -> the sums of that day. The sums over all, and over days drawn at random"""
    v = np.array(list(days.values()), float)
    return v.sum(0), v[draw.integers(len(v), size=(TWICE, len(v)))].sum(1)


def rates(name, whales, ways, draw):
    """Buzzes in an hour of the time in which the usual clicks are loud enough, less those of the beams aside"""
    days = defaultdict(lambda: np.zeros(4))
    for w in whales:
        hours = float(w[f"over{LOUD}"]) / 3600
        days[w["recorder"], w["recording"][:8]] += 0, hours, float(w["buzzes_aside"]), hours * float(w["beams_aside"])
    for b in ways:
        days[b["recorder"], b["recording"][:8]] += float(b["here"]) >= LOUD, 0, 0, 0
    days = {k: v for k, v in days.items() if v[1]}
    if len(days) < 3:
        print(f"   {name}: fewer than three days")
        return np.nan, np.nan
    (n, hours, aside, more), b = drawn(days, draw)
    with np.errstate(invalid="ignore", divide="ignore"):
        low, high = np.nanpercentile(b[:, 0] / b[:, 1] - np.nan_to_num(b[:, 2] / b[:, 3]), [2.5, 97.5])
    print(f"   {name}: {n:.0f} buzzes in {hours:.1f} hours on {len(days)} days, {n / hours:.0f} an hour, beams aside {aside:.0f} in {more:.1f} hours. Less these {n / hours - (aside / more if more else 0):.0f} an hour ({low:.0f} to {high:.0f})")
    return (low, high) if hours >= HOURS and len(days) >= DAYS else (np.nan, np.nan)


def at_once(name, ways, draw):
    """Share of the buzzes whose level falls from 4 to 12 dB under the usual one with one click on the way or none, among those with a steady row of loud usual clicks before. One that never falls by
    12 dB is none of them. Every day one vote"""
    days, some = defaultdict(list), [b for b in ways if float(b["loud"]) >= LOUD and not np.isnan(float(b["between"]))]
    for b in some:
        days[b["recorder"], b["recording"][:8]].append(float(b["between"]) <= 1)
    v = np.array([np.mean(x) for x in days.values()])
    if len(v) < 3:
        print(f"   {name}: fewer than three days")
        return np.nan, np.nan
    low, high = np.percentile(v[draw.integers(len(v), size=(TWICE, len(v)))].mean(1), [2.5, 97.5])
    clicks, seconds = (np.array([float(b[k]) for b in some]) for k in ("between", "seconds"))
    fell, quick = np.isfinite(clicks), clicks <= 1
    print(f"   {name}: {len(some)} buzzes on {len(v)} days, at once {v.mean():.0%} ({low:.0%} to {high:.0%}). Clicks on the way, 0 to 5 and more: " + " ".join(map(str, np.bincount(np.minimum(clicks[fell], 6).astype(int), minlength=7))) + f", never 12 dB less {np.sum(~fell)}. With no click on the way {np.mean(clicks == 0):.0%} of all. At once takes " + (" to ".join(f"{x:.1f}" for x in np.percentile(seconds[quick], [10, 90])) if quick.any() else "-") + " s, eight in ten")
    return low, high


def count(whales, ways):
    from silences import PLACES

    known, draw = used(), np.random.default_rng(1)
    fresh = [[r for r in csv.DictReader(open(p)) if (r["recorder"], r["recording"][:8]) not in known] for p in (whales, ways)]
    place = lambda names: [[r for r in table if any(r["recorder"] in PLACES[p] for p in names)] for table in fresh]
    length = lambda r: float(r["pulses"] or "nan")
    print(f"1. Buzzes heard in an hour of whales with usual clicks of {LOUD} dB or more, on days that T-3287 has not used")
    stops = lambda rows: [b for b in rows if not float(b["goes_on"]) >= 0.5]
    gulf = place(GULF)
    got = rates("Gulf of Maine, all three places", *gulf, draw), rates("the same without buzzes in which loud usual clicks go on", gulf[0], stops(gulf[1]), draw)
    low, high = min(g[0] for g in got), max(g[1] for g in got)
    print(f"   VERDICT: {'they hunt there' if low > MARK else f'fewer than {MARK} an hour' if high < MARK else 'cannot be told'}")
    for p in PLACES:
        rates(p, *place([p]), draw)
    for p in GULF:
        rates(f"Gulf of Maine without {p}", *place([x for x in GULF if x != p]), draw)
    for name, keep in (("Gulf of Maine, 12.5 m or longer", lambda r: length(r) >= 5.4), ("Gulf of Maine, under 12.5 m", lambda r: length(r) < 5.4)):
        rates(name, *([r for r in table if keep(r)] for table in place(GULF)), draw)
    print("2. How the level falls from 4 to 12 dB under the usual one")
    sure = [b for b in fresh[1] if b["recorder"][:3] not in ("JAX", "WIL")]
    got = at_once("all places but Jacksonville and Wilmington", sure, draw), at_once("the same without buzzes in which loud usual clicks go on", stops(sure), draw)
    low, high = min(g[0] for g in got), max(g[1] for g in got)
    print(f"   VERDICT: {'as a rule at once' if low > 0.6 else 'as a rule not' if high < 0.5 else 'cannot be told'}")
    for p in PLACES:
        at_once(p, place([p])[1], draw)
    for name, keep in (("under 11 m", lambda r: length(r) < SMALL), ("11 to 12.5 m", lambda r: SMALL <= length(r) < 5.4), ("12.5 m or longer", lambda r: length(r) >= 5.4)):
        at_once(name, [r for r in sure if keep(r)], draw)
    print(f"   Of {len(fresh[1])} buzzes {sum(float(b['here']) >= LOUD for b in fresh[1])} lie in loud time, {sum(not np.isnan(float(b['usual'])) for b in fresh[1])} have a steady row of usual clicks before")
    some = [b for b in sure if float(b["loud"]) >= LOUD and np.isfinite(float(b["between"]))]
    table = np.zeros((3, 3), int)
    for b in some:
        table[tuple(min(int(float(b[k])) // 2, 2) for k in ("between", "short"))] += 1
    print("3. Level and pace. Rows: 0 or 1 click on the way of the level, 2 or 3, more. Columns: 0 or 1 short gap before the first one under 0.22 s, 2 or 3, more")
    print("\n".join("   " + " ".join(f"{x:4d}" for x in row) for row in table))
    deep = np.array([float(b["inside"]) for b in some])
    print(f"   Level 0.5 to 1.5 s into the buzz against the usual one: {np.nanmedian(deep):.0f} dB, half of them {np.nanpercentile(deep, 25):.0f} to {np.nanpercentile(deep, 75):.0f}")


if __name__ == "__main__":
    mode, *given = sys.argv[1:] or [""]
    if mode not in ("find", "count"):
        sys.exit(__doc__)
    dict(find=find, count=count)[mode](*given)

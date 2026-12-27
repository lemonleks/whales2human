"""Size and pace from the same clicks: a whale in blocks of 30 clicks, each block read by itself. plan-blocks.md

    python3 blocks.py lot FILES.json LOT.json SEEN.csv INSIDE.csv [LEAVE.csv ...]     one whale a day at each place, by lot. FILES.json from ../whale-minutes/listen.py files,
                                                                                      LEAVE.csv: recordings already used, columns recorder and recording
    python3 blocks.py read LOT.json OUT PROCESSES                                     streams the recordings (no sound is kept), one file for each whale in OUT
    python3 blocks.py join OUT blocks.csv                                             one line for each block
    python3 blocks.py count blocks.csv                                                the count of the plan"""

import collections
import csv
import datetime
import json
import multiprocessing
import os
import pathlib
import random
import sys
import urllib.parse
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
INSIDE = {"AEON2-507": ("aeon2", 507), "AEON2ECS-507": ("aeon2-ecs", 507), "AEON4-504": ("aeon4", 504), "AEON4JOB-929": ("aeon4-job", 929), "AEON5WIB-696": ("aeon5-wib", 696)}
PLACES = {  # recorders with 16,000 samples a second, and how many days are drawn
    "Entrance": (("2022", "2023", "2024"), 150),
    "Jordan Basin": (("AEON4-504", "AEON4JOB-929"), 150),
    "85 km inside": (("AEON2-507", "AEON2ECS-507", "AE22023-705"), 90),
    "Virginia Canyons": (("VAC2018-510", "VAC2019-510"), 90),
    "Blake Escarpment": (("BLE2018-384", "BLE2019-705"), 90),
    "Savannah, Jacksonville, Hatteras, Wilmington": (("SAV2018-509", "SAV2019-679", "JAX2018-511", "JAX2020-495", "HAT2018-501", "HAT2019-378", "WIL2018-504", "WIL2019-532", "WIL2020-371"), 120),
}
CLICKS, STEADY, NEAR, LEAST = 30, 10, 0.06, 3  # a block, steady intervals that give a pace, ms within which blocks agree, blocks that must agree
LARGE, FAST = 5.0, 0.6
COLUMNS = "recorder recording bearing block begins seconds steady interval spacing height clear loud".split()


def lot(files, out, *tables):
    known = {(r[0], r[1].split(".")[1]): r[2] for r in json.loads(pathlib.Path(files).read_text())["take"]}
    other = {(r["recorder"], r["day"]) for r in csv.DictReader((HERE.parent / "whale-minutes" / "days.csv").open()) if r["kind"] == "other"}
    leave = {(r["recorder"], r["recording"]) for path in tables[2:] for r in csv.DictReader(open(path))}
    days = collections.defaultdict(lambda: collections.defaultdict(list))
    for path in tables[:2]:
        for r in csv.DictReader(open(path)):
            day = r["recorder"], r["recording"][:8]
            if r["fit"] and float(r["fit"]) >= 70 and float(r["steady"] or 0) >= 60 and r["uneven"] and 0.5 <= float(r["uneven"]) < 10 and day not in other and (r["recorder"], r["recording"]) not in leave:
                days[r["recorder"]][day].append(r)
    draw, take = random.Random(20261227), []
    for place, (recorders, many) in PLACES.items():
        pool = sorted(day for q in recorders for day in days[q])
        for day in sorted(draw.sample(pool, min(many, len(pool)))):
            r = draw.choice(sorted(days[day[0]][day], key=lambda r: (r["recording"], int(r["whale"]))))
            take.append([place, r["recorder"], r["recording"], float(r["bearing"]), float(r["interval"])])
        print(place, len(pool), "days with a whale,", min(many, len(pool)), "drawn")
    for t in take:
        if (t[1], t[2]) in known:
            t.append(known[t[1], t[2]])
        else:
            site, amar = INSIDE[t[1]]
            q = dict(prefix=f"aeon/audio/{site}/aeon_{site}_amar{amar}.1-2-3-4.16000/audio/AMAR{amar}.{t[2]}.", fields="items(name,md5Hash,size)")
            with urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=60) as f:
                found = sorted(json.load(f)["items"], key=lambda i: not i["name"].endswith(".flac"))
            t.append([[found[0]["name"], found[0]["md5Hash"], int(found[0]["size"])]])
    pathlib.Path(out).write_text(json.dumps(take))
    print(len(take), "whales,", round(sum(f[2] for t in take for f in t[5]) / 1e9, 1), "GB")


def one(job):
    (place, recorder, recording, bearing, interval, parts), out = job
    target = out / f"{recorder}.{recording}.{bearing:+.1f}.csv"
    if target.exists():
        return
    try:
        x, rate = listen.sound(parts)
        d, noise = lander.detect(x, sos=lander.SOS)
        d = lander.usable(d).astype("f4")
        cal = listen.array(recorder, recording)
        y = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x])
        best = None
        for s, g, t in listen.whales(d, cal, len(noise)):
            to = tables.compass(np.unwrap(lander.azel(g, cal["up"])[0], period=360).mean())
            off = abs((to - bearing + 180) % 360 - 180), abs(np.median(pace.pace(t)[0]) - interval) if len(t) > 3 and len(pace.pace(t)[0]) else 9
            if off[0] < 3 and (best is None or off < best[0]):
                best = off, t
        if best is None:
            return f"{recorder} {recording} {bearing} NOT FOUND"
        t, rows = best[1], []
        for n in range(len(t) // CLICKS):
            b = t[n * CLICKS : (n + 1) * CLICKS]
            steady = pace.pace(b)[0]
            c = length.cepstra(y, b)
            s, height, clear = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)])) if len(c) > 9 else (np.nan, 0, False)
            loud = np.median(d[np.isin(d[:, 0], b.astype("f4")), 1])
            rows.append([recorder, recording, bearing, n, f"{b[0]:.1f}", f"{b[-1] - b[0]:.1f}", len(steady), f"{np.median(steady):.4f}" if len(steady) else "", f"{s:.3f}", f"{height:.1f}", int(clear), f"{loud:.1f}"])
        part = target.with_suffix(".part")
        with part.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])
        os.replace(part, target)
    except Exception as e:  # tried again at the next start
        return f"{recorder} {recording} {e!r}"


def middle(blocks):
    """The middle of the time of these blocks, so that a fast part does not count more for its many clicks"""
    good = sorted((float(b["interval"]), float(b["seconds"])) for b in blocks if int(b["steady"]) >= STEADY)
    if not good:
        return np.nan
    p, w = np.array(good).T
    return float(p[np.searchsorted(np.cumsum(w), w.sum() / 2)])


def whale(blocks):
    """Spacing, and the pace of just those blocks: three or more, and more than a third of all, must give one spacing"""
    if len(blocks) >= LEAST:
        s = np.array([round(1e3 * float(b["spacing"])) for b in blocks])  # whole microseconds: 5.700 - 5.640 is more than 0.06 for a computer
        k = abs(s[:, None] - s) <= 1e3 * NEAR
        k = k[k.sum(1).argmax()]
        if k.sum() >= LEAST and k.sum() > len(s) / 3:
            return float(np.median(s[k])) / 1e3, middle([b for b, own in zip(blocks, k) if own])
    return np.nan, np.nan


def drawn(f, v, week, draws=10000):
    """The value again and again with whole weeks drawn, and its 95% interval"""
    g, n = np.unique(week, return_inverse=True)
    parts, draw = [v[n == k] for k in range(len(g))], np.random.default_rng(27)
    b = np.array([f(np.concatenate([parts[k] for k in draw.integers(len(g), size=len(g))])) for _ in range(draws)])
    return b, *np.percentile(b, [2.5, 97.5])


def count(path):
    whales, home = collections.defaultdict(list), {q: p for p, (recorders, _) in PLACES.items() for q in recorders}
    for r in csv.DictReader(open(path)):
        whales[r["recorder"], r["recording"], r["bearing"]].append(r)
    table, middles = collections.defaultdict(list), {}
    for (q, recording, _), blocks in sorted(whales.items()):
        day = datetime.date(int(recording[:4]), int(recording[4:6]), int(recording[6:8]))
        table[home[q]].append((f"{q} {day.toordinal() // 7}", middle(blocks), *whale(blocks)))
    for place in PLACES:
        if not (v := table[place]):
            continue
        week, a = np.array([r[0] for r in v]), np.array([r[1:] for r in v])
        read = np.isfinite(a[:, 1:]).all(1)
        large, fast, own = read & (a[:, 1] >= LARGE), a[:, 0] <= FAST, read & (a[:, 2] <= FAST)
        print(f"\n{place}: {len(a)} whales, one a day. The blocks agree in {read.sum()} ({read.mean():.0%})")
        if read.sum() < 5:
            continue
        ms = a[read, 1]
        m = np.where(ms < 4.25, 4.833 + 1.453 * ms - 0.001 * ms**2, 1.257 * ms + 5.736)
        print("  length, 10 25 50 75 90%: " + " ".join(f"{x:.1f}" for x in np.percentile(m, [10, 25, 50, 75, 90])) + f" m. Under 11 m {np.mean(m < 11):.0%}, 12.5 m or longer {np.mean(m >= 12.5):.0%}")
        if large.sum() >= 5:
            middles[place], low, high = drawn(np.median, a[large, 2], week[large])
            print(f"  whales of 12 m or longer: {large.sum()}, a click every {np.median(a[large, 2]):.2f} s ({low:.2f} to {high:.2f})")
        text = f"  size and pace from the same clicks, 0.6 s or less: {own.sum()}, 12 m or longer {large[own].sum()}"
        if own.sum() >= 15:
            _, low, high = drawn(np.mean, large[own].astype(float), week[own])
            text += f", {np.mean(large[own]):.0%} ({low:.0%} to {high:.0%}): " + ("MOST ARE LARGE" if low > 0.5 else "FEW ARE LARGE" if high < 0.25 else "CANNOT TELL")
        print(text)
        if fast.any():
            print(f"  all with 0.6 s or less: {fast.sum()}. 12 m or longer {(fast & large).sum()}, shorter {(fast & read & ~large).sum()}, no size {(fast & ~read).sum()}. So between {np.mean(large[fast]):.0%} and {np.mean((large | ~read)[fast]):.0%} of them are large")
    if {"Entrance", "Jordan Basin"} <= set(middles):
        b = middles["Jordan Basin"] / middles["Entrance"]
        low, high = np.percentile(b, [2.5, 97.5])
        print(f"\nJordan Basin against the entrance, whales of 12 m or longer: {np.median(b):.2f} times ({low:.2f} to {high:.2f}): " + ("HELD" if low > 1.25 else "NOT HELD" if high < 1.25 else "CANNOT TELL"))


if sys.argv[1:2] == ["read"]:
    sys.path.insert(0, str(HERE.parent / "whale-minutes"))
    import listen
    from scipy import signal

    with (HERE / "recorders.csv").open() as f:
        ROWS = listen.recorders() | {r["recorder"]: r for r in csv.DictReader(f)}
    listen.recorders = lambda: ROWS
    listen.ARRAYS = listen.arrays()
    import lander
    import length
    import pace
    import tables

if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "lot":
        lot(*rest)
    elif step == "read":
        target = pathlib.Path(rest[1])
        target.mkdir(parents=True, exist_ok=True)
        jobs = [(t, target) for t in json.loads(pathlib.Path(rest[0]).read_text())]
        with multiprocessing.Pool(int(rest[2])) as pool:
            for i, problem in enumerate(pool.imap_unordered(one, jobs), 1):
                if problem or i % 25 == 0 or i == len(jobs):
                    print(i, problem or "done", flush=True)
    elif step == "join":
        with open(rest[1], "w", newline="") as f:
            rows = [r for p in sorted(pathlib.Path(rest[0]).glob("*.csv")) for r in list(csv.reader(p.open()))[1:]]
            csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])
        print(len(rows), "blocks")
    elif step == "count":
        count(rest[0])
    else:
        sys.exit(__doc__)

"""The diary of one male: every recording of twelve days, and in each the whale whose pulses are 7.96 ms apart. plan-diary.md

    python3 diary.py list RECORDER FROM TO OUT.json            all recordings of these days, for example AEON2-507 20220713 20220724
    python3 diary.py read OUT.json FOLDER PROCESSES            streams them (no sound is kept): every whale in blocks of 30 clicks, as in blocks.py
    python3 diary.py join FOLDER diary.csv
    python3 diary.py count diary.csv USED.csv [diary.png]      USED.csv: recordings heard before, with columns recorder and recording. They do not count"""

import csv
import datetime
import json
import multiprocessing
import os
import pathlib
import sys
import urllib.parse
import urllib.request

import numpy as np

STEP, *REST = sys.argv[1:] or [""]
MALE, NEAR, FAST, SLOW = 7.96, 0.05, 0.7, 0.9  # ms between his pulses; s between his clicks
COMPASS = {"AEON2-507": 95.7}  # degrees to add to a bearing, from ships that passed (../whale-distances of T-3158, 0.4 degrees)
NORTH = (270, 30)  # compass, the side on which large whales had been heard to click slowly
COLUMNS = "recorder recording track bearing first last block begins seconds steady interval spacing height loud".split()


def listing(recorder, first, last, out):
    import blocks

    site, amar = blocks.INSIDE[recorder]
    day, take = datetime.date.fromisoformat(first), []
    while day <= datetime.date.fromisoformat(last):
        q = dict(prefix=f"aeon/audio/{site}/aeon_{site}_amar{amar}.1-2-3-4.16000/audio/AMAR{amar}.{day:%Y%m%d}T", fields="items(name,md5Hash,size)", maxResults=1000)
        with urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=60) as f:
            take += [[recorder, i["name"].split(".")[-2], [[i["name"], i["md5Hash"], int(i["size"])]]] for i in json.load(f).get("items", [])]
        day += datetime.timedelta(1)
    pathlib.Path(out).write_text(json.dumps(take))
    print(len(take), "recordings,", round(sum(t[2][0][2] for t in take) / 1e9, 1), "GB")


def one(job):
    (recorder, recording, parts), out = job
    target = out / f"{recorder}.{recording}.csv"
    if target.exists():
        return
    try:
        x, rate = listen.sound(parts)
        d, noise = lander.detect(x, sos=lander.SOS)
        d = lander.usable(d).astype("f4")
        cal = listen.array(recorder, recording)
        y, rows = None, []
        for n, (s, g, t) in enumerate(listen.whales(d, cal, len(noise))):
            to = tables.compass(np.unwrap(lander.azel(g, cal["up"])[0], period=360).mean())
            for k in range(len(t) // 30):
                b = t[30 * k : 30 * (k + 1)]
                y = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x]) if y is None else y
                steady, c = pace.pace(b)[0], length.cepstra(y, b)
                ms, height, _ = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)])) if len(c) > 9 else (np.nan, 0, False)
                loud = np.median(d[np.isin(d[:, 0], b.astype("f4")), 1])
                rows.append([recorder, recording, n, f"{to:.1f}", f"{t[0]:.0f}", f"{t[-1]:.0f}", k, f"{b[0]:.1f}", f"{b[-1] - b[0]:.1f}", len(steady), f"{np.median(steady):.4f}" if len(steady) else "", f"{ms:.3f}", f"{height:.1f}", f"{loud:.1f}"])
        part = target.with_suffix(".part")
        with part.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])
        os.replace(part, target)
    except Exception as e:  # tried again at the next start
        return f"{recorder} {recording} {e!r}"


def readings(path):
    """One line for each time he is read: recording, compass, spacing, pace, loudness, and when in the recording"""
    import blocks

    tracks, out = {}, []
    for r in csv.DictReader(open(path)):
        tracks.setdefault((r["recorder"], r["recording"], int(r["track"])), []).append(r)
    for (recorder, recording, _), b in sorted(tracks.items()):
        ms, pace = blocks.whale(b)
        if np.isfinite(pace) and abs(ms - MALE) <= NEAR:
            t = datetime.datetime.strptime(recording, "%Y%m%dT%H%M%SZ")
            out.append((recorder, recording, t, (COMPASS[recorder] + float(b[0]["bearing"])) % 360, ms, pace, np.median([float(r["loud"]) for r in b]), float(b[0]["first"]), float(b[0]["last"])))
    return out


def count(path, used, picture=None):
    heard = {(r["recorder"], r["recording"]) for r in csv.DictReader(open(used))}
    every = readings(path)
    v = [r for r in every if r[:2] not in heard]
    day = np.array([f"{r[2]:%Y%m%d}" for r in v])
    pace, side = np.array([r[5] for r in v]), np.array([r[3] >= NORTH[0] or r[3] < NORTH[1] for r in v])
    print(f"He is read {len(every)} times, {len(v)} of them in recordings that nobody had heard, on {len(set(day))} days")
    if len(v) < 30 or len(set(day)) < 5:
        return print("VERDICT: none, too few")
    fast, slow = pace <= FAST, pace >= SLOW
    print(f"1. A click every {FAST} s or faster in {fast.sum()} ({fast.mean():.0%}), {SLOW} s or slower in {slow.sum()} ({slow.mean():.0%}), between in {(~fast & ~slow).sum()}: " + ("ONE MALE, BOTH PACES" if min(fast.mean(), slow.mean()) >= 0.2 else "NOT BOTH"))
    draw, ratio = np.random.default_rng(27), []
    days = np.unique(day)
    for _ in range(10000):
        k = np.concatenate([np.flatnonzero(day == d) for d in draw.choice(days, len(days))])
        if side[k].any() and (~side[k]).any():
            ratio.append(np.median(pace[k][side[k]]) / np.median(pace[k][~side[k]]))
    if min(side.sum(), (~side).sum()) >= 8:
        low, high = np.percentile(ratio, [2.5, 97.5])
        print(f"2. From the north {np.median(pace[side]):.2f} s ({side.sum()}), from elsewhere {np.median(pace[~side]):.2f} ({(~side).sum()}): {np.median(pace[side]) / np.median(pace[~side]):.2f} times ({low:.2f} to {high:.2f}): " + ("HELD" if low > 1.25 else "NOT HELD" if high < 1.25 else "CANNOT TELL"))
    else:
        print(f"2. From the north {side.sum()}, from elsewhere {(~side).sum()}: too few on one side")
    turns = [(a, b) for a, b in zip(v, v[1:]) if (b[2] - a[2]).total_seconds() <= 3 * 3600 and (a[5] <= FAST and b[5] >= SLOW or a[5] >= SLOW and b[5] <= FAST)]
    print(f"3. From one pace to the other in three hours or less: {len(turns)} times: " + ("HE CHANGES WITHIN HOURS" if len(turns) >= 10 else "NOT SHOWN"))
    twice = 0
    for i, a in enumerate(every):
        for b in every[i + 1 :]:
            if a[1] == b[1] and min(a[8], b[8]) - max(a[7], b[7]) >= 60 and abs((a[3] - b[3] + 180) % 360 - 180) >= 15:
                twice += 1
    print(f"4. The same spacing from two sides at the same time: {twice} recordings. If two males had it, it would happen")
    if picture:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        f, (a, b) = plt.subplots(2, 1, figsize=(13, 7), sharex=True, height_ratios=(1.2, 1))
        t0 = min(r[2] for r in every).replace(hour=0, minute=0, second=0)
        x = np.array([(r[2] - t0).total_seconds() / 86400 + (r[7] + r[8]) / 2 / 86400 for r in every])
        p, c = np.array([r[5] for r in every]), np.array([r[3] for r in every])
        a.axhspan(0.3, 0.6, color="#f3d9c4", lw=0)
        a.axhspan(0.8, 2, color="#cfe0ee", lw=0)
        colour = np.where(p <= FAST, "#c8641e", np.where(p >= SLOW, "#1f5f99", "0.5"))
        a.scatter(x, p, c=colour, s=22)
        a.set_ylim(1.9, 0.35)
        a.set_ylabel("time from click to click, s")
        a.text(0.02, 0.41, "“social group”", fontsize=9, color="#8a4b1f")
        a.text(0.02, 1.83, "“adult male”", fontsize=9, color="#1f4e79")
        b.scatter(x, (c + 180) % 360 - 180, c=colour, s=22)
        b.axhspan(NORTH[0] - 360, NORTH[1], color="0.92", lw=0, zorder=0)
        b.set_yticks([-180, -90, 0, 90, 180], ["S", "W", "N", "E", "S"])
        b.set_ylabel("heard from")
        n = int(np.ceil(x.max()))
        b.set_xlim(0, n)
        b.set_xticks(range(n + 1), [f"{t0 + datetime.timedelta(k):%-d %b}" for k in range(n + 1)], fontsize=8)
        plt.tight_layout()
        plt.savefig(picture, dpi=100)


if STEP == "read":
    HERE = pathlib.Path(__file__).resolve().parent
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
    if STEP == "list":
        listing(*REST)
    elif STEP == "read":
        target = pathlib.Path(REST[1])
        target.mkdir(parents=True, exist_ok=True)
        jobs = [(t, target) for t in json.loads(pathlib.Path(REST[0]).read_text())]
        with multiprocessing.Pool(int(REST[2])) as pool:
            for i, problem in enumerate(pool.imap_unordered(one, jobs), 1):
                if problem or i % 50 == 0 or i == len(jobs):
                    print(i, problem or "done", flush=True)
    elif STEP == "join":
        with open(REST[1], "w", newline="") as f:
            rows = [r for p in sorted(pathlib.Path(REST[0]).glob("*.csv")) for r in list(csv.reader(p.open()))[1:]]
            csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])
        print(len(rows), "blocks")
    elif STEP == "count":
        count(*REST)
    else:
        sys.exit(__doc__)

"""Is the spacing there in sound that we have not used? plan-wide.md

After every recording of nine minutes the recorders of AEON make one of a minute with 512,000 samples a second. We read the spacing between 1.8 and 7.4 kHz in the long one.
Here we look for it in the short one, and between 8 and 20 kHz, where we never looked. Is there a peak at the spacing of that whale, more often than at those of other whales?

    python3 wide.py lot SEEN.csv INSIDE.csv LOTS.csv LEAVE.csv wide-lot.csv     one loud whale a day at the entrance and in Jordan Basin, and the short recording that follows
    python3 wide.py read wide-lot.csv OUT.npz PROCESSES                         streams them, no sound is kept
    python3 wide.py count wide-lot.csv OUT.npz"""

import collections
import csv
import datetime
import io
import json
import multiprocessing
import random
import sys
import urllib.parse
import urllib.request

import numpy as np
from scipy import signal
from scipy.ndimage import median_filter

BUCKET = "https://storage.googleapis.com/"
FAST = {"2022": ("aeon1", 511), "2023": ("aeon1-nec", 700), "2024": ("aeon1-nec", 370), "AEON4-504": ("aeon4", 504), "AEON4JOB-929": ("aeon4-job", 929)}
PLACE = {r: "Entrance" if r.startswith("20") else "Jordan Basin" for r in FAST}
BANDS = {"1.8 to 7.4 kHz": (1800, 7400), "8 to 20 kHz": (8000, 20000)}
LOUD, CLICK, LEAST = 20.0, 15.0, 10  # dB over the noise: of the whale in the long recording, of a click in the short one; clicks
LAG = np.arange(1.0, 10.5, 0.01)  # ms
COLUMNS = "place recorder recording pulses interval loud short".split()


def get(url):
    for _ in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as f:
                return f.read()
        except OSError as e:
            error = e
    raise error


def lot(*paths):
    import after

    leave = {(r["recorder"], r["recording"]) for r in csv.DictReader(open(paths[3]))}
    days, out = collections.defaultdict(list), []
    for path in paths[:3]:
        for r, strict in after.paced(path):
            if strict and r["recorder"] in FAST and float(r["loud"]) >= LOUD and (r["recorder"], r["recording"]) not in leave:
                days[r["recorder"], r["recording"][:8]].append(r)
    draw = random.Random(20261227)
    for _, v in sorted(days.items()):
        r = draw.choice(sorted(v, key=lambda r: (r["recording"], r["whale"])))
        site, amar = FAST[r["recorder"]]
        t = datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ")
        found = []
        for hour in sorted({(t + datetime.timedelta(minutes=m)).strftime("%Y%m%dT%H") for m in (0, 11)}):
            q = dict(prefix=f"aeon/audio/{site}/aeon_{site}_amar{amar}.1.512000/audio/AMAR{amar}.{hour}", fields="items(name)")
            found += [i["name"] for i in json.loads(get(BUCKET + "storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q))).get("items", [])]
        found = [n for n in found if 0 < (datetime.datetime.strptime(n.split(".")[-2], "%Y%m%dT%H%M%SZ") - t).total_seconds() < 660]
        if found:
            out.append([PLACE[r["recorder"]], r["recorder"], r["recording"], r["pulses"], r["interval"], r["loud"], found[0]])
    with open(paths[4], "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([COLUMNS, *out])
    print(sum(map(len, days.values())), "loud whales on", len(days), "days,", len(out), "with a short recording after it")


def cepstra(x, fs, t):
    """Mean over the clicks at the times t, one line for each band: how strongly the spectrum of a click ripples at each spacing"""
    n = int(0.026 * fs)
    f = np.fft.rfftfreq(4 * n, 1 / fs)
    s = np.log(abs(np.fft.rfft(np.stack([x[a : a + n] for a in np.round(t * fs).astype(int) - int(0.004 * fs)]), 4 * n, axis=1)) ** 2 + 1e-12)
    out = []
    for low, high in BANDS.values():
        k = (f > low) & (f < high)
        c = s[:, k] - s[:, k].mean(1, keepdims=True)
        out.append(abs((c * np.hanning(k.sum())) @ np.exp(-2j * np.pi * f[k][:, None] * LAG[None] / 1e3)).mean(0))
    return np.array(out)


def one(name):
    import soundfile

    try:
        x, fs = soundfile.read(io.BytesIO(get(BUCKET + "noaa-passive-bioacoustic/" + name)), dtype="float32", always_2d=True)
        x = signal.resample_poly(x[:, 0], 1, fs // 64000).astype("f4")
        y = signal.sosfiltfilt(signal.butter(4, [2000, 7500], "band", fs=64000, output="sos"), x)[::4]
        e = np.sqrt(np.convolve(y * y, np.ones(16) / 16, "same"))
        up, k = 20 * np.log10(e / np.median(e) + 1e-9), []
        for i in np.flatnonzero(up > CLICK):
            if not k or i - k[-1] > 0.12 * 16000:
                k.append(i)
            elif up[i] > up[k[-1]]:
                k[-1] = i
        t = np.array([i for i in k if 200 < i < len(e) - 500]) / 16000
        return len(t), cepstra(x, 64000, t) if len(t) >= LEAST else np.full((2, len(LAG)), np.nan)
    except Exception as error:
        print(name, repr(error)[:100], flush=True)
        return -1, np.full((2, len(LAG)), np.nan)


def count(lot, kept):
    rows, z = list(csv.DictReader(open(lot))), np.load(kept)
    ms, pace, place = np.array([float(r["pulses"]) for r in rows]), np.array([float(r["interval"]) for r in rows]), np.array([r["place"] for r in rows])
    ok = z["clicks"] >= LEAST
    print(f"{len(rows)} short recordings, {ok.sum()} with {LEAST} clicks or more")
    share = {}
    for b, band in enumerate(BANDS):
        c = z["cepstra"][:, b]
        y = c - np.array([median_filter(v, 121) for v in c])
        near = lambda i, s: y[i][abs(LAG - s) <= 0.05].max()
        hit, by_chance = np.full(len(rows), np.nan), np.full(len(rows), np.nan)
        for i in np.flatnonzero(ok):
            others = [near(i, s) for j, s in enumerate(ms) if ok[j] and place[j] == place[i] and abs(s - ms[i]) > 0.25]
            hit[i] = near(i, ms[i]) > np.quantile(others, 0.9)
            m = (LAG >= 1.9) & (LAG <= 9)
            top = LAG[m][y[i][m].argmax()]
            by_chance[i] = abs(top - ms[i]) <= 0.1
        share[band] = hit
        print(f"{band}: the peak at the whale's own spacing is higher than at 9 of 10 spacings of other whales of that place. By chance 10%")
        for name, k in (("all", ok), ("entrance", ok & (place == "Entrance")), ("Jordan Basin", ok & (place == "Jordan Basin")), ("a click every 0.6 s or faster, 5 ms or more", ok & (pace <= 0.6) & (ms >= 5)), ("0.8 s or slower, 5 ms or more", ok & (pace >= 0.8) & (ms >= 5)), ("under 4.5 ms", ok & (ms < 4.5))):
            if k.sum() >= 5:
                g = np.random.default_rng(27)
                low, high = np.percentile([np.mean(g.choice(hit[k], k.sum())) for _ in range(4000)], [2.5, 97.5])
                print(f"  {name}: {hit[k].mean():.0%} ({low:.0%} to {high:.0%}) of {k.sum()}. The highest peak of all in {by_chance[k].mean():.0%}")
                if name.startswith("a click every") and b == 1:
                    print("  VERDICT:", "THERE" if low > 0.2 else "NOT SHOWN" if high < 0.2 else "CANNOT TELL")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "lot":
        lot(*rest)
    elif step == "read":
        names = [r["short"] for r in csv.DictReader(open(rest[0]))]
        with multiprocessing.Pool(int(rest[2])) as pool:
            n, c = zip(*pool.imap(one, names))
        np.savez_compressed(rest[1], clicks=np.array(n), cepstra=np.array(c, "f4"))
        print(len(n), "done")
    elif step == "count":
        count(*rest)
    else:
        sys.exit(__doc__)

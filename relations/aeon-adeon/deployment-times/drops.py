"""When did each AEON recorder go into the sea and come out of it, by its own sound?

  python3 drops.py listen LEVELS [PROCESSES]     fetches the 16 kHz recordings around the times of the deployment tables (some 60 GB) and keeps the level of every second (numpy, soundfile)
  python3 drops.py judge LEVELS > times.csv      finds the minute and sets it beside the table

On deck the band from 20 to 200 Hz is 20 to 40 dB louder than in the sea, and the splash overloads the recorder"""

import collections
import csv
import datetime as dt
import io
import json
import multiprocessing
import pathlib
import re
import sys
import urllib.parse
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from out_of_the_sea import ask, floor  # noqa: E402

SOUND = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
HOURS = {"down": (75, 3), "up": (14, 14)}  # before and after the time of the table
CAME_UP = {"AEON1-370-2024-up": dt.datetime(2025, 4, 12)}  # by itself, says the cruise report of 2025. It drifted until the time in the table. Here a day and a half before and after are heard
DEAD = ("AEON4-509-2021-up",)  # its first hydrophone had failed in April 2021: only recordings with all four
FIT = {"down": 10, "up": 45}  # minutes between the table and what is heard. A lander sinks for some minutes, and is on deck half an hour after it was let go


def windows():
    """name of the end of a deployment -> its time in the table and the recordings around it, one for every ten minutes, with four hydrophones if there is one"""
    folders = collections.defaultdict(list)
    for site in (p for d in ask(prefix="aeon/audio/", delimiter="/") for p in d.get("prefixes", [])):
        for f in (p for d in ask(prefix=site, delimiter="/") for p in d.get("prefixes", [])):
            m = re.search(r"/aeon_(aeon\d)[^/]*_amar(\d+)\.(1|1-2-3-4)\.16000/$", f)
            if m:
                folders[m[1].upper(), m[2]].append(f)
    ends = {}
    for (serial, _), stays in floor().items():
        for station, down, up in stays:
            ends[f"{station[:5]}-{serial}-{down:%Y}"] = (station[:5], serial, down, up)
    for name, (station, serial, down, up) in sorted(ends.items(), key=lambda x: x[1][2]):
        for end, when in (("down", down), ("up", up)):
            low, high = when - dt.timedelta(hours=HOURS[end][0]), when + dt.timedelta(hours=HOURS[end][1])
            if f"{name}-{end}" in CAME_UP:
                low, high = (CAME_UP[f"{name}-{end}"] + dt.timedelta(hours=h) for h in (-36, 36))
            slots = {}
            for f in sorted(folders[station, serial], key=len, reverse=True):
                if f"{name}-{end}" in DEAD and ".1-2-3-4." not in f:
                    continue
                for n in range((high.date() - low.date()).days + 1):
                    for d in ask(prefix=f"{f}audio/AMAR{serial}.{low.date() + dt.timedelta(n):%Y%m%d}", fields="items(name),nextPageToken"):
                        for i in d.get("items", []):
                            t = dt.datetime.strptime(re.search(r"\d{8}T\d{6}", i["name"])[0], "%Y%m%dT%H%M%S")
                            if low <= t <= high:
                                slots.setdefault(t.replace(minute=t.minute // 10 * 10, second=0), i["name"])
            yield f"{name}-{end}", when, [slots[k] for k in sorted(slots)]


def levels(job):
    import soundfile

    name, target = job
    if target.exists():
        return ""
    try:
        for turn in range(4):
            try:
                with urllib.request.urlopen(SOUND + urllib.parse.quote(name), timeout=120) as f:
                    data = f.read()
                break
            except OSError:
                if turn == 3:
                    raise
        x, rate = soundfile.read(io.BytesIO(data), dtype="float32", always_2d=True)
        k = len(x) // rate
        x = x[: k * rate].T.reshape(x.shape[1], k, rate)
        s = np.abs(np.fft.rfft(x * np.hanning(rate).astype("f4"), axis=2)) ** 2 / (0.375 * rate**2 / 2)
        low = 10 * np.log10(s[:, :, 20:200].sum(2) + 1e-20).min(0)  # the quietest hydrophone, because one was dead
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_suffix(".part.npz")
        np.savez_compressed(part, low=low.astype("f4"), peak=20 * np.log10(np.abs(x).max((0, 2)) + 1e-10).astype("f4"))
        part.replace(target)
        return ""
    except Exception as e:  # said, and tried again at the next start
        return f"{name} {e!r}"


def heard(folder, end):
    """(last second before, first second after) the change, or None.
    down: the last overload after three hours (or all there is) of deck after which the low band is 6 dB lower for an hour, then the first minute below the middle of the two. A pause of the
    recorder may lie between.
    up: the first rise of the low band by 15 dB from one quarter of an hour of sound to the next, with peaks above -6 dB. A ship above the recorder makes it as loud, but not such peaks"""
    t, low, peak = [], [], []
    for p in sorted(folder.glob("*Z.npz")):
        with np.load(p) as z:
            a = dt.datetime.strptime(p.stem, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).timestamp()
            t.append(a + np.arange(len(z["low"])))
            low.append(z["low"])
            peak.append(z["peak"])
    if not t:
        return None
    t, low, peak = map(np.concatenate, (t, low, peak))
    n, middle = len(low), lambda a, b: np.median(low[max(0, a) : b])
    if end == "down":
        deck = np.maximum.accumulate([middle(k, k + 600) for k in range(0, n, 600)])  # the loudest ten minutes so far
        # on deck in the last ten minutes and in the last three hours, so no ship that passes over the lander
        aboard = lambda i: min(middle(i - 660, i), middle(np.searchsorted(t, t[i] - 3 * 3600), i)) >= deck[i // 600] - 17
        last = next((i for i in np.flatnonzero(peak > -1.5)[::-1] if 60 <= i < n - 1800 and middle(i - 660, i) >= middle(i + 60, i + 3660) + 6 and aboard(i)), None)
        i = None if last is None else next((i for i in range(last, n - 60) if 2 * middle(i, i + 60) <= middle(last - 660, last) + middle(last + 60, last + 3660)), None)
    else:
        rise = lambda i: middle(i, i + 900) - middle(i - 900, i)
        first = next((i for i in range(900, n - 900, 10) if rise(i) >= 15 and peak[i : i + 1800].max() > -6), None)
        i = None if first is None else max(range(first, min(first + 900, n - 900), 10), key=rise)
    if i is not None:  # over a pause of the recorder the change is somewhere in the pause
        i = next((k for k in range(i + 1, min(i + 60, n)) if t[k] - t[k - 1] > 30), i)
    return None if i is None else tuple(dt.datetime.fromtimestamp(x, dt.timezone.utc).replace(tzinfo=None) for x in (t[i - 1], t[i]))


if __name__ == "__main__":
    step, folder = sys.argv[1], pathlib.Path(sys.argv[2])
    if step == "listen":
        known, jobs = {}, []
        for name, when, files in windows():
            known[name] = str(when), len(files)
            jobs += [(f, folder / name / (re.search(r"\d{8}T\d{6}Z", f)[0] + ".npz")) for f in files]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "table.json").write_text(json.dumps(known, indent=1))
        print(len(jobs), "recordings", flush=True)
        with multiprocessing.Pool(int(sys.argv[3]) if sys.argv[3:] else 4, maxtasksperchild=60) as pool:
            for i, wrong in enumerate(pool.imap_unordered(levels, jobs), 1):
                if wrong or i % 200 == 0 or i == len(jobs):
                    print(i, "of", len(jobs), wrong, flush=True)
        print("LISTENED", flush=True)
    else:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow("recorder,end,table,recordings,until,from,minutes_from_the_table,fits".split(","))
        for name, (when, n) in json.loads((folder / "table.json").read_text()).items():
            recorder, end = name.rsplit("-", 1)
            seen, when = heard(folder / name, end), dt.datetime.fromisoformat(when)
            if seen:
                fits = seen[0] - dt.timedelta(minutes=FIT[end]) <= when <= seen[1] + dt.timedelta(minutes=FIT[end])
                w.writerow([recorder, end, when, n, *seen, f"{(seen[1] - when).total_seconds() / 60:.0f}", "yes" if fits else "no"])
            else:
                w.writerow([recorder, end, when, n, "", "", "", ""])

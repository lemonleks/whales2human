"""How long are the lone sperm whales off Monterey? From the pulses inside their clicks, in MBARI's open sound at 16,000 samples a second

    python3 lengths.py pull TABLES OUT FROM TO [PROCESSES]   fetches the even trains of the days FROM to TO (2017-01-01) and keeps the mean cepstrum of each
    python3 lengths.py tell TABLES OUT FROM TO               the whales measured on these days
    python3 lengths.py quiet TABLES IN FROM TO               the same for loud sounds on days without whales
    python3 lengths.py pulses TABLES OUT FROM TO             fetches the best trains again and looks for the pulses one by one
    python3 lengths.py trace TABLES OUT FROM TO MS           do other whales show a trace of the spacing MS? Then it would come from the hydrophone
    python3 lengths.py write TABLES OUT FROM TO [OUT FROM TO]   writes trains.csv and whales.csv, added after the count
    python3 lengths.py hours                                 do trains of a day agree when hours lie between them? From trains.csv, added after the count
    python3 lengths.py again                                 do the lengths come back in other visits? From whales.csv, added after the count
    python3 lengths.py recount                               both counts from trains.csv alone, in seconds, added after the count

TABLES is the folder data/BLED of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4, or tables made alike, IN the folder with their presence.csv.

A click of a sperm whale is a series of pulses. The time from one to the next is the time that sound needs through the head and back, so it grows with the body. The mean cepstrum of many clicks has a peak at this time, the spacing. Method of ../adeon/length.py by @abarsegov, for one hydrophone.
"""

import pathlib
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.ndimage import median_filter
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "monterey-sizes"))
import sizes as z  # noqa: E402

FS = 16000
URL = "https://pacific-sound-16khz.s3.us-west-2.amazonaws.com/{0}/{1}/MARS-{0}{1}{2}T000000Z-16kHz.wav"
SOS = butter(4, [1500, 7600], "band", fs=FS, output="sos")
FQ = np.fft.rfftfreq(1024, 1 / FS)
BAND, FINE = (FQ > 1800) & (FQ < 7400), 4096
LAG = np.arange(FINE) / (FINE * (FQ[1] - FQ[0])) * 1000  # ms
KEEP = LAG < 12.5
LAG = LAG[KEEP]
MOST, LOUD, CLICKS = 24, 12, 16  # trains of a day, dB over the sound 60 ms before, clicks of a train that are so loud
LOW, HIGH, HALVES = 1.9, 12, 0.08  # ms: where the peak may lie, how well odd and even clicks must agree
TRAINS, WIDE, LARGE = 3, 0.3, 7  # a whale is measured by three trains of a day within 0.3 ms. 7 ms is 14.5 or 14.9 m, females do not grow so long


def metres(spacing):
    """By the lines of Growcott and others 2011 and of Dickson and others 2021, both from grown males off New Zealand"""
    return f"{5.736 + 1.258 * spacing:.1f} or {8.593 + 0.9016 * spacing:.1f} m"


# ---- sound


def fetch(url, a, b):
    for last in (False, False, False, True):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{b}"}), timeout=60).read()
            if len(raw) == b - a + 1:
                return raw
        except OSError:
            if last:
                raise
    raise RuntimeError(url)


def opened(date):
    """Address of the sound of a day, the byte where it begins and the number of samples"""
    url = URL.format(*date.split("-"))
    head, at = fetch(url, 0, 4095), 12
    while head[at : at + 4] != b"data":
        at += 8 + int.from_bytes(head[at + 4 : at + 8], "little")
    return url, at + 8, int.from_bytes(head[at + 4 : at + 8], "little") // 3


def sound(day, a, b):
    """Filtered sound between two seconds of an opened day, and its first sample"""
    url, at, size = day
    i, j = max(0, int(a * FS)), min(size, int(b * FS))
    raw = np.frombuffer(fetch(url, at + 3 * i, at + 3 * j - 1), np.uint8).reshape(-1, 3).astype(np.int32)
    return sosfiltfilt(SOS, (((raw[:, 0] | raw[:, 1] << 8 | raw[:, 2] << 16) ^ 0x800000) - 0x800000).astype(float)), i


def cepstra(x, i, t):
    """Mean cepstrum of the odd and of the even loud clicks at the seconds t, and how many are loud"""
    e = np.convolve(x**2, np.ones(16) / 16, "same")
    k = np.rint(np.asarray(t) * FS).astype(int) - i
    k = k[(k > 1700) & (k < len(x) - 1000)]
    if not len(k):
        return 0, np.zeros((2, len(LAG)), "f4")
    p = np.array([q - 80 + e[q - 80 : q + 480].argmax() for q in k])
    before = np.array([(x[q - 1024 : q - 608] ** 2).mean() for q in p])
    p = p[10 * np.log10(e[p] / before) > LOUD]
    if len(p) < 2:
        return len(p), np.zeros((2, len(LAG)), "f4")
    f = np.log(np.abs(np.fft.rfft(np.stack([x[q - 64 : q + 352] for q in p]), 1024, axis=1)[:, BAND]) ** 2 + 1e-12)
    c = np.abs(np.fft.fft((f - f.mean(axis=1, keepdims=True)) * np.hanning(BAND.sum()), FINE, axis=1)[:, KEEP]).astype("f4")
    return len(p), np.stack([c[0::2].mean(axis=0), c[1::2].mean(axis=0)])


def trains(f):
    """The even trains of a day that stand alone, the finder of T-1651: seconds of their clicks"""
    t = z.m.load(f)
    runs = z.m.trains(t)
    r = z.m.table(t, runs)
    return [t[x] / z.m.TICK for x, ok in zip(runs, z.m.good(r) & ~z.m.machines(r)) if ok]


def name(f):
    return f"{f.name[5:9]}-{f.name[9:11]}-{f.name[11:13]}"


def pull(job):
    f, out = job
    out = out / f"{name(f)}.npz"
    if out.exists():
        return 0
    c = trains(f)
    if len(c) > MOST:
        c = [c[i] for i in np.linspace(0, len(c) - 1, MOST).astype(int)]
    rows, ceps = np.zeros((len(c), 4)), np.zeros((len(c), 2, len(LAG)), "f4")
    if c:
        day = opened(name(f))
        with ThreadPoolExecutor(4) as pool:
            for k, (x, i) in enumerate(pool.map(lambda t: sound(day, t[0] - 0.4, t[-1] + 0.4), c)):
                n, ceps[k] = cepstra(x, i, c[k])
                rows[k] = c[k][0], c[k][-1], np.median(np.diff(c[k])), n
    half = out.with_suffix(".half.npz")
    np.savez_compressed(half, rows=rows, cep=ceps)
    half.rename(out)
    return len(c)


# ---- spacings


def flat(c):
    c = c / np.median(c[LAG > 5])
    return c - median_filter(c, int(1.2 / (LAG[1] - LAG[0])) | 1)


def peak(y):
    k, about = find_peaks(y, prominence=0)
    ok = (LAG[k] >= LOW) & (LAG[k] <= HIGH)
    if not ok.any():
        return np.nan
    i = k[ok][about["prominences"][ok].argmax()]
    a, b, c = y[i - 1 : i + 2]
    return LAG[i] + 0.5 * (a - c) / (a - 2 * b + c) * (LAG[1] - LAG[0])


def spacing(halves):
    """The spacing of a train if its odd and even clicks agree, else nothing"""
    a, b = (peak(flat(c)) for c in halves)
    return (a + b) / 2 if abs(a - b) < HALVES else np.nan


def whale(x):
    """The spacing that most trains of a day share: its median and how many share it. At a tie the shorter one"""
    x = np.sort(np.asarray(x, float)[~np.isnan(x)])
    if len(x) < TRAINS:
        return np.nan, 0
    n = np.searchsorted(x, x + WIDE, "right") - np.arange(len(x))
    i = int(n.argmax())
    return (float(np.median(x[i : i + n[i]])), int(n[i])) if n[i] >= TRAINS else (np.nan, 0)


def listed(folder, first, last):
    """The tables of these days. None may be missing"""
    f = [f for f in z.tables(folder) if first <= name(f) <= last]
    days = [x.split()[-1] for x in (HERE.parent / "monterey-pace-tables.txt").read_text().splitlines()]
    days = {f"{x[5:9]}-{x[9:11]}-{x[11:13]}" for x in days} | set((HERE.parent / "monterey-sizes" / "new-days.txt").read_text().split())
    wanted = sorted(d for d in days if first <= d <= last and d[:4] != "2016")
    if [name(x) for x in f] != wanted:
        raise SystemExit(f"{len(f)} tables, but {len(wanted)} days have one")
    return f


def read(files, out):
    """One row for each train: day, visit as in ../monterey-sizes/pace.py, winter, pace, loud clicks, spacing"""
    rows = []
    for f in files:
        with np.load(out / f"{name(f)}.npz") as q:
            rows += [(name(f), *r, spacing(c) if r[3] >= CLICKS else np.nan) for r, c in zip(q["rows"], q["cep"])]
    q = pd.DataFrame(rows, columns=["date", "begin", "end", "pace", "loud", "spacing"])
    day = (pd.to_datetime(q.date) - pd.Timestamp("2015-01-01")).dt.days
    q["visit"] = np.cumsum(np.r_[True, np.diff(day) > 2])
    q["winter"] = q.date.str[5:7].astype(int).isin(z.WINTER)
    return q


def measured(q):
    """The days with a measured whale"""
    d = q.groupby("date").agg(visit=("visit", "first"), winter=("winter", "first"), whale=("spacing", whale))
    d["spacing"], d["trains"] = zip(*d.whale) if len(d) else ((), ())
    return d[d.trains > 0].drop(columns="whale")


def alike(day, x):
    """Of two trains of one day with large spacings, how often do they lie within 0.15 ms of each other? Mean of the days with two such trains or more"""
    out = []
    edge = np.flatnonzero(np.r_[True, day[1:] != day[:-1], True])
    for i, j in zip(edge, edge[1:]):
        if j - i > 1:
            d = np.abs(x[i:j, None] - x[None, i:j])[np.triu_indices(j - i, 1)]
            out.append((d < WIDE / 2).mean())
    return np.mean(out), len(out)


def pace(loud, r, times):
    """Does the pace go with a large spacing? 0.6 and 0.8 s are the limits of Oestreich and others 2024: females and young below, grown males above"""
    large = loud.spacing >= LARGE
    others = [whale(g.spacing.drop(i))[0] >= LARGE for _, g in loud.groupby("date") for i in g.index]

    def numbers(n):
        return n["fast large"] / n["fast"] / (n["slow large"] / n["slow"]), 1 - n["slow large"] / (n["fast large"] + n["middle large"] + n["slow large"])

    for title, k in (("all days", np.ones(len(loud), bool)), ("days on which the OTHER trains measure a large whale, told beside it", np.array(others))):
        c = pd.DataFrame({"visit": loud.visit[k]})
        for t, a in (("fast", loud.pace < 0.6), ("middle", (loud.pace >= 0.6) & (loud.pace <= 0.8)), ("slow", loud.pace > 0.8)):
            c[t], c[t + " large"] = a, a & large
        c = c.groupby("visit").sum()
        n = c.sum()
        drawn = np.array([numbers(c.iloc[r.integers(0, len(c), len(c))].sum()) for _ in range(times // 10)])
        (a, b), low, high = numbers(n), *np.nanpercentile(drawn, (2.5, 97.5), axis=0)
        print(f"{title}. Trains with loud clicks, and those with a large spacing:", ", ".join(f"{t} {n[t]} and {n[t + ' large']}" for t in ("fast", "middle", "slow")))
        print(f"   under 0.6 s a large spacing is {a:.2f} times as common as over 0.8 s (95% limits {low[0]:.2f} to {high[0]:.2f})")
        if title == "all days":
            print("   BY THE RULE:", "less often in fast trains" if high[0] < 1 else "open")
            print(f"   {100 * b:.0f}% of the trains with a large spacing have a pace of 0.8 s or less (95% limits {100 * low[1]:.0f} to {100 * high[1]:.0f}%). BY THE RULE:", "often" if low[1] > 0.1 else "open")


def recount():
    """The count again from trains.csv alone, no sound and no tables of finds needed"""
    t = pd.read_csv(HERE / "trains.csv").set_axis(["date", "begin", "end", "pace", "loud", "spacing", "part"], axis=1)
    for part, q in t.groupby("part", sort=False):
        print(f"\n---- {part}")
        q = q.reset_index(drop=True)
        day = (pd.to_datetime(q.date) - pd.Timestamp("2015-01-01")).dt.days
        q["visit"] = np.cumsum(np.r_[True, np.diff(day) > 2])
        q["winter"] = q.date.str[5:7].astype(int).isin(z.WINTER)
        tell(q)


def tell(q, times=10000):
    r, d, loud = np.random.default_rng(1230), measured(q), q[q.loud >= CLICKS]
    print(f"{len(q):,} trains on {q.date.nunique()} days in {q.visit.nunique()} visits, {len(loud):,} with {CLICKS} loud clicks, {int(loud.spacing.notna().sum())} of them with a spacing")
    s, more = q[q.spacing >= LARGE], []
    big = d[d.spacing >= LARGE]
    v = big.groupby("visit").agg(spacing=("spacing", "median"), winter=("winter", "mean"))
    print(f"a whale is measured on {len(d)} days in {d.visit.nunique()} visits, one with {LARGE} ms or more on {len(big)} days in {len(v)} visits")
    parts = v.spacing[v.winter > 0.5].to_numpy(), v.spacing[v.winter <= 0.5].to_numpy()
    for title, k, x in (("winter", s.winter, parts[0]), ("summer", ~s.winter, parts[1])):
        day, y = s.date[k].to_numpy(), s.spacing[k].to_numpy()
        same, n = alike(day, y)
        chance = np.array([alike(day, r.permutation(y))[0] for _ in range(times // 10)])
        more.append(same > np.percentile(chance, 97.5) and len(x) >= 5)
        print(
            f"{title}: {len(y)} trains with {LARGE} ms or more. Two of one day are alike in {100 * same:.0f}% ({n} days). With the spacings changing places between the days {100 * chance.mean():.0f}%, at most {100 * np.percentile(chance, 97.5):.0f}% in 97.5% of the drawings"
        )
        if len(x):
            print(f"   {len(x)} visits, spacing {np.mean(x):.2f} ms, {x.min():.1f} to {x.max():.1f}, length {metres(np.mean(x))}, from {metres(x.min())} to {metres(x.max())}")
    print("BY THE RULE:", "large whales are measured again, in winter and in summer" if all(more) else "open")
    w, u = parts
    if min(len(w), len(u)) >= 10:
        k = r.choice(w, (times, len(w))).mean(axis=1) - r.choice(u, (times, len(u))).mean(axis=1)
        low, high = np.percentile(k, (2.5, 97.5))
        print(f"winter less summer {w.mean() - u.mean():+.2f} ms (95% limits {low:+.2f} to {high:+.2f}). BY THE RULE:", "shorter spacings in winter" if high < 0 else "longer spacings in winter" if low > 0 else "open")
    else:
        print("fewer than ten visits in a season, winter and summer are not compared")
    pace(loud, r, times)
    small = d[d.spacing < LARGE]
    print("other days with a measured spacing:", {a: round(b, 1) for a, b in small.spacing.items()})
    return d


def quiet(files, inputs):
    """Loud sounds on days without whales as published: five stretches of 40 s a day with 12 finds or more. Writes quiet.csv"""
    p = pd.read_csv(inputs / "presence.csv")
    empty = set(p.date[p.yn == 0])
    files = [f for f in files if name(f) in empty]
    files = [files[i] for i in np.random.default_rng(9).permutation(len(files))[:220]]

    def one(f):
        t = z.m.load(f) / z.m.TICK
        rich = np.flatnonzero(np.bincount((t // 40).astype(int), minlength=2160)[:2159] >= 12)
        if len(rich) < 5:
            return []
        day, out = opened(name(f)), []
        for b in np.random.default_rng(int(name(f).replace("-", ""))).choice(rich, 5, replace=False):
            x, i = sound(day, 40 * b, 40 * b + 41)
            n, c = cepstra(x, i, t[(t >= 40 * b) & (t < 40 * b + 40)])
            out.append((name(f), 40 * b, n, spacing(c) if n >= CLICKS else np.nan))
        return out

    with ThreadPoolExecutor(6) as pool:
        q = pd.DataFrame([r for day in pool.map(one, files) for r in day], columns=["date", "second", "loud_sounds", "spacing_ms"])
    q.round({"spacing_ms": 3}).to_csv(HERE / "quiet.csv", index=False)
    q = q[q.loud_sounds >= CLICKS]
    print(f"{len(q)} stretches with {CLICKS} loud sounds or more on {q.date.nunique()} days without whales: {q.spacing_ms.notna().sum()} with a spacing, {(q.spacing_ms >= LARGE).sum()} of {LARGE} ms and more")


def best(q):
    """The loudest trains of each day whose large spacing two others of the day share, three a day"""
    q = q.assign(number=q.groupby("date").cumcount())
    s = q[(q.spacing >= LARGE) & (q.loud >= 25)]
    s = s[[((s.spacing[s.date == d] - x).abs() < WIDE / 2).sum() >= TRAINS for d, x in zip(s.date, s.spacing)]]
    return s.sort_values("loud", ascending=False).groupby("date").head(3).sort_values(["date", "begin"])


def around(date, t):
    """Mean energy from 25 ms before to 45 ms after the loudest pulse of the loud clicks of a train, 1 at this pulse"""
    x, i = sound(opened(date), t[0] - 0.4, t[-1] + 0.4)
    e = np.convolve(x**2, np.ones(8) / 8, "same")
    k = np.rint(t * FS).astype(int) - i
    k = k[(k > 1700) & (k < len(x) - 1500)]
    p = np.array([v - 80 + e[v - 80 : v + 480].argmax() for v in k])
    p = p[10 * np.log10(e[p] / np.array([(x[v - 1024 : v - 608] ** 2).mean() for v in p])) > LOUD]
    return np.mean([e[v - 400 : v + 720] / e[v] for v in p], axis=0)


def taken(t):
    """At most 24 trains of a day, evenly over the day"""
    return [t[k] for k in np.linspace(0, len(t) - 1, min(len(t), MOST)).astype(int)]


def pulses(files, out):
    """Is there a third pulse, two spacings after the loudest? A single echo has none"""
    s = best(read(files, out))
    files = {name(f): f for f in files}
    ms = np.arange(-400, 720) / FS * 1000

    with ThreadPoolExecutor(6) as pool:
        y = np.array(list(pool.map(lambda r: around(r.date, taken(trains(files[r.date]))[int(r.number)]), s.itertuples())))
    day, days = np.unique(s.date, return_inverse=True)[1], s.date.nunique()
    own = s.spacing.to_numpy()
    middle = np.array([np.median(own[day == d]) for d in range(days)])

    def over(spacings, m):
        """Energy at m spacings over the energy beside it, mean of the days"""
        r = []
        for e, v in zip(y, spacings):
            far = np.abs(ms - m * v)
            r.append(np.log(e[far <= 0.3].mean() / e[(far > 0.7) & (far < 1.6)].mean()))
        return np.exp((np.bincount(day, r) / np.bincount(day)).mean())

    r = np.random.default_rng(1230)
    print(f"{len(s)} trains on {days} days. Energy at a pulse over the energy beside it")
    for m in (1, 2, 3):
        chance = [over(own - middle[day] + middle[r.permutation(days)][day], m) for _ in range(1000)]
        print(f"   {m} spacings after the loudest: {over(own, m):.2f}. With the spacing of another day {np.mean(chance):.2f}, as high or higher in {sum(np.array(chance) >= over(own, m))} of 1,000 drawings")


def trace(files, out, at):
    """Height of the curve at a spacing over the height beside it: in trains of whales that have this spacing, and in those of other large whales. Mean of the days"""
    q = read(files, out)
    q["number"] = q.groupby("date").cumcount()
    on, beside = np.abs(LAG - at) < 0.06, (np.abs(LAG - at) > 0.15) & (np.abs(LAG - at) < 0.27)
    for title, k in (("trains with this spacing", (q.spacing - at).abs() < 0.06), ("trains with another large one", (q.spacing >= LARGE) & ((q.spacing - at).abs() > 0.3))):
        h = []
        for d, x in q[k].groupby("date"):
            with np.load(out / f"{d}.npz") as z_:
                c = z_["cep"][x.number.to_numpy()]
            y = np.array([(flat(a) + flat(b)) / 2 for a, b in c])
            h.append((y[:, on].mean(axis=1) - y[:, beside].mean(axis=1)).mean())
        print(f"{at} ms, {title}: {k.sum()} on {len(h)} days, height {np.mean(h):+.3f}, uncertain by {np.std(h, ddof=1) / np.sqrt(len(h)):.3f}")


def whales():
    """One row for each length in a visit: days of a visit within 0.15 ms are taken as one. From whales.csv and trains.csv"""
    days = pd.Series(sorted(pd.read_csv(HERE / "trains.csv").date.unique()))
    n = (pd.to_datetime(days) - pd.Timestamp("2015-01-01")).dt.days
    visit = dict(zip(days, np.cumsum(np.r_[True, np.diff(n) > 2])))
    d = pd.read_csv(HERE / "whales.csv")
    d = d[d.spacing_ms >= LARGE].sort_values("spacing_ms")
    rows = []
    for v, x in d.groupby(d.date.map(visit)):
        for k in np.split(np.arange(len(x)), np.flatnonzero(np.diff(x.spacing_ms) > WIDE / 2) + 1):
            rows.append((v, x.date.iloc[k].min(), x.spacing_ms.iloc[k].mean()))
    return pd.DataFrame(rows, columns=["visit", "first", "spacing"])


def hours(times=1000):
    """Do trains of one day still agree when hours lie between them? A pulse that depends on where the whale points would not"""
    t = pd.read_csv(HERE / "trains.csv")
    r = np.random.default_rng(1230)
    for part, q in t[t.spacing_ms >= LARGE].groupby("part"):
        s, day, begin = q.spacing_ms.to_numpy(), q.date.to_numpy(), q.begin_s.to_numpy()
        winter = q.date.str[5:7].astype(int).isin(z.WINTER).to_numpy()
        i, j = np.triu_indices(len(q), 1)
        i, j = i[day[i] == day[j]], j[day[i] == day[j]]
        apart, drawn = np.abs(begin[i] - begin[j]) / 60, []
        for _ in range(times):
            x = s.copy()
            for k in (winter, ~winter):
                x[k] = r.permutation(s[k])
            drawn.append(np.abs(x[i] - x[j]) < WIDE / 2)
        drawn = np.array(drawn)
        print(f"{part}: two trains of one day with {LARGE} ms or more, how often within {WIDE / 2} ms? By chance: the times of a season change places, {times:,} drawings, at most: in 97.5% of them")
        for a, b in ((0, 5), (5, 20), (20, 60), (60, 180), (180, 360), (360, 1440)):
            k = (apart >= a) & (apart < b)
            c = 100 * drawn[:, k].mean(axis=1)
            days, d = np.unique(day[i[k]], return_inverse=True)
            same, n = np.abs(s[i] - s[j]) < WIDE / 2, np.bincount(d)
            e = [100 * (np.bincount(d, x) / n).mean() for x in drawn[:, k]]  # every day counts once
            print(
                f"   {a:4d} to {b:4d} minutes apart: {k.sum():4d} pairs on {len(days):2d} days, {100 * same[k].mean():.0f}% alike, by chance {c.mean():.0f}%, at most {np.quantile(c, 0.975):.0f}%. Each day once: {100 * (np.bincount(d, same[k]) / n).mean():.0f}%, by chance {np.mean(e):.0f}%, at most {np.quantile(e, 0.975):.0f}%"
            )


def again(times=10000):
    """Do whales of the same length come closer together in time than others? The lengths change places between the whales of the second hydrophone, 13 June 2017 to 2022: among all of them, and only within a year and season"""
    w = whales()
    print(f"{len(w)} lengths in {w.visit.nunique()} visits, one for each group of alike times in a visit")
    w = w[w["first"] > "2017-06-12"].reset_index(drop=True)
    y, v, day = w.spacing.to_numpy(), w.visit.to_numpy(), (pd.to_datetime(w["first"]) - pd.Timestamp("2015-01-01")).dt.days.to_numpy()
    i, j = np.triu_indices(len(y), 1)
    i, j = i[v[i] != v[j]], j[v[i] != v[j]]
    apart, r = np.abs(day[i] - day[j]), np.random.default_rng(1230)
    same = w["first"].str[:4] + w["first"].str[5:7].astype(int).isin(z.WINTER).astype(str)
    parts = [g.index.to_numpy() for _, g in w.groupby(same)]
    near = np.abs(y[i] - y[j]) < 0.05
    print(f"second hydrophone: {len(y)} lengths in {len(np.unique(v))} visits, {near.sum()} pairs from two visits within 0.05 ms, on average {apart[near].mean():.0f} days apart")

    def drawn(groups):
        out = []
        for _ in range(times):
            x = y.copy()
            for g in groups:
                x[g] = r.permutation(y[g])
            out.append(apart[np.abs(x[i] - x[j]) < 0.05].mean())
        return np.array(out)

    for title, groups in (("among all", [np.arange(len(y))]), ("within a year and season", parts)):
        c = drawn(groups)
        print(f"   lengths change places {title}: {c.mean():.0f} days, as close or closer in {100 * (c <= apart[near].mean()).mean():.1f}% of the drawings")


def write(folder, parts):
    """Every train and every day with a measured whale, for others to use"""
    q = pd.concat([read(listed(folder, first, last), pathlib.Path(out)).assign(part=f"{first[:4]} to {last[:4]}") for out, first, last in parts])
    t = q[["date", "begin", "end", "pace", "loud", "spacing", "part"]].set_axis(["date", "begin_s", "end_s", "pace_s", "loud_clicks", "spacing_ms", "part"], axis=1)
    t.astype({"loud_clicks": int}).round({"begin_s": 2, "end_s": 2, "pace_s": 5, "spacing_ms": 6}).to_csv(HERE / "trains.csv", index=False)
    d = pd.concat([measured(x).assign(part=k) for k, x in q.groupby("part")]).reset_index()
    rest = [whale(x[(x - at).abs() > WIDE]) for x, at in ((q.spacing[q.date == a], b) for a, b in zip(d.date, d.spacing))]  # another time that three other trains share
    d["also_ms"], d["also_trains"] = [a for a, _ in rest], [n for _, n in rest]
    d = d.assign(season=np.where(d.winter, "November to April", "May to October"), length_2011_m=5.736 + 1.258 * d.spacing, length_2021_m=8.593 + 0.9016 * d.spacing).rename(columns={"spacing": "spacing_ms"})
    d.loc[d.spacing_ms < LARGE, ["length_2011_m", "length_2021_m"]] = np.nan  # the short ones may be no whales
    d[["date", "season", "spacing_ms", "trains", "length_2011_m", "length_2021_m", "also_ms", "also_trains", "part"]].round({"spacing_ms": 2, "also_ms": 2, "length_2011_m": 1, "length_2021_m": 1}).to_csv(HERE / "whales.csv", index=False)
    print(len(t), "trains,", len(d), "days with a measured spacing,", int((d.spacing_ms >= LARGE).sum()), f"of them {LARGE} ms or more, in the months", sorted(set(d.date[d.spacing_ms >= LARGE].str[5:7])))
    print("a second time on", int((d.also_trains > 0).sum()), "days, on", int(((d.also_ms >= LARGE) & (d.spacing_ms < LARGE)).sum()), "of them only the second is large, on", int(((d.also_ms >= LARGE) & (d.spacing_ms >= LARGE)).sum()), "both are")


if __name__ == "__main__":
    if sys.argv[1] == "again":
        sys.exit(again())
    if sys.argv[1] == "hours":
        sys.exit(hours())
    if sys.argv[1] == "recount":
        sys.exit(recount())
    if sys.argv[1] == "write":
        a = sys.argv[3:]
        sys.exit(write(pathlib.Path(sys.argv[2]), [a[i : i + 3] for i in range(0, len(a), 3)]))
    step, first, second = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    files = listed(first, sys.argv[4], sys.argv[5])
    if step == "pull":
        second.mkdir(exist_ok=True)
        with Pool(int(sys.argv[6]) if len(sys.argv) > 6 else 2) as pool:
            n = sum(pool.imap_unordered(pull, [(f, second) for f in files], chunksize=5))
        print(len(files), "days,", n, "new trains")
    elif step == "tell":
        tell(read(files, second))
    elif step == "quiet":
        quiet(files, second)
    elif step == "pulses":
        pulses(files, second)
    elif step == "trace":
        trace(files, second, float(sys.argv[6]))

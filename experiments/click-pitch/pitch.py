"""When a sperm whale goes deeper, does the low part of its click go up in pitch? Whales followed for some minutes by four hydrophones on the sea floor (ADEON and AEON). See plan.md

python3 pitch.py list OUT                       OUT/recordings.csv, the names, sizes and MD5 of the recordings of the plan, from the open tables of ../whale-minutes. Opens no sound
python3 pitch.py read WORK K N [LIST] [thin]    every N-th recording of the list: streams it, checks its MD5, WORK/LANDER-RECORDING.json. Prints no answer. Can be started again
                                                LIST is recordings.csv, or seen-recordings.csv for those with which the plan was made. thin: brought down to 8 kHz before, as a rehearsal
python3 pitch.py table WORK OUT [LIST]          OUT/half-minutes.csv.gz, OUT/spectra.csv.gz, OUT/read.csv, a row for each recording, and OUT/sha256.csv, a row for each file. Prints no answer
python3 pitch.py check WORK                     are the recordings read into WORK those of the tables in this folder?
python3 pitch.py seen                           the count on the recordings with which the plan was made
python3 pitch.py tell OUT                       the count of plan.md, once, from the tables in OUT. OUT/told.txt, which must not exist, and OUT/tracks.csv
python3 pitch.py again                          the same count from the tables in this folder
"""

import base64
import contextlib
import csv
import hashlib
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
MINUTES = HERE.parent / "whale-minutes"
sys.path[:0] = [str(MINUTES), str(HERE.parent / "adeon")]

import lander
import listen
import neighbours
import numpy as np
import pandas as pd
from scipy import interpolate, signal

SEEN = ("BLE2018-384", "BLE2019-705")
NEW = ("BLE2017-501", "BLE2018-508", "SAV2017-510", "SAV2018-505", "SAV2018-509", "SAV2019-679", "WIL2017-511", "WIL2018-379", "WIL2018-504", "WIL2019-532", "WIL2020-371")
FS, N = 16000, 1024  # samples a second after a recording of 8 kHz is brought up, and of one spectrum
WINDOW, WHOLE = (0.002, 0.010, 0.002, 0.004), (0.009, 0.015, 0.001, 0.001)  # s before and after the time that the detector gives a click, and how long the window opens and closes. The first
# is that of Zimmer and others 2005, the second holds the whole click wherever in it the detector has set the time
WIDE = 30  # s
STRAIGHT, ECHOES = 8, 5  # clicks with nothing else beside them, and echoes with nothing else beside them, that a half minute needs
LOW, PART, LOUD, HUM = (300, 3000), (420, 3000), (1000, 1900), (420, 700)  # Hz
TENTH = 0.1  # of the power of the low part lies under its lower edge
LATE = 0.05  # s from a click to its echo from the surface, at least
SAME, NEAR, COPY = 50, 5000, 0.25  # m between the two readings of the depth, m to the whale, share of clicks that follow another track at one steady delay
TABLE = 12  # dB over the noise in the open table, by which the recordings are chosen
ENOUGH, SURFACE = 9, 5  # dB over the noise, straight and by way of the surface
LEAST = 4  # half minutes of a track. The first third of them is held against the last
STEP, STILL = 100, 50  # m: deeper or higher by so much, or at the same depth within so much
RISE = 0.05  # octaves by which the pitch has to go up in the middle of the tracks that go deeper by STEP
FEW = 20  # tracks that an answer needs
KNOTS = (5, 100)  # one knot of the smooth functions in so many degrees of the angle, and in so many m of the depth
WEAK, MISSED = 0.02, 0.05  # directions weaker than this share of the strongest are not used, and a track whose change of angle lies outside of the rest by more than this has no answer
ERROR, SCATTER = 1.0, 0.25  # degrees and octaves by which an angle and a pitch of half a minute are put wrong in made-up tables
FLIPS = 20000
API, RAW = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?", "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FREQ = np.fft.rfftfreq(N, 1 / FS)
EDGES = 300 * 2 ** (np.arange(21) / 6)  # Hz, sixths of an octave for spectra.csv.gz
band = lambda b: (FREQ >= b[0]) & (FREQ <= b[1])


def outside(path):
    """A place to write to. Never in the repository"""
    path = pathlib.Path(path).resolve()
    if HERE.parents[1] in (path, *path.parents):
        raise SystemExit(f"{path} lies in the repository, take a place outside of it")
    path.mkdir(parents=True, exist_ok=True)
    return path


# ---------------------------------------------------------------- sound


def named(prefix):
    out, token = [], ""
    while True:
        q = dict(prefix=prefix, maxResults=1000, fields="items(name,size,md5Hash),nextPageToken") | ({"pageToken": token} if token else {})
        with urllib.request.urlopen(API + urllib.parse.urlencode(q), timeout=60) as f:
            d = json.load(f)
        out += d.get("items", [])
        token = d.get("nextPageToken", "")
        if not token:
            return out


def wanted(recorder):
    """Recordings in which the open table has a whale at 12 dB or more with a depth in three minutes, on days that are not marked as those of other animals"""
    m = pd.read_csv(MINUTES / "minutes" / f"{recorder}.csv.gz").dropna(subset=["depth"])
    m = m[(m.range < NEAR) & (m.loud >= TABLE)]
    days = pd.read_csv(MINUTES / "days.csv", dtype=str, keep_default_na=False)
    other = set(days.day[(days.recorder == recorder) & (days.kind == "other")])
    n = m[~m.recording.str[:8].isin(other)].groupby(["recording", "whale"]).size()
    return sorted(n[n >= 3].reset_index().recording.unique())


def choose(out):
    """One file for all four hydrophones, or one for each. Some recordings are there twice, as FLAC and as WAV: then the FLAC. The folders are those of T-2986"""
    rows, folders = [], {r["recorder"]: r["folder"].split("|") for r in csv.DictReader((HERE.parent / "start-stop" / "inputs.csv").open())}
    for r in NEW:
        ask = []
        for folder in folders[r]:
            one = json.load(urllib.request.urlopen(API + urllib.parse.urlencode(dict(prefix=folder + "AMAR", maxResults=1, fields="items(name)")), timeout=60))["items"][0]["name"]
            ask += [(folder, stamp, folder + re.match(r"(AMAR\d+\..*?)\d{8}T\d{6}Z", one[len(folder) :])[1] + stamp) for stamp in wanted(r)]
        with ThreadPoolExecutor(8) as pool:
            found = list(pool.map(lambda a: named(a[2]), ask))
        mine = []
        for (_, stamp, start), items in zip(ask, found):
            kinds = {i["name"].rsplit(".", 1)[1]: i for i in items}
            if not kinds.keys() & {"flac", "wav"}:
                raise SystemExit(f"nothing begins with {start}")
            i = kinds.get("flac") or kinds["wav"]
            mine.append(dict(lander=r, recording=stamp, file=i["name"], size=int(i["size"]), md5=i["md5Hash"]))
        rows += sorted(mine, key=lambda x: (x["recording"], x["file"]))
        print(r, len(wanted(r)), "recordings,", len(mine), "files,", round(sum(x["size"] for x in mine) / 1e9, 1), "GB", flush=True)
    pd.DataFrame(rows).to_csv(outside(out) / "recordings.csv", index=False)


def fetch(name, md5):
    for k in range(6):
        try:
            with urllib.request.urlopen(RAW + urllib.parse.quote(name), timeout=120) as f:
                b = f.read()
            if base64.b64encode(hashlib.md5(b).digest()).decode() == md5:
                return b
        except OSError:
            if k == 5:
                raise
    raise SystemExit(f"{name} is not the file of recordings.csv")


def sound(files):
    """Four hydrophones at 16 kHz, whether they were recorded at 8, and the SHA-256 of each file"""
    import soundfile

    x, sums = [], {}
    for name, md5 in files:
        b = fetch(name, md5)
        sums[name] = hashlib.sha256(b).hexdigest()
        with soundfile.SoundFile(io.BytesIO(b)) as f:
            rate = f.samplerate
            x.append(f.read(-1, dtype="float32", always_2d=True).T)
    n = min(y.shape[1] for y in x)
    x = np.concatenate([y[:, :n] for y in x])
    if len(x) != 4 or rate not in (8000, FS):
        raise ValueError(f"{x.shape} at {rate} Hz")
    return (x, False, sums) if rate == FS else (signal.resample_poly(x, 2, 1, axis=1).astype("f4"), True, sums)


# ---------------------------------------------------------------- one recording


def readings(el, high, lag, H):
    """Where a whale is, read twice: from the height over the horizon of its straight clicks, and of their echoes from the surface, each with the delay between them. Depth and distance in m by
    the first, then by the second. H: depth of the hydrophones. Straight paths, 1,500 m/s"""
    more, a, b = lander.C * lag, np.sin(np.radians(el)), np.sin(np.radians(high))
    path, echo = (4 * H * H - more**2) / (4 * H * a + 2 * more), (4 * H * H - more**2) / (4 * H * b - 2 * more)
    return H - path * a, path * np.sqrt(1 - a * a), echo * b - H, echo * np.sqrt(1 - b * b)


def edge(P):
    """The lower edge of the low part, in Hz: a tenth of the power between 420 and 3,000 Hz lies under it"""
    b, wide = band(PART), FS / N
    c = np.cumsum(P[b]) / P[b].sum()
    k = int(np.argmax(c >= TENTH))
    return float(FREQ[b][k] + wide * (0.5 - (c[k] - TENTH) / (c[k] - (c[k - 1] if k else 0)))) if P[b].sum() > 0 else np.nan


def middle(P):
    """The middle of the power between 300 and 3,000 Hz on a scale of octaves, in Hz"""
    b = band(LOW)
    return float(np.exp((P[b] * np.log(FREQ[b])).sum() / P[b].sum())) if P[b].sum() > 0 else np.nan


def spectrum(y, at, window):
    """Median spectrum of these times, each in its window, smoothed over 40 Hz"""
    before, after, opens, closes = (int(round(v * FS)) for v in window)
    w = np.r_[np.linspace(0, 1, opens), np.ones(before + after - opens - closes), np.linspace(1, 0, closes)]
    i = np.round(at * FS).astype(int) - before
    i = i[(i > 0) & (i + len(w) < len(y))]
    P, k = np.median(np.abs(np.fft.rfft(y[i[:, None] + np.arange(len(w))] * w, N, axis=1)) ** 2, 0), np.arange(-12, 13) * FS / N
    g = np.exp(-0.5 * (k / 40) ** 2)
    return np.convolve(np.pad(P, 12, mode="edge"), g / g.sum(), "valid")


MEASURED = ["loud", "edge", "middle", "edge_upper", "edge_whole", "hum"]


def sounds(x, at):
    """The sounds at these times: loudness over the noise in dB, lower edge and middle in Hz, the edge at the upper hydrophone, which is the first, the edge in the window that holds the whole
    click, and the noise from 420 to 700 Hz against the sound in dB. The noise is what the hydrophones hear 30 ms before each. Where there is noise alone, sound less noise may be below 0, so
    that noise adds nothing on average"""
    S, Q, S2, Q2 = (np.array([spectrum(y, at - ago, window) for y in x]) for window in (WINDOW, WHOLE) for ago in (0, 0.03))
    P, db = S - Q, lambda a, b: float(np.mean(10 * np.log10(a[1:].sum(1) / b[1:].sum(1))))
    lower = lambda f, u: float(np.exp(np.mean([np.log(f(v)) for v in u[1:]])))
    row = dict(zip(MEASURED, (db(S[:, band(LOUD)], Q[:, band(LOUD)]), lower(edge, P), lower(middle, P), edge(P[0]), lower(edge, S2 - Q2), db(Q[:, band(HUM)], S[:, band(PART)]))))
    shown = np.maximum(P, S / 50)[1:]  # a logarithm needs a power above 0
    sixths = [int(round(100 * np.mean(np.log10(shown[:, (FREQ >= a) & (FREQ < b)].mean(1))))) for a, b in zip(EDGES, EDGES[1:])]  # tenths of a dB
    return {k: round(v, 2) for k, v in row.items()}, sixths


def half_minutes(x, low, recorder, stamp):
    """One row for each track and half minute, and how many half minutes of a track there were at the start and after each step"""
    cal = listen.array(recorder, stamp) | (lander.LOW_TRACK if low else {})
    H = cal["depth"]
    d = lander.detect(x, **(lander.LOW_KHZ if low else {"sos": lander.SOS}))[0]
    whales = lander.whales(d, cal, H)[0] or []
    left = dict(tracks=len(whales), with_clicks=0, with_clean_clicks=0, with_clean_echoes=0)
    if not whales:
        return left | dict(rows=[])
    e, U = lander.directions(d, cal, cal.get("snr", 11.8))
    order = np.argsort(e[:, 0])
    t = e[order, 0].astype(float)  # every sound that the four hear, its bearing and its height over the horizon
    az, el = (v[order] for v in lander.azel(U, cal["up"]))
    clean = lambda at: (np.searchsorted(t, at - 0.045) == np.searchsorted(t, at - 0.0015)) & (np.searchsorted(t, at + 0.0015) == np.searchsorted(t, at + 0.015))

    def nearest(at):
        """The sound that the four hear next to this time, and how far away it is"""
        j = np.clip(np.searchsorted(t, at), 1, len(t) - 1)
        j = np.where(np.abs(t[j - 1] - at) < np.abs(t[j] - at), j - 1, j)
        return j, np.abs(t[j] - at)

    def height(at):
        j, far = nearest(at)
        return np.where(far < 0.003, el[j], np.nan)

    out = []
    for number, q in enumerate(whales):
        at, lag, paired = q["t"].astype(float), q["lag"], q["paired"]
        usual = bool(neighbours.sperm(q))
        copy = max([max(neighbours.copy_share(at, o["t"]), neighbours.copy_share(o["t"], at)) for k, o in enumerate(whales) if k != number], default=0.0)
        for a in np.arange(0, x.shape[1] / FS - WIDE + 1, WIDE):
            m = (at >= a) & (at < a + WIDE)
            k = m & paired
            own = at[m][clean(at[m])]
            left["with_clicks"] += int(m.sum() >= STRAIGHT)
            if len(own) < STRAIGHT:
                continue
            left["with_clean_clicks"] += 1
            up = height(at[k] + lag[k])
            if np.isfinite(up).sum() < ECHOES:
                continue
            left["with_clean_echoes"] += 1
            low_way, high_way, delay = float(np.nanmedian(height(at[k]))), float(np.nanmedian(up)), float(np.median(lag[k]))
            gaps, turn = np.diff(at[m]), np.radians(az[nearest(own)[0]])
            z1, far, z2, _ = readings(low_way, high_way, delay, H)
            row = dict(
                whale=number,
                second=int(a),
                usual=int(usual),
                copy=round(float(copy), 2),
                clicks=len(own),
                interval=round(float(np.median(gaps[gaps < 3])), 3),
                bearing=round(float(np.degrees(np.arctan2(np.median(np.sin(turn)), np.median(np.cos(turn))))), 1),
                height=round(low_way, 2),
                height_echo=round(high_way, 2),
                delay_ms=round(1e3 * delay, 1),
                depth=round(z1, 1),
                depth_echo=round(z2, 1),
                distance=round(far),
            )
            said, sixths = sounds(x, own)
            row |= said | dict(sixths=sixths)
            j, off = nearest(at[k] + lag[k])
            both = (off < 0.003) & (lag[k] > LATE) & clean(at[k]) & clean(t[j])
            if both.sum() >= ECHOES:  # the same clicks both ways
                for name, when in (("pair_", at[k][both]), ("echo_", t[j][both])):
                    said, sixths = sounds(x, when)
                    row |= {name + c: v for c, v in said.items()} | {name + "sixths": sixths}
                row["pairs"] = int(both.sum())
            out.append(row)
    return left | dict(rows=out)


def read(work, k, n, listed="recordings.csv", thin=""):
    work = outside(work)
    q = pd.read_csv(HERE / listed, dtype=str)
    todo = [(key, g) for key, g in q.groupby(["lander", "recording"], sort=False)]
    todo = [todo[i] for i in np.random.default_rng(0).permutation(len(todo))][int(k) :: int(n)]
    for i, ((recorder, stamp), g) in enumerate(todo, 1):
        path = work / f"{recorder}-{stamp}.json"
        if not path.exists():
            x, low, sums = sound(list(zip(g.file, g.md5)))
            if thin:
                x, low = signal.resample_poly(signal.resample_poly(x, 1, 2, axis=1), 2, 1, axis=1).astype("f4"), True
            part = path.with_suffix(".part")
            part.write_text(json.dumps(half_minutes(x, low, recorder, stamp) | dict(sha256=sums)))
            part.rename(path)
        if i % 20 == 0 or i == len(todo):
            print(i, "of", len(todo), flush=True)


KEY = ["lander", "recording", "whale", "second"]
COLUMNS = [*KEY, *"usual copy clicks pairs interval bearing height height_echo delay_ms depth depth_echo distance".split(), *(way + c for way in ("", "pair_", "echo_") for c in MEASURED)]


def table(work, out, listed="recordings.csv"):
    names = pd.read_csv(HERE / listed, dtype=str)[["lander", "recording"]].drop_duplicates()
    said = [json.loads((pathlib.Path(work) / f"{r.lander}-{r.recording}.json").read_text()) for r in names.itertuples()]
    q, gz = pd.DataFrame([dict(lander=n.lander, recording=n.recording) | x for n, r in zip(names.itertuples(), said) for x in r["rows"]]), dict(index=False, compression=dict(method="gzip", mtime=0))
    q.reindex(columns=COLUMNS).to_csv(outside(out) / "half-minutes.csv.gz", **gz)
    names.assign(**{c: [r[c] for r in said] for c in ("tracks", "with_clicks", "with_clean_clicks", "with_clean_echoes")}).to_csv(outside(out) / "read.csv", index=False)
    parts = [q.dropna(subset=[c])[KEY].assign(way=way, **{f"{f:.0f}": q[c].dropna().str[k] for k, f in enumerate(EDGES[:-1])}) for way, c in (("straight", "sixths"), ("the same clicks", "pair_sixths"), ("their echoes", "echo_sixths")) if c in q]
    pd.concat(parts).astype({f"{f:.0f}": int for f in EDGES[:-1]}).to_csv(outside(out) / "spectra.csv.gz", **gz)
    pd.DataFrame([dict(file=f, sha256=h) for r in said for f, h in r.get("sha256", {}).items()], columns=["file", "sha256"]).to_csv(outside(out) / "sha256.csv", index=False)
    print(len(names), "recordings read,", len(q), "half minutes")


def check(work):
    q, sums = pd.read_csv(HERE / "half-minutes.csv.gz", dtype=dict(recording=str)), pd.read_csv(HERE / "sha256.csv").set_index("file").sha256
    for path in sorted(pathlib.Path(work).glob("*.json")):
        said, recorder, stamp = json.loads(path.read_text()), path.stem[:11], path.stem[12:]
        old = q[(q.lander == recorder) & (q.recording == stamp)].reset_index(drop=True)
        new = pd.DataFrame([dict(lander=recorder, recording=stamp) | r for r in said["rows"]]).reindex(columns=COLUMNS)
        same = len(old) == len(new) and np.allclose(old[COLUMNS[2:]].to_numpy(float), new[COLUMNS[2:]].to_numpy(float), atol=0.02, rtol=1e-4, equal_nan=True)
        print(recorder, stamp, len(new), "half minutes,", "the same as here," if same else "NOT the same as here,", "files the same" if all(sums[f] == h for f, h in said["sha256"].items()) else "files NOT the same")


# ---------------------------------------------------------------- the count

TRACK, WAYS = KEY[:3], {"straight": "", "by way of the surface": "echo_"}
CHANGES = dict(deeper="z", raw="tone", louder="loud", higher="up", farther="far", slower="pace", noisier="hum")  # what is held against itself, last third less first
VISIT = ("20180907", "20180912")  # six days in a row that hold six in ten of the tracks of the open table


def visits(days):
    """Days in a row are one visit. The number of the visit for each of these days"""
    d = pd.to_datetime(pd.Series(days), format="%Y%m%d")
    each = d.drop_duplicates().sort_values()
    return d.map(dict(zip(each, (each.diff().dt.days > 1).cumsum()))).to_numpy()


def placed(q):
    """The half minutes of whales with a place, and one place for each. The delay of an echo is good to a fraction of a millisecond, an angle only to about a degree. So the distance of a track is
    one smooth curve through both readings of all its half minutes, 1 / distance as a square function of the time. Depth and both angles come from this curve and from the delay"""
    H, more = q.lander.map(lambda r: listen.ARRAYS[r]["depth"]).to_numpy(float), lander.C * q.delay_ms.to_numpy() / 1000
    with np.errstate(divide="ignore"):
        _, one, _, two = readings(q.height.to_numpy(), q.height_echo.to_numpy(), more / lander.C, H)
    q = q.assign(H=H, more=more, one=one, two=two)
    q = q[(q.usual == 1) & (q["copy"] < COPY) & ((q.depth - q.depth_echo).abs() < SAME) & (q.distance < NEAR) & (q.more < 2 * q.H) & (q.one > 0) & (q.two > 0)]
    q = q[q.groupby(TRACK).second.transform("size") >= LEAST].sort_values(KEY, ignore_index=True)
    H, more, one, two, t = q.H.to_numpy(), q.more.to_numpy(), q.one.to_numpy(), q.two.to_numpy(), q.second.to_numpy() / 300 - 1
    far = np.empty(len(q))
    for m in q.groupby(TRACK).indices.values():
        far[m] = 1 / np.maximum(np.polyval(np.polyfit(np.r_[t[m], t[m]], np.r_[1 / one[m], 1 / two[m]], 2), t[m]), 0.5 / NEAR)
    z = more / 2 * np.sqrt(1 + far**2 / (H * H - more**2 / 4))
    return q.assign(z=z, far=far, apart=q.depth_echo - q.depth, up=np.degrees(np.arctan2(H - z, far)), echo_up=np.degrees(np.arctan2(H + z, far)), visit=visits(q.recording.str[:8]))


def good(q, column="edge"):
    """The half minutes that count, both ways in one table, of tracks with four of them or more. Pitches in octaves"""
    out, q = [], placed(q)
    for name, way in WAYS.items():
        g = q[(q[way + "loud"] >= (SURFACE if way else ENOUGH)) & q[way + column].notna()]
        g = g[g.groupby(TRACK).second.transform("size") >= LEAST]
        out.append(
            g[[*KEY, "visit", "bearing", "z", "far", "apart"]].assign(
                way=name, clicks=g.pairs if way else g.clicks, up=g[way + "up"], loud=g[way + "loud"], hum=g[way + "hum"], pace=np.log2(g.interval.astype(float)), tone=np.log2(g[way + column].astype(float))
            )
        )
    return pd.concat(out, ignore_index=True)


def thirds(n):
    return np.arange(n // 3), np.arange(n - n // 3, n)


def smooth_in(v, wide):
    """Cubic splines with a knot in every `wide` of v, one column for each"""
    low, high = v.min(), v.max()
    knots = np.linspace(low, high, max(1, int(np.ceil((high - low) / wide))) + 1)
    return interpolate.BSpline.design_matrix(np.clip(v, low, high - 1e-9 * (high - low)), np.r_[[low] * 3, knots, [high] * 3], 3).toarray()


def solved(X):
    """The matrix that finds the best weights of the columns of X, and the directions that X can tell. Directions weaker than a fiftieth of the strongest are left out"""
    u, s, v = np.linalg.svd(X, full_matrices=False)
    k = s > WEAK * s[0]
    return (v[k].T / s[k]) @ u[:, k].T, v[k]


def without_angle(g):
    """What the angle does at which the sound arrives, for each lander and each of the two ways by itself. Inside a track the pitch may hang on the height over the horizon and on the depth, each
    by a smooth function. Both are found together from the changes inside the tracks. If whales are heard from one distance only, depth and angle are one and the same. So a track is told only
    if the recordings can tell the two apart for it. Gives for each block its rows of g, the tracks among them, a function that takes the angle away, what the angle alone would explain, the
    rest, and which tracks are told"""
    for _, h in g.groupby(["way", "lander"], sort=False):
        rows, up, z, y = h.index.to_numpy(), h.up.to_numpy(float), h.z.to_numpy(float), h.tone.to_numpy(float)
        if min(np.ptp(up), np.ptp(z)) == 0:
            continue
        track = h.groupby(TRACK, sort=False).ngroup().to_numpy()
        size = np.bincount(track)
        inside = lambda v: v - (np.stack([np.bincount(track, c) for c in v.T]) / size).T[track]
        angle = smooth_in(up, KNOTS[0])
        n, both = angle.shape[1], inside(np.hstack([angle, smooth_in(z, KNOTS[1])]))
        find, known = solved(both)
        only, _ = solved(both[:, :n])
        y = inside(y[:, None])[:, 0]
        alone = both[:, :n] @ (only @ y)
        parts, told = [np.flatnonzero(track == t) for t in range(len(size))], []
        for m in parts:
            first, last = (m[k] for k in thirds(len(m)))
            change = np.r_[angle[last].mean(0) - angle[first].mean(0), np.zeros(both.shape[1] - n)]
            told.append(np.linalg.norm(change - known.T @ (known @ change)) <= MISSED * np.linalg.norm(change))
        yield rows, parts, lambda v, a=both[:, :n], f=find[:n]: v - a @ (f @ v), alone, y - alone, told


def ranks(v):
    return pd.DataFrame(v).rank().to_numpy() / len(v) - (len(v) + 1) / 2 / len(v)


def together(w, change, hold=("louder",)):
    """Rank correlation of the change in depth with each column of `change`, the changes of `hold` held. A visit weighs as the root of its tracks, so that one with many whales does not decide
    alone. 0 if nothing changes"""
    u = w.groupby("visit").visit.transform("size").to_numpy() ** -0.25  # the root of the weight
    held = np.linalg.qr(np.column_stack([np.ones(len(w))] + [ranks(w[h].to_numpy())[:, 0] for h in hold]) * u[:, None])[0]
    a, b = ((r := ranks(np.asarray(v, float).reshape(len(w), -1)) * u[:, None]) - held @ (held.T @ r) for v in (w.deeper, change))
    size = np.sqrt((a * a).sum(0) * (b * b).sum(0))
    return np.where(size > 1e-9, (a * b).sum(0) / np.maximum(size, 1e-9), 0)


def count(q, column="edge", flips=0):
    """One row for each track and way, and for each way r and p. Also for the two ways taken together, the mean of both r.
    p: visits get the other sign by lot, in what the angle alone does not explain, and the angle is taken away anew each time (after Freedman and Lane). So p knows that the angle's part was
    estimated, and that whales of one visit may be alike"""
    g, rows, changes = good(q, column), [], []
    each, visit = np.unique(g.visit, return_inverse=True)
    signs = np.column_stack([np.ones(len(each)), np.random.default_rng(20261230).choice([-1.0, 1.0], (len(each), flips))])
    columns = [*CHANGES.values(), "bearing", "apart"]
    v = g[columns].to_numpy(float)
    for at, parts, freed, alone, rest, told in without_angle(g):
        turned = [freed(alone[:, None] + rest[:, None] * signs[visit[at], k : k + 2000]) for k in range(0, flips + 1, 2000)]
        for m, sure in zip(parts, told):
            first, last = (m[k] for k in thirds(len(m)))
            changes.append(np.concatenate([np.median(t[last], 0) - np.median(t[first], 0) for t in turned]))
            a, b = (dict(zip(columns, np.median(v[at[k]], 0))) for k in (first, last))
            h = g.iloc[at[m]]
            about = {c: h[c].iloc[0] for c in ("way", *TRACK, "visit")} | dict(
                half_minutes=len(m), first=int(h.second.iloc[0]), last=int(h.second.iloc[-1]), bearing=a["bearing"], depth=a["z"], distance=a["far"], angle=a["up"], readings_apart=float(h.apart.median()), clicks=int(h.clicks.sum()), told=int(sure)
            )
            rows.append(about | {n: b[c] - a[c] for n, c in CHANGES.items()} | dict(freed=changes[-1][0], doublings=np.log2((b["z"] + 10) / (a["z"] + 10))))
    w = pd.DataFrame(rows, columns=["way", *TRACK, *"visit half_minutes first last bearing depth distance angle readings_apart clicks told".split(), *CHANGES, "freed", "doublings"])
    said, share = {}, lambda r: float((1 + (np.abs(r[1:]) >= abs(r[0]) - 1e-12).sum()) / (flips + 1))
    for way in WAYS:
        k = ((w.way == way) & (w.told == 1)).to_numpy()
        if k.sum() >= FEW:
            said[way] = together(w[k], np.array([c for c, x in zip(changes, k) if x]))
    if len(said) == len(WAYS):
        said["both"] = np.mean([said[way] for way in WAYS], 0)
    return w, {n: (float(r[0]), share(r)) for n, r in said.items()}


def rule(q, flips=FLIPS):
    """The rule of plan.md without its last part: does it hold, and which of its parts? Made-up tables have no pitch in the longer window, then its part is left out"""
    w, said = count(q, flips=flips)
    _, rest = count(q[~q.recording.str[:8].between(*VISIT)])
    if len(said) < 3 or len(rest) < 3:
        return False, ["too few tracks"], w, said
    r = said["both"][0]
    parts = [r > 0 and said["both"][1] < 0.05]
    for way in WAYS:
        deep = w.freed[(w.way == way) & (w.told == 1) & (w.deeper >= STEP)]
        parts += [said[way][0] > 0, len(deep) > 0 and deep.median() > RISE, rest[way][0] > 0]
    if "edge_whole" in q:
        parts.append(r > 0 and count(q, "edge_whole")[1].get("both", (0, 1))[0] >= r / 3)
    return all(parts), [bool(x) for x in parts], w, said


def bounce(up, m):
    """What a sound straight back from the sea floor could do to a hydrophone m above it, as a shift in octaves. The size is one that the two heights of the hydrophones make likely, and no upper
    bound (beside.py)"""
    return 0.1 * np.cos(2 * np.pi * 2 * m * np.sin(np.radians(up)) * 1000 / lander.C)


def dip(up, at):
    return -0.5 * np.exp(-(((up - at) / 6) ** 2))


ANGLES = {"up with it": lambda up: 0.03 * up, "down with it": lambda up: -0.03 * up} | {f"a dip at {a} degrees": lambda up, a=a: dip(up, a) for a in (10, 20, 30, 40)} | {f"a bounce from {m} m under it": lambda up, m=m: bounce(up, m) for m in (0.75, 1.25, 2)}


def blurred(t, rng):
    """The same whales with an error of a degree in each angle, from which the places are read anew"""
    el, high = (t[c].to_numpy() + rng.normal(0, ERROR, len(t)) for c in ("up", "echo_up"))
    z1, far, z2, _ = readings(el, high, t.delay_ms.to_numpy() / 1000, t.lander.map(lambda r: listen.ARRAYS[r]["depth"]).to_numpy(float))
    return t.drop(columns=["edge_whole", "echo_edge_whole"], errors="ignore").assign(height=el, height_echo=high, depth=z1, depth_echo=z2, distance=far)


def angle_alone(q, draws=20, flips=1000):
    """The last part of the rule. In these very places, would the first three hold if the pitch hung on the angle alone? The pitches are made up. The true ones are not used. Only drawings with
    enough tracks count. If five times as many do not give enough of them, nothing is tested and the part does not hold"""
    t, rng, holds, enough = placed(q), np.random.default_rng(20261231), [], True
    for name, f in ANGLES.items():
        said, tried = [], 0
        while len(said) < draws and tried < 5 * draws:
            yes, parts, _, r = rule(blurred(t, rng).assign(**{way + "edge": 800 * 2 ** (f(t[way + "up"]) + rng.normal(0, SCATTER, len(t))) for way in WAYS.values()}), flips)
            tried += 1
            if len(parts) > 1:
                said.append([yes] + [r[way][0] for way in WAYS])
        n, a, b = (sum(v[0] for v in said), *np.median(np.array(said, float)[:, 1:], 0)) if said else (0, 0, 0)
        holds.append(n)
        enough &= len(said) == draws
        print(f"  the pitch hangs on the angle alone, {name}: the rule holds in {n} of {len(said)} drawings with enough tracks, of {tried} made, r = {a:+.2f} straight and {b:+.2f} by way of the surface", flush=True)
    return enough and max(holds) <= 0.15 * draws and sum(holds) <= 0.05 * draws * len(ANGLES)


def groups(w):
    return {"deeper by 100 m or more": w[w.deeper >= STEP], "the same within 50 m": w[w.deeper.abs() < STILL], "higher by 100 m or more": w[w.deeper <= -STEP]}


def say(title, w, said):
    """Prints the answers and what stands beside them"""
    print(title)
    if "both" in said:
        print(f"  both ways together: r = {said['both'][0]:+.2f}, p = {said['both'][1]:.5f}")
    for way in WAYS:
        every = w[w.way == way]
        v = every[every.told == 1]
        if way not in said:
            print(f"  {way}: {len(v)} tracks, too few")
            continue
        r = {n: together(v, v[c], hold)[0] for n, c, hold in (("raw", "raw", ("louder",)), ("pace", "freed", ("louder", "slower")), ("hum", "freed", ("louder", "noisier")), ("far", "freed", ("louder", "farther")))}
        print(
            f"  {way}: {len(v)} tracks in {v.visit.nunique()} visits ({len(every) - len(v)} more cannot be told from the angle), r = {said[way][0]:+.2f}, p = {said[way][1]:.5f} | the angle left in {r['raw']:+.2f} | held too: the pace {r['pace']:+.2f}, the noise under 700 Hz {r['hum']:+.2f}, the distance {r['far']:+.2f}"
        )
        for g, z in groups(v).items():
            if len(z):
                print(
                    f"    {g}: {len(z)} tracks in {z.visit.nunique()} visits, pitch up in {(z.freed > 0).sum()}, middle {z.freed.median():+.2f} octaves (the angle left in {(z.raw > 0).sum()}, {z.raw.median():+.2f}), height over the horizon {z.higher.median():+.1f} degrees, loudness {z.louder.median():+.1f} dB, the noise under 700 Hz {z.noisier.median():+.1f} dB, distance {z.farther.median():+.0f} m, clicks {100 * (2 ** z.slower.median() - 1):+.0f}% apart"
                )


def seen():
    for name, title in (("seen-half-minutes.csv.gz", "The recordings with which the plan was made"), ("seen-half-minutes-8khz.csv.gz", "The same, brought down to 8,000 samples a second before")):
        q = pd.read_csv(HERE / name, dtype=dict(recording=str))
        say(title, *count(q, flips=FLIPS))
        for r, g in q.groupby("lander"):
            say(r, *count(g, flips=FLIPS))


def whole(folder):
    """The tables of the plan: every column there, every recording read, no half minute twice"""
    q, done, want = (pd.read_csv(p, dtype=dict(recording=str)) for p in (folder / "half-minutes.csv.gz", folder / "read.csv", HERE / "recordings.csv"))
    if list(q.columns) != COLUMNS or q[[*KEY, *"usual copy clicks height height_echo delay_ms depth depth_echo distance".split()]].isna().any().any():
        raise SystemExit("half-minutes.csv.gz lacks columns or numbers")
    pairs = lambda t: sorted(set(zip(t.lander, t.recording)))
    if pairs(done) != pairs(want) or len(done) != len(pairs(want)) or not set(pairs(q)) <= set(pairs(done)):
        raise SystemExit("read.csv does not have each recording of recordings.csv once")
    n = q.groupby(["lander", "recording"]).size().reindex(pd.MultiIndex.from_frame(done[["lander", "recording"]]), fill_value=0)
    if q.duplicated(["lander", "recording", "whale", "second"]).any() or (n.to_numpy() != done.with_clean_echoes.to_numpy()).any():
        raise SystemExit("half minutes are missing or there twice")
    return q


def answer(q):
    blake = q[q.lander.isin(NEW[:2])]
    holds, parts, w, said = rule(blake)
    say("Blake Escarpment, 2017 to 2018", w, said)
    say("The same without 7 to 12 September 2018", *count(blake[~blake.recording.str[:8].between(*VISIT)], flips=FLIPS))
    parts.append(angle_alone(blake))
    print("BY THE PLAN:", "open" if not holds else "the pitch goes up with the depth" if parts[-1] else "the pitch goes up when whales go deeper, but the angle alone could do it", parts)
    rest = []
    for title, names in (("Savannah Deep", NEW[2:6]), ("Wilmington", NEW[6:]), *((r, (r,)) for r in NEW[:2])):
        v, z = count(q[q.lander.isin(names)], flips=FLIPS)
        say(title, v, z)
        rest += [v] if len(names) > 1 else []
    return pd.concat([w, *rest])


def tell(out):
    folder = outside(out)
    if (folder / "told.txt").exists():
        raise SystemExit("told.txt is there already. It is counted once")
    q = whole(folder)
    with (folder / "told.txt").open("w") as f, contextlib.redirect_stdout(f):
        w = answer(q)
    w.round(3).to_csv(folder / "tracks.csv", index=False)
    print((folder / "told.txt").read_text())


if __name__ == "__main__":
    {"list": choose, "read": read, "table": table, "check": check, "seen": seen, "tell": tell, "again": lambda: answer(whole(HERE))}[sys.argv[1]](*sys.argv[2:])

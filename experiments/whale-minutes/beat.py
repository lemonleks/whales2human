"""Which whales of the tables are the propeller of a ship? The clicks of a whale come every half second or so, and each interval differs a little from the one before. The noise of a propeller swells and
fades 4 to 42 times a second. The finder takes some of these peaks for clicks, two in a second or so, and their times favour one fast beat. Page: tools/whale-minutes.md#some-are-the-propeller-of-a-ship

  python3 beat.py tell           the numbers of the page, from beats.csv.gz, in seconds
  python3 beat.py sound [N]      a check on the sound itself: does it beat between the clicks, too? For the first N whales of each side in beats-sample.csv, 110 MB for each N, or for all 44, 1.2 GB.
                                 Each file is held against its SHA-256 before it is read, and none is kept. Stops if a number is not the one of beats-sample.csv
  python3 beat.py echoes         the condition of T-4607 (@Tenischev) that hangs on such recordings: whale-minutes found at equal reliability by the old and the new echo tool, with them and without, in seconds
  python3 beat.py sounder CLICKS    which hours were chosen by the pings of an echosounder and not by whales: the hours at the three recorders where @Tenischev heard it, with its pings and without
  python3 beat.py read CLICKS    how beats.csv.gz was made: the best beat of each whale, from the clicks of the release `whale-minutes` in the folder CLICKS (870 MB, 6 minutes)
  python3 beat.py draw CLICKS FILES.json    how the sample was drawn. FILES.json is the list that listen.py makes

Python with numpy, pandas, scipy, soundfile. With pyarrow for `read` and `draw`."""

import csv
import gzip
import hashlib
import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
KEY, NAMES = ["recorder", "recording", "whale"], dict(recorder=str, recording=str)
HERTZ = np.arange(4, 42.001, 0.02)
PIECE, LEAST = 20.0, 6  # seconds, and clicks that a piece needs
SHIFT, TIMES = 0.125, 5  # by up to so many seconds each click is moved to see what chance gives, and how often
UNEVEN, STRONG = 8, 6  # the rule: neighbouring intervals differ by 8% or more in the middle, and the best beat has a power of 6.00 or more, with the two decimals of beats.csv.gz
CLEAR = 20  # power from which we say that the sound has the beat


def power(t):
    """For each frequency the power of the click times, the mean of pieces of 20 seconds. Clicks at random give 1"""
    out, n = np.zeros(len(HERTZ)), 0
    for a in np.arange(t[0], t[-1], PIECE):
        s = t[(t >= a) & (t < a + PIECE)] - a
        if len(s) >= LEAST:
            out += np.abs(np.exp(-2j * np.pi * np.outer(HERTZ, s)).sum(1)) ** 2 / len(s)
            n += 1
    return out / max(n, 1)


def one(job):
    recorder, recording, whale, t = job
    p, rng = power(t), np.random.default_rng([int(recording[:8]), int(recording[9:15]), whale])
    chance = max(power(np.sort(t + rng.uniform(-SHIFT, SHIFT, len(t)))).max() for _ in range(TIMES))
    return [recorder, recording, whale, len(t), f"{HERTZ[p.argmax()]:.2f}", f"{p.max():.2f}", f"{chance:.2f}"]


def clicks(file, **options):
    """The clicks of the whales of one recorder, from a file of the release"""
    import pyarrow.parquet as pq

    d = pq.read_table(file, columns=["recording", "second", "whale"], **options).to_pandas()
    return d.assign(recording=d.recording.astype(str))


def sounder(folder):
    """An hour was chosen if the first 45 s of its first recording had 15 clicks or more, with a middle of under 4.4 kHz. The sounder pings every 3 s: ten loud clicks or more at one time of these 3 s"""
    import pyarrow.parquet as pq

    for name in ("HAT2019-378", "HAT2018-501", "JAX2018-511"):
        d = pq.read_table(pathlib.Path(folder) / f"{name}.parquet", columns=["recording", "second", "loud", "khz"]).to_pandas()
        d["recording"] = d.recording.astype(str)
        whales = pd.read_csv(HERE / "whales" / f"{name}.csv.gz", dtype=NAMES)
        chosen, clean, heard, lost = 0, 0, 0, 0
        for recording, g in d[d.recording.str[11:13].astype(int) < 20].groupby("recording"):
            t = g.second.to_numpy(float) % 3
            loud = np.sort(t[g.loud > 25])
            ping = (g.loud > 25).to_numpy() & (np.searchsorted(loud, t + 0.004, "right") - np.searchsorted(loud, t - 0.004) >= 10)
            passes = lambda k: k.sum() >= 15 and np.median(g.khz[k]) < 4.4
            first = g.second.to_numpy() < 45
            whale = whales.recording.str.startswith(recording[:11]).any()
            chosen, clean = chosen + passes(first), clean + passes(first & ~ping)
            heard, lost = heard + whale, lost + (whale and not passes(first & ~ping))
        print(f"{name}: {chosen:,} hours chosen by this rule, {clean:,} without the pings. {heard} have a whale in the tables, {lost} of them only thanks to the pings")


def read(folder):
    sums = {line.split()[1]: line.split()[0] for line in (pathlib.Path(folder) / "SHA256SUMS").read_text().splitlines()}
    jobs = []
    for path in sorted((HERE / "whales").glob("*.csv.gz")):
        name = path.name[:-7]
        file = pathlib.Path(folder) / f"{name}.parquet"
        if hashlib.sha256(file.read_bytes()).hexdigest() != sums[file.name]:
            raise SystemExit(f"{file} is not the file of the release")
        jobs += [(name, k[0], int(k[1]), np.sort(g.second.to_numpy(float))) for k, g in clicks(file, filters=[("whale", ">=", 0)]).groupby(["recording", "whale"])]
    with ProcessPoolExecutor(6) as pool, io.TextIOWrapper(gzip.GzipFile(HERE / "beats.csv.gz", "wb", mtime=0), newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder recording whale clicks hertz power chance".split())
        w.writerows(pool.map(one, jobs, chunksize=32))


def table():
    """The whales of the tables with the beat of their clicks, and whether the rule takes them for a propeller"""
    w = pd.concat((pd.read_csv(f, dtype=NAMES).assign(recorder=f.name[:-7]) for f in sorted((HERE / "whales").glob("*.csv.gz"))), ignore_index=True)
    w = w.merge(pd.read_csv(HERE / "beats.csv.gz", dtype=NAMES).drop(columns="clicks"), on=KEY, how="outer", validate="one_to_one", indicator=True)
    if not w.pop("_merge").eq("both").all():
        raise SystemExit("beats.csv.gz has not the whales of the tables")
    return w.assign(propeller=w.uneven.ge(UNEVEN) & w.power.ge(STRONG))


def draw(folder, listed):
    """By lot 14 whales that the rule takes, 14 as uneven that it does not take, and 14 with even intervals, all from the recorders of the first. And two that we know it misses"""
    w, rng, out, times = table(), np.random.default_rng(2986), [], []
    files = {(r, stamp.split(".")[-1]): parts for r, stamp, parts in json.loads(pathlib.Path(listed).read_text())["take"]}
    w = w[w.recorder.isin(w[w.propeller].recorder)]
    even = w.uneven.between(0.5, UNEVEN, inclusive="left") & w.steady.ge(60)
    sides = [(side, w[some].iloc[rng.choice(some.sum(), 14, replace=False)]) for side, some in (("propeller", w.propeller), ("uneven", ~w.propeller & w.uneven.ge(UNEVEN)), ("even", even))]
    sides.append(("missed", w[w.recorder.eq("VAC2019-510") & w.recording.isin(["20200308T180101Z", "20200308T182101Z"])]))
    for side, r in ((side, r) for side, some in sides for r in some.itertuples()):
        name = files[r.recorder, r.recording][0][0]
        about = json.load(urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o/{urllib.parse.quote(name, safe='')}", timeout=60))
        url = f"https://storage.googleapis.com/noaa-passive-bioacoustic/{urllib.parse.quote(name)}?generation={about['generation']}"
        t = np.sort(clicks(pathlib.Path(folder) / f"{r.recorder}.parquet", filters=[("recording", "==", r.recording), ("whale", "==", r.whale)]).second.to_numpy(float))
        times += [[r.recorder, r.recording, r.whale, f"{v:.6f}"] for v in t]
        raw = urllib.request.urlopen(url, timeout=300).read()
        out.append([side, r.recorder, r.recording, r.whale, r.first, r.last, f"{r.hertz:.2f}", f"{r.power:.2f}", *between(raw, r.first, r.last, t, r.hertz), url, len(raw), hashlib.sha256(raw).hexdigest()])
        print(*out[-1][:10], flush=True)
    pd.DataFrame(out, columns="side recorder recording whale first last hertz power sound_there sound_best url bytes sha256".split()).to_csv(HERE / "beats-sample.csv", index=False)
    pd.DataFrame(times, columns=[*KEY, "second"]).to_csv(HERE / "beats-sample-clicks.csv.gz", index=False, compression=dict(method="gzip", mtime=0))


def tell():
    w = table()
    print(f"{len(w):,} whales. Of {TIMES * len(w):,} copies with each click moved by up to {1000 * SHIFT:.0f} ms the best beat has a power of {w.chance.max():.2f} at most")
    for title, some in ((f"neighbouring intervals differ by {UNEVEN}% or more in the middle", w.uneven.ge(UNEVEN)), ("they differ by less", ~w.uneven.ge(UNEVEN))):
        n = np.histogram(w[some].power, bins=[0, 3, 4, 5, 6, 10, 20, 100])[0]
        print(f"  {title}: {some.sum():,} whales. Power under 3 {n[0]:,}, 3 to 4 {n[1]}, 4 to 5 {n[2]}, 5 to 6 {n[3]}, 6 to 10 {n[4]}, 10 to 20 {n[5]}, 20 or more {n[6]}")
    q = pd.read_csv(HERE / "beats-sample.csv", dtype=NAMES)
    print("The sound between the clicks has a beat, whales by lot: " + "; ".join(f"{side} {(g.sound_best >= CLEAR).sum()} of {len(g)} (power {g.sound_best.min()} to {g.sound_best.max()})" for side, g in q.groupby("side", sort=False)))

    sys.path.insert(0, str(HERE.parents[1]))
    from tools import whale_minutes as wm

    v, h = wm.whales(), wm.hours()
    before = v.kind.ne("other") & v.fit.ge(70) & ~v.double
    print(f"In tools/whale_minutes.py: {v.propeller.sum()} propellers, {(before & v.propeller).sum()} of {before.sum():,} whales that would be likely else, {v.paced.sum():,} paced. {wm.minutes().propeller.sum()} of their minutes")
    days = v[before].groupby(["recorder", "day"]).propeller.all()
    print(f"  {days.sum()} of {len(days):,} days with a whale that passes the other screens have propellers alone")
    hours = lambda some: len(set(zip(v[some].recorder, v[some].recording.str[:11])) & set(zip(h[h.usable > 0].recorder, h[h.usable > 0].hour)))
    print(f"  {hours(before):,} usable hours have a likely whale with them and {hours(v.likely):,} without")
    of = v[before].groupby("recorder").propeller.agg(["sum", "size"])
    print("  by recorder: " + ", ".join(f"{r} {a} of {b}" for r, a, b in of[of["sum"] > 0].sort_values("sum", ascending=False).itertuples()))
    k = v[before & v.recorder.eq("AE22023-705")]
    print("  AE22023-705 by month: " + ", ".join(f"{m} {g.sum()} of {len(g)}" for m, g in k.propeller.groupby(k.day.str[:6])))


def between(raw, first, last, t, hertz):
    """Does the sound have a beat between the clicks? The loudness every 4 ms, without 12 ms before and 28 ms after each click of the whale. Its power is given at the beat of the clicks, or at
    half or twice of it, and where it is highest. A loudness without any beat has 1 in the mean"""
    import soundfile
    from scipy.signal import butter, sosfiltfilt

    x, rate = soundfile.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    x = sosfiltfilt(butter(4, [2000, 7600] if rate == 16000 else [1000, 3900], "band", fs=rate, output="sos"), x.T, axis=1)
    n = round(0.004 * rate)
    loud = 10 * np.log10((x[:, : x.shape[1] // n * n].reshape(len(x), -1, n) ** 2).mean(2).sum(0) + 1e-20)
    at, free = (np.arange(len(loud)) + 0.5) * 0.004, np.ones(len(loud), bool)
    for c in t:
        free[max(int((c - 0.012) / 0.004), 0) : int((c + 0.028) / 0.004)] = False
    out, pieces = np.zeros(len(HERTZ)), 0
    for a in np.arange(max(first - 30, 0), last + 30 - PIECE + 0.1, PIECE):
        k = free & (at >= a) & (at < a + PIECE)
        if k.sum() >= 1000:
            v = np.clip(loud[k] - np.median(loud[k]), -10, 10)
            v -= v.mean()
            out += np.abs(np.exp(-2j * np.pi * np.outer(HERTZ, at[k] - a)) @ v) ** 2 / (v @ v)
            pieces += 1
    out /= max(pieces, 1)
    near = [out[np.abs(HERTZ - h) < 0.12].max() for h in (hertz / 2, hertz, 2 * hertz) if 4 <= h <= 42]
    return f"{max(near):.0f}", f"{out.max():.0f}"


def sound(count):
    q = pd.read_csv(HERE / "beats-sample.csv", dtype=NAMES | dict(sound_there=str, sound_best=str))
    t = pd.read_csv(HERE / "beats-sample-clicks.csv.gz", dtype=NAMES).groupby(KEY).second
    w = q[KEY].merge(table(), on=KEY, how="left", validate="one_to_one")
    side = np.where(w.propeller, "propeller", np.where(w.uneven.ge(UNEVEN), "uneven", "even"))
    if (q.side.replace("missed", "uneven") != side).any() or any((q[k] != w[k]).any() for k in ("first", "last", "hertz", "power")):
        raise SystemExit("beats-sample.csv is not as the tables and beats.csv.gz have it")
    for side, some in q.groupby("side", sort=False):
        for r in some.head(count).itertuples():
            raw = urllib.request.urlopen(r.url, timeout=300).read()
            if hashlib.sha256(raw).hexdigest() != r.sha256 or len(raw) != r.bytes or f".{r.recording}." not in r.url:
                raise SystemExit(f"{r.url} is not the file of beats-sample.csv")
            here = between(raw, r.first, r.last, t.get_group((r.recorder, r.recording, r.whale)).to_numpy(), r.hertz)
            if here != (r.sound_there, r.sound_best):
                raise SystemExit(f"{r.recorder} {r.recording}: {here} here, {(r.sound_there, r.sound_best)} in beats-sample.csv")
            print(f"{side:10} {r.recorder:12} {r.recording}, SHA-256 right: the clicks beat {r.hertz:.2f} times a second, power {r.power:.2f}. The sound between them has power {here[0]} there, {here[1]} at its best beat")


def echoes():
    """Not a new verdict: these recordings are left out after the fact. The programs and tables are those of T-4607"""
    sys.path[:0] = [str(HERE.parent / d) for d in ("echo-version-4", "mended-finder")]
    del sys.argv[1:]  # whole_scores.py reads it, and prints its two headings
    import count4
    import whole_scores

    w, folder = table(), HERE.parent / "echo-version-4" / "new"
    ships = {f"{r.recorder}_{r.recording}" for r in w[w.propeller].itertuples()}
    one = "VAC2019-510_20200222T230101Z"
    asked = lambda name: [r for r in count4.table(folder, name) if count4.place(r) in count4.VOTE]
    minutes, lines = [r for r in asked("atlantic-minutes.csv.gz") if float(r["ms"]) >= 26], asked("atlantic-lines.csv.gz")
    there = sorted(ships & {r["recording"] for r in lines + minutes})
    print(f"Of its recordings {len(there)} have a propeller: {', '.join(there)}")
    for title, out in (("as published", set()), (f"without these {len(there)}", ships), (f"without {one} alone", {one})):
        whole_scores.equal(title, [r for r in minutes if r["recording"] not in out], [r for r in lines if r["recording"] not in out], True, 10000)
    beat = w[w.recording.eq(one.split("_")[1]) & w.propeller].hertz.item()
    ms = np.array([float(r["ms"]) for r in lines if r["recording"] == one and r["finder"] == "new" and count4.backed(r) == "1"])
    near = lambda h: (np.abs(ms - np.rint(ms * h / 1000) * 1000 / h) < 2).sum()
    print(f"In {one} the propeller beats {beat} times a second. Of the {len(ms)} echo lines of the new tool that count as confirmed {near(beat)} lie within 2 ms of whole beats, {near(beat - 0.5)} and {near(beat + 0.5)} if it beat 0.5 times slower or faster")


if __name__ == "__main__":
    step, rest = sys.argv[1:2], sys.argv[2:]
    if step == ["tell"] and not rest:
        tell()
    elif step == ["sound"] and len(rest) < 2:
        sound(int(rest[0]) if rest else 14)
    elif step == ["echoes"] and not rest:
        echoes()
    elif step == ["sounder"] and len(rest) == 1:
        sounder(*rest)
    elif step == ["read"] and len(rest) == 1:
        read(*rest)
    elif step == ["draw"] and len(rest) == 2:
        draw(*rest)
    else:
        raise SystemExit(__doc__)

"""Rows of clicks at NOAA's Ocean Noise Reference Stations, in the first 800 s of every file of four hours

python3 read.py list STATION                      files/STATION.csv.gz: every file in the open archive, its size, MD5 and version
python3 read.py whales WORK                       WORK/whales.npz: the clicks of eight rows of the pilot, to be laid into other sound
python3 read.py read STATION WORK MONTHS [N]      WORK/STATION/DAY.json for these months (3,4,5) or days (20150115,20150415), N processes. Can be stopped and called again. Prints nothing of what it hears
python3 read.py table STATION WORK MONTHS OUT     OUT/pieces-NAME.csv.gz, one row for each piece of 200 s, and OUT/laid-NAME.csv.gz, one for each trial. NAME: the station and the months. OUT may be this folder

STATION is 01 to 12. The sound has 16 bit and 5,000 samples a second, and its owners call it good up to 2,000 Hz.
"""

import io
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request
import zlib
from multiprocessing import Pool

import numpy as np
import pandas as pd
import soundfile

# isort: split
import ear5

HERE = pathlib.Path(__file__).resolve().parent
BUCKET = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
SOUND = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS, PIECE, PIECES = ear5.FS, 200, 4  # samples a second, seconds of a piece, pieces of a file
FIRST, MORE = 7_500_000, 2_500_000  # bytes. Loud sound is packed less tightly, so some files need more for 800 s
FULL = 32000  # counts, near the end of the scale of 32,768
WHALES = (  # file and piece of the pilot, all at Papa. Rows of 42 clicks or more, 12 dB or more over the noise
    ("20211020T210102", 0),
    ("20211020T090035", 3),
    ("20201020T041415", 2),
    ("20211020T010017", 3),
    ("20201020T161435", 3),
    ("20201005T080413", 3),
    ("20201005T200433", 2),
    ("20201020T081421", 0),
)
LEVELS = (52, 56, 60, 64)  # dB of counts: the middle height of the clicks of a laid minute, whatever the noise
BEFORE, LONG = 30, 130  # samples: where a click stands in its cut, and how long the cut is
ONE_IN = 4  # pieces without a row that get a laid one


def ask(**q):
    for wait in (0, 2, 10, 60):
        time.sleep(wait)
        try:
            return json.load(urllib.request.urlopen(f"{BUCKET}?{urllib.parse.urlencode(q)}", timeout=60))
        except OSError:
            pass
    raise RuntimeError(q)


def files(station):
    rows = []
    for folder in ask(prefix=f"nrs/audio/{station}/", delimiter="/")["prefixes"]:
        page = {}
        while page is not None:
            r = ask(prefix=f"{folder}audio/", maxResults=1000, fields="items(name,size,md5Hash,generation),nextPageToken", **page)
            for i in r.get("items", []):
                day, clock = i["name"].removesuffix(".flac").split("_")[-2:]
                rows.append((folder.split("/")[-2], f"{day}T{clock}", i["name"], int(i["size"]), i["md5Hash"], i["generation"]))
            page = dict(pageToken=r["nextPageToken"]) if "nextPageToken" in r else None
    q = pd.DataFrame(rows, columns=["deployment", "begin", "name", "bytes", "md5", "generation"])
    (HERE / "files").mkdir(exist_ok=True)
    q.to_csv(HERE / "files" / f"{station}.csv.gz", index=False, compression=dict(method="gzip", mtime=0))
    print(f"{station}: {len(q):,} files, {q.bytes.sum() / 1e12:.2f} TB, {q.begin.str[:8].nunique():,} days, {q.begin.min()} to {q.begin.max()}")


def fetch(name, generation, a, z):
    url = f"{SOUND}{urllib.parse.quote(name)}?generation={generation}"
    for wait in (0, 1, 5, 20, 60, 300):
        time.sleep(wait)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{z - 1}"}), timeout=60).read()
        except OSError:
            pass
    raise RuntimeError(name)


def sound(name, generation, size, seconds=PIECE * PIECES):
    """The first seconds of a file. FLAC can be read from a part of the file, as far as the part goes"""
    raw, want = b"", FIRST
    while True:
        raw += fetch(name, generation, len(raw), min(want, size))
        out = []
        with soundfile.SoundFile(io.BytesIO(raw)) as f:
            if f.samplerate != FS or f.channels != 1:
                raise RuntimeError(f"{name}: {f.samplerate} samples a second, {f.channels} channels")
            try:
                while sum(map(len, out)) < seconds * FS and len(x := f.read(FS, dtype="int16")):
                    out.append(x)
            except (soundfile.LibsndfileError, RuntimeError):
                pass  # the end of the part
        x = np.concatenate(out)[: seconds * FS] if out else np.zeros(0, "int16")
        if len(x) == seconds * FS or len(raw) >= size:
            return x
        want += MORE


def listed(station):
    return pd.read_csv(HERE / "files" / f"{station}.csv.gz", dtype=dict(generation=str))


def outside(folder):
    folder = pathlib.Path(folder).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise SystemExit(f"{folder} lies in the repository")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def whales(work):
    """The best row of each: times from its first click, 26 ms of sound for each click, and the height of each click in it"""
    q, out = listed("02").set_index("begin"), {}
    for n, (begin, piece) in enumerate(WHALES):
        x = sound(q.name[begin], q.generation[begin], q.bytes[begin]).astype(float)[piece * PIECE * FS : (piece + 1) * PIECE * FS]
        x -= np.median(x)
        t, _, _, rows = ear5.ear.trains(x)
        k = max(rows, key=lambda r: r[0])[1]
        y = ear5.ear.signal.sosfiltfilt(ear5.ear.signal.butter(4, 250, "high", fs=FS, output="sos"), x)
        at = np.round(t[k] * FS).astype(int) - BEFORE
        ok = (at >= 0) & (at < len(y) - LONG)
        c = np.array([y[i : i + LONG] for i in at[ok]]) * ear5.ear.signal.windows.tukey(LONG, 0.4)
        out |= {f"t{n}": t[k][ok] - t[k][0], f"c{n}": c, f"h{n}": np.array([ear5.ear.loud(np.pad(s, 600))[600 : 600 + LONG].max() for s in c])}
        print(begin, piece, len(c), "clicks,", round(float(np.median(np.diff(t[k]))), 2), "s apart")
    np.savez(outside(work) / "whales.npz", **out)


def lay(x, key, rows):
    """Up to a minute of a real row laid into this sound at four heights, what the ear says, and how many of the clicks of its row are laid ones"""
    rng = np.random.default_rng(zlib.crc32(key.encode()))
    n = int(rng.integers(len(WHALES)))
    t, c = rows[f"t{n}"], rows[f"c{n}"]
    a = rng.uniform(0, max(t[-1] - 60, 0))
    minute, start = (t >= a) & (t < a + 60), rng.uniform(2, 135)
    at, c = ((t[minute] - a + start) * FS).astype(int), c[minute] / np.median(rows[f"h{n}"][minute])
    said = []
    for level in LEVELS:
        y = x.copy()
        for j, one in zip(at, c):
            y[j : j + LONG] += one * 10 ** (level / 20)
        b, row = ear5.hear(y)
        own = float((np.abs(row[:, None] - (at + BEFORE) / FS).min(1) < 0.006).mean()) if len(row) else 0.0
        said.append((n, level, b["score"], b["clicks"], b["clock"], b["thump"], round(own, 2), b["level"]))
    return said


def day(job):
    out, rows, laid = job
    whale, said = dict(np.load(laid)), []
    for r in rows:
        x = sound(r["name"], r["generation"], r["bytes"])
        for i in range(PIECES):
            y = x[i * PIECE * FS : (i + 1) * PIECE * FS].astype(float)
            one = dict(deployment=r["deployment"], begin=r["begin"], piece=i, seconds=len(y) / FS)
            if len(y) == PIECE * FS:
                full = int((np.abs(y) >= FULL).sum())
                y -= np.median(y)
                one |= dict(full=full, wide=round(20 * np.log10(y.std() + 1e-9), 2)) | ear5.hear(y)[0]
                key = f"{r['begin']}/{i}"
                if one["score"] < 10 and not one["clock"] and zlib.crc32(key.encode()) % ONE_IN == 1:
                    one["laid"] = lay(y, key, whale)
            said.append(one)
    half = out.with_suffix(".half")
    half.write_text(json.dumps(said))
    half.rename(out)


def chosen(station, months):
    q, m = listed(station), months.split(",")
    return q[q.begin.str[:8].isin(m)] if len(m[0]) == 8 else q[q.begin.str[4:6].astype(int).isin([int(k) for k in m])]


def read(station, work, months, processes=3):
    work = outside(work)
    (work / station).mkdir(exist_ok=True)
    q, jobs = chosen(station, months), []
    for d, g in q.groupby(q.begin.str[:8]):
        out = work / station / f"{d}.json"
        if not out.exists():
            jobs.append((out, g.to_dict("records"), work / "whales.npz"))
    with Pool(int(processes)) as pool:
        for n, _ in enumerate(pool.imap_unordered(day, jobs), 1):
            if n % 50 == 0 or n == len(jobs):
                print(time.strftime("%H:%M", time.gmtime()), n, "of", len(jobs), "days", flush=True)


def table(station, work, months, out):
    q = chosen(station, months)
    t = [r for d in sorted(q.begin.str[:8].unique()) for r in json.loads((pathlib.Path(work) / station / f"{d}.json").read_text())]
    laid = [(r["begin"], r["piece"], r["noise"], *one) for r in t for one in r.get("laid", [])]
    t = pd.DataFrame([{k: v for k, v in r.items() if k != "laid"} for r in t])
    if set(t.begin) != set(q.begin) or len(t) != PIECES * len(q) or t.duplicated(["begin", "piece"]).any():
        raise SystemExit(f"{t.begin.nunique():,} of {q.begin.nunique():,} files are read")
    out = HERE if pathlib.Path(out).resolve() == HERE else outside(out)
    name = f"{station}-{'days' if len(months.split(',')[0]) == 8 else months.replace(',', '-')}"
    for f, x in (("pieces", t.sort_values(["begin", "piece"])), ("laid", pd.DataFrame(laid, columns=["begin", "piece", "noise", "whale", "level", "score", "clicks", "clock", "thump", "own", "arrives"]))):
        x.to_csv(out / f"{f}-{name}.csv.gz", index=False, compression=dict(method="gzip", mtime=0))
    print(f"{name}: {len(t):,} pieces of {len(q):,} files, {len(laid) // len(LEVELS):,} with a laid row")
    differ = False
    for f in HERE.glob(f"pieces-{station}-*.csv.gz") if out != HERE else ():  # what is read again is held against the tables that are here
        shared = set(pd.read_csv(f).begin) & set(q.begin)
        for kind, key in (("pieces", ["begin", "piece"]), ("laid", ["begin", "piece", "level"])) if shared else ():
            old, new = (x[x.begin.isin(shared)].sort_values(key, ignore_index=True) for x in (pd.read_csv(f.with_name(f.name.replace("pieces", kind))), pd.read_csv(out / f"{kind}-{name}.csv.gz")))
            same = old.equals(new)
            differ |= not same
            print(f"{len(new)} rows {'the same as' if same else 'NOT the same as the ' + str(len(old))} in {f.name.replace('pieces', kind)}")
    if differ:
        raise SystemExit("not the same as the tables here")


if __name__ == "__main__":
    {"list": files, "whales": whales, "read": read, "table": table}[sys.argv[1]](*sys.argv[2:])

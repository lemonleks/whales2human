"""Reads the open sound of the Perth Canyon: IMOS, Passive Acoustic Observatory PAPCA, CC BY 4.0. Of each hour of each instrument the first 200 s of its first recording

python3 read.py list WORK             WORK/archive.csv: every recording in the bucket of IMOS
python3 read.py choose WORK           WORK/days.csv: the first recording of each hour, the days in random order
python3 read.py read WORK K N         reads every N-th day, WORK/days/INSTRUMENT-DAY.json. Prints no result. Again after a break: days that are there stay
python3 read.py table WORK OUT        OUT/INSTRUMENT.csv, a row for each hour, and OUT/digests.csv, for each day the SHA-256 of the names and MD5 of its recordings, for each table that of the table
python3 read.py one NAME              what the ear finds in one recording: 2962/20110101/raw/4D1F6BA3.DAT
python3 read.py wav NAME OUT.wav      the same recording as sound to listen to, all of it
python3 read.py check HOURS           do the tables in this folder have the digests of digests.csv, and every hour once?
"""

import csv
import datetime
import hashlib
import http.client
import json
import pathlib
import re
import sys
import time
import urllib.parse
import wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import ear

HOST, ROOT = "imos-data.s3.ap-southeast-2.amazonaws.com", "IMOS/ANMN/Acoustic/PAPCA/"
INSTRUMENTS = ("2802", "2823", "2884", "2962", "3004", "3154", "3318", "3376", "3444", "3445")
SECONDS = 200  # the shortest recordings have 204
NEED = 2 * ear.FS * SECONDS + 1000  # bytes: two for each sample, and the head
COLUMNS = "deployment file begin noise low clipped score clicks interval change start end over bad".split()


def outside(path):
    """A place to write to. Never in the repository"""
    path = pathlib.Path(path).resolve()
    if pathlib.Path(__file__).resolve().parents[2] in (path, *path.parents):
        raise SystemExit(f"{path} lies in the repository, take a place outside of it")
    path.mkdir(parents=True, exist_ok=True)
    return path


class Line:
    """One connection, used again and again"""

    def __init__(self):
        self.c = None

    def get(self, path, last=None):
        """Bytes up to `last`, and the ETag, which here is the MD5 of the whole file"""
        for k in range(9):
            try:
                if self.c is None:
                    self.c = http.client.HTTPSConnection(HOST, timeout=60)
                self.c.request("GET", "/" + path, headers={} if last is None else {"Range": f"bytes=0-{last}"})
                r = self.c.getresponse()
                data = r.read()
                if r.status in (200, 206):
                    return data, (r.headers["ETag"] or "").strip('"')
                raise OSError(r.status)
            except (OSError, http.client.HTTPException):
                self.c = None
                time.sleep(2**k / 2)
        raise SystemExit(f"{path} does not come")


def listed(prefix, line, folders=False):
    """Names and sizes in the bucket"""
    out, token = [], ""
    while True:
        t = line.get("?list-type=2&max-keys=1000" + "&delimiter=/" * folders + "&prefix=" + urllib.parse.quote(prefix) + (f"&continuation-token={urllib.parse.quote(token, safe='')}" if token else ""))[0].decode()
        out += re.findall(r"<CommonPrefixes><Prefix>([^<]+)<", t) if folders else list(zip(re.findall(r"<Key>([^<]+)</Key>", t), re.findall(r"<Size>(\d+)</Size>", t)))
        more = re.search(r"<NextContinuationToken>([^<]+)<", t)
        if not more:
            return out
        token = more[1]


def archive(work):
    with open(outside(work) / "archive.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("deployment", "day", "begin", "bytes", "key"))
        for d in INSTRUMENTS:
            days = [p for p in listed(f"{ROOT}{d}/", Line(), True) if re.search(r"/\d{8}/$", p)]
            with ThreadPoolExecutor(8) as pool:
                rows = [r for day in pool.map(lambda p: listed(p + "raw/", Line()), days) for r in day]
            for key, size in rows:
                if key.endswith(".DAT"):  # the name is the clock in seconds since 1970, some 15 s before the first sound
                    t = datetime.datetime.fromtimestamp(int(key.rsplit("/", 1)[1][:-4], 16) + 16, datetime.timezone.utc)
                    w.writerow((d, key.split("/")[5], f"{t:%Y-%m-%dT%H:%M:%S}", size, key))
            print(d, len(days), "days", len(rows), "recordings", flush=True)


def choose(work):
    a = pd.read_csv(pathlib.Path(work) / "archive.csv", dtype={"deployment": str, "day": str}, parse_dates=["begin"]).sort_values(["deployment", "begin"])
    f = a.assign(hour=a.begin.dt.floor("h")).groupby(["deployment", "hour"], as_index=False, sort=False).first()
    order = f[["deployment", "day"]].drop_duplicates().sample(frac=1, random_state=2008)
    f = f.merge(order.assign(order=range(len(order)))).sort_values(["order", "begin"])
    f[["deployment", "day", "key"]].to_csv(outside(work) / "days.csv", index=False)
    print(len(f), "recordings,", len(order), "days")


def sound(data, longest=SECONDS):
    """200 s of samples, and the begin as the head has it. The head has five lines. A sample is an unsigned number of two bytes, the high one first, as in the program of IMOS that reads these files"""
    at, head = 0, []
    for _ in range(5):
        end = data.index(b"\n", at)
        head.append(data[at:end].decode("latin1").strip())
        at = end + 1
    rate, seconds = map(int, re.search(r"Rate (\d+) Duration (\d+)", head[2]).groups())
    if rate != ear.FS or "C0=1 C1=0" not in head[3] or "C2=0 C3=0" not in head[4]:
        raise ValueError(f"another kind of recording: {head[2:]}")
    x = np.frombuffer(data, ">u2", count=min(ear.FS * min(longest, seconds), (len(data) - at) // 2), offset=at).astype("f4")
    if len(x) < SECONDS * ear.FS:
        raise ValueError(f"only {len(x) / ear.FS:.0f} s")
    return x, "T".join(re.search(r"(\d{4}/\d\d/\d\d) (\d\d:\d\d:\d\d)", head[1]).groups()).replace("/", "-")


def heard(data):
    """One row of the table: begin, noise between 1 and 2.75 kHz and height between 20 and 100 Hz in dB of counts, share of clipped samples, and the best row of clicks"""
    x, begin = sound(data)
    y = x - np.median(x)
    P = np.abs(np.fft.rfft(y[: len(y) // 1200 * 1200].reshape(-1, 1200) * np.hanning(1200), axis=1)) ** 2 * 2 / (ear.FS * 450)
    t, h, noise, rows = ear.trains(y)
    return dict(begin=begin, noise=round(float(noise), 1), low=round(float(10 * np.log10(P[:, 4:20].mean() * 80 + 1e-6)), 1), clipped=round(float(np.mean((x <= 0) | (x > 6e4))), 4)) | ear.best(t, h, rows)


def read(work, k, n):
    work = outside(work)
    (work / "days").mkdir(exist_ok=True)
    q = pd.read_csv(work / "days.csv", dtype=str)
    done = 0
    with ThreadPoolExecutor(8) as pool:
        lines = [Line() for _ in range(8)]
        for (d, day), g in [x for x in q.groupby(["deployment", "day"], sort=False)][int(k) :: int(n)]:
            path = work / "days" / f"{d}-{day}.json"
            if path.exists():
                continue
            rows = []
            for a in range(0, len(g), 8):
                for key, (data, etag) in zip(g.key[a : a + 8], pool.map(lambda j: lines[j[0]].get(j[1], NEED - 1), enumerate(g.key[a : a + 8]))):
                    try:
                        rows.append(dict(key=key, etag=etag) | heard(data))
                    except ValueError as e:
                        rows.append(dict(key=key, etag=etag, bad=str(e)))
            part = path.with_suffix(f".part{k}")
            part.write_text(json.dumps(rows))
            part.rename(path)
            done += 1
            if done % 10 == 0:
                print(done, "days", flush=True)


def table(work, out):
    out = outside(out)
    q = pd.read_csv(pathlib.Path(work) / "days.csv", dtype=str)
    digests = []
    for d, g in q.groupby("deployment"):
        rows = []
        for day, z in g.groupby("day"):
            r = json.loads((pathlib.Path(work) / "days" / f"{d}-{day}.json").read_text())
            if [x["key"] for x in r] != z.key.tolist():
                raise SystemExit(f"{d} {day}: not the recordings of days.csv")
            digests.append(dict(deployment=d, day=day, recordings=len(r), sha256=hashlib.sha256("\n".join(f"{x['key']} {x['etag']}" for x in r).encode()).hexdigest()))
            rows += r
        t = pd.DataFrame(rows)
        t.insert(0, "file", t.key.str.rsplit("/", n=1).str[1].str[:-4])
        t.insert(0, "deployment", d)
        t.reindex(columns=COLUMNS).to_csv(out / f"{d}.csv", index=False)
        digests.append(dict(deployment=d, day="table", recordings=len(t), sha256=hashlib.sha256((out / f"{d}.csv").read_bytes()).hexdigest()))
        print(d, len(t), "recordings", flush=True)
    pd.DataFrame(digests).to_csv(out / "digests.csv", index=False)


def check(folder):
    """The tables of the ten instruments, each as digests.csv has it"""
    folder = pathlib.Path(folder)
    q = pd.read_csv(folder / "digests.csv", dtype=str)
    q = q[q.day == "table"].set_index("deployment").sha256
    if list(q.index) != list(INSTRUMENTS):
        raise SystemExit("not the ten instruments")
    out = []
    for d in INSTRUMENTS:
        data = (folder / f"{d}.csv").read_bytes()
        if hashlib.sha256(data).hexdigest() != q[d]:
            raise SystemExit(f"{d}.csv is not the table of digests.csv")
        t = pd.read_csv(folder / f"{d}.csv", dtype={"deployment": str, "file": str}, parse_dates=["begin"])
        good = t[t.bad.isna()]
        name = pd.to_datetime([int(f, 16) + 60 for f in good.file], unit="s").floor("h")
        hour = (good.begin + pd.Timedelta(seconds=60)).dt.floor("h")  # some begin a second before the hour
        if hour.duplicated().any() or (hour.to_numpy() != name.to_numpy()).any():
            raise SystemExit(f"{d}.csv: an hour twice, or a name that is not its hour")
        out.append(t.assign(hour=hour))
    t = pd.concat(out, ignore_index=True)
    print(len(t), "recordings,", t.bad.notna().sum(), "of them not to be read, digests as in digests.csv", file=sys.stderr)
    return t[t.bad.isna()].drop(columns="bad")


def listen(name, out):
    """A WAV file, the loudest sample at half of what it can hold"""
    path = pathlib.Path(out).resolve()
    outside(path.parent)
    x, begin = sound(Line().get(ROOT + name)[0], longest=10**6)
    y = ear.signal.sosfiltfilt(ear.signal.butter(4, 200, "high", fs=ear.FS, output="sos"), x - np.median(x))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(ear.FS)
        w.writeframes(np.round(y / np.percentile(np.abs(y), 99.99) * 16000).clip(-32000, 32000).astype("<i2").tobytes())
    print(path, begin, "UTC")


def one(name):
    data, etag = Line().get(ROOT + name, NEED - 1)
    print(etag, heard(data))


if __name__ == "__main__":
    {"list": archive, "choose": choose, "read": read, "table": table, "one": one, "wav": listen, "check": check}[sys.argv[1]](*sys.argv[2:])

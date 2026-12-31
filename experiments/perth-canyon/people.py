"""Does the ear hear what people heard? Recordings off California in which analysts marked the encounters with sperm whales and other toothed whales (DCLDE 2015, Scripps Institution of Oceanography, NOAA)

python3 people.py choose WORK          WORK/people-list.csv: the recordings of plan.md, from the names of all files and the tables of the analysts. Opens no sound
python3 people.py read WORK K N        every N-th of people-list.csv here: its first 200 s, brought down to 6,000 samples a second. WORK/people-K.csv. Prints no answer
python3 people.py tell WORK            WORK/people.csv and the count, once
python3 people.py after                looked at afterwards, from people.csv: where are the marks that people do not have?
"""

import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd
import soundfile
from scipy import signal

import ear
import read

HERE = pathlib.Path(__file__).resolve().parent
BUCKET = "noaa-passive-bioacoustic"
SECONDS = 200
FAR = pd.Timedelta(minutes=30)


def listed(prefix):
    out, token = [], ""
    while True:
        url = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?maxResults=1000&fields=nextPageToken,items(name,size,md5Hash)&prefix={urllib.parse.quote(prefix)}" + (f"&pageToken={urllib.parse.quote(token)}" if token else "")
        with urllib.request.urlopen(url, timeout=60) as f:
            d = json.load(f)
        out += d.get("items", [])
        token = d.get("nextPageToken", "")
        if not token:
            return out


def fetch(name, last=None):
    r = urllib.request.Request(f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(name)}", headers={} if last is None else {"Range": f"bytes=0-{last}"})
    for k in range(6):
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                return f.read()
        except OSError:
            if k == 5:
                raise


def labels():
    """One row for each encounter with a begin, an end after it and less than 12 hours between them, as in T-2847"""
    rows = []
    for i in listed("dclde/2015/products/detections/"):
        if "_hf_" in i["name"] and i["name"].endswith(".csv"):
            d = pd.read_csv(io.BytesIO(fetch(i["name"])), header=None).iloc[:, :5]
            d.columns = ["area", "site", "code", "begin", "end"]
            rows.append(d.assign(place=d.area.str.strip() + "-" + d.site.str.strip(), code=d.code.str.strip(), begin=pd.to_datetime(d.begin, errors="coerce"), end=pd.to_datetime(d.end, errors="coerce")))
    q = pd.concat(rows, ignore_index=True)
    long = (q.end - q.begin).dt.total_seconds() / 3600
    print(len(q), "encounters,", int((~long.between(0, 12, inclusive="neither")).sum()), "without a usable time")
    return q[long.between(0, 12, inclusive="neither")]


def choose(work):
    a = pd.DataFrame(i for i in listed("dclde/2015/audio/") if "_hf/audio/" in i["name"] and i["name"].endswith(".x.flac"))
    m = a.name.str.extract(r"dclde_2015_([a-z]+-[a-z])_(\d+_\d)_hf/audio/.*_(\d{6})_(\d{6})\.x\.flac")
    a = a.assign(place=m[0].str.upper(), week=m[0] + "_" + m[1], begin=pd.to_datetime("20" + m[2] + m[3], format="%Y%m%d%H%M%S")).sort_values(["week", "begin"], ignore_index=True)
    q, kind = labels(), []
    for r in a.itertuples():
        e = q[q.place == r.place]
        end = r.begin + pd.Timedelta(seconds=SECONDS)
        w, o = e[e.code == "Pm"], e[e.code != "Pm"]
        if ((w.begin <= r.begin) & (w.end >= end)).any():
            kind.append("sperm whale")
        elif ((w.begin < end + FAR) & (w.end > r.begin - FAR)).any():
            kind.append("near")
        else:
            i = o[(o.begin <= r.begin) & (o.end >= end)]
            kind.append("other: " + "+".join(sorted(set(i.code))) if len(i) else "partly other" if ((o.begin < end) & (o.end > r.begin)).any() else "none")
    a["people"] = kind
    print(a.people.str.split(":").str[0].value_counts().to_dict())
    other, none = a[a.people.str.startswith("other:")], a[a.people == "none"]
    q = pd.concat([a[a.people == "sperm whale"], other.sample(100, random_state=2015), none.sample(400, random_state=2015)]).sample(frac=1, random_state=2015)
    q[["people", "week", "begin", "size", "md5Hash", "name"]].to_csv(read.outside(work) / "people-list.csv", index=False)
    print(len(q), "recordings chosen, about", round(45 * len(q) / 1000), "GB")


def down(name, size):
    """The first 200 s as an instrument in the Perth Canyon would have kept them"""
    last = 60_000_000
    while True:
        data = fetch(name, min(last, int(size)) - 1)
        try:
            with soundfile.SoundFile(io.BytesIO(data)) as f:
                fs = f.samplerate
                x = f.read(SECONDS * fs, dtype="float32")
            if len(x) == SECONDS * fs:
                break
        except soundfile.LibsndfileError:
            pass
        if last >= int(size):
            raise SystemExit(f"{name}: less than 200 s")
        last += 40_000_000
    if fs not in (200_000, 320_000) or x.ndim != 1:
        raise SystemExit(f"{name}: another kind of recording")
    n, beta = signal.kaiserord(80, 400 / (1.5 * fs))  # nothing over 3 kHz may fold back: 80 dB down at 3,200 Hz
    y = signal.resample_poly(x * 32768.0, 3, fs // 2000, window=signal.firwin(n | 1, 3000, window=("kaiser", beta), fs=3 * fs))
    return signal.sosfiltfilt(signal.butter(4, 2800, "low", fs=ear.FS, output="sos"), y), fs


def run(work, k, n):
    q, rows, path = pd.read_csv(HERE / "people-list.csv"), [], read.outside(work) / f"people-{k}.csv"
    now = {i["name"]: (int(i["size"]), i["md5Hash"]) for i in listed("dclde/2015/audio/")}
    if any(now.get(r.name) != (r.size, r.md5Hash) for r in q.itertuples()):
        raise SystemExit("a recording in the bucket is not the one of people-list.csv")
    for i, r in enumerate(list(q.itertuples())[int(k) :: int(n)], 1):
        x, fs = down(r.name, r.size)
        t, h, noise, found = ear.trains(x)
        rows.append(dict(people=r.people, week=r.week, begin=r.begin, rate=fs, noise=round(float(noise), 1)) | ear.best(t, h, found) | dict(name=r.name))
        pd.DataFrame(rows).to_csv(path, index=False)
        if i % 20 == 0:
            print(i, flush=True)


def tell(work):
    q = pd.concat([pd.read_csv(f) for f in sorted(pathlib.Path(work).glob("people-[0-9]*.csv"))], ignore_index=True)
    want, say = pd.read_csv(HERE / "people-list.csv"), ["name", "people", "week", "begin"]
    if not q[say].sort_values("name").reset_index(drop=True).equals(want[say].sort_values("name").reset_index(drop=True)) or q.name.duplicated().any():
        raise SystemExit("not the recordings of people-list.csv")
    s = q[q.score != 0]
    if q.score.isna().any() or not ((s.clicks >= 10) & s.interval.between(ear.SHORT, ear.LONG) & (s.change >= ear.EVEN)).all():
        raise SystemExit("answers that the ear cannot give")
    q.sort_values(["people", "week", "begin"]).to_csv(read.outside(work) / "people.csv", index=False)
    q = q.assign(mark=q.score >= 15, day=q.begin.str[:10], kind=q.people.str.split(":").str[0])
    a, b = q[q.kind == "sperm whale"], q[q.kind != "sperm whale"]
    if q.kind.value_counts().to_dict() != {"none": 400, "sperm whale": 105, "other": 100}:
        raise SystemExit("not the three groups of the plan")
    ok = a.mark.mean() >= 0.5 and b.mark.mean() <= 0.01
    print(f"people marked sperm whales: the ear marks {a.mark.sum()} of {len(a)} ({100 * a.mark.mean():.0f}%), on {a[a.mark].groupby('week').day.nunique().sum()} of {a.groupby('week').day.nunique().sum()} days")
    print(f"people marked none within 30 minutes: the ear marks {b.mark.sum()} of {len(b)} ({100 * b.mark.mean():.1f}%)")
    print("THE EAR PASSES" if ok else "THE EAR FAILS", "(half or more of the first, 1% or less of the second)")
    print(q.groupby("people").mark.agg(["size", "sum"]).to_string())
    print(q.groupby(["week", "kind"]).mark.agg(["size", "sum"]).unstack(fill_value=0).to_string())
    print("score of 12, 20 and 30:", [(int((a.score >= s).sum()), int((b.score >= s).sum())) for s in (12, 20, 30)])
    print("marked where people marked no sperm whale:")
    print(b[b.mark].sort_values("score", ascending=False)[["people", "week", "begin", "score", "clicks", "interval", "change", "over"]].to_string(index=False))


def after():
    q = pd.read_csv(HERE / "people.csv", parse_dates=["begin"])
    e = labels()
    e = e[e.code == "Pm"]
    q = q.assign(mark=q.score >= 15, place=q.week.str.rsplit("_", n=2).str[0].str.upper())
    first, last = q.groupby("week").begin.min(), q.groupby("week").begin.max()
    here = {w: e[(e.place == w.rsplit("_", 2)[0].upper()) & (e.end > first[w] - FAR) & (e.begin < last[w] + pd.Timedelta(hours=1))] for w in first.index}
    b = q[q.people != "sperm whale"].copy()
    b["whales"] = [len(here[w]) > 0 for w in b.week]
    for has, say in ((True, "weeks in which people marked sperm whales"), (False, "weeks in which they marked none")):
        z = b[b.whales == has]
        print(f"{z.week.nunique()} {say}: the ear marks {z.mark.sum()} of the {len(z)} recordings without one")
    m = b[b.mark].copy()
    m["hours_to_the_next_encounter"] = [round(min(max((x.begin - t).total_seconds(), (t - x.end).total_seconds(), 0) for x in here[w].itertuples()) / 3600, 1) for w, t in zip(m.week, m.begin)]
    print(m.sort_values("begin")[["week", "begin", "people", "score", "clicks", "interval", "over", "hours_to_the_next_encounter"]].to_string(index=False))
    f = b[b.whales & ~b.mark]
    f = [min(max((x.begin - t).total_seconds(), (t - x.end).total_seconds(), 0) for x in here[w].itertuples()) / 3600 for w, t in zip(f.week, f.begin)]
    print(f"hours to the next encounter, in the middle: {m.hours_to_the_next_encounter.median():.1f} for the {len(m)} marked, {np.median(f):.1f} for the {len(f)} others of these weeks")


if __name__ == "__main__":
    {"choose": choose, "read": run, "tell": tell, "after": after}[sys.argv[1]](*sys.argv[2:])

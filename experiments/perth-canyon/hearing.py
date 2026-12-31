"""How well does the ear hear? Up to a minute of real clicks from the canyon laid into recordings in which it finds no row of clicks

python3 hearing.py run HOURS WORK K N      WORK/laid-K.csv, every N-th of the recordings that `chosen` takes from the tables of read.py
python3 hearing.py table HOURS WORK        WORK/laid.csv, all of them, and WORK/hearing.csv: for each height over the noise how many were found, in each half of the year
python3 hearing.py inputs HOURS READ OUT   OUT/inputs.csv: the recordings of this test and of the picture, with their MD5 as read.py found it. READ: the folder of `read.py read`. Added after the count
"""

import csv
import json
import pathlib
import sys
import zlib

import numpy as np
import pandas as pd

import ear
import read

ROWS = ("2962/20110101/raw/4D1F6BA3", "2962/20110101/raw/4D1F5D81", "2823/20090515/raw/4A0D12EA", "2823/20090515/raw/4A0D20F1", "2823/20090315/raw/49BD8860", "2823/20090315/raw/49BC7D31", "2823/20090315/raw/49BD7A51")
PICTURE = ("3154/20130315/raw/51428EA1", "2962/20110101/raw/4D1F6BA3")  # figure.py row
OVER = (4, 6, 8, 10, 12, 14, 16, 18)  # dB over the noise, the middle of the clicks


def whole(name):
    """All samples of one recording of the pilot"""
    data = read.Line().get(f"{read.ROOT}{name}.DAT")[0]
    at = 0
    for _ in range(5):
        at = data.index(b"\n", at) + 1
    seconds = int(data[:at].split(b"Duration ")[1].split()[0])
    x = np.frombuffer(data, ">u2", count=min(seconds * ear.FS, (len(data) - at) // 2), offset=at).astype(float)
    return x - np.median(x)


def cuts():
    """The best row of each: times from its first click, and 25 ms of sound for each click, scaled so that the height of the middle click is 1"""
    out = []
    for name in ROWS:
        x = whole(name)
        t, _, _, rows = ear.trains(x, price=15.0, most=5)
        k = max(rows, key=lambda r: r[0])[1]
        y = ear.signal.sosfiltfilt(ear.signal.butter(4, 250, "high", fs=ear.FS, output="sos"), x)
        at = np.round(t[k] * ear.FS).astype(int) - 45
        ok = (at >= 0) & (at < len(y) - 150)
        c = np.array([y[i : i + 150] for i in at[ok]]) * ear.signal.windows.tukey(150, 0.4)
        c /= np.median([ear.loud(np.pad(s, 600))[600:750].max() for s in c])
        out.append((t[k][ok] - t[k][0], c))
    return out


def chosen(hours):
    """In the sea, no row of clicks with a score of 10 or more, and the checksum of the name has the rest 1 when it is divided by 64"""
    q = read.check(hours)
    q = q[(q.low >= 12) & (q.score < 10)]
    q = q.assign(key=read.ROOT + q.deployment + "/" + q.hour.dt.strftime("%Y%m%d") + "/raw/" + q.file + ".DAT")
    return q[[zlib.crc32(k.encode()) % 64 == 1 for k in q.key]]


def run(hours, work, k, n):
    q = chosen(hours)
    work, line, C = read.outside(work), read.Line(), cuts()
    with open(work / f"laid-{k}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("deployment", "begin", "noise", "row", "over_db", "score"))
        for r in list(q.itertuples())[int(k) :: int(n)]:
            x, begin = read.sound(line.get(r.key, read.NEED - 1)[0])
            x = x - np.median(x)
            rng = np.random.default_rng(zlib.crc32(r.key.encode()))
            noise = float(np.median(ear.loud(x)))
            i = int(rng.integers(len(C)))
            t, c = C[i]
            a = rng.uniform(0, max(t[-1] - 60, 0))
            minute = (t >= a) & (t < a + 60)
            start = rng.uniform(2, 135)
            for over in OVER:
                y = x.copy()
                for s, one in zip(t[minute] - a + start, c[minute]):
                    j = int(s * ear.FS)
                    y[j : j + 150] += one * noise * 10 ** (over / 20)
                times, heights, _, rows = ear.trains(y)
                w.writerow((r.deployment, begin, round(20 * np.log10(noise), 1), i, over, ear.best(times, heights, rows)["score"]))
            f.flush()


def table(hours, work):
    work = read.outside(work)
    q = pd.concat([pd.read_csv(f, parse_dates=["begin"]) for f in sorted(work.glob("laid-*.csv"))]).sort_values(["deployment", "begin", "over_db"])
    want = chosen(hours)
    if len(q) != len(want) * len(OVER) or q.duplicated(["deployment", "begin", "over_db"]).any() or set(zip(q.deployment.astype(str), q.begin)) != set(zip(want.deployment, want.begin)) or q.score.isna().any():
        raise SystemExit("not every chosen recording at every height once")
    q.to_csv(work / "laid.csv", index=False)
    q = q.assign(warm=q.begin.dt.month.isin((12, 1, 2, 3, 4, 5)), found=q.score >= 15)
    a = q.groupby("over_db").found.agg(tried="size", found="mean")
    for w, say in ((True, "december_to_may"), (False, "june_to_november")):
        a[say] = q[q.warm == w].groupby("over_db").found.mean()
    a.to_csv(work / "hearing.csv")
    print(a.round(3).to_string())


def inputs(hours, work, out):
    """use, recording, MD5 of the whole file, and how much of it is read"""
    md5 = {r["key"]: r["etag"] for f in (pathlib.Path(work) / "days").glob("*.json") for r in json.loads(f.read_text())}
    rows = [("clicks that are laid in", f"{r}.DAT", "all") for r in ROWS] + [("picture", f"{r}.DAT", "all") for r in PICTURE]
    rows += [("sound into which they are laid", k.removeprefix(read.ROOT), "200 s") for k in chosen(hours).key]
    q = pd.DataFrame(rows, columns=["use", "recording", "read"])
    q.insert(2, "md5", [md5[read.ROOT + r] for r in q.recording])
    q.to_csv(read.outside(out) / "inputs.csv", index=False)
    print(q.use.value_counts().to_string())


if __name__ == "__main__":
    {"run": run, "table": table, "inputs": inputs}[sys.argv[1]](*sys.argv[2:])

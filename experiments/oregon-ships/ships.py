"""What does the rule for clicks say when a ship passes the hydrophone off Oregon? The plan is plan.md

python3 ships.py get WORK [K N]             the ships of each day of 2018 within 30 km of the station, from MarineCadastre (the K-th day of every N). About 80 MB pass through for a day
python3 ships.py passages WORK ARCHIVE.csv  passages.csv, the passages of the plan in the order in which they are drawn, and slots.csv, the seven recordings of each. ARCHIVE.csv: date, time, file, mb of all files of OOI
python3 ../oregon-seasons/fetch.py slots.csv RAW && python3 ships.py listen RAW OUT [K N]     the rule of ../oregon-days on each recording. Prints no result
python3 ships.py table OUT                  slots-files.csv, once every recording is there
python3 ships.py count                      the rule of the plan, once
python3 ships.py try                        the same rule on made-up passages
"""

import csv
import gzip
import hashlib
import io
import pathlib
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oregon-seasons"))
from fetch import outside, pinned, same, save  # noqa: E402

AIS = "https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2018/AIS_{}.zip"
DAYS = [str(d.date()) for d in pd.date_range("2018-02-15", "2018-12-31")]
STATION = 44.3695, -124.9537  # degrees north and east, ../oregon-days/read.py
KM = 111.2  # a degree of latitude
KEEP, NEAR, ALONE = 30, 3, 10  # km: rows that are kept, a passage, and how far all others must stay away
GAP, KNOT = 600, 1.852 / 3600  # s between two reports that are joined, km/s
SLOW, LEAST, FAST = 8, 6, 40  # knots: a ship under way in the mean, between any two reports, and more than a ship can do
AROUND = 95 * 60  # s before and after the passage in which no other ship comes within ALONE
BESIDE = (-90, -75, -60, 60, 75, 90)  # minutes from the passage to the recordings that it is compared with
EACH, HALVES = 60, {"March to July": (3, 4, 5, 6, 7), "September to December": (9, 10, 11, 12)}
CHANGE = "2018-06-25"  # the day on which the hydrophone was changed, and with it the ping of the station
SEED, DRAWS, MUCH = 5079, 10_000, 10  # points: a difference that we call large
NAMES = {"ship": ("mmsi",), "time": ("basedatetime", "base_date_time"), "lat": ("lat", "latitude"), "lon": ("lon", "longitude"), "type": ("vesseltype", "vessel_type"), "length": ("length",)}


def near(path):
    """The rows of an archive within KEEP km of the station. Stops at a header that it does not know, counts rows that it cannot read"""
    high, wide, bad = KEEP / KM, KEEP / KM / np.cos(np.radians(STATION[0])), 0
    with zipfile.ZipFile(path) as z:
        (name,) = [n for n in z.namelist() if n.lower().endswith(".csv")]
        with z.open(name) as f:
            rows, out = csv.reader(io.TextIOWrapper(f, "utf-8-sig", errors="replace")), []
            head = [x.strip().lower() for x in next(rows)]
            at = [next(head.index(k) for k in keys if k in head) for keys in NAMES.values()]
            a, b = at[2:4]
            for r in rows:
                try:
                    if abs(float(r[a]) - STATION[0]) < high and abs(float(r[b]) - STATION[1]) < wide:
                        out.append([r[k] for k in at])
                except (ValueError, IndexError):
                    bad += 1
    return out, bad


def get(work, k=0, n=1):
    work = outside(work)
    (work / "near").mkdir(parents=True, exist_ok=True)
    for day in DAYS[int(str(k)) :: int(str(n))]:
        out = work / "near" / f"{day}.csv.gz"
        if out.exists():
            continue
        with tempfile.TemporaryDirectory(dir=work) as folder:
            whole = pathlib.Path(folder) / "whole.zip"
            code = subprocess.run(["curl", "-sSL", "--fail", "--retry", "4", "--retry-delay", "20", "-o", whole, AIS.format(day.replace("-", "_"))], check=False).returncode
            if code or not zipfile.is_zipfile(whole):
                print(day, "did not come,", code, flush=True)
                continue
            rows, bad = near(whole)
            part = pathlib.Path(folder) / "part.gz"
            with gzip.open(part, "wt", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerows([list(NAMES), *rows])
            (work / "near" / f"{day}.txt").write_text(f"{day} {whole.stat().st_size} {hashlib.file_digest(whole.open('rb'), 'sha256').hexdigest()} {bad}\n")
            part.rename(out)
        print(day, flush=True)


def tracks(q):
    """Runs of reports of one ship, km east and north of the station, joined over GAP or less. Only real ships (MMSI 2 to 7 and eight digits), and no jumps that no ship can do"""
    q = q[q.ship.str.fullmatch(r"[2-7]\d{8}")].copy()
    q["s"] = pd.to_datetime(q.time, utc=True).dt.tz_localize(None).astype("datetime64[s]").astype("int64")
    q["x"], q["y"] = (q.lon - STATION[1]) * KM * np.cos(np.radians(STATION[0])), (q.lat - STATION[0]) * KM
    q = q.sort_values(["ship", "s"]).drop_duplicates(["ship", "s"])
    step = q.groupby("ship").s.diff()
    away = np.hypot(q.groupby("ship").x.diff(), q.groupby("ship").y.diff())
    return q.assign(run=(~((step <= GAP) & (away <= FAST * KNOT * step))).cumsum())


def lines(q):
    """The straight lines between two joined reports: ship, run, from and to in s and km. A report that is joined to none is a line without length"""
    ship, run, t, x, y = (q[k].to_numpy() for k in ("ship", "run", "s", "x", "y"))
    same_run = run[1:] == run[:-1]
    alone = ~np.r_[False, same_run] & ~np.r_[same_run, False]
    a, b = np.r_[np.flatnonzero(same_run), np.flatnonzero(alone)], np.r_[np.flatnonzero(same_run) + 1, np.flatnonzero(alone)]
    return pd.DataFrame(dict(ship=ship[a], run=run[a], t0=t[a].astype(float), t1=t[b].astype(float), x0=x[a], y0=y[a], x1=x[b], y1=y[b])).sort_values("t0", ignore_index=True)


def closest(k, begin, end):
    """The smallest distance of each line from the station between begin and end, km, and when. inf if the line lies outside"""
    d = (k.t1 - k.t0).to_numpy()
    a, b = (np.clip((v - k.t0.to_numpy()) / np.maximum(d, 1e-9), 0, 1) for v in (begin, end))
    dx, dy = (k.x1 - k.x0).to_numpy(), (k.y1 - k.y0).to_numpy()
    f = np.clip(-(k.x0.to_numpy() * dx + k.y0.to_numpy() * dy) / np.maximum(dx**2 + dy**2, 1e-12), a, b)
    out = (k.t1.to_numpy() < begin) | (k.t0.to_numpy() > end)
    return np.where(out, np.inf, np.hypot(k.x0 + f * dx, k.y0 + f * dy)), k.t0.to_numpy() + f * d


def crossing(g, i):
    """When the ship comes within ALONE before the line i of its run g, when it is out again, and whether it goes straight through and never slowly. None if its reports do not show both"""
    r0, r1 = np.hypot(g.x0, g.y0).to_numpy(), np.hypot(g.x1, g.y1).to_numpy()
    t0, t1 = g.t0.to_numpy(), g.t1.to_numpy()
    before, after = np.flatnonzero(r0[: i + 1] > ALONE), np.flatnonzero(r1[i:] > ALONE)
    if not len(before) or not len(after):
        return None
    a, b = before[-1], i + after[0]
    come = t0[a] + (t1[a] - t0[a]) * ((r0[a] - ALONE) / (r0[a] - r1[a]) if r1[a] <= ALONE else 0)
    go = t0[b] + (t1[b] - t0[b]) * ((ALONE - r0[b]) / (r1[b] - r0[b]) if r0[b] <= ALONE else 1)
    way = np.hypot(g.x1 - g.x0, g.y1 - g.y0).to_numpy()[a : b + 1] / np.maximum(t1 - t0, 1)[a : b + 1]
    through = g.x0.iloc[a] * g.x1.iloc[b] + g.y0.iloc[a] * g.y1.iloc[b] < 0  # it goes out on the other side
    return come, go, bool(way.min() >= LEAST * KNOT and through)


def passages(work, archive):
    have_days = {p.name[:10] for p in (work / "near").glob("*.csv.gz")}
    q = pd.concat([pd.read_csv(p, dtype=dict(ship=str, time=str, lat=float, lon=float, type=float, length=float)) for p in sorted((work / "near").glob("*.csv.gz"))], ignore_index=True)
    q = tracks(q)
    k = lines(q)
    about = q.groupby("ship").agg(type=("type", "first"), length_m=("length", "first"))
    rows, why = [], []
    for _, g in k.groupby("run"):
        g = g.reset_index(drop=True)
        km, when = closest(g, -np.inf, np.inf)
        if km.min() > NEAR:
            continue
        hits = np.flatnonzero(km <= NEAR)
        for h in np.split(hits, np.flatnonzero(np.diff(when[hits]) > 1800) + 1):  # the same ship may come twice in one run
            i = h[km[h].argmin()]
            at, inside = when[i], crossing(g, i)
            begin, end = at - AROUND, at + AROUND
            near_by = k[(k.t1 >= begin) & (k.t0 <= end)]
            d, _ = closest(near_by, begin, end)
            mine = (near_by.ship == g.ship[0]).to_numpy()
            days = pd.date_range(pd.Timestamp(begin - GAP, unit="s").normalize(), pd.Timestamp(end + GAP, unit="s"), freq="D")
            fault = (
                "its reports do not show both how it comes and how it goes"
                if inside is None
                else f"slower than {SLOW} knots on its way through, or it stays or turns"
                if not inside[2] or inside[1] - inside[0] > 2 * np.sqrt(ALONE**2 - km[i] ** 2) / (SLOW * KNOT)
                else "another ship"
                if (d[~mine] <= ALONE).any()
                else "it comes back"
                if ((d <= ALONE) & mine & ((near_by.t1 < inside[0]) | (near_by.t0 > inside[1])).to_numpy()).any()
                else "a day of the archive is missing"
                if not {str(v.date()) for v in days} <= have_days
                else ""
            )
            why.append(fault or "counts")
            if not fault:
                rows.append(dict(ship=g.ship[0], at=at, km=km[i], knots=2 * np.sqrt(ALONE**2 - km[i] ** 2) / (inside[1] - inside[0]) / KNOT))
    print(f"ships within {NEAR} km:\n" + pd.Series(why).value_counts().to_string())
    p = pd.DataFrame(rows).sort_values("at")
    p["begin"] = pd.to_datetime(p["at"], unit="s")
    f = pd.read_csv(archive, dtype={"time": str})
    f = f[(f.mb >= 30) & f.file.str.startswith("OO-HYEA1--YDH") & f.time.fillna("").str.match(r"\d\d:\d[05]:00")]
    have = pd.Series(f.file.to_numpy(), pd.to_datetime(f.date + " " + f.time)).groupby(level=0).last()
    first = p.begin.dt.floor("5min")
    p["sound"] = np.all([(first + pd.Timedelta(minutes=m)).isin(have.index) & ((first + pd.Timedelta(minutes=m)).dt.date.astype(str) != CHANGE) for m in (0, *BESIDE)], axis=0)
    p["half"] = p.begin.dt.month.map({m: h for h, months in HALVES.items() for m in months})
    p["day"] = p.begin.dt.date.astype(str)
    print("with all seven recordings:", int(p.sound.sum()), p[p.sound].half.value_counts().to_dict())
    c = p[p.sound & p.half.notna()].sample(frac=1, random_state=SEED).drop_duplicates("day")
    c = c.groupby("half").head(EACH).sort_values("begin")
    print("drawn, one a day:", c.half.value_counts().to_dict(), "by", c.ship.nunique(), "ships")
    c = c.assign(passage=range(1, len(c) + 1), at_utc=c.begin.dt.strftime("%Y-%m-%dT%H:%M:%SZ"), type=c.ship.map(about.type), length_m=c.ship.map(about.length_m), ship=pd.factorize(c.ship)[0] + 1).round(dict(km=3, knots=2))
    save(c[["passage", "half", "at_utc", "km", "knots", "ship", "type", "length_m"]], "passages.csv")
    rows = [(r.passage, m, *str(r.begin.floor("5min") + pd.Timedelta(minutes=m)).split(" "), have[r.begin.floor("5min") + pd.Timedelta(minutes=m)]) for r in c.itertuples() for m in (0, *BESIDE)]
    save(pd.DataFrame(rows, columns=["passage", "minutes", "date", "time", "file"]), "slots.csv")
    pins = [p.read_text().split() for p in sorted((work / "near").glob("*.txt"))]
    save(pd.DataFrame(pins, columns=["day", "bytes", "sha256", "rows_not_read"]), "archives.csv")


def tools():
    """The rule as the table of all days uses it, with the station's ping of each instrument"""
    sys.path.insert(0, str(HERE.parent / "oregon-days"))
    import read

    return read


def listen(raw, out, k=0, n=1):
    read, q, pins, out = tools(), pd.read_csv(HERE / "slots.csv").drop_duplicates("file"), pinned(HERE / "slots.csv"), outside(out)
    out.mkdir(parents=True, exist_ok=True)
    for r in q.iloc[int(str(k)) :: int(str(n))].itertuples():
        stem = f"{r.date}T{r.time[:5].replace(':', '')}"
        path = out / f"{stem}.csv"
        if path.exists():
            continue
        sound = same(raw / r.file.replace(":", ""), pins[r.file])
        who, rate, seconds = read.streams(sound)
        row = dict(file=r.file, sha256=pins[r.file], seconds=round(seconds, 2), state=read.OTHER)
        if read.alone(who, rate, seconds):
            row |= read.measure.one(sound, out, stem)
            row["state"] = read.state(row)
        pd.DataFrame([row]).to_csv(path.with_suffix(".part"), index=False)
        path.with_suffix(".part").rename(path)
        print(stem, flush=True)


def table(out):
    read, q, pins = tools(), pd.read_csv(HERE / "slots.csv"), pinned(HERE / "slots.csv")
    rows = [pd.read_csv(out / f"{r.date}T{r.time[:5].replace(':', '')}.csv") for r in q.drop_duplicates("file").itertuples()]  # stops if one is missing
    assert all(len(x) == 1 and x.sha256[0] == pins[x.file[0]] for x in rows), "a row of OUT is not from the file of the list"
    t = q.merge(pd.concat(rows, ignore_index=True), how="left", on="file", validate="m:1")
    assert len(t) == len(q) and t.state.isin(["usable", "knocking", "short", "ping not found", read.OTHER]).all() and t[t.state != read.OTHER][["train", "knocks", "clicks", "trains", "floor_db"]].notna().all(axis=None), "an answer is missing"
    known = t.state.isin(["usable", "knocking"])
    t["marked"] = np.where(known, ((t.state == "usable") & (t.train == 1)).astype(int), np.nan)
    heard = t[t.marked == 1].drop_duplicates("file")
    p = read.pulses.table(heard, out)
    large = set(zip(p[p.spacing_ms >= read.pulses.LARGE].date, p[p.spacing_ms >= read.pulses.LARGE].time))
    t["with_spacing"] = np.where(known, [int(x in large) for x in zip(t.date, t.time)], np.nan)
    t[["marked", "with_spacing"]] = t[["marked", "with_spacing"]].astype("Int64")
    save(t[["passage", "minutes", "date", "time", "state", "marked", "with_spacing", "trains", "clicks", "floor_db", "knocks", "file"]], "slots-files.csv")
    print(t.state.value_counts().to_string())


def difference(w):
    """w: a row for each passage, a column for each of the seven recordings. The mark at the passage less the mean of the two sides, each with two answers or more"""
    before, after = (w[[m for m in BESIDE if (m > 0) == late]] for late in (False, True))
    d = w[0] - (before.mean(axis=1) + after.mean(axis=1)) / 2
    return d.where((before.notna().sum(axis=1) >= 2) & (after.notna().sum(axis=1) >= 2))


def verdict(d, half, louder, show=print, draws=DRAWS):
    """d: the difference of each passage, 0 to 1. half: its half of the year, in which it is drawn again. louder: did the noise rise?"""
    ok = d.notna()
    d, half, louder = 100 * d[ok].to_numpy(float), half[ok].to_numpy(), louder[ok].to_numpy(float)
    if len(d) < 40:
        show(f"only {len(d)} passages with an answer. OPEN")
        return "open"
    if louder.mean() - 1.96 * np.sqrt(0.25 / len(d)) <= 0.5:
        show(f"the noise was higher at only {louder.mean():.0%} of the passages, so perhaps the ships were not heard. OPEN")
        return "open"
    r, total = np.random.default_rng(1), np.zeros(draws)
    for h in np.unique(half):
        x = d[half == h]
        total += x[r.integers(0, len(x), (draws, len(x)))].sum(axis=1)
    low, high = np.percentile(total / len(d), [2.5, 97.5])
    said = "more marks while a ship passes" if low > 0 and d.mean() >= MUCH else "a rise of ten points or more is excluded" if high < MUCH else "open"
    show(f"marks at the passage less marks beside it: {d.mean():+.1f} points ({low:+.1f} to {high:+.1f}) in {len(d)} passages. {said.upper()}" + (". The marks go down" if high < 0 else ""))
    return said


def count():
    p = pd.read_csv(HERE / "passages.csv").set_index("passage")
    t = pd.read_csv(HERE / "slots-files.csv")
    w, noise = (t.pivot(index="passage", columns="minutes", values=v).loc[p.index] for v in ("marked", "floor_db"))
    noise = noise.where(w.notna())
    louder = noise[0] - noise[list(BESIDE)].median(axis=1)
    d = difference(w)
    print(f"{len(w)} passages, {d.notna().sum()} with an answer. The noise of the first minute, 3 to 8 kHz, at the passage less beside it: {louder[d.notna()].median():+.1f} dB in the middle, higher in {(louder[d.notna()] > 0).mean():.0%}")
    verdict(d, p.half, louder > 0)
    print("\n---- beside it\nrecordings by the minutes from the passage\n" + t.groupby("minutes").agg(marked=("marked", "sum"), with_spacing=("with_spacing", "sum"), answers=("marked", "count"), knocking=("knocks", "sum")).to_string())
    b = w[list(BESIDE)]
    quiet = b.eq(0).all(axis=1) & w[0].notna()
    turns = [b[m][b.drop(columns=m).eq(0).all(axis=1)].dropna() for m in BESIDE]  # each recording beside it in its turn, where the five others have no mark
    print(f"\nin hours without a mark beside it: marked at the passage {int(w[0][quiet].sum())} of {quiet.sum()}. A recording beside it whose five neighbours have none: {int(sum(v.sum() for v in turns))} of {sum(len(v) for v in turns)}")
    one = p.sample(frac=1, random_state=SEED).drop_duplicates("ship").index
    verdict(d[one], p.half[one], louder[one] > 0, show=lambda x: print("only one passage of each ship:", x))
    kind = p.type.map(lambda v: "cargo" if 70 <= v < 80 else "tanker" if 80 <= v < 90 else "tug" if v in (21, 22, 31, 32, 52) else "fishing" if v == 30 else "not told" if not v > 0 else "other")
    for name, by in (("half of the year", p.half), ("km at the passage", pd.cut(p.km, [-1, 1, 2, 3])), ("what the ship says that it is", kind), ("how much louder it got, dB", pd.cut(louder, [-99, 0, 3, 6, 99]))):
        print(
            f"\nby {name}: passages with an answer, marked at the passage, mean share beside it\n"
            + pd.DataFrame(dict(n=1, at=w[0], beside=w[0] - d))[d.notna()].groupby(by, observed=True).agg(n=("n", "sum"), at=("at", "sum"), beside=("beside", "mean")).round(2).to_string()
        )


def attempt():
    """Made-up passages: whales mark whole hours, or not. A ship then makes a mark where there was none with chance `makes`, and hides one that was there with chance `hides`. It is heard in nine of ten"""
    r = np.random.default_rng(3)
    for n in (120, 80, 50):
        for base in (0.08, 0.3):
            for makes, hides in ((0, 0), (0.05, 0), (0.15, 0), (0.3, 0), (0.15, 0.3)):
                said = []
                for _ in range(300):
                    whales = r.random(n) < base * 1.6  # hours with whales, in which six of ten recordings are marked
                    marks = (r.random((n, 7)) < 0.62) & whales[:, None]
                    at = np.where(marks[:, 0], r.random(n) >= hides, r.random(n) < makes)
                    w = pd.DataFrame(np.c_[at, marks[:, 1:]].astype(float), columns=[0, *BESIDE])
                    said.append(verdict(difference(w), pd.Series(np.arange(n) % 2), pd.Series(r.random(n) < 0.9), show=lambda *_: None, draws=400))
                v = pd.Series(said).value_counts(normalize=True)
                print(f"{n} passages, {base:.0%} marked without a ship, it makes {makes:.0%} and hides {hides:.0%}: " + ", ".join(f"{k} {x:.0%}" for k, x in v.items()), flush=True)


if __name__ == "__main__":
    {"get": get, "passages": passages, "listen": listen, "table": table, "count": count, "try": attempt}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))

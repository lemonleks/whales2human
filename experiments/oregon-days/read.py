"""Which recordings of grid.csv does the rule of ../oregon-pair (T-1778) for hydrophone 105 mark, as in ../oregon-seasons, and which of the marked ones have a repeated spacing of 5 to 10 ms inside the clicks, as sperm whales of about 12 m and more have?

A mark is a train of clicks that passes the rule. It is no proof of a sperm whale (../oregon-seasons/analyst.md), and the spacing is none either (../oregon-seasons/pulses.py).

python3 read.py run RAW OUT [K N]       one small table for each recording. Prints no result. RAW as ../oregon-seasons/fetch.py leaves it, OUT a folder outside the repository. With K and N a worker takes the K-th of every N
python3 read.py wind BUOY               the 17 files of wind that WIND names, from NOAA's National Data Buoy Center
python3 read.py table OUT BUOY          recordings.csv, trains.csv, days.csv and months.csv, once every recording is there
python3 read.py one BEGIN FOLDER        one recording for your own eyes and ears, by its begin_utc: fetches it (40 MB), reads it again, and writes 20 seconds of it as a picture and as a WAV file
python3 read.py again                   makes days.csv and months.csv once more from recordings.csv in this folder, holds trains.csv against it, and stops if anything does not fit. The numbers of the page: facts.py
python3 read.py draw RAW OUT BLIND      pictures of all marked recordings that no reviewer has seen yet, mixed with 48 that are not marked. From recordings.csv in this folder. The key goes to OUT/key-days.csv
python3 read.py judged OUT A.csv B.csv  their answers, in days-judged.csv. With it in this folder, table fills the columns of the reviewers
python3 read.py alike RAW OUT BLIND     60 marked recordings and 60 others, all cut by the same rule, so that the picture does not hang on the answer of the program. The key goes to OUT/key-alike.csv
python3 read.py told OUT A.csv B.csv    what the reviewers say of these, in alike.csv
python3 read.py knocks RAW              can other loud sounds have such a spacing? The 40 loudest of 60 recordings in which the station knocks: knocks.csv
python3 read.py between RAW OUT         does the sound between the clicks have the spacing, too? Of each train with one the strongest peak 60 ms before its clicks and 60 to 300 ms after them: between.csv

Each command writes over what it wrote into its folder before.
"""

import io
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oregon-seasons"))
import judges  # noqa: E402
import measure  # noqa: E402
import pilot  # noqa: E402
import pulses  # noqa: E402
import weather  # noqa: E402
from fetch import ROOT, outside, pinned, same, save  # noqa: E402

pilot.MEND = True  # one sample in 476 is false on the days of FAULT, ../oregon-seasons/mend.py
FAULT = "2022-01-27", "2022-02-10"
pilot.PINGS |= {("2015-08-03", "2016-07-21"): 2.1500, ("2018-06-25", "2019-06-19"): 1.8808, ("2024-08-22", "2024-12-31"): 1.8808}  # ../oregon-summers/period.txt and period.txt
DEPLOYMENTS = {  # first day, number and serial number of the hydrophone, by OOI's list of deployments. Each recording lies between the begin and the end of its deployment
    "2015-08-03": (2, "ATOSU-58324-00013"),
    "2016-07-22": (3, "ATOSU-58324-00015"),
    "2017-08-10": (4, "ATOSU-58324-00013"),
    "2018-06-25": (5, "ATOSU-58324-00014"),
    "2021-08-23": (8, "ATOSU-58324-00013"),
    "2022-08-20": (9, "ATOSU-58324-00015"),
    "2023-08-29": (10, "ATOSU-58324-00013"),
    "2024-08-22": (11, "ATOSU-58324-00015"),
}
MOST = 300.01  # seconds of sound in a file
WIND = {  # https://www.ndbc.noaa.gov/data/historical/stdmet/BUOYhYEAR.txt.gz. 46050 is Stonewall Bank, 46 km away. 46098 lies about 1 km from the station, has no wind before October 2016 and gaps after it
    46050: {
        2015: "bf9974d21456b45c1af12c42a4cccf014b642026961d367205b1f284e66cb1d8",
        2016: "233dc196f08f3376a6320fab5668b2e46a602e067e31187de64d6a9b5035763d",
        2017: "63a615a917df4db51bb84fd133c44d28311a5b9dd078d5eb1934720d49110c58",
        2018: "b4fc80bb9a833311c1dbf5442986afc9e8e72ca695750817aa805089bf331420",
        2019: "f5e7b9332f0023142a7c358e3eb9803b234c4cad24db2abe4ae82010a86dafc6",
        2021: "c1683c3f449da0fc08b2615d7b2ecf93603f48e419e33a19888c2452b8f0877b",
        2022: "69c48ea8fb00d4f2c5964b0d9d115e7698ebecc0b1d1c961ad356fb4da95ae45",
        2023: "2c037515dda1c2ce2eccd2495afeeff324943cda5b9880465ebb6e2b8e824f55",
        2024: "31f64cb2254ee207960676006774259be331a63ee38669d70aa509a73bb5e1fd",
    },
    46098: weather.PINS | {2018: "e67b948c0745b54096560a8d3eb7ba242fa37fcc027f6c3fa62928e1e8eb6016", 2019: "9daa9fb670724e98659c323c3b08cc166a4663b323453b777070115d263b71f0", 2024: "d3590489c987ef40c12f981477870ba8115597a6f1bc2f5fdc01e33eb1cb89fc"},
}
OTHER = "other or more sound than five minutes of this hydrophone"
MODELS = "gpt_6_3_astra", "claude_fable_5_2"  # the columns with what each says of a picture of the recording: sperm whale, not, cannot tell, or nothing if it was not shown
WHOLE = ["train", "knocks", "trains", "clicks", "mended", "counts", "marked", "with_spacing", "included_in_day", "gaps", "back", "clipped"]
COLUMNS = """begin_utc date_utc oregon_date sun_deg deployment hydrophone state counts included_in_day marked with_spacing gpt_6_3_astra claude_fable_5_2 knocks trains loudest_db longest_s clicks floor_db
    wind_46050_m_s wind_46050_min wind_46098_m_s wind_46098_min seconds gaps gap_s packets_out_of_time clipped ping_s ping_in mended read_before_for other_recordings_of_the_day_read_for file""".split()
STATION = 44.3695, -124.9537  # degrees north and east, OOI's list of deployments


def streams(path):
    """What the file holds: stations and channels, rates, and seconds of sound"""
    import obspy

    parts = obspy.read(str(path), headonly=True)
    return sorted({f"{q.stats.station} {q.stats.channel}" for q in parts}), sorted({q.stats.sampling_rate for q in parts}), sum(q.stats.npts for q in parts) / pilot.FS


def alone(who, rate, seconds):
    return who == ["HYEA1 YDH"] and rate == [float(pilot.FS)] and seconds <= MOST


def state(row):
    """What can be said of a recording of five minutes of this hydrophone. row: as measure.one gives it"""
    return "short" if row["seconds"] < pilot.WHOLE else "ping not found" if np.isnan(row["ping_s"]) else "knocking" if row["knocks"] else "usable"


def run(raw, out, k=0, n=1, name="grid.csv"):
    q, pins, out = pd.read_csv(HERE / name), pinned(HERE / name), outside(out)
    out.mkdir(parents=True, exist_ok=True)
    for r in q.iloc[int(k) :: int(n)].itertuples():
        stem = f"{r.date}T{r.time[:5].replace(':', '')}"
        path = out / f"{stem}.csv"
        if path.exists():
            continue
        sound = same(raw / r.file.replace(":", ""), pins[r.file])
        who, rate, seconds = streams(sound)
        row = dict(streams="+".join(who), seconds=round(seconds, 2))
        if not alone(who, rate, seconds):
            row |= dict(state=OTHER)
        else:
            row |= measure.one(sound, out, stem)
            row["state"] = state(row)
        pd.DataFrame([row | dict(sha256=pins[r.file])]).to_csv(path.with_suffix(".part"), index=False)
        path.with_suffix(".part").rename(path)
        print(stem, flush=True)


def sun(utc):
    """Degrees of the sun above the horizon at the station, by the short formula of the Astronomical Almanac, good to 0.01 degree. No bending of the light by the air"""
    days = (utc - pd.Timestamp("2000-01-01 12:00", tz="UTC")).dt.total_seconds() / 86400
    mean, anomaly = np.radians(280.460 + 0.9856474 * days), np.radians(357.528 + 0.9856003 * days)
    along, tilt = mean + np.radians(1.915 * np.sin(anomaly) + 0.020 * np.sin(2 * anomaly)), np.radians(23.439 - 0.0000004 * days)
    north, east = np.arcsin(np.sin(tilt) * np.sin(along)), np.arctan2(np.cos(tilt) * np.sin(along), np.cos(along))
    turn = np.radians(15 * (18.697374558 + 24.06570982441908 * days) + STATION[1]) - east
    here = np.radians(STATION[0])
    return np.degrees(np.arcsin(np.sin(here) * np.sin(north) + np.cos(here) * np.cos(north) * np.cos(turn)))


def before(q):
    """Which recordings, and which other recordings of the same UTC day, had we or others here read for whales before this table?"""
    lists = {
        "T-1778": "oregon-pair/files.csv",
        "T-2782": "oregon-ends/inputs.csv.gz",
        "T-5004": "oregon-seasons/slots.csv",
        "T-5004, winter and summer": "oregon-seasons/winter.csv",
        "T-5004, test of hearing": "oregon-seasons/tried.csv",
        "T-5004, a person's marks": "oregon-seasons/analyst.csv",
        "T-5040": "oregon-summers/files.csv",
        "season.md": "oregon-days/season.csv",
    }
    same, day = pd.Series("", q.index), pd.Series("", q.index)
    for name, path in lists.items():
        k = pd.read_csv(HERE.parent / path)
        if "date" not in k:
            k = k.file.str.extract(r"(?P<date>\d{4}-\d\d-\d\d)T(?P<time>\d\d:\d\d)")
        at = set(zip(k.date, k.time.str[:5]))
        here = pd.Series([v in at for v in zip(q.date, q.time.str[:5])], q.index)
        others = q.date.map(pd.Series([d for d, _ in at]).value_counts()).fillna(0) - here
        same[here] += "; " + name
        day[others > 0] += "; " + name
    return same.str[2:], day.str[2:]


def reviewed():
    """What the two AI models have said of the pictures of recordings, in all rounds: of all that are marked, and of some others. Of the days of FAULT only what they said of the mended sound"""
    old = [pd.read_csv(HERE.parent / "oregon-seasons" / f"{n}.csv") for n in ("judged", "judged-rest", "winter-judged", "winter-judged-rest", "winter-judged-mended")]
    old[2:4] = [k[~k.date.between(*FAULT)] for k in old[2:4]]
    k = pd.concat([*old, *(pd.read_csv(f) for f in (HERE / "season-judged.csv", HERE / "days-judged.csv") if f.exists())])
    assert not k.duplicated(["date", "time"]).any() and k[["a", "b"]].isin(judges.ANSWERS).all(axis=None)
    return k[["date", "time", "yes", "a", "b"]]


def draw(raw, out, blind):
    t = pd.read_csv(HERE / "recordings.csv")
    t = t.assign(date=t.date_utc, time=t.begin_utc.str[11:19], yes=(t.marked == 1).astype(int), season=t.date_utc.str[:7], odd=0)
    new = t[(t.yes == 1) & t[MODELS[0]].isna()]
    rest, r = t[(t.yes == 0) & (t.counts == 1) & (t.read_before_for.fillna("") == "")], np.random.default_rng(534)
    odd = (rest.knocks == 1) | (rest.clicks >= pilot.DENSE)
    none = [g.sample(24, random_state=int(r.integers(1 << 30))).assign(odd=n) for n, g in enumerate((rest[(rest.trains == 0) & ~odd], rest[odd]))]
    judges.tell.SLOTS = "../oregon-days/grid"
    judges.pictures(pd.concat([new, *none]).sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True), raw, out, blind, "key-days.csv")


def alike(raw, out, blind):
    """Of a marked recording the reviewers see the loudest train that the program has found, of another the 40 loudest sounds. Here both are cut as if no train had been found"""
    t = pd.read_csv(HERE / "recordings.csv")
    t = t.assign(date=t.date_utc, time=t.begin_utc.str[11:19], season=t.date_utc.str[:7], odd=t.marked, yes=0)
    r = np.random.default_rng(535)
    some = pd.concat([t[t.marked == v].sample(60, random_state=int(r.integers(1 << 30))) for v in (1, 0)])
    judges.tell.SLOTS = "../oregon-days/grid"
    judges.pictures(some.sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True), raw, out, blind, "key-alike.csv")


def told(out, a, b):
    k = pd.read_csv(out / "key-alike.csv")
    said = [pd.read_csv(f).set_index("number").answer.str.strip() for f in (a, b)]
    assert all(v.index.is_unique and set(v.index) == set(k.number) and v.isin(judges.ANSWERS).all() for v in said), "an answer is missing, or one too many"
    k = pd.DataFrame(dict(begin_utc=k.date + "T" + k.time + "Z", marked=k.odd.astype(int))).assign(**{m: k.number.map(v) for m, v in zip(MODELS, said)})
    save(k.sort_values("begin_utc"), "alike.csv")


def by_day(t, archive):
    """A row for each day of the archive, UTC. A day has an answer if two of its recordings count"""
    yes = (t.marked == 1).astype(int)
    q = pd.DataFrame(dict(date_utc=t.date_utc, one=1, counted=t.counts, knocking=(t.state == "knocking").astype(int), marked=yes, both=yes * t[list(MODELS)].eq(judges.ANSWERS[0]).all(axis=1), spacing=(t.with_spacing == 1).astype(int)))
    g = q.groupby("date_utc").agg(recordings_read=("one", "sum"), recordings_counted=("counted", "sum"), knocking=("knocking", "sum"), marked=("marked", "sum"), marked_and_both_models=("both", "sum"), with_spacing=("spacing", "sum"))
    d = archive.rename(columns=dict(date="date_utc"))[["date_utc", "state"]].merge(g.astype(float).reset_index(), how="left", on="date_utc")
    mine = d.state == "read"
    d.loc[mine, "state"] = np.where(d.recordings_counted[mine] >= 2, "answer", "fewer than two recordings that count")
    d.loc[d.state != "answer", ["marked", "marked_and_both_models", "with_spacing"]] = np.nan
    day = pd.to_datetime(d.date_utc)
    minutes = (day - day.dt.to_period("Q").dt.start_time).dt.total_seconds() / 60
    d.insert(2, "recordings_scheduled", ((minutes + 1440 - 1) // 520 - (minutes - 1) // 520).astype(int))  # how many of the grid fall on this day, sound or not
    return d.assign(percent_marked=100 * d.marked / d.recordings_counted, percent_with_spacing=100 * d.with_spacing / d.recordings_counted)


def by_month(d):
    """Every month from the first to the last, also those without an answer. For the marks three shares that are not the same: of the recordings of a day and then the mean of the days, of all recordings, and of the days with a mark in any recording"""
    k = d[d.state == "answer"]
    k = k.assign(month=k.date_utc.str[:7], days=1, days_marked=(k.marked > 0).astype(int), days_with_spacing=(k.with_spacing > 0).astype(int))
    whole = ["days", "recordings_counted", "knocking", "marked", "marked_and_both_models", "with_spacing", "days_marked", "days_with_spacing"]
    m = k.groupby("month")[whole].sum()
    m["percent_marked_mean_of_the_days"] = k.groupby("month").percent_marked.mean()
    m["percent_marked_of_recordings"], m["percent_marked_of_days"], m["percent_with_spacing_of_recordings"] = 100 * m.marked / m.recordings_counted, 100 * m.days_marked / m.days, 100 * m.with_spacing / m.recordings_counted
    m = m.reindex(sorted(set(d.date_utc.str[:7]))).rename_axis("month").reset_index()
    m[whole] = m[whole].astype("Int64")
    return m


def summaries(t):
    """days.csv and months.csv from the recordings"""
    d = by_day(t, pd.read_csv(HERE / "archive.csv"))
    m = by_month(d)
    whole = ["recordings_read", "recordings_counted", "knocking", "marked", "marked_and_both_models", "with_spacing"]
    d[whole] = d[whole].astype("Int64")
    return d.round(dict(percent_marked=1, percent_with_spacing=1)), m.round(1)


def trains(t, out):
    """A row for each train of clicks that passes the rule, also where the station knocks and the recording is not marked, or where the recording gives no answer. The seconds count from the first sample, gaps in the file not added"""
    rows, a, b = [], 256 - pilot.BEFORE, 256 + pilot.AFTER  # measure.one keeps 256 samples before each click
    fade = np.sin(np.linspace(0, np.pi / 2, pilot.EDGE)) ** 2
    fade = np.r_[fade, np.ones(b - a - 2 * len(fade)), fade[::-1]].astype("f4")
    for r in t[t.trains > 0].itertuples():
        with np.load(out / f"{r.date}T{r.time[:5].replace(':', '')}.npz") as z:
            train, sample, win = z["train"], z["sample"], z["window"].astype("f4")
        assert train.max() + 1 == r.trains
        inside = win[:, a : a + 8].any(axis=1) & win[:, b - 8 : b].any(axis=1)  # pilot.cut leaves out a click cut off by the end of the file
        level = [float(np.median(pilot.loud(win[(train == k) & inside, a:b] * fade))) for k in range(int(r.trains))]  # as judges.shown takes the train for its picture
        assert abs(max(level) - r.loudest_db) < 0.1, r.begin_utc
        for k in range(int(r.trains)):
            at, m = sample[train == k] / pilot.FS, dict(zip(pulses.COLUMNS, pulses.measure(win[train == k])))
            row = dict(begin_utc=r.begin_utc, state=r.state, marked=r.marked, train=k + 1, first_click_s=round(at[0], 2), last_click_s=round(at[-1], 2), clicks=len(at), middle_gap_s=round(float(np.median(np.diff(at))), 3), level_db=round(level[k], 1))
            row |= dict(shown_to_models=int(r.marked == 1 and k == np.argmax(level)), loud_clicks=m["loud_clicks"], spacing_ms=round(m["spacing_ms"], 3)) | {f"peak_{c}": round(m[c], 3) for c in ("all_ms", "odd_ms", "even_ms", "first_ms", "last_ms")}
            rows.append(row | dict(deployment=r.deployment, url=ROOT + r.date.replace("-", "/") + "/" + r.file))
    q = pd.DataFrame(rows)
    return q.assign(marked=q.marked.astype("Int64"))


def table(out, buoy):
    q, pins = pd.read_csv(HERE / "grid.csv"), pinned(HERE / "grid.csv")
    rows = [pd.read_csv(out / f"{r.date}T{r.time[:5].replace(':', '')}.csv") for r in q.itertuples()]  # stops if one is missing
    assert all(len(x) == 1 and x.sha256[0] == pins[f] for x, f in zip(rows, q.file)), "a row of OUT is not from the file of the list"
    t = pd.concat([q, pd.concat(rows, ignore_index=True)], axis=1)
    read = t.state != OTHER
    assert t.state.isin(["usable", "knocking", "short", "ping not found", OTHER]).all() and t[read][["train", "knocks", "clicks", "trains", "floor_db"]].notna().all(axis=None), "an answer is missing"
    t["counts"] = t.state.isin(["usable", "knocking"]).astype(int)
    t["marked"] = np.where(t.counts == 1, ((t.state == "usable") & (t.train == 1)).astype(int), np.nan)
    t["included_in_day"] = t.counts * (t.groupby("date").counts.transform("sum") >= 2)
    t = t.merge(reviewed(), how="left", on=["date", "time"]).rename(columns=dict(zip("ab", MODELS)))
    assert (t.yes.isna() | (t.yes == t.marked)).all(), "a model has seen it as something else than what it is now"
    begin = pd.to_datetime(t.date + " " + t.time).dt.tz_localize("UTC")
    t["begin_utc"], t["date_utc"], t["oregon_date"] = begin.dt.strftime("%Y-%m-%dT%H:%M:%SZ"), t.date, begin.dt.tz_convert("America/Los_Angeles").dt.strftime("%Y-%m-%d")
    t["sun_deg"] = sun(begin).round(1)
    t["deployment"], t["hydrophone"] = zip(*(DEPLOYMENTS[max(s for s in DEPLOYMENTS if s <= d)] for d in t.date))
    middle = pd.DatetimeIndex(begin.dt.tz_localize(None) + pd.Timedelta(seconds=150))
    for name, years in WIND.items():
        w = weather.buoy(buoy, years, name)
        at = w.index.get_indexer(middle, method="nearest", tolerance=pd.Timedelta("30min"))
        t[f"wind_{name}_m_s"] = np.where(at >= 0, w.to_numpy()[at], np.nan)
        t[f"wind_{name}_min"] = np.where(at >= 0, (w.index[at] - middle) / pd.Timedelta("1min"), np.nan)
    t["read_before_for"], t["other_recordings_of_the_day_read_for"] = before(t)
    k = trains(t, out)
    save(k, "trains.csv")
    large = set(k.begin_utc[(k.marked == 1) & (k.spacing_ms >= pulses.LARGE)])
    t["with_spacing"] = np.where(t.counts == 1, t.begin_utc.isin(large).astype(int), np.nan)
    t[WHOLE] = t[WHOLE].astype("Int64")
    t = t.rename(columns={"back": "packets_out_of_time"})[COLUMNS]
    save(t, "recordings.csv")
    t = pd.read_csv(io.StringIO(t.to_csv(index=False)))  # from here on as whoever reads the file has it, and as `again` does
    for name, k in zip(("days.csv", "months.csv"), summaries(t)):
        save(k, name)
    said(t)
    for name in ("slots", "winter"):  # the same recordings, read twice
        old = pd.read_csv(HERE.parent / "oregon-seasons" / f"{name}-files.csv").assign(begin_utc=lambda v: v.date + "T" + v.time + "Z").merge(t, on="begin_utc", suffixes=("_then", ""))
        print(f"{name}: {len(old)} recordings of the grid were read in this count, another answer now in {int(((old.train * (1 - old.knocks_then)) != old.marked.fillna(-1)).sum())}")


def said(t):
    """What the page says of the recordings and of the two models"""
    print(t.state.value_counts().to_string())
    word = judges.ANSWERS[0]
    odd = (t.knocks == 1) | (t.clicks >= pilot.DENSE)
    for name, k in (("marked", t.marked == 1), ("marked, with a spacing of 5 to 10 ms", t.with_spacing == 1), ("not marked, no train and few clicks", (t.marked == 0) & ~odd), ("not marked, although there is knocking or many clicks", (t.marked == 0) & odd)):
        a, b = (t[m][k & t[m].notna()] == word for m in MODELS)
        print(f"{name}: {k.sum()} recordings, seen by both models {len(a)}, both say sperm whale {(a & b).sum()}, one of them {(a ^ b).sum()}")


def again():
    """The two summaries once more, from the table that is here, and whether the trains fit it"""
    t = pd.read_csv(HERE / "recordings.csv")
    assert not t.begin_utc.duplicated().any() and t[list(MODELS)][t.marked == 1].isin(judges.ANSWERS).all(axis=None), "a recording stands there twice, or a marked one has not been seen by both models"
    for name, k in zip(("days.csv", "months.csv"), summaries(t)):
        assert k.to_csv(index=False) == (HERE / name).read_text(), f"{name} is not what recordings.csv gives"
        print(name, "is what recordings.csv gives:", len(k), "rows")
    k, r = pd.read_csv(HERE / "trains.csv"), t.set_index("begin_utc")
    five = k[[f"peak_{c}_ms" for c in ("all", "odd", "even")]]
    fits = {
        "a train stands there twice": not k.duplicated(["begin_utc", "train"]).any(),
        "another number of trains": (r.trains.fillna(0).sub(k.groupby("begin_utc").size(), fill_value=0) == 0).all(),
        "another state or mark": (k.state == k.begin_utc.map(r.state)).all() and k.marked.fillna(-1).eq(k.begin_utc.map(r.marked).fillna(-1)).all(),
        "a spacing that its readings do not give": (k.spacing_ms.notna() == ((np.ptp(five, axis=1) < pulses.w.AGREE) & (five.peak_all_ms <= pulses.w.HIGH)))[abs(np.ptp(five, axis=1) - pulses.w.AGREE) > 0.002].all()
        and k.spacing_ms.dropna().eq(five.peak_all_ms[k.spacing_ms.notna()]).all(),
        "another answer on the spacing": set(k.begin_utc[(k.marked == 1) & (k.spacing_ms >= pulses.LARGE)]) == set(t.begin_utc[t.with_spacing == 1]),
        "not one train of a marked recording shown to the models, the loudest": k[k.marked == 1].groupby("begin_utc").shown_to_models.sum().eq(1).all()
        and k.shown_to_models.sum() == (t.marked == 1).sum()
        and (k.level_db >= k.groupby("begin_utc").level_db.transform("max"))[k.shown_to_models == 1].all(),
    }
    assert all(fits.values()), "trains.csv: " + "; ".join(n for n, v in fits.items() if not v)
    print("trains.csv fits:", len(k), "trains of", k.begin_utc.nunique(), "recordings")


def one(begin, folder):
    """The 20 seconds with most clicks of the loudest train, a triangle over each of them, or with most of the 40 loudest sounds if there is no train"""
    import types

    import scipy.signal
    from fetch import known
    from scipy.io import wavfile

    q, folder = pd.read_csv(HERE / "grid.csv"), outside(folder)
    r = q[q.date + "T" + q.time.str[:8] + "Z" == str(begin)].iloc[0]
    stem = f"{r.date}T{r.time[:5].replace(':', '')}"
    folder.mkdir(parents=True, exist_ok=True)
    sound = known(HERE / "grid.csv", folder, r)
    who, rate, seconds = streams(sound)
    if not alone(who, rate, seconds):
        raise SystemExit(f"{begin}: no answer, {OTHER}: {who}, {seconds:.1f} s")
    row = measure.one(sound, folder, stem)
    if state(row) not in ("usable", "knocking"):
        raise SystemExit(f"{begin}: no answer, {state(row)}")
    x, yes = pilot.read(sound)[0], int(state(row) == "usable" and row["train"])
    clicks, start = judges.shown(x, types.SimpleNamespace(yes=yes, date=r.date, time=r.time), folder)
    judges.picture(x, clicks, start, folder / f"{stem}.png", mark=True)
    y = scipy.signal.sosfiltfilt(scipy.signal.butter(4, (1500, 15000), "band", fs=pilot.FS, output="sos"), x[int(start * pilot.FS) : int((start + judges.PIECE) * pilot.FS)])[::2]
    wavfile.write(folder / f"{stem}.wav", pilot.FS // 2, (0.9 * 32767 * y / np.abs(y).max()).astype("i2"))
    print(
        f"{begin}: {'marked' if yes else 'not marked, whatever else is heard, because the station knocks' if row['knocks'] else 'not marked'}. Written into {folder}: {stem}.png and {stem}.wav, 20 seconds from second {start:.1f}, with {len(clicks)} of the sounds marked"
    )


def knocks(raw):
    """The measure of ../oregon-seasons/pulses.py on sounds that are no whale: loud, short, and near"""
    t, pins, rows = pd.read_csv(HERE / "recordings.csv"), pinned(HERE / "grid.csv"), []
    for r in t[t.state == "knocking"].sample(60, random_state=535).sort_values("begin_utc").itertuples():
        x = pilot.read(same(raw / r.file.replace(":", ""), pins[r.file]))[0]
        at, level = pilot.hear(x, pilot.ping(r.date_utc))[:2]
        at = np.sort((at[np.argsort(level)[-40:]] * pilot.FS).astype(int))
        rows.append((r.begin_utc, *pulses.measure(np.pad(x, 2048)[at[:, None] + 2048 + np.arange(-256, 1408)].astype("f4"))))
    k = pd.DataFrame(rows, columns=["begin_utc", *pulses.COLUMNS]).round(3)
    save(k, "knocks.csv")


def between(raw, out):
    """A hum with overtones would give the same number where no click is. The strongest peak of the mean cepstrum of all windows of one place, odd and even ones not asked to agree. Windows with another loud click are left out, fainter ones and echoes of the click itself are not"""
    t, k, pins = pd.read_csv(HERE / "recordings.csv").set_index("begin_utc"), pd.read_csv(HERE / "trains.csv"), pinned(HERE / "grid.csv")
    rows, w = [], pulses.w
    for b, g in k[(k.marked == 1) & (k.spacing_ms >= pulses.LARGE)].groupby("begin_utc"):
        x = pilot.read(same(raw / t.file[b].replace(":", ""), pins[t.file[b]]))[0]
        with np.load(out / f"{b[:16].replace(':', '')}.npz") as z:
            train, sample, win = z["train"], z["sample"], z["window"].astype("f4")
        for r in g.itertuples():
            at = sample[train == r.train - 1][pulses.level(win[train == r.train - 1], 330) > w.LOUD]
            row = dict(begin_utc=b, train=r.train, spacing_ms=r.spacing_ms)
            for ms in (-60, 60, 120, 200, 300):
                i = at + ms * pilot.FS // 1000
                v = np.pad(x, 2048)[i[(i > 0) & (i < len(x)), None] + 2048 + np.arange(-256, 1408)].astype("f4")
                v = v[pulses.level(v, 1400) < w.LOUD]
                row |= {f"windows_{ms}_ms": len(v), f"peak_{ms}_ms": round(float(w.peak(pulses.cepstra(v).mean(axis=0))), 3) if len(v) >= w.CLICKS // 2 else np.nan}
            rows.append(row)
    save(pd.DataFrame(rows), "between.csv")


def wind(buoy):
    """NOAA's files, each held against its SHA-256 when it is read"""
    import urllib.request

    outside(buoy).mkdir(parents=True, exist_ok=True)
    for name, years in WIND.items():
        for year in years:
            file = f"{name}h{year}.txt.gz"
            if not (buoy / file).exists():
                urllib.request.urlretrieve(f"https://www.ndbc.noaa.gov/data/historical/stdmet/{file}", buoy / file)
            print(file)


if __name__ == "__main__":
    todo = {
        "again": again,
        "one": one,
        "wind": wind,
        "run": lambda raw, out, k=0, n=1: run(raw, out, str(k), str(n)),
        "table": table,
        "draw": draw,
        "judged": lambda out, a, b: judges.answers(out, a, b, "key-days.csv", "days-judged.csv"),
        "alike": alike,
        "told": told,
        "knocks": knocks,
        "between": between,
    }
    todo[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))

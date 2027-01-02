"""One row for each date from 1 August 2015 to 1 December 2026, in UTC: the hydrophone, the sound, and what the counts found. An empty field means not measured, never zero

python3 every_day.py files                          files.csv: the files of sound that MBARI has for these dates, asked from their bucket
python3 every_day.py make IN TABLES OUT SCAN...     every-day.csv, after the counts
python3 every_day.py check                          the same with made-up inputs, nothing of ours is opened

IN     the folder with presence.csv and recording_time.mat of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4
TABLES the folder with a table of finds for each day of 2016 and of 2023 to 2026, made by ../monterey-2016/tables.py
OUT    the folder with a file for each of these days, made by ../monterey-stay/stay.py pull and ../monterey-lengths/lengths.py pull
SCAN   one folder or more of ../monterey-2016/scan.py. A day that is in two of them stops the program

The columns:
hydrophone          1 to June 2017, 2 to August 2024, 3 from April 2025, empty while none was in the water
sound               counted, no file, or not counted: a file of a day in August or November 2024 or April 2025 on which the hydrophone was not on the sea floor, or not all day. What was found is empty if it is not `counted`
bytes               of MBARI's file, 4,147,200,332 for a whole day
finds_of            whose finds are counted: `authors`, the tables of Oestreich and others 2024, or `our scan`, made by our copy of their detector. The settings are those of their Table S3 for both
hours               of sound. For our scans also stretches, the number of pieces of 2.000375 s with sound: 41,393 or more are 23 hours, which the count on El Niño asks for
noise               the middle of the detector's noise levels, 1,400 to 4,000 Hz, dB without a reference, only for our scans
finds, rows         of the detector, and rows of even distances by the rule of Oestreich and others 2024
                    A row: six distances or more between one find and the next are the same, rounded to a quarter of a second, and lie between 0.5 and 2 s. Those under 0.4 s are left out
rows_on_a_clock     rows that keep the beat of a clock, minutes_with_a_clock the minutes with such a beat (../monterey-2016/clocks.py)
whales              1 if the day has a row, by the settings of Table S3 in all years, 2016 too. It does not ask for a train
trains, pace_s      even trains of 20 clicks or more, and the mean time from click to click. Another rule, that of ../monterey_pace.py: from 0.35 to 2.5 s, the distance may drift slowly,
                    other finds may lie between, the train stands alone and does not keep the beat of a machine. So 567 days have a row and no train. Three have a train and no row: 19 July 2018, 7 May and 24 August 2023
fetched             trains whose sound was fetched to measure the time between the pulses, at most 24 of a day. Empty for the days on which nobody tried: 10 to 31 December 2018 and 31 December 2022
loud                those with 16 loud clicks or more. The others cannot be measured. with_spacing those of them that have a time between the pulses, large those with 7 ms or more
visit               days with trains and no more than one day without between them have one number
used_before         what the date had been used for before the counts of December 2026: the paper, or our T-4915 (days with whales in 2016), T-5004 (days with whales) and T-2734 (killer whales, with another detector, and the minutes with sperm whales round their calls)
"""

import pathlib
import re
import sys
import tempfile
import urllib.request

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
for folder in ("monterey-sizes", "monterey-lengths", "monterey-stay", "monterey-2016", "monterey-days"):
    sys.path.insert(0, str(HERE.parent / folder))
DATES = pd.date_range("2015-08-01", "2026-12-01").strftime("%Y-%m-%d")
WATER = {1: ("2015-08-01", "2017-06-12"), 2: ("2017-06-13", "2024-08-07"), 3: ("2025-04-10", "2026-12-01")}
BUCKET = "https://pacific-sound-16khz.s3.us-west-2.amazonaws.com/?list-type=2&prefix={}/{:02d}/"
LARGE, CLICKS = 7, 16
TRIED = ("2015-08-01", "2018-12-09"), ("2019-01-01", "2022-12-30")  # the days of the paper whose trains T-4622 has fetched, 2016 left out


def files():
    out = []
    for m in pd.period_range("2015-08", "2026-12", freq="M"):
        text = urllib.request.urlopen(BUCKET.format(m.year, m.month), timeout=60).read().decode()
        if "<IsTruncated>false" not in text:
            raise SystemExit(f"the list of {m} is cut")
        for one in re.findall(r"<Contents>(.*?)</Contents>", text, re.S):
            k = re.search(r"<Key>\d{4}/\d\d/MARS-(\d{4})(\d\d)(\d\d)T000000Z-16kHz\.wav</Key>", one)
            if k:
                out.append(("-".join(k.groups()), int(re.search(r"<Size>(\d+)", one)[1]), re.search(r"<ETag>(?:&quot;)?([^&<]*)", one)[1], re.search(r"<LastModified>([^<]*)", one)[1]))
    q = pd.DataFrame(out, columns=["date", "bytes", "etag", "last_modified"])
    q = q[q.date.isin(DATES)]
    if q.date.duplicated().any():
        raise SystemExit("two files of one date")
    q.sort_values("date").to_csv(HERE / "files.csv", index=False)
    print(f"{len(q):,} files for {len(DATES):,} dates")


def scanned(folders):
    """What the scans say of each day by itself"""
    import clocks
    import days as y
    import detector as d

    out = {}
    for f in sorted(f for folder in folders for f in pathlib.Path(folder).glob("????-??-??.npz")):
        if f.stem in out:
            raise SystemExit(f"{f.stem} is in two folders")
        with np.load(f) as z:
            t, noise = d.begin(np.sort(z["NEW_start"]), d.NEW), z["NEW_noise"]
        noise = noise[noise > -29]
        rows, ticks, minutes, _ = clocks.judge(t)
        out[f.stem] = dict(
            hours=len(noise) * y.STRETCH / 3600, stretches=len(noise), finds_of="our scan", noise=np.median(noise) if len(noise) else np.nan, finds=len(t), rows=rows, rows_on_a_clock=ticks, minutes_with_a_clock=minutes, whales=int(d.whales(t) > 0)
        )
    return pd.DataFrame.from_dict(out, orient="index")


def paper(folder):
    """The same for the days of the paper but those of 2016, from what is public here and from the authors' hours"""
    import count

    q = pd.read_csv(HERE.parent / "monterey-2016/clocks.csv").set_index("date").rename(columns={"published": "whales", "on_a_clock": "rows_on_a_clock"})
    q["finds"] = pd.read_csv(HERE.parent / "monterey-2016/chance.csv").set_index("date").finds
    q["hours"] = count.hours(folder).reindex(q.index)
    q["finds_of"] = "authors"
    return q.loc[q.index.str[:4] != "2016", ["finds_of", "hours", "finds", "rows", "rows_on_a_clock", "minutes_with_a_clock", "whales"]]


def paces(folder):
    """Even trains and their pace: published for the days of the paper, from our tables for 2016 and the new days"""
    import pace

    old = pd.read_csv(HERE.parent / "monterey-sizes/pace-days.csv").set_index("date")
    new = pd.DataFrame([pace.one(f) for f in sorted(pathlib.Path(folder).rglob("MARS-*.txt"))], columns=["date", "trains", "pace"]).set_index("date")
    return join(old, new).rename(columns={"pace": "pace_s"})


def spacings(folder, out):
    """How many trains of a day were fetched, loud enough and measured. Those of the paper's days are public, the others are read again from the files of the count. A day that was tried and had no train gets zeros"""
    import lengths
    import stay

    old = pd.read_csv(HERE.parent / "monterey-lengths/trains.csv")
    new = lengths.read(stay.tables(pathlib.Path(folder), stay.new()), pathlib.Path(out)).rename(columns={"spacing": "spacing_ms", "loud": "loud_clicks"})
    if set(old.date) & set(new.date):
        raise SystemExit("a day is in both tables of trains")
    q = pd.concat([old, new])
    q = q.assign(fetched=1, loud=q.loud_clicks >= CLICKS, with_spacing=q.spacing_ms.notna(), large=q.spacing_ms >= LARGE).groupby("date")[["fetched", "loud", "with_spacing", "large"]].sum()
    paper = pd.read_csv(HERE.parent / "monterey-sizes/pace-days.csv").date
    tried = [*stay.new(), *(d for d in paper if any(a <= d <= b for a, b in TRIED))]
    if not q.index.isin(tried).all():
        raise SystemExit(f"{q.index[~q.index.isin(tried)][0]} has trains, but nobody had tried it")
    return q.reindex(sorted(tried), fill_value=0)


def join(*parts):
    q = pd.concat(parts)
    if q.index.has_duplicates:
        raise SystemExit(f"{q.index[q.index.duplicated()][0]} comes from two sources")
    return q


def calendar(have, days, pace, spacing, used):
    """have: bytes of the files by date. days: hours, noise, finds, rows, whales of the counted days. The other three belong to counted days only"""
    q = pd.DataFrame(index=pd.Index(DATES, name="date"))
    q["hydrophone"] = pd.Series({d: n for n, (a, b) in WATER.items() for d in DATES if a <= d <= b}, dtype="Int64")
    counted, file, water = q.index.isin(days.index), q.index.isin(have.index), q.hydrophone.notna()
    q["sound"] = np.select([counted, ~file], ["counted", "no file"], "not counted")
    for name, part in (("days", days), ("pace", pace), ("spacing", spacing)):
        if not part.index.isin(q.index[counted]).all():
            raise SystemExit(f"{name}: {part.index[~part.index.isin(q.index[counted])][0]} is no counted day")
    if (counted & ~(file & water)).any():
        raise SystemExit(f"{q.index[counted & ~(file & water)][0]} was counted, but there is no file or no hydrophone")
    if len(gone := q.index[counted & ~q.index.isin(pace.index)]):
        raise SystemExit(f"{len(gone)} counted days have no table of trains, the first is {gone[0]}")
    q["bytes"] = have.astype("Int64")
    q = q.join(days).join(pace).join(spacing)
    short = q.fetched.notna() & (q.fetched != q.trains.clip(upper=24))
    if short.any():
        raise SystemExit(f"{q.index[short][0]} has {q.trains[short].iloc[0]} trains, but {q.fetched[short].iloc[0]} were fetched")
    at = np.flatnonzero((q.trains > 0).to_numpy())
    q["visit"] = pd.Series(np.cumsum(np.r_[True, np.diff(at) > 2]), q.index[at], dtype="Int64")
    q["used_before"] = pd.Series(used)
    whole = ["stretches", "finds", "rows", "rows_on_a_clock", "whales", "trains", "fetched", "loud", "with_spacing", "large"]
    return q.astype({c: "Int64" for c in whole}).round({"hours": 2, "noise": 3, "minutes_with_a_clock": 1, "pace_s": 3})[
        ["hydrophone", "sound", "bytes", "finds_of", "hours", "stretches", "noise", "finds", "rows", "rows_on_a_clock", "minutes_with_a_clock", "whales", "trains", "pace_s", "fetched", "loud", "with_spacing", "large", "visit", "used_before"]
    ]


def before():
    """The days that had been used, so that nobody takes them for new ones"""
    lists = [
        ("Oestreich and others 2024", pd.read_csv(HERE.parent / "monterey-2016/clocks.csv").date),
        ("T-4915", pd.read_csv(HERE.parent / "monterey-2016/2016.csv").date),
        ("T-2734", [d for x in ("development", "test") for d in (HERE.parent / f"killer-whales-monterey/days-{x}.txt").read_text().split()]),
        ("T-5004", pd.read_csv(HERE.parent / "oregon-seasons/monterey-scan.csv").date),
    ]
    q = pd.concat([pd.Series(name, list(days)) for name, days in lists])
    return q.groupby(level=0, sort=False).agg(", ".join).to_dict()


def make(folder, tables, out, *scans):
    have = pd.read_csv(HERE / "files.csv").set_index("date").bytes
    scan = scanned(scans)
    wanted = set((HERE.parent / "monterey-sizes/new-days.txt").read_text().split()) | set((HERE.parent / "monterey-stay/days-2016.txt").read_text().split())
    scan = scan[(scan.index.str[:4] == "2016") | (scan.index >= "2023")]  # some days of other years were scanned for a test of our copy, the paper has them
    if wanted != set(scan.index):
        raise SystemExit(f"{len(wanted ^ set(scan.index))} days are missing in the scans or too many, the first is {min(wanted ^ set(scan.index))}")
    q = calendar(have, join(paper(pathlib.Path(folder)), scan), paces(tables), spacings(tables, out), before())
    q.to_csv(HERE / "every-day.csv")
    print(f"{len(q):,} dates: " + ", ".join(f"{k} {v:,}" for k, v in q.sound.value_counts().items()))
    print(q[q.sound == "counted"].groupby(q.index[q.sound == "counted"].str[:4]).agg(days=("whales", "size"), hours=("hours", "sum"), with_whales=("whales", "sum"), trains=("trains", "sum"), large=("large", "sum")).to_string())


def check():
    """Made-up days: is each kind of gap told apart, is nothing measured never zero, does the table alone say which days have 23 hours, and does the program stop where it must?"""
    import days as y

    r = np.random.default_rng(0)
    days = pd.Index([d for d in DATES if any(a <= d <= b for a, b in WATER.values())][::3])
    have, n = pd.Series(4147200332, [*days, "2024-08-20"]), len(days)
    stretches = np.where(days >= "2023", r.choice([y.FULL - 9, y.FULL - 1, y.FULL, 43192], n), np.nan)  # the first two are 23.00 hours when rounded, and too few
    one = pd.DataFrame(
        dict(finds_of="made up", hours=np.where(days >= "2023", stretches * y.STRETCH / 3600, 24.0), stretches=stretches, noise=np.where(days >= "2023", 1.0, np.nan), finds=r.integers(0, 9, n), rows=0, rows_on_a_clock=0, minutes_with_a_clock=0.0, whales=0),
        days,
    )
    pace = pd.DataFrame(dict(trains=r.integers(0, 40, n) * r.integers(0, 2, n), pace_s=0.9), days)
    tried = days[(days < "2018-12-10") | (days > "2018-12-31")]
    spacing = pd.DataFrame(dict(fetched=pace.trains[tried].clip(upper=24), loud=0, with_spacing=0, large=0), tried)
    q = calendar(have, one, pace, spacing, {days[0]: "x"})
    assert len(q) == 4141 and q.index[0] == "2015-08-01" and q.index[-1] == "2026-12-01"
    assert q.sound["2024-08-20"] == "not counted" and q.sound["2015-08-03"] == "no file" and q.sound["2024-12-24"] == "no file" and q.sound.value_counts()["not counted"] == 1
    assert q.hydrophone["2017-06-12"] == 1 and q.hydrophone["2017-06-13"] == 2 and q.hydrophone["2024-08-07"] == 2 and pd.isna(q.hydrophone["2024-08-08"]) and pd.isna(q.hydrophone["2025-04-09"]) and q.hydrophone["2025-04-10"] == 3
    off = q[q.sound != "counted"].drop(columns=["hydrophone", "sound", "bytes", "used_before"])
    on, counts = q[q.sound == "counted"], ["fetched", "loud", "with_spacing", "large"]
    assert off.isna().all().all() and on[["finds", "trains", "whales"]].notna().all().all() and on.noise[on.index < "2023"].isna().all() and on.stretches[on.index < "2023"].isna().all()
    assert on.loc[on.index.isin(tried), counts].notna().all().all() and on.loc[~on.index.isin(tried), counts].isna().all().all() and (~on.index.isin(tried)).sum() == len(days) - len(tried) > 0
    assert on.visit[on.trains == 0].isna().all() and on.visit[on.trains > 0].notna().all()
    with tempfile.TemporaryDirectory() as t:  # what is read again is what was written
        q.to_csv(pathlib.Path(t) / "x.csv")
        again = pd.read_csv(pathlib.Path(t) / "x.csv", index_col="date")
        assert again.finds.isna().sum() == q.finds.isna().sum() and (again.finds.dropna() == q.finds.dropna().astype(float)).all()
        assert ((again.stretches >= y.FULL)[days] == (stretches >= y.FULL)).all() and (again.hours[days][stretches == y.FULL - 1] == 23).all()
    fewer = spacing.copy()
    fewer.loc[pace.trains[tried].idxmax(), "fetched"] = 1
    for wrong in (
        lambda: calendar(have, one, pace.drop(days[5]), spacing, {}),
        lambda: calendar(have.drop(days[5]), one, pace, spacing, {}),
        lambda: join(one, one[:1]),
        lambda: calendar(have, one.drop(days[5]), pace, spacing, {}),
        lambda: calendar(have, one, pace, fewer, {}),
    ):
        try:
            wrong()
        except SystemExit as e:
            print("stops:", e)
        else:
            raise AssertionError("it did not stop")
    print("all right")


if __name__ == "__main__":
    {"files": files, "make": make, "check": check}[sys.argv[1]](*sys.argv[2:])

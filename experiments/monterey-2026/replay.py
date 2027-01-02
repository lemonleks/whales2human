"""All four counts again from the tables of this folder, without sound

python3 replay.py write TABLES OUT    after both counts: trains.csv.gz, every train of the 1,506 days that was fetched, with all digits
python3 replay.py days                what ../monterey-days/days.py told, from every-day.csv, and a line that was added after the count
python3 replay.py quiet               the controls of quiet-until-2024.csv and quiet-from-2025.csv: stretches of 40 s, five by lot of each of 162 and 148 days without an even train. They are a sample, not all such days.
                                      Told of those with 16 loud sounds or more: all of them as planned, and those on days without a row, too
python3 replay.py rules [TABLES ...]  on how many days the rule for rows and the rule for trains agree, and each day with a train and no row. With folders of tables also why
python3 replay.py pace                what ../monterey-sizes/pace.py told of the new days, from new-pace.csv
python3 replay.py lengths             what ../monterey-lengths/lengths.py told of 2023 to 2026, from trains.csv.gz
python3 replay.py stay                what ../monterey-stay/stay.py told of 2016 and 2023 to 2026, from trains.csv.gz

date, begin_s and end_s of the train, pace_s from click to click, loud_clicks, and spacing_ms from pulse to pulse. Empty: fewer than 16 loud clicks, or no spacing that the odd and the even clicks share. A day that is missing had no even train, see every-day.csv.
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
for folder in ("monterey-sizes", "monterey-lengths", "monterey-stay", "monterey-2016", "monterey-days"):
    sys.path.insert(0, str(HERE.parent / folder))
import lengths as l
import stay

NAMES = {"date": "date", "begin": "begin_s", "end": "end_s", "pace": "pace_s", "loud": "loud_clicks", "spacing": "spacing_ms"}


def write(tables, out):
    q = l.read(stay.tables(pathlib.Path(tables), stay.new()), pathlib.Path(out))
    q = q[list(NAMES)].rename(columns=NAMES).astype({"loud_clicks": int}).sort_values(["date", "begin_s"], kind="stable")
    q.to_csv(HERE / "trains.csv.gz", index=False, compression=dict(method="gzip", mtime=0))
    again = read()
    assert all(np.array_equal(again[k], q[v].to_numpy(), equal_nan=k == "spacing") for k, v in NAMES.items()), "a digit is lost"
    print(f"{len(q):,} trains of {q.date.nunique():,} days, {q.spacing_ms.notna().sum():,} with a spacing")


def read():
    return pd.read_csv(HERE / "trains.csv.gz", float_precision="round_trip").rename(columns={v: k for k, v in NAMES.items()})


def lengths():
    q = read()
    q = q[q.date >= "2023"].reset_index(drop=True)
    day = (pd.to_datetime(q.date) - pd.Timestamp("2015-01-01")).dt.days
    l.tell(q.assign(visit=np.cumsum(np.r_[True, np.diff(day) > 2]), winter=q.date.str[5:7].astype(int).isin(l.z.WINTER)))


def again():
    q = read()
    t = stay.large(q.date, q.begin, q.spacing)
    stay.tell(t)
    stay.choices(t)


def days():
    import days as y

    q = pd.read_csv(HERE / "every-day.csv", index_col="date")
    a, b = ({x: q.loc[f"{year}-{x}"] for x in y.DATES} for year in (2023, 2024))
    pairs = {m: [x for x in y.DATES if x[:2] == m and min(a[x].stretches, b[x].stretches) >= y.FULL] for m in y.MONTHS}
    n = [len(x) for x in pairs.values()]
    print("pairs of dates, February to July:", n, "in all", sum(n))
    up = []
    for m, dates in pairs.items():
        old, new = (int(sum(k[x].whales for x in dates)) for k in (a, b))
        up.append(new - old)
        print(f"month {m}: {len(dates)} pairs, whales on {old} dates in 2023 and {new} in 2024, {100 * (new - old) / len(dates):+.1f} points")
    print(f"2024 less 2023: {100 * sum(up) / sum(n):+.1f} points on {sum(n)} pairs, higher in {sum(x > 0 for x in up)} of 6 months")
    print("BY THE RULE:", "the rise came" if y.verdict(up, n) else "the line was not reached")
    dates = [x for k in pairs.values() for x in k]
    whales, noise = (np.array([b[x][k] - a[x][k] for x in dates], float) for k in ("whales", "noise"))
    for title, k in (("quieter", noise < 0), ("noisier", noise > 0)):
        print(f"   pairs on which 2024 was {title}: {k.sum()}, {100 * whales[k].mean():+.1f} points")
    slope, level = np.polyfit(noise, 100 * whales, 1)
    print(f"ADDED AFTER THE COUNT: a straight line through the {len(dates)} pairs has {level:+.1f} points at equal noise, and {slope:+.1f} points for each dB more noise in 2024")


def quiet():
    q = pd.read_csv(HERE / "every-day.csv", index_col="date")
    for name in ("until-2024", "from-2025"):
        s = pd.read_csv(HERE / f"quiet-{name}.csv")
        s = s[s.loud_sounds >= l.CLICKS]
        for title, k in (("days without even trains", s.date.map(q.trains) == 0), ("days without a row of clicks, too", s.date.map(q.whales) == 0)):
            print(f"{name}, {title}: {(s.spacing_ms[k] >= l.LARGE).sum()} of {k.sum()} stretches on {s.date[k].nunique()} days have {l.LARGE} ms or more")


def rules(*folders):
    q = pd.read_csv(HERE / "every-day.csv", index_col="date")
    q = q[q.sound == "counted"]
    row, train = q.rows > 0, q.trains > 0
    print(f"{len(q):,} days: {(row & train).sum():,} with a row and a train, {(~row & ~train).sum():,} with neither, {(row & ~train).sum()} with a row and no train, {(~row & train).sum()} with a train and no row")
    for date, r in q[~row & train].iterrows():
        print(f"{date}: rows {r.rows:.0f}, whales {r.whales:.0f}, trains {r.trains:.0f}, {r.pace_s:.2f} s from click to click")
        for f in (f for x in folders for f in pathlib.Path(x).rglob(f"MARS-{date.replace('-', '')}T*.txt")):
            t = pd.read_csv(f, sep="\t")["Begin Time (s)"].drop_duplicates().sort_values().to_numpy()
            for c in l.trains(f):
                x = np.diff(t[(t > c[0] - 1e-6) & (t < c[-1] + 1e-6)])
                x = np.round(np.where(x < 0.4, np.nan, x) / 0.25) * 0.25  # as in whales() of ../monterey-2016/detector.py
                same = [len(k) for k in np.split(x, np.flatnonzero(np.diff(x)) + 1) if 0.5 <= k[0] <= 2]
                print(f"   {len(c)} clicks, {np.diff(c).min():.2f} to {np.diff(c).max():.2f} s apart. By the rule for rows at most {max(same, default=0)} distances in a row are the same, it asks for 6 and leaves out those under 0.4 s")


def pace():
    import pace as p

    q = pd.read_csv(HERE / "new-pace.csv")
    v, winter = p.visits(q), q.date.str[5:7].astype(int).isin(p.z.WINTER)
    print(f"{len(q):,} days, {int(q.trains.sum()):,} trains. Days with trains: {100 * (q.trains[winter] > 0).mean():.0f}% in winter, {100 * (q.trains[~winter] > 0).mean():.0f}% in summer")
    print("BY THE RULE:", p.compare(v, "All"))
    p.compare(v[v["first"] < "2025"], "Instrument until August 2024")
    p.compare(v[v["first"] > "2025"], "Instrument from April 2025")
    p.compare(pd.concat([p.visits(pd.read_csv(HERE.parent / "monterey-sizes/pace-days.csv")), v]), "Old and new years together")
    p.slow_visits(v)


if __name__ == "__main__":
    {"write": write, "days": days, "quiet": quiet, "rules": rules, "pace": pace, "lengths": lengths, "stay": again}[sys.argv[1]](*sys.argv[2:])

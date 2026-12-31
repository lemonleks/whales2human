"""Which files are read? From OOI's lists of files alone, no sound

python3 grid.py FILES.csv LATE.csv     both: date, time, file, mb. FILES.csv is every file of HYDBBA105 as OOI lists it, LATE.csv those in the folders addendum/ of a day, where OOI puts data that came late (since May 2023)

One file of five minutes every 520 minutes, counted from the first midnight (UTC) of each quarter of a year. A day is whole if 100 files or more of 30 MB or more begin on a five-minute mark, two or more of them on this grid.
8 January to 24 March 2024 and everything from 2025 on is left out: the author of ../oregon-pair (T-1778) keeps it for a later test. Writes grid.csv (the files) and archive.csv (a row for each day from the first to the last, with what the archive has)
"""

import pathlib
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oregon-seasons"))
import fetch  # noqa: E402

STEP, FULL, LEAST = 520, 30, 100  # minutes, MB, files
CLOSED = ("2024-01-08", "2024-03-24"), ("2025-01-01", "2099-12-31")


def main(files, late):
    f = pd.concat([pd.read_csv(files, dtype={"time": str}).assign(late=0), pd.read_csv(late, dtype={"time": str}).assign(late=1)], ignore_index=True)
    f["whole"] = (f.mb >= FULL) & f.file.str.startswith("OO-HYEA1--YDH") & f.time.fillna("").str.match(r"\d\d:\d[05]:00")
    q = f[f.whole].assign(at=lambda v: pd.to_datetime(v.date + " " + v.time)).sort_values(["at", "late"]).drop_duplicates("at").set_index("at")
    minute = (q.index - q.index.to_period("Q").start_time).total_seconds() // 60
    q["grid"] = minute % STEP == 0
    day = q.groupby("date").agg(five_minute_files=("file", "size"), late_files=("late", "sum"), on_the_grid=("grid", "sum"))
    day = f.groupby("date").agg(listed=("file", "size")).join(day).fillna(0).astype(int)
    span = pd.date_range(f.date.min(), "2024-12-31").strftime("%Y-%m-%d")
    day = day.reindex(span, fill_value=0)
    shut = pd.Series(False, day.index)
    for a, b in CLOSED:
        shut |= (day.index >= a) & (day.index <= b)
    good = (day.five_minute_files >= LEAST) & (day.on_the_grid >= 2) & ~shut
    day["state"] = "too few whole files"
    day.loc[day.five_minute_files >= LEAST, "state"] = "fewer than two files on the grid"
    day.loc[day.listed == 0, "state"] = "no files"
    day.loc[good, "state"] = "read"
    day.loc[shut, "state"] = "kept closed by T-1778"
    g = q[q.grid & q.date.isin(day.index[good])]
    g = g.assign(file=[("addendum/" if r.late else "") + r.file for r in g.itertuples()])
    fetch.save(g[["date", "time", "file"]], "grid.csv")
    fetch.save(day.rename_axis("date").reset_index(), "archive.csv")
    print(day.state.value_counts().to_string())
    print(len(g), "files,", int(g.late.sum()), "of them late ones,", round(g.mb.sum() / 1000), "GB")


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))

"""Whales in the recordings that were heard for ../../whales-per-area and are not in ../distances.csv: python3 new_table.py [TRACKS]

distances-new.csv     the columns of ../distances.csv, whales without a distance stay in. Behind them `source` and `known_date`
recordings-new.csv.gz every new recording, also those without a whale
new-dates.csv         dates with a whale in a recording drawn by lot on which nobody had one before (known-dates.csv, made by @abarsegov)
tracks-new.csv.gz     if TRACKS is given: the bearing every half minute (../tracks.py)"""

import gzip
import io
import pathlib
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
AREA = HERE.parent.parent / "whales-per-area"
sys.path.insert(0, str(HERE.parent))
from table import NO_WHALE  # noqa: E402

KEY = ["recorder", "recording"]
PLACE = {"AEON2-507": "second", "AE22023-705": "second", "AEON2ECS-507": "second", "AEON4-504": "jordan", "AEON4JOB-929": "jordan"}


def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def save(table, name):
    text = io.StringIO()
    table.to_csv(text, index=False)
    data = text.getvalue().encode()
    if name.endswith(".gz"):
        with open(HERE / name, "wb") as raw, gzip.GzipFile("", "wb", 9, raw, 0) as f:
            f.write(data)
    else:
        (HERE / name).write_bytes(data)
    print(name, len(table), "lines")


def keys(table):
    return pd.MultiIndex.from_frame(table[KEY])


old, whales, heard = read(HERE.parent / "distances.csv"), read(AREA / "counted/whales.csv.gz"), read(AREA / "counted/heard.csv.gz")
sample, again = read(AREA / "sample.csv.gz"), read(AREA / "again.csv").rename(columns={"recording": "after", "other": "recording"})
sample["six"] = sample.recorder + sample.recording.str[:8] + (sample.recording.str[9:11].astype(int) // 6).astype(str)
lot = sample[sample.why != "before"].copy()
lot["drawn"] = lot.groupby("six").recording.transform("size").astype(str)
lot["undrawn_too"] = lot.groupby("six").weight.transform(lambda w: w.astype(float).sum()).round().astype(int).astype(str)

r = heard[~keys(heard).isin(keys(old))].copy()
r = r[r.recorder.isin(set(sample.recorder))].merge(lot[[*KEY, "drawn", "undrawn_too"]], on=KEY, how="left").fillna("")
r["source"] = "heard before for its clicks or for a ship"
r.loc[keys(r).isin(keys(again)), "source"] = "20 to 60 minutes beside a known whale"
r.loc[r.drawn != "", "source"] = "drawn by lot"
start = pd.to_datetime(r.recording, format="%Y%m%dT%H%M%SZ")
r["until"] = (start + pd.to_timedelta(r.seconds.astype(int), unit="s")).dt.strftime("%Y%m%dT%H%M%SZ")
r["place"], r["date"] = r.recorder.map(PLACE).fillna("entrance"), r.recording.str[:8]
r["can_tell"] = ["no" if d in NO_WHALE.get(k, ()) else "yes" for k, d in zip(r.recorder, r.date)]
known = pd.MultiIndex.from_frame(read(HERE / "known-dates.csv")[["place", "date"]])
r["known_date"] = ["" if p == "entrance" else "yes" if (p, d) in known else "no" for p, d in zip(r.place, r.date)]
r.loc[r.can_tell == "no", "whales"] = ""

w = whales.merge(r[[*KEY, "source", "known_date", "place", "date"]], on=KEY)
save(w[[*old.columns, "source", "known_date"]], "distances-new.csv")
save(r[["place", *KEY, "until", "seconds", "noise", "can_tell", "whales", "source", "drawn", "undrawn_too", "known_date"]], "recordings-new.csv.gz")
f = w[(w.source == "drawn by lot") & (w.known_date == "no")]
dates = f.groupby(["place", "recorder", "date"]).agg(whales=("whale", "size"), with_distance=("distance", lambda d: (d != "").sum()), recordings=("recording", lambda x: " ".join(sorted(set(x))))).reset_index()
save(dates, "new-dates.csv")
if len(sys.argv) > 1:
    t = read(sys.argv[1])
    save(t[pd.MultiIndex.from_frame(t[[*KEY, "whale"]]).isin(pd.MultiIndex.from_frame(w[[*KEY, "whale"]]))], "tracks-new.csv.gz")
print(w.groupby(["place", "source"]).size().unstack().fillna(0).astype(int).to_string())
print(r.groupby(["place", "source"]).size().unstack().fillna(0).astype(int).to_string())
print("new dates:", dates.groupby("place").size().to_dict(), "whales on them:", dates.groupby("place").whales.sum().to_dict())

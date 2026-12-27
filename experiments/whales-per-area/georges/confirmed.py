"""On the days on which NOAA's table has sperm whales, do our programs follow one at the same recorder? python3 confirmed.py FOLDER > confirmed.txt. Written after the count of 2023

FOLDER holds heard-2023.csv.gz, pulses-2023.csv.gz and sample-2023.csv.gz of the western end of Georges Basin, the others come from ../counted and ../sample.csv.gz.
Three comparisons: with all that we heard, by season, and with one recording drawn by lot in every six hours. At the other recorders we had heard more, and a part of it because it had many clicks,
so the first flatters them. From the last these recordings are missing, so it is too hard on them. Counts only, no days: copies of the table are given out on request"""

import io
import pathlib
import sys
import urllib.request

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DAYS = "https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv"
# place, year of the recorder, our name of it, row of the table, who analysed for the table
ALL = [
    ("Entrance", 2022, "2022", "UNH_GOM_202201_HF_AEON1", "JASCO"),
    ("Entrance", 2023, "2023", "UNH_Gulf-of-Maine_2022-12_AEON1-NEC-HF", "UNH"),
    ("Entrance", 2024, "2024", "UNH_GOM_202403_HF_AEON1-NEC", "JASCO"),
    ("85 km inside", 2022, "AEON2-507", "UNH_GOM_202201_HF_AEON2", "JASCO"),
    ("85 km inside", 2023, "AE22023-705", "UNH_Gulf-of-Maine_2022-12_AEON2-ECS-HF", "UNH"),
    ("85 km inside", 2024, "AEON2ECS-507", "UNH_GOM_202403_HF_AEON2-ECS", "JASCO"),
    ("Jordan Basin", 2022, "AEON4-504", "UNH_GOM_202201_HF_AEON4", "JASCO"),
    ("Jordan Basin", 2023, "AEON4JOB-929", "UNH_Gulf-of-Maine_2022-12_AEON4-JOB-HF", "UNH"),
    ("Georges Basin, western end", 2023, "AEON3-679", "UNH_Gulf-of-Maine_2022-12_AEON3-GEB-HF", "UNH"),
]
# Days on which something that is no whale was followed: ../../whale-distances/table.py, and at AEON3-679 two directions that stand still all year
NO_WHALE = {
    "AE22023-705": ["20230222", "20230318", "20230319", "20230327", "20230328", "20230329", "20230530", "20230618", "20231011"],
    "AEON3-679": ["20230614", "20230705"],
}
KEY = ["recorder", "recording"]


def read(name, folder):
    return pd.concat([pd.read_csv(p, dtype={"recorder": str}) for p in (HERE.parent / name, folder)])


def days(heard, recorder):
    x = heard[(heard.recorder == recorder) & ~heard.day.isin(NO_WHALE.get(recorder, []))]
    return x.groupby("day").agg(whale=("whales", "max"), n=("whales", "size"), minutes=("seconds", lambda s: s.sum() / 60), clear=("clear", "max"))


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1])
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(DAYS).read()), dtype=str)
    d = d[d.species == "SPWH"].assign(day=lambda x: x.date.str.replace("-", ""), row=lambda x: x.deployment_id.str.replace("UNH:", "", regex=False))
    heard, pulses, lot = read("counted/heard.csv.gz", folder / "heard-2023.csv.gz"), read("counted/pulses.csv.gz", folder / "pulses-2023.csv.gz"), read("sample.csv.gz", folder / "sample-2023.csv.gz")
    heard = heard.merge(pulses.groupby(KEY).size().rename("clear").reset_index(), how="left").fillna({"clear": 0})
    heard["day"] = heard.recording.str[:8]
    lot = lot[lot.why == "drawn"].assign(quarter=lambda x: x.recording.str[:8] + (x.recording.str[9:11].astype(int) // 6).astype(str)).drop_duplicates(["recorder", "quarter"])
    drawn = heard.merge(lot[KEY])

    print("Days on which we listened, without 11 on which we followed something that is no whale. yes, no: NOAA's table. whale: we follow one. clear: with the pulses that only sperm whales have")
    total, spring = pd.Series(0, ["yes", "whale", "clear", "no", "whale at no", "clear at no"]), []
    least, most = 99, 0
    for place, year, ours, row, who in ALL:
        said = d[d.row == row].drop_duplicates("day").set_index("day").presence
        a, b = days(heard, ours), days(drawn, ours)
        a["said"], b["said"] = said.reindex(a.index), said.reindex(b.index)
        yes, no = a[a.said == "y"], a[a.said == "n"]
        n = [len(yes), (yes.whale > 0).sum(), (yes.clear > 0).sum(), len(no), (no.whale > 0).sum(), (no.clear > 0).sum()]
        total += n
        least, most = min(least, no.n.min()), max(most, no.n.max())
        print(f"  {place} {year} ({who}): whale on {n[1]} of {n[0]} days yes ({n[1] / n[0]:.0%}, clear {n[2]}) and on {n[4]} of {n[3]} days no ({n[4] / n[3]:.0%}, clear {n[5]})")
        s, t = (x[(x.said == "y") & x.index.str[4:6].isin(["02", "03", "04", "05"])] for x in (a, b))
        spring.append((place, year, who, (s.whale > 0).sum(), len(s), s.minutes.mean(), (t.whale > 0).sum(), len(t), t.minutes.mean(), n[1] - (s.whale > 0).sum(), n[0] - len(s)))
    print("  all:", ", ".join(f"{k} {v}" for k, v in total.items()), f"| recordings heard on a day of no: {least} to {most}")
    print("\nDays yes from February to May, when the sea is louder: a whale with all that we heard, and with one recording by lot in every six hours. Then all that we heard in the other months")
    for place, year, who, a, b, m, c, e, k, o, p in spring:
        print(f"  {place} {year} ({who}): " + (f"{a} of {b} ({m:.0f} minutes a day), by lot {c} of {e} ({k:.0f} minutes)" if b else "no such day") + f", other months {o} of {p}")
    for name, some in (("2023, UNH, the two others", [x for x in spring if x[1] == 2023 and "Georges" not in x[0]]), ("all eight others", [x for x in spring if "Georges" not in x[0]])):
        print(f"  {name}: " + "{} of {}, by lot {} of {}, other months {} of {}".format(*(sum(x[i] for x in some) for i in (3, 4, 6, 7, 9, 10))))

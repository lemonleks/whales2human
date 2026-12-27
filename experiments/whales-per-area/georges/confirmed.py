"""On the days on which NOAA's table has sperm whales, do our programs follow one at the same recorder? python3 confirmed.py FOLDER > confirmed.txt. Written after the count of 2023

FOLDER holds heard-2023.csv.gz and pulses-2023.csv.gz of the western end of Georges Basin, the others come from ../counted. Our recordings are a lot, so a day without a followed whale says little. The share of
days says more. Counts only, no days: copies of the table are given out on request"""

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

if __name__ == "__main__":
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(DAYS).read()), dtype=str)
    d = d[d.species == "SPWH"].assign(day=lambda x: x.date.str.replace("-", ""), row=lambda x: x.deployment_id.str.replace("UNH:", "", regex=False))
    heard = pd.concat([pd.read_csv(p, dtype={"recorder": str}) for p in (HERE.parent / "counted" / "heard.csv.gz", pathlib.Path(sys.argv[1]) / "heard-2023.csv.gz")])
    pulses = pd.concat([pd.read_csv(p, dtype={"recorder": str}) for p in (HERE.parent / "counted" / "pulses.csv.gz", pathlib.Path(sys.argv[1]) / "pulses-2023.csv.gz")])
    heard = heard.merge(pulses.groupby(["recorder", "recording"]).size().rename("clear").reset_index(), how="left").fillna({"clear": 0})
    heard["day"] = heard.recording.str[:8]
    print("Days on which we listened. A whale followed on ... of the days on which the table says yes, and on ... of those on which it says no (and with the pulses inside its clicks that only sperm whales have)")
    total, seasons = pd.Series(0, ["yes", "whale", "clear", "no", "whale at no", "clear at no"]), []
    for place, year, ours, row, who in ALL:
        mine = heard[heard.recorder == ours].groupby("day").agg(max=("whales", "max"), size=("whales", "size"), clear=("clear", "max"))
        said = d[d.row == row].drop_duplicates("day").set_index("day").presence.reindex(mine.index)
        yes, no, whale, clear = said == "y", said == "n", mine["max"] > 0, mine.clear > 0
        n = [x.sum() for x in (yes, yes & whale, yes & clear, no, no & whale, no & clear)]
        total += n
        spring = mine.index.str[4:6].isin(["02", "03", "04", "05"])
        seasons.append((place, year, who, *(x.sum() for x in (yes & whale & spring, yes & spring, yes & whale & ~spring, yes & ~spring))))
        print(f"  {place} {year} ({who}, {mine['size'].mean():.0f} recordings a day): yes {n[1]} of {n[0]} ({n[1] / n[0]:.0%}, clear {n[2]}), no {n[4]} of {n[3]} ({n[4] / n[3]:.0%}, clear {n[5]})")
    print("  all:", ", ".join(f"{k} {v}" for k, v in total.items()))
    print("\nThe same by season, because in spring the sea is louder. Days with yes on which we follow a whale")
    for place, year, who, a, b, c, e in seasons:
        print(f"  {place} {year} ({who}): February to May {a} of {b}, the other months {c} of {e}")
    print("  together, without Georges Basin: February to May {} of {}, the other months {} of {}".format(*(sum(x[k] for x in seasons if "Georges" not in x[0]) for k in (3, 4, 5, 6))))
    print("  2023 alone, the same analysis: February to May {} of {}, the other months {} of {}".format(*(sum(x[k] for x in seasons if "Georges" not in x[0] and x[1] == 2023) for k in (3, 4, 5, 6))))

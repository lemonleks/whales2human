"""Groups of females and adult males in the Gulf of Alaska by season: python3 north.py AllSites_HourlyBinaryData.csv

The file is by Natalie Posdaljian and others, doi.org/10.5061/dryad.4tmpg4fg2, CC0. Its classes are presumed from the pace of the clicks. The three places that were recorded in every month of the year.
"""

import sys

import pandas as pd

q = pd.read_csv(sys.argv[1])
q["day"] = pd.to_datetime(q.tbin, format="mixed").dt.normalize()
q = q[(q.Effort_Bin > 0) & q.Site.isin(["CB", "PT", "QN"])]
d = q.groupby(["Site", "day"])[["PreAbsF", "PreAbsM"]].max().reset_index()
print(len(d), "days of recording at a place,", d.day.nunique(), "dates")
d["season"] = d.day.dt.month.map(lambda m: ("1 Dec to Feb", "2 Mar to May", "3 Jun to Aug", "4 Sep to Nov")[m % 12 // 3])
for name, c in (("groups of females", "PreAbsF"), ("adult males", "PreAbsM")):
    x = 100 * d.groupby(["Site", "season"])[c].mean().unstack()
    print(f"{name}, percent of the days\n{pd.concat([x, x.mean().to_frame('mean').T]).round(1).to_string()}")
    print("   months of the calendar with them:", d[d[c] > 0].groupby("Site").day.apply(lambda x: x.dt.month.nunique()).to_dict(), "all places together", d[d[c] > 0].day.dt.month.nunique())
print("days\n" + d.groupby(["Site", "season"]).size().unstack().to_string())

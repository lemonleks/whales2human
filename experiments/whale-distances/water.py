"""The speed of sound around the recorders of the Gulf, month by month.

From 10 to 250 m: the buoy M01 of NERACOOS in Jordan Basin (43.49 N 67.88 W; its sensor at 20 m does not fit its neighbours and is left out). On the floor: the thermometer and salinity
sensor beside the recorder itself (CT-ODO of AEON, deep.csv, made by ctodo.py). Where the two differ, the whole deep water gets the difference, and above it fades out up to 50 m. The first
sound of a far whale comes through the deep water, so this is what decides how much earlier it is than the steep ones"""

import csv
import functools
import pathlib

import numpy as np
import pandas as pd
import rays

HERE = pathlib.Path(__file__).resolve().parent
FILE, DEEP = HERE / "water" / "M01.csv.gz", HERE / "water" / "deep.csv"
DEPTHS = [10, 50, 100, 200, 250]
# Depths (m) from pressure gauges on five of the landers: 224 in Jordan Basin (2022 and 2023), 136 in Wilkinson Basin, 231 at the place 85 km inside and 241 at the entrance (2022). The four
# recorders that lay at these last two places later had no gauge and get the same depth. The archive says 238, 160, 231 to 236 and 239 to 244, GEBCO 223, 133, 229 and 238
with (HERE / "recorders.csv").open() as f:
    ROWS = {r["recorder"]: r for r in csv.DictReader(f)}
FLOOR = {name: int(r["depth_m"]) for name, r in ROWS.items()}
# m. In Jordan Basin the echoes of ships come later than from the floor itself, as if turned back this much deeper, perhaps under the mud. At the other places they do not (ships_echo.py)
BELOW = {"AEON4-504": 9, "AEON4JOB-929": 9}


def speeds():
    d = pd.read_csv(FILE, skiprows=[1], parse_dates=["time"])
    d["c"] = rays.speed(d.temperature, d.salinity, d.depth)
    return d[d.depth.isin(DEPTHS)]


@functools.cache
def table():
    d = speeds()
    m = d.assign(month=d.time.dt.strftime("%Y%m")).pivot_table(index="month", columns="depth", values="c", aggfunc="mean")
    whole = m.reindex(pd.period_range("2022-01", "2025-05", freq="M").strftime("%Y%m"))
    year = whole.groupby(whole.index.str[4:]).transform("mean")  # a month without a sensor gets that month of the other years
    return whole.fillna(year).interpolate(limit_direction="both")


@functools.cache
def deep():
    d = pd.read_csv(DEEP, dtype={"recorder": str, "month": str})
    return {(r, m): c for r, m, c in zip(d.recorder, d.month, d.c)}


def several(month, recorder=None):
    """The water of the month first, then others that it may have been: warmer or colder in the deep, or that of the months before and after"""
    t, near, floor = table(), pd.Period(month, "M"), FLOOR.get(recorder, 236)
    get = lambda n: np.array(t.loc[k]) if (k := str(n).replace("-", "")) in t.index else None
    share = np.clip((np.array(DEPTHS) - 50) / (0.6 * (floor - 50)), 0, 1)
    known = deep().get((recorder, month))
    fit = lambda v: v if known is None else v + share * (known - np.interp(floor, DEPTHS, v))
    here = fit(get(near))
    out = [here + share * d for d in ((0, -4, -8, 4) if known is None else (0, -3, 3))] + [fit(v) for n in (near - 1, near + 1) if (v := get(n)) is not None]
    return [tuple(float(x) for x in v) for v in out]


@functools.cache
def of(speeds_at, floor):
    return rays.prepare([0, *DEPTHS], [speeds_at[0], *speeds_at], floor)


if __name__ == "__main__":
    print(table().round(1).to_string())

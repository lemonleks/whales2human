"""The distances for the whales of @abarsegov: python3 match.py distances.csv TRACKS.csv.gz [TRACKS.csv.gz ...]

TRACKS: built-inside.csv.gz and built-entrance.csv.gz of experiments/aeon in his branch. We both numbered the whales of a recording on our own. Bearings differ by one angle and one sense for
each recorder. These two are found first, from all whales that were heard at the same time. Then each of his whales gets the one of ours with the nearest bearing, if it lies within
5 degrees and both were heard for a minute or more at the same time.

ranges.csv      in the form of his experiments/gulf-water/ranges.csv, only whales with a distance, and with the limits beside it
ranges-all.csv  every whale of his in a recording that we have heard (recordings.json.gz): which of ours it is, by how many degrees they differ, distance or why there is none"""

import pathlib
import sys

import numpy as np
import pandas as pd
from places import recordings

HERE = pathlib.Path(__file__).resolve().parent
NAME = {
    "AEON2-507": ("aeon2", "AMAR507"),
    "AEON2ECS-507": ("aeon2-ecs", "AMAR507"),
    "AEON4-504": ("aeon4", "AMAR504"),
    "AEON4JOB-929": ("aeon4-job", "AMAR929"),
    "AEON5WIB-696": ("aeon5-wib", "AMAR696"),
    "2022": ("aeon1", "AMAR511"),
    "2023": ("aeon1-nec", "AMAR700"),
    "2024": ("aeon1-nec", "AMAR370"),
}
NEAR, TOGETHER = 5, 60  # degrees, s


def turned(a):
    return (np.asarray(a) + 180) % 360 - 180


def his_whales(files):
    d = pd.concat([pd.read_csv(f) for f in files])
    t = d.groupby(["recording", "station_day", "whale"], as_index=False).agg(a=("second", "min"), b=("second", "max"), bearing=("bearing", "mean"))
    t["site"], t["amar"], t["stamp"] = t.station_day.str[:-8], t.recording.str.split(".").str[0], t.recording.str.split(".").str[1]
    return t


if __name__ == "__main__":
    ours, his, out = pd.read_csv(sys.argv[1], dtype={"recorder": str}), his_whales(sys.argv[2:]), []
    heard = {(r, name.split(".")[1]) for r, name, _ in recordings(HERE / "recordings.json.gz")}
    for recorder, (site, amar) in NAME.items():
        a = ours[ours.recorder == recorder].rename(columns={"recording": "stamp"})
        b = his[(his.site == site) & (his.amar == amar) & np.array([(recorder, s) in heard for s in his.stamp])]
        both = b.merge(a, on="stamp", suffixes=("", "_ours"))
        both = both[np.minimum(both.b, 60 * both["to"]) - np.maximum(both.a, 60 * both["from"]) >= TOGETHER].copy()
        best = (0, 1, 0.0)
        for sense in (1, -1):
            off = turned(both.bearing - sense * both.bearing_ours)
            for k in range(-180, 180):
                near = abs(turned(off - k)) < 6
                if near.sum() > best[0]:
                    best = (near.sum(), sense, float(np.median(turned(off[near] - k)) + k))
        _, sense, angle = best
        both["miss"] = abs(turned(both.bearing - sense * both.bearing_ours - angle)).round(1)
        good = both[both.miss < NEAR].sort_values("miss").drop_duplicates(["recording", "whale"]).drop_duplicates(["stamp", "whale_ours"])
        print(
            f"{recorder}: {len(b)} whales of his in {b.stamp.nunique()} recordings, {len(good)} found, {good.miss.median():.1f} degrees apart in the middle; his bearing = {'' if sense == 1 else '-'}ours {angle:+.1f}"
        )
        out.append(
            b[["recording", "station_day", "whale"]]
            .assign(recorder=recorder, none=~b.stamp.isin(a.stamp))
            .merge(good[["recording", "whale", "whale_ours", "miss", "distance", "low", "high", "sure", "why"]], on=["recording", "whale"], how="left")
        )
    t = pd.concat(out).rename(columns={"distance": "range_m", "low": "low_m", "high": "high_m"})
    t["why"] = np.select([t.none, t.whale_ours.isna()], ["our program follows no whale in this recording", "not among our whales"], t.why.fillna(""))
    for k in ("whale_ours", "range_m", "low_m", "high_m"):
        t[k] = t[k].astype("Int64")
    t = t.sort_values(["recording", "station_day", "whale"])
    t[["recording", "station_day", "whale", "recorder", "whale_ours", "miss", "range_m", "low_m", "high_m", "sure", "why"]].to_csv(
        HERE / "ranges-all.csv", index=False
    )
    r = t[t.range_m.notna()]
    assert not r.duplicated(["recording", "whale"]).any()
    r[["recording", "station_day", "whale", "range_m", "low_m", "high_m", "sure"]].to_csv(HERE / "ranges.csv", index=False)
    print(
        len(t),
        "whales of his,",
        t.whale_ours.notna().sum(),
        "found,",
        len(r),
        "with a distance,",
        (r.sure == "yes").sum(),
        "with limits less than a factor of two apart",
    )
    print(t.why[t.why != ""].value_counts().to_dict())

"""The whale-minute tables with their joins, the compass and the most common faults as columns. Page: tools/whale-minutes.md

from tools import whale_minutes as wm      # from the root of the repository, with pandas
wm.whales(), wm.minutes(), wm.pairs(), wm.hours()

No row is dropped. Old columns stay as they are, but for depth and range at VAC2019-510, where the tables were made with a wrong sea floor.
python3 -m tools.whale_minutes prints the number of rows and stops if one is new.
"""

from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "experiments" / "whale-minutes"
RECORDING = ["recorder", "recording"]
DAY = ["recorder", "day"]
FLAGS = ["likely", "paced", "double", "propeller", "up_doubt", "pulses_doubt"]

DEEPER = "VAC2019-510"  # its sea floor is deeper than the tables were made with

# Here bearings run anticlockwise: tools/whale-north.md#recorders-that-hear-the-world-mirrored
MIRRORED = {"2022": 231.9, "2023": 326.8, "2024": 232.8, "AE22023-705": 3.2}

# Up is unsure at the first eight by tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong, at the
# others by the ships in tools/whale-north.md#which-recorders-lean-every-ship-tells-near-or-far. HAT2018-381 surely leans
UP_DOUBT = "HAT2018-381 JAX2018-494 CHB2018-493 CHB2017-507 VAC2018-510 VAC2019-510 2022 HAT2019-378 HAT2018-501 HAT2017-509 JAX2020-495 JAX2017-504".split()


def whole(column, file):
    if column.isna().any():
        raise ValueError(f"{file} has gaps")


def same_recorders(names, file):
    """A recorder that is missing in one file would else be lost in silence."""
    if differ := set(names) ^ set(pd.read_csv(DATA / "recorders.csv").recorder):
        raise ValueError(f"not the recorders of recorders.csv in {file}: {', '.join(sorted(differ))}")


def table(folder, **options):
    files = sorted((DATA / folder).glob("*.csv.gz"))
    same_recorders((f.name[:-7] for f in files), f"the folder {folder}")
    return pd.concat((pd.read_csv(f, **options).assign(recorder=f.name[:-7]) for f in files), ignore_index=True)


def recorders():
    """One row for each recorder: its array, its place and when it was in the water. Two files, because others pin the old one."""
    old, lays = pd.read_csv(DATA / "recorders.csv", dtype={"north_until": str}).drop(columns=["latitude", "longitude"]), pd.read_csv(DATA / "lays.csv")
    same_recorders(lays.recorder, "lays.csv")
    r = old.merge(lays, on="recorder", validate="one_to_one").set_index("recorder")
    r.loc[DEEPER, "depth_m"] = 257  # the tables were made with 212, the depth of the lay before
    return r


def _minutes(**options):
    """The minutes, with the depths and ranges of one recorder made again: tools/whale-minutes.md#one-sea-floor-was-wrong"""
    m = table("minutes", **options)
    here = m.recorder.eq(DEEPER)
    new = pd.read_csv(DATA / f"depths-{DEEPER}.csv", **options)
    new = m.loc[here, ["recording", "whale", "minute"]].merge(new, how="left", validate="one_to_one")
    m.loc[here, ["depth", "range"]] = new[["depth", "range"]].fillna("" if options else np.nan).to_numpy()
    return m


def _compass(rows):
    """Degrees from true north, clockwise. Empty where no ship tells where north is: tools/whale-north.md#use-it"""
    r = recorders()
    known = rows.day < rows.recorder.map(r.north_until).fillna("9")
    return ((rows.bearing - rows.recorder.map(r.north)).fillna(rows.recorder.map(MIRRORED) - rows.bearing) % 360).where(known)


def whales():
    """A whale in a recording: 15,832 rows."""
    days = pd.read_csv(DATA / "days.csv", dtype=str, keep_default_na=False, usecols=[*DAY, "kind"])
    w = table("whales")
    w["day"] = w.recording.str[:8]
    w = w.merge(days, on=DAY, how="left", validate="many_to_one")
    w = w.merge(table("recordings", usecols=["recording", "fit", "whales"]), on=RECORDING, how="left", validate="many_to_one")
    whole(w.kind, "days.csv")
    whole(w.pop("whales"), "the folder recordings")
    w["track"] = w.recorder + "/" + w.recording + "/" + w.whale.astype(str)
    w["time"] = pd.to_datetime(w.recording, format="%Y%m%dT%H%M%SZ", utc=True)
    w["place"] = w.recorder.map(recorders().place)
    here = w.recorder.eq(DEEPER)
    again = _minutes()[lambda m: m.recorder.eq(DEEPER)].groupby(["recording", "whale"])[["depth", "range"]].median()
    w.loc[here, ["depth", "range"]] = again.reindex(pd.MultiIndex.from_frame(w.loc[here, ["recording", "whale"]])).to_numpy()

    # The double click of Virginia Canyons is no hunting whale. 19 days were `sperm` by these clicks alone
    w["double"] = w.place.eq("Virginia Canyons") & w.interval.ge(1.4) & w.low.ge(0.9)

    # The propeller of a ship: uneven clicks whose times favour one fast beat. tools/whale-minutes.md#some-are-the-propeller-of-a-ship
    beats = pd.read_csv(DATA / "beats.csv.gz", usecols=[*RECORDING, "whale", "power"], dtype={"recorder": str})
    w = w.merge(beats, on=[*RECORDING, "whale"], how="left", validate="one_to_one")
    whole(w.power, "beats.csv.gz")
    w["propeller"] = w.uneven.ge(8) & w.pop("power").ge(6)
    share = w.pulses.notna().where(~w.double & ~w.propeller).groupby([w.recorder, w.day]).transform("mean")
    w.loc[w.kind.eq("sperm") & ~share.ge(0.15), "kind"] = ""

    # The first screens of the page, no proof of a sperm whale
    w["likely"] = w.kind.ne("other") & w.fit.ge(70) & ~w.double & ~w.propeller
    w["paced"] = w.likely & w.uneven.between(0.5, 10, inclusive="left") & w.steady.ge(60)
    # experiments/whale-minutes/spacings.md: such short ones do not clearly repeat in the next hours at the entrance of the Gulf of Maine
    short = w.recorder.isin(["2022", "2023", "2024"]) & w.pulses.lt(3.3)
    w["pulses_doubt"] = w.kind.ne("sperm") | w.double | w.propeller | short
    w["up_doubt"] = w.recorder.isin(UP_DOUBT) | (w.recorder.eq("BLE2018-384") & w.day.between("20191028", "20191104"))
    w["compass"] = _compass(w)
    return w


def minutes():
    """Such a whale in one minute: 77,699 rows, with the screens of its whale."""
    known = whales()[[*RECORDING, "whale", "track", "time", "day", "place", "kind", "fit", *FLAGS]]
    m = _minutes().merge(known, on=[*RECORDING, "whale"], how="left", validate="many_to_one")
    m["compass"] = _compass(m)
    m["to_east"], m["to_north"] = m.range * np.sin(np.radians(m.compass)), m.range * np.cos(np.radians(m.compass))
    return m


def pairs():
    """Two whales in a minute in which both clicked: 48,633 rows, with the screens passed by both. `track_a` and `track_b` are `track` of the others."""
    maker = import_module("experiments.whale-minutes.pairs")
    names = "recording minute a b side angle metres deeper".split()
    each = _minutes(dtype=str, keep_default_na=False).groupby("recorder", sort=False)
    p = pd.concat((pd.DataFrame(maker.pairs(m.to_dict("records")), columns=names).assign(recorder=r) for r, m in each), ignore_index=True)
    p[names[1:]] = p[names[1:]].apply(pd.to_numeric)
    w = whales().set_index([*RECORDING, "whale"])
    for flag in ("likely", "paced", "up_doubt"):
        one, other = (w[flag].reindex(pd.MultiIndex.from_frame(p[[*RECORDING, x]])).to_numpy() for x in "ab")
        p[flag] = one | other if flag == "up_doubt" else one & other
    for x in "ab":
        p["track_" + x] = p.recorder + "/" + p.recording + "/" + p[x].astype(str)
    return p


def hours():
    """An hour in which recordings began: 216,901 rows. `usable` of the recordings `listened` to could have shown a whale, and `fits` of these a `likely` one.

    An hour that nobody listened to is no silence: a quick look at 45 seconds had found too few clicks.
    """
    h, r = table("hours"), table("recordings", usecols=["recording", "noise", "fit"])
    begin, end = (recorders()[c] for c in ("water_from", "water_until"))
    # tools/whale-minutes.md#what-the-tables-cannot-say: too loud for any whale, a hydrophone that had moved, or the array of VAC2018-506 no longer fits. 39 later recordings there still do
    moved = r.recorder.eq("VAC2019-510") & r.recording.ge("20200607T1247")
    broken = moved | r.recorder.eq("VAC2018-506") & r.recording.ge("20180626T2130") & ~r.fit.ge(70)
    good = ~r.noise.gt(-40) & ~broken & r.recording.between(r.recorder.map(begin), r.recorder.map(end))
    for name, some in (("usable", good), ("fits", good & r.fit.ge(70))):
        count = some.groupby([r.recorder, r.recording.str[:11]]).sum()
        h[name] = count.reindex(pd.MultiIndex.from_frame(h[["recorder", "hour"]]), fill_value=0).to_numpy()
    h["in_water"] = h.hour.between(h.recorder.map(begin).str[:11], h.recorder.map(end).str[:11])
    return h


def main():
    w, p = whales(), pairs()
    for name, rows, expected in (
        ("whales", len(w), 15832),
        ("  likely", w.likely.sum(), 15420),
        ("  paced", w.paced.sum(), 13339),
        ("minutes", len(minutes()), 77699),
        ("pairs", len(p), 48633),
        ("hours", len(hours()), 216901),
    ):
        print(f"{name:10}{rows:8,}")
        if rows != expected:
            raise SystemExit(f"expected {expected:,}")


if __name__ == "__main__":
    main()

"""How many sperm whales are there near three places, and does the map fit? python3 count.py FOLDER > count.txt

FOLDER holds heard.csv.gz (heard.py) and whales.csv.gz (../whale-distances/table.py for all recordings of sample.csv.gz and again.csv). The rules are in plan.md."""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
NEAR = 5000  # m
AREA = np.pi * (NEAR / 1e4) ** 2  # in 100 km2
PLACE = {
    "2022": "entrance",
    "2023": "entrance",
    "2024": "entrance",
    "AEON2-507": "85 km inside",
    "AE22023-705": "85 km inside",
    "AEON2ECS-507": "85 km inside",
    "AEON4-504": "Jordan Basin",
    "AEON4JOB-929": "Jordan Basin",
}
PLACES = ("entrance", "85 km inside", "Jordan Basin")
SEASONS = ("December to May", "June to November")
KINDS = ("near", "surely", "maybe")  # by the best distance, by the upper limit, by the lower limit
DRAWS, WIDE = 4000, 98.75  # %, four comparisons, one chance in twenty that any of them is wrong
KEY = ["recorder", "recording"]


def whales(folder):
    w = pd.read_csv(folder / "whales.csv.gz", dtype={"recorder": str})
    long = w["to"] - w["from"] + 1  # minutes, each window of the finder is one minute long
    w["near"] = long * (w.distance < NEAR)
    w["surely"] = long * (w.high < NEAR)
    w["maybe"] = long * ((w.low < NEAR) | w.distance.isna())
    return w


def table(folder, w):
    """One line for each recording: how much time it stands for and the minutes of near whales in it"""
    s = pd.read_csv(HERE / "sample.csv.gz", dtype={"recorder": str}).merge(pd.read_csv(folder / "heard.csv.gz", dtype={"recorder": str}), on=KEY, how="left")
    print(f"{len(s)} recordings, {s.seconds.isna().sum()} of them could not be heard. Without these:")
    s = s[s.seconds.notna()].merge(w.groupby(KEY)[list(KINDS)].sum().reset_index(), on=KEY, how="left").fillna(dict.fromkeys(KINDS, 0.0))
    day = pd.to_datetime(s.recording.str[:8])
    s["place"], s["month"] = s.recorder.map(PLACE), day.dt.month
    s["season"] = np.where(s.month.between(6, 11), SEASONS[1], SEASONS[0])
    s["week"] = (day - day.groupby(s.recorder).transform("min")).dt.days // 7
    s["time"] = s.weight * s.seconds / 60
    for k in KINDS:
        s[k] *= s.weight
    return s


def density(s):
    return s[list(KINDS)].sum() / s.time.sum() / AREA


def drawn(s, rng):
    """The sums of every week, and DRAWS times how often each week is drawn. Weeks are drawn again within their recorder"""
    g = s.groupby(["recorder", "week", "season"])[["time", *KINDS]].sum().reset_index()
    weeks = g[["recorder", "week"]].drop_duplicates().reset_index(drop=True)
    times = np.zeros((DRAWS, len(weeks)))
    for _, k in weeks.groupby("recorder").groups.items():
        times[:, k] = rng.multinomial(len(k), np.full(len(k), 1 / len(k)), DRAWS)
    where = g.merge(weeks.reset_index(), on=["recorder", "week"])["index"].to_numpy()
    return g, times[:, where]


def share(g, times, kind, one, other=None):
    """Density of the rows `one`, or its ratio to that of the rows `other`, in every draw"""
    rate = lambda k: (times[:, k] @ g[kind].to_numpy()[k]) / np.maximum(times[:, k] @ g.time.to_numpy()[k], 1e-9) / AREA
    with np.errstate(divide="ignore", invalid="ignore"):
        return rate(one) if other is None else rate(one) / rate(other)


def limits(x, wide=95.0):
    return np.nanpercentile(x, [50 - wide / 2, 50 + wide / 2])


def chart():
    m = pd.read_csv(HERE / "map.csv")
    return m.set_index(["place", "month"])[["density", "lower", "upper"]]


def on_map(s, m):
    """The map for the same months, each as long as it was listened to"""
    t = s.groupby(["place", "month"]).time.sum()
    return (m.loc[t.index].mul(t, axis=0)).sum() / t.sum()


def again(folder, w):
    """How often is a whale that is there followed again?"""
    a = pd.read_csv(HERE / "again.csv", dtype={"recorder": str})
    heard = pd.read_csv(folder / "heard.csv.gz", dtype={"recorder": str})
    a = a.merge(heard.rename(columns={"recording": "other"})[["recorder", "other", "seconds"]], on=["recorder", "other"])
    first = w.set_index([*KEY, "whale"])
    by = {k: g for k, g in w.groupby(KEY)}
    seen = []
    for r in a.itertuples():
        x, g = first.loc[(r.recorder, r.recording, r.whale)], by.get((r.recorder, r.other))
        if g is None:
            seen.append(False)
            continue
        apart = np.hypot(
            g.distance * np.sin(np.radians(g.bearing)) - x.distance * np.sin(np.radians(x.bearing)),
            g.distance * np.cos(np.radians(g.bearing)) - x.distance * np.cos(np.radians(x.bearing)),
        )
        seen.append(bool((g.distance.isna() | (apart <= 2 * 60 * abs(r.lag) + 1500)).any()))
    a["seen"] = seen
    a["lag"] = a.lag.abs()
    return a


if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(26), chart()
    w = whales(folder)
    s = table(folder, w)
    for r, k in s.groupby("recorder", sort=False):
        d = k[k.why == "drawn"]
        print(
            f"  {r:13s} {k.time.sum() / 1440:5.0f} days of sound, near whales in {(k[k.why == 'before'].near > 0).sum():4d} of {(k.why == 'before').sum():5d} heard before"
            f" and in {(d.near > 0).sum():3d} of {len(d):5d} drawn"
        )
    a = again(folder, w)
    by_day = [g.seen.to_numpy() for _, g in a[a.lag == 20].groupby(a.recorder + a.recording.str[:8])]
    pick = [np.concatenate([by_day[i] for i in rng.integers(len(by_day), size=len(by_day))]).mean() for _ in range(2000)]
    low, high = limits(pick)
    back = a[a.lag == 20].seen.mean()
    print("\nA lone whale nearer than 4 km is followed again", ", ".join(f"{k} minutes away in {g.seen.mean():.0%} of {len(g)}" for k, g in a.groupby("lag")))
    print(f"So for each whale that is followed there may be up to {1 / back:.1f} ({1 / high:.1f} to {1 / low:.1f}) that are there")

    print("\nWhales per 100 km2. Followed: nearer than 5 km by the best distance (95% limits by weeks; by the upper limit of the distance; by the lower one).")
    print("All: divided by the share followed again. Map: its value (its limits)")
    g, times = drawn(s, rng)
    of = g.recorder.map(PLACE)
    for place in PLACES:
        for season in (*SEASONS, None):
            k = (s.place == place) & ((s.season == season) if season else True)
            i = np.flatnonzero((of == place) & ((g.season == season) if season else True))
            d, (lo, hi), c = density(s[k]), limits(share(g, times, "near", i)), on_map(s[k], m)
            print(
                f"  {place:13s} {season or 'all year':17s} {d.near:.4f} ({lo:.4f} to {hi:.4f}; {d.surely:.4f}; {d.maybe:.4f}) | all {d.near / back:.4f} | map {c.density:.4f}"
                f" ({c.lower:.4f} to {c.upper:.4f}), {c.density / max(d.near, 1e-9):.1f} times those followed, {c.density / max(d.near / back, 1e-9):.1f} times all"
            )
    print(
        "\nEach recorder: "
        + "; ".join(f"{r} " + ", ".join(f"{q} {density(x).near:.4f}" for q, x in k.groupby("season")) for r, k in s.groupby("recorder", sort=False))
    )

    print(
        f"\nThe four comparisons, {WIDE}% limits by weeks. The map does not fit if its whole span lies outside and each recorder (each year) alone lies on the same side"
    )
    winter, summer = (g.season == q for q in SEASONS)
    for name, one, other, parts in (
        ("entrance, December to May over June to November", (of == PLACES[0]) & winter, (of == PLACES[0]) & summer, "recorder"),
        ("85 km inside, December to May over June to November", (of == PLACES[1]) & winter, (of == PLACES[1]) & summer, "recorder"),
        ("Jordan Basin over 85 km inside", of == PLACES[2], of == PLACES[1], "year"),
        ("85 km inside over entrance", of == PLACES[1], of == PLACES[0], "year"),
    ):
        rows = lambda q: s.merge(g[q][["recorder", "week", "season"]], on=["recorder", "week", "season"])
        x, y = rows(one), rows(other)
        cx, cy = on_map(x, m), on_map(y, m)
        ours = {k: density(x)[k] / density(y)[k] for k in KINDS}
        lo, hi = limits(share(g, times, "near", np.flatnonzero(one), np.flatnonzero(other)), WIDE)
        span = cx.lower / cy.upper, cx.upper / cy.lower
        if parts == "recorder":
            alone = {r: density(x[x.recorder == r]).near / density(y[y.recorder == r]).near for r in x.recorder.unique()}
        else:
            year = lambda q: q.recorder.map(
                {"2022": "2022", "AEON2-507": "2022", "AEON4-504": "2022", "2023": "2023", "AE22023-705": "2023", "AEON4JOB-929": "2023"}
            ).fillna("2024")
            alone = {q: density(x[year(x) == q]).near / density(y[year(y) == q]).near for q in sorted(set(year(x)) & set(year(y)))}
        side = np.sign(cx.density / cy.density - ours["near"])
        out = (hi < span[0] or lo > span[1]) and all(np.sign(cx.density / cy.density - v) == side for v in alone.values())
        print(
            f"  {name}: {ours['near']:.3f} ({lo:.3f} to {hi:.3f}); by the upper limit {ours['surely']:.3f}, by the lower {ours['maybe']:.3f}; alone "
            + ", ".join(f"{k} {v:.3f}" for k, v in alone.items())
            + f" | map {cx.density / cy.density:.3f} (at most {span[0]:.3f} to {span[1]:.3f}): {'THE MAP DOES NOT FIT' if out else 'no contradiction shown'}"
        )

    s.assign(near=s.near, year=s.recording.str[:4]).groupby(["place", "recorder", "year", "month"])[["time", *KINDS]].sum().reset_index().to_csv(
        folder / "months.csv", index=False
    )

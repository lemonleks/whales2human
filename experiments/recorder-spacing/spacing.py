"""How often are sperm whales heard on both of two drifting recorders, by the distance between them? See README.md."""

import hashlib
import sys
import warnings
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import rdata

matplotlib.use("Agg")
warnings.filterwarnings("ignore", "Missing constructor")  # the times are read as seconds, which is what we want
import matplotlib.pyplot as plt

FILES = {
    "pmBin_adrift.rdata": "e677f5a57f8f0118bec95f1a7040551a43fa60bd7545165080174e85049fd656",
    "Deployment_Details_-_deployDetails.csv": "5f0e352c7f74ff975481e034290d9935777c64ecb02081191ccdd73eaedca356",
}
AREAS = {"HUM": "Humboldt", "MBY": "Morro Bay", "ORE": "Oregon"}
EDGES = [0, 5, 10, 20, 40, 80]
BANDS = ["under 5", "5 to 10", "10 to 20", "20 to 40", "40 to 80"]
APART = (3, 12)  # the comparison takes hours this far before or after the hour in question
DRAWS = 5000


def distance_km(lat1, lon1, lat2, lon2):
    """Great circle distance on a sphere of 6371 km."""
    lat1, lon1, lat2, lon2 = (np.radians(v) for v in (lat1, lon1, lat2, lon2))
    h = np.sin((lat1 - lat2) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon1 - lon2) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(h))


def read_hours(folder):
    """One row for each recorder and hour with full effort and a position, and the notes on each recorder."""
    for name, digest in FILES.items():
        path = folder / name
        if not path.is_file():
            raise SystemExit(f"{name} is not in {folder}. The README says where to get it.")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name} is not the version this page was made from (its SHA-256 differs). Nothing was counted.")
    table = pd.DataFrame(rdata.read_rda(folder / "pmBin_adrift.rdata")["pmBinClick_adrift"])
    table = table[(table.pctEff == 1) & table.Latitude.notna()]
    hours = pd.DataFrame({"hour": pd.to_datetime(table.UTC, unit="s"), "site": table.DeploymentSite.astype(str), "recorder": table.DriftName.astype(str)})
    hours = hours.assign(lat=table.Latitude, lon=table.Longitude, heard=table.call.astype(str) == "Clicks").reset_index(drop=True)
    notes = pd.read_csv(folder / "Deployment_Details_-_deployDetails.csv")
    notes = notes[notes.Project == "ADRIFT"].set_index("Data_ID")
    return hours, pd.DataFrame({"quality": notes.Quality_Category, "low_level": notes.Notes.fillna("").str.contains("lower rec")})


def name_groups(hours):
    """Recorders of one site whose times overlap drifted together. A group is called by its site and its first day."""
    names = {}
    spans = hours.groupby(["site", "recorder"]).hour.agg(["min", "max"]).reset_index().sort_values(["site", "min", "recorder"])
    for site, rows in spans.groupby("site"):
        end = pd.Timestamp.min
        for row in rows.itertuples():
            if row.min > end:
                group = f"{site} {row.min:%Y-%m-%d}"
            end = max(end, row.max)
            names[row.recorder] = group
    return hours.recorder.map(names)


def pair_hours(hours, apart=APART):
    """One row for each pair of recorders of a group and each hour that both have, and beside it one recorder's hour against the other's hours 3 to 12 hours earlier or later."""
    pairs = hours.merge(hours.drop(columns="site"), on=["group", "hour"], suffixes=("_a", "_b"))
    pairs = pairs[pairs.recorder_a < pairs.recorder_b].sort_values(["recorder_a", "recorder_b", "hour"], ignore_index=True)
    pairs["km"] = distance_km(pairs.lat_a, pairs.lon_a, pairs.lat_b, pairs.lon_b)
    pairs["both"], pairs["either"] = pairs.heard_a & pairs.heard_b, pairs.heard_a | pairs.heard_b
    pairs["band"] = pd.cut(pairs.km, EDGES, labels=BANDS)
    pairs[["other_both", "other_either", "compared", "over_midnight", "other_band"]] = np.nan
    midnights = pairs.hour.dt.tz_localize("UTC").dt.tz_convert("America/Los_Angeles").dt.strftime("%Y%m%d").to_numpy()
    for rows in pairs.groupby(["recorder_a", "recorder_b"]).indices.values():
        a, b = (pairs[c].to_numpy()[rows].astype(float) for c in ("heard_a", "heard_b"))
        t = pairs.hour.to_numpy()[rows].astype("datetime64[h]").astype(int)
        gap = np.abs(t[:, None] - t[None, :])
        other = ((gap >= apart[0]) & (gap <= apart[1])).astype(float)
        n = other.sum(1)
        pairs.loc[rows, "compared"] = n
        for name, value in (("over_midnight", midnights[rows]), ("other_band", pairs.band.cat.codes.to_numpy()[rows])):
            pairs.loc[rows, name] = (other * (value[:, None] != value[None, :])).sum(1)
        with np.errstate(invalid="ignore"):
            both = (a * (other @ b) + b * (other @ a)) / 2 / n
            pairs.loc[rows, "other_both"] = both
            pairs.loc[rows, "other_either"] = (a + b) / 2 + (other @ (a + b)) / 2 / n - both
    return pairs


def self_check():
    """One degree of latitude is 111.2 km. Three recorders and a stranger give the pairs that can be counted by hand."""
    assert abs(distance_km(40, -124, 41, -124) - 111.195) < 0.01 and abs(distance_km(60, 0, 60, 1) - 55.6) < 0.01
    t = pd.date_range("2022-01-01", periods=5, freq="h")
    # A hears in hours 0 and 1, B in 0 and 4, C has only hour 0. D is elsewhere, E comes a week later.
    rows = [("X", "A", h, h in (0, 1)) for h in range(5)] + [("X", "B", h, h in (0, 4)) for h in range(5)] + [("X", "C", 0, False), ("Y", "D", 0, True)]
    hours = pd.DataFrame([(s, r, t[h], heard, 40.0, -124.0) for s, r, h, heard in rows] + [("X", "E", t[0] + pd.Timedelta(days=7), True, 40.0, -124.0)], columns=["site", "recorder", "hour", "heard", "lat", "lon"])
    hours["group"] = name_groups(hours)
    pairs = pair_hours(hours)
    ab = pairs[(pairs.recorder_a == "A") & (pairs.recorder_b == "B")]
    assert len(pairs) == 7 and set(pairs.recorder_a + pairs.recorder_b) == {"AB", "AC", "BC"}
    assert (ab.both.sum(), ab.either.sum()) == (1, 3)
    # Hour 0 meets hours 3 and 4: A(0) with B(3), B(4) and B(0) with A(3), A(4) is both once in four, either in all four.
    assert (ab.other_both.iloc[0], ab.other_either.iloc[0]) == (0.25, 1.0)


def percent(both, either):
    return 100 * both / either


def draw_groups(sums, rng):
    """Redraw whole groups 5000 times, with replacement. Gives ranges that hold 95% of the redraws, or nothing with fewer than three groups or no shared hour."""
    if len(sums) < 3 or not sums.both.any():
        return dict.fromkeys(["low", "high", "same_weight_low", "same_weight_high", "above_other_hours_low", "above_other_hours_high"], np.nan)
    pick = rng.integers(len(sums), size=(DRAWS, len(sums)))
    v = {c: sums[c].to_numpy(float)[pick] for c in sums}
    pooled = percent(v["both"].sum(1), v["either"].sum(1))
    above = pooled - percent(v["other_both"].sum(1), v["other_either"].sum(1))
    out = {}
    for name, draws in (("", pooled), ("same_weight_", percent(v["both"], v["either"]).mean(1)), ("above_other_hours_", above)):
        out[f"{name}low"], out[f"{name}high"] = np.percentile(draws, [2.5, 97.5])
    return out


def cell(rows, rng):
    """One cell of the table. Only hours with sperm whales on at least one of the two count for the percentages."""
    heard = rows[rows.either]
    # The comparison takes every pair and hour, because a silent hour can meet an hour with whales.
    sums = rows.groupby("group")[["both", "either", "other_both", "other_either"]].sum()
    sums = sums[sums.either > 0]
    total = sums.sum()
    share = percent(total.both, total.either)
    out = {"groups": len(sums), "pairs": len(heard[["recorder_a", "recorder_b"]].drop_duplicates()), "clock_hours": len(heard[["group", "hour"]].drop_duplicates())}
    out |= {
        "pair_hours_all": len(rows),
        "percent_one_recorder": 50 * (rows.heard_a.mean() + rows.heard_b.mean()),
        "percent_both_of_all": 100 * rows.both.mean(),
        "pair_hours_heard": int(total.either),
        "pair_hours_both": int(total.both),
        "percent_both": share,
        "percent_same_weight": percent(sums.both, sums.either).mean(),
    }
    others = percent(total.other_both, total.other_either)
    out |= {"percent_other_hours": others, "above_other_hours": share - others} | draw_groups(sums, rng)
    if len(sums) > 1:
        rest = percent(total.both - sums.both, total.either - sums.either)
        out["strongest_group"] = (rest - share).abs().idxmax()
        out["percent_without_it"] = rest[out["strongest_group"]]
    return out


def cells(pairs, rng):
    rows = []
    for area, name in {**AREAS, "": "All together"}.items():
        for band in BANDS:
            part = pairs[(pairs.band == band) & pairs.site.str.startswith(area)]
            if part.either.any():
                rows.append({"area": name, "km": band} | cell(part, rng))
    return pd.DataFrame(rows)


def near_and_far(pairs, rng):
    """The nearer half of a group's pairs against the farther half (a middle pair is left out), only in hours with sperm whales on a pair of each half.

    The difference is averaged over the hours of a group, then over the groups.
    """
    by_hour = pairs.groupby(["group", "hour"]).km
    rank, n = by_hour.rank(method="first"), by_hour.transform("size")
    half = np.where(rank <= n // 2, "near", np.where(rank > n - n // 2, "far", "middle"))
    heard = pairs.assign(half=half, percent=100.0 * pairs.both)[pairs.either & (half != "middle")]
    hours = heard.groupby(["group", "hour", "half"])[["km", "percent"]].mean().unstack().dropna()
    hours.columns = [f"{half}_{value}" for value, half in hours.columns]
    rows = hours.assign(near_minus_far=hours.near_percent - hours.far_percent).groupby("group").mean()
    draws = rng.choice(rows.near_minus_far, size=(DRAWS, len(rows))).mean(1)
    mean = {"group": f"mean of {len(rows)} groups"} | rows.mean().to_dict() | {"low": np.percentile(draws, 2.5), "high": np.percentile(draws, 97.5)}
    rows.insert(0, "hours", hours.groupby("group").size())
    return pd.concat([rows.reset_index(), pd.DataFrame([mean])])


def silent_recorders(hours, notes):
    """Recorders without one note of sperm whales, in groups where another recorder has some, and how near that one was."""
    rows = []
    for recorder, own in hours.groupby("recorder"):
        others = hours[(hours.group == own.group.iloc[0]) & (hours.recorder != recorder) & hours.heard]
        if own.heard.any() or others.empty:
            continue
        met = own.merge(others, on="hour", suffixes=("", "_o"))
        nearest = met.assign(km=distance_km(met.lat, met.lon, met.lat_o, met.lon_o)).groupby("hour").km.min()
        row = {"recorder": recorder, "group": own.group.iloc[0], "hours": len(own), "hours_another_heard": len(nearest), "of_these_within_5_km": int((nearest <= 5).sum()), "of_these_within_10_km": int((nearest <= 10).sum())}
        rows.append(row | {"median_km": nearest.median()} | notes.loc[recorder].to_dict())
    return pd.DataFrame(rows)


def draw(pairs, table, path):
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.9), sharey=True, layout="constrained")
    heard = pairs[pairs.either].groupby(["site", "group", "band"], observed=True).both.agg(["sum", "size"]).reset_index()
    for ax, (site, area) in zip(axes, AREAS.items()):
        dots = heard[heard.site == site]
        ax.scatter([BANDS.index(b) for b in dots.band], percent(dots["sum"], dots["size"]), s=12 + 1.6 * dots["size"], color="#1f78b4", alpha=0.3, linewidth=0, label="one group (larger: more hours)")
        rows = table[table.area == area]
        x = [BANDS.index(b) for b in rows.km]
        ax.plot(x, rows.percent_both, "o-", color="#08306b", label="same hour, all groups")
        ax.plot(x, rows.percent_other_hours, "s--", color="#d95f02", markersize=4, label="3 to 12 hours earlier or later")
        for i, n in zip(x, rows.groups):
            ax.text(i, -13, f"{n}", ha="center", fontsize=9, color="#444444")
        ax.set(title=area, xticks=range(len(BANDS)), xticklabels=[b.replace(" to ", "-") for b in BANDS], ylim=(-18, 105), xlim=(-0.5, 4.5), xlabel="km between the two recorders")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set(ylabel="heard on both, % of the hours\nheard on either", yticks=range(0, 101, 20))
    axes[0].text(-0.45, -6, "groups:", fontsize=8, color="#444444")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncols=3, frameon=False)
    fig.savefig(path, dpi=130)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Use: python3 spacing.py FOLDER_WITH_THE_TWO_FILES FOLDER_FOR_THE_RESULTS")
    source, out = (Path(p).expanduser().resolve() for p in sys.argv[1:])
    if out.is_relative_to(Path(__file__).resolve().parents[2]):
        raise SystemExit("Please give a folder for the results that is outside the repository.")
    self_check()
    hours, notes = read_hours(source)
    hours["group"] = name_groups(hours)
    pairs = pair_hours(hours)
    rng = np.random.default_rng(1)
    silent = silent_recorders(hours, notes)
    low = notes.index[notes.low_level]
    without = lambda names: ~(pairs.recorder_a.isin(names) | pairs.recorder_b.isin(names))
    # The log of ADRIFT_017 has sperm whales from 12:00:30 to 15:03 on a day when it began to record at 18:59:59 UTC. That is 7 hours off, local time.
    moved = hours.assign(heard=hours.heard | ((hours.recorder == "ADRIFT_017") & hours.hour.between("2022-04-25 19:00", "2022-04-25 22:00")))
    kept = {"all recorders": pairs, "without silent recorders": pairs[without(silent.recorder)], "without recorders noted as too quiet": pairs[without(low)]}
    halves = pd.concat([near_and_far(p, rng).assign(kept=name) for name, p in kept.items()])
    kept |= {"ADRIFT_017 moved by 7 hours": pair_hours(moved), "compared with 6 to 12 hours away": pair_hours(hours, (6, 12))}
    table = pd.concat([cells(p, rng).assign(kept=name) for name, p in kept.items()])
    by_pair = (
        pairs.groupby(["group", "recorder_a", "recorder_b"])
        .agg(hours=("km", "size"), km_min=("km", "min"), km_median=("km", "median"), km_max=("km", "max"), heard_a=("heard_a", "sum"), heard_b=("heard_b", "sum"), both=("both", "sum"), either=("either", "sum"))
        .reset_index()
    )
    for side in "ab":
        by_pair = by_pair.join(notes.add_suffix(f"_{side}"), on=f"recorder_{side}")

    out.mkdir(parents=True, exist_ok=True)
    columns = ["group", "hour", "recorder_a", "recorder_b", "km", "heard_a", "heard_b"]
    pairs[columns].assign(hour=pairs.hour.dt.strftime("%Y-%m-%dT%HZ")).to_csv(out / "pair_hours.csv", index=False, float_format="%.2f")
    for name, frame in {"cells": table, "near_far": halves, "silent": silent, "pairs": by_pair}.items():
        frame.to_csv(out / f"{name}.csv", index=False, float_format="%.1f")
    draw(pairs, table[table.kept == "all recorders"], out / "spacing.png")

    met = pairs.groupby("group").either.sum()
    print(f"{hours.recorder.nunique()} recorders, {len(hours)} hours with full effort. {len(met)} groups of two or more, {(met > 0).sum()} of them with sperm whales.")
    print(f"{len(pairs)} pairs and hours, {pairs.either.sum()} of them with sperm whales on at least one of the two, from {len(pairs[pairs.either].groupby(['group', 'hour']))} different hours.")
    sums = pairs[["compared", "over_midnight", "other_band"]].sum()
    print(f"Hours compared 3 to 12 hours apart: {percent(sums.over_midnight, sums.compared):.0f}% cross local midnight, {percent(sums.other_band, sums.compared):.0f}% are in another distance band.")
    pd.set_option("display.width", 300, "display.max_columns", 40, "display.float_format", "{:.0f}".format)
    shown = table[(table.kept == "all recorders") | (table.area == "All together")].drop(columns=["pairs", "clock_hours"])
    rates = shown[["percent_one_recorder", "percent_both_of_all"]].map("{:.1f}".format)
    print(shown.assign(**rates).to_string(index=False), halves.to_string(index=False, float_format="{:.1f}".format), silent.to_string(index=False), sep="\n\n")


if __name__ == "__main__":
    main()

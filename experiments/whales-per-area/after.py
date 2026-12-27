"""Looked at after the count, so nothing here has a vote. python3 after.py counted > after.txt"""

import pathlib
import sys

import count as c
import numpy as np
import pandas as pd

if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(26), c.chart()
    s = c.table(folder, c.whales(folder))[0]
    jordan, inside = c.PLACES[2], c.PLACES[1]
    d = c.together(s, jordan, inside)
    x, y = (c.rows(d, (p, None)) for p in (jordan, inside))
    print(f"All recordings of the sample: {s.seconds.sum() / 86400:.1f} days of sound that stand for {s.time.sum() / 1440:.1f}. Jordan Basin: {s[s.place == jordan].seconds.sum() / 86400:.1f} and {s[s.place == jordan].time.sum() / 1440:.1f}")
    print(f"\nJordan Basin and 85 km inside on their {x.day.nunique()} and {y.day.nunique()} common days, whales followed per 100 km2 and the map for the same months")
    print(f"  all           {c.rate(x):.4f} (map {c.on_map(x, m).density:.4f}) and {c.rate(y):.4f} (map {c.on_map(y, m).density:.4f})")
    for name, q in ((jordan, x), (inside, y)):
        lot = q[q.why != "before"]
        print(f"  {name}: a near whale in {(lot.near > 0).sum()} of {len(lot)} recordings drawn by lot")
    for name, months in [(f"month {k}", [k]) for k in range(1, 13)] + [("April to June", [4, 5, 6])]:
        a, b = (q[q.month.isin(months)] for q in (x, y))
        if len(a) and len(b):
            u, v, at, bt = c.rate(a), c.rate(b), c.on_map(a, m).density, c.on_map(b, m).density
            print(f"  {name:13s} {u:.4f} (map {at:.4f}) and {v:.4f} (map {bt:.4f})")

    print("\nJordan Basin alone, all days: followed (95% limits; only those whose upper limit is nearer than 5 km), the map (its limits)")
    for name, months in (("April to June", [4, 5, 6]), ("July to March", [7, 8, 9, 10, 11, 12, 1, 2, 3])):
        for year in (None, 2022, 2023):
            q = s[(s.place == jordan) & s.month.isin(months) & ((s.year == year) if year else True)]
            lo, hi = c.limits(c.draws(q, rng))
            t = c.on_map(q, m)
            print(
                f"  {name} {year or 'both years'}: {c.rate(q):.4f} ({lo:.4f} to {hi:.4f}; {c.rate(q, 'surely'):.4f}), map {t.density:.4f} ({t.lower:.4f} to {t.upper:.4f}),"
                f" {c.rate(q) / t.density:.1f} times the map; near whales on {q[q.near > 0].day.nunique()} of {q.day.nunique()} days"
            )

    print("\nApril to June again, only whales with clear pulses whose upper limit of distance is nearer than 5 km as well")
    w = c.whales(folder)
    both = w.assign(near=w.surely * w.pulses.notna())
    b = c.table(folder, both)[0]
    for year in (2022, 2023):
        q = b[(b.place == jordan) & b.month.isin([4, 5, 6]) & (b.year == year)]
        part = (q.near * q.weight).groupby(q.day).sum()
        print(f"  {year}: {c.rate(q):.5f}, map {c.on_map(q, m).density:.4f}, on {(part > 0).sum()} days, the richest day has {part.max() / part.sum():.0%} of it")

    ours, (value, span) = c.ratio(x, y), c.map_ratio(x, y, m)
    print(f"\nWhales in Jordan Basin would have to be followed {ours / value:.0f} times as well as 85 km inside for the map to be right in its middle, {ours / span[1]:.0f} times for its upper end")
    print("\nIf every distance in Jordan Basin were so many times as long, and every one 85 km inside so many times as short: the ratio (98.75% limits). It was " + f"{ours:.2f}, the map has at most {span[1]:.2f}")
    raw = pd.read_csv(folder / "whales.csv.gz", dtype={"recorder": str})
    pulses = pd.read_csv(folder / "pulses.csv.gz", dtype={"recorder": str})
    raw = raw.assign(long=raw["to"] - raw["from"] + 1).merge(pulses, on=[*c.KEY, "whale"], how="left")
    for far, near in ((1.5, 1), (2, 1), (2.5, 1), (3, 1), (3.5, 1), (1.5, 1.5), (2, 2), (2.5, 2.5)):
        k = raw.recorder.map(c.PLACE).map({jordan: far, inside: 1 / near}).fillna(1.0)
        t = c.together(c.table(folder, c.measure(raw.assign(**{q: raw[q] * k for q in ("distance", "low", "high")}), c.NEAR))[0], jordan, inside)
        a, b = (c.rows(t, (p, None)) for p in (jordan, inside))
        lo, hi = c.limits(c.draws(a, rng) / np.maximum(c.draws(b, rng), 1e-12), c.WIDE)
        print(f"  {far:g} and {near:g}: {c.ratio(a, b):.2f} ({lo:.2f} to {hi:.2f})")
    mix = c.mixtures(folder)
    print("\nWhales whose sound was mixed into other recordings of the same recorder")
    for when in c.SEASONS:
        a, b = (mix[(mix.place == p) & (mix.season == when)] for p in (jordan, inside))
        print(f"  {when}: of the minutes of whales mixed in, {a.near.sum() / a.there.sum():.2f} are found again near in Jordan Basin and {b.near.sum() / b.there.sum():.2f} 85 km inside")

    given = pd.read_csv(folder / "mixed.csv", dtype={"recorder": str})
    given = given.assign(place=given.recorder.map(c.PLACE), of=c.season(given.giver)).drop_duplicates(["recorder", "giver", "whale"])
    print("\nThe whales that were mixed in, by their own season, and how many of them have no upper limit nearer than 5 km")
    for p, g in given.groupby("place"):
        print(f"  {p}: {len(g)}, {(g.of == c.WINTER).sum()} of them from December to May, {(~(g.high < c.NEAR)).sum()} without such a limit")

    print("\nHow loud was the sea (median, quarter to three quarters, as heard.py measures it), and days with a near whale")
    for p in c.PLACES:
        for when in c.SEASONS:
            q = s[(s.place == p) & (s.season == when)]
            z = q.noise.repeat(q.weight.round().astype(int))
            print(
                f"  {p}, {when}: {z.median():.1f} dB ({z.quantile(0.25):.1f} to {z.quantile(0.75):.1f}); near whales on {q[q.near > 0].day.nunique()} of {q.day.nunique()} days,"
                f" in {(q.near > 0).sum()} recordings"
            )
    quiet = [np.nanquantile(np.concatenate([x.noise, y.noise]), k) for k in (0.25, 0.5, 0.75)]
    print("\nJordan Basin over 85 km inside in recordings that were equally loud, from the quietest quarter to the loudest")
    for lo, hi in zip([-np.inf, *quiet], [*quiet, np.inf]):
        a, b = (q[(q.noise > lo) & (q.noise <= hi)] for q in (x, y))
        print(f"  {lo:.1f} to {hi:.1f} dB: {c.rate(a):.4f} and {c.rate(b):.4f}, ratio {c.ratio(a, b):.1f} (map {c.on_map(a, m).density / c.on_map(b, m).density:.3f})")

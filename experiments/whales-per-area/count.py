"""How many sperm whales are there near three places, and does the map fit? python3 count.py FOLDER > count.txt

FOLDER holds heard.csv.gz and pulses.csv.gz (heard.py), whales.csv.gz (../whale-distances/table.py for all recordings of sample.csv.gz and again.csv), mixed.csv and mixed-whales.csv.gz (mixed.py,
then the same table). The rules are in plan.md. python3 count.py FOLDER --if-the-map-were-right: how often would the rules say "does not fit" in seas where it does?"""

import pathlib
import sys

import numpy as np
import pandas as pd
from draw import STAY

HERE = pathlib.Path(__file__).resolve().parent
NEAR = 5000  # m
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
WINTER, SUMMER = SEASONS = ("December to May", "June to November")
KINDS = ("near", "surely", "maybe", "pulsed")  # by the best distance, by its upper limit, by its lower limit, by the best distance and with clear pulses
DRAWS, WIDE = 4000, 98.75  # %: four comparisons, together wrong one time in twenty
ENOUGH = 60  # minutes of near whales in a year or at a recorder, with less it is not asked alone
KEY = ["recorder", "recording"]
COMPARE = (  # name, one place and season, the other, what is shown alone
    ("entrance, December to May over June to November", (PLACES[0], WINTER), (PLACES[0], SUMMER), "recorder"),
    ("85 km inside, December to May over June to November", (PLACES[1], WINTER), (PLACES[1], SUMMER), "recorder"),
    ("Jordan Basin over 85 km inside", (PLACES[2], None), (PLACES[1], None), "year"),
    ("85 km inside over the entrance", (PLACES[1], None), (PLACES[0], None), "year"),
)


def area(near):
    return np.pi * (near / 1e4) ** 2  # in 100 km2


def whales(folder):
    """Minutes of each whale nearer than NEAR, by the four ways to tell"""
    w = pd.read_csv(folder / "whales.csv.gz", dtype={"recorder": str})
    w["long"] = w["to"] - w["from"] + 1  # minutes, each window of the finder is one minute long
    if (folder / "pulses.csv.gz").exists():
        w = w.merge(pd.read_csv(folder / "pulses.csv.gz", dtype={"recorder": str}), on=[*KEY, "whale"], how="left")
    else:
        w["pulses"] = 1.0
    return measure(w, NEAR)


def measure(w, near):
    return w.assign(
        near=w.long * (w.distance < near),
        surely=w.long * (w.high < near),
        maybe=w.long * ((w.low < near) | w.distance.isna()),
        pulsed=w.long * ((w.distance < near) & w.pulses.notna()),
    )


def table(folder, w):
    """One line for each recording: how much time it stands for and the minutes of near whales in it"""
    s = pd.read_csv(HERE / "sample.csv.gz", dtype={"recorder": str}).merge(pd.read_csv(folder / "heard.csv.gz", dtype={"recorder": str}), on=KEY, how="left")
    lost = s.seconds.isna()
    s = s[~lost].merge(w.groupby(KEY)[list(KINDS)].sum().reset_index(), on=KEY, how="left").fillna(dict.fromkeys(KINDS, 0.0))
    s["day"] = pd.to_datetime(s.recording.str[:8])
    s["place"], s["month"], s["year"] = s.recorder.map(PLACE), s.day.dt.month, s.day.dt.year
    s["season"] = np.where(s.month.between(6, 11), SUMMER, WINTER)
    s["week"] = (s.day - s.recorder.map({r: pd.Timestamp(a) for r, (_, a, _) in STAY.items()})).dt.days // 7
    s["time"] = s.weight * s.seconds / 60
    return s, int(lost.sum())


def together(s, a, b):
    """The days on which both places had a recorder on the floor"""
    days = [set().union(*(pd.date_range(*STAY[r][1:]) for r, p in PLACE.items() if p == q)) for q in (a, b)]
    return s[s.day.isin(days[0] & days[1])]


def rows(s, which):
    place, season = which
    return s[(s.place == place) & ((s.season == season) if season else True)]


def rate(x, kind="near", near=NEAR):
    return (x[kind] * x.weight).sum() / x.time.sum() / area(near)


def draws(x, rng, kind="near", near=NEAR):
    """The density DRAWS times. Weeks are drawn again within their recorder. And the lot may have missed whales: as many recordings with one as a lot that found k of them allows (Gamma
    of k + 1/2) in place of the k that it found"""
    g = (
        x.assign(sure=x[kind] * (x.why == "before"), lot=x[kind] * x.weight * (x.why != "before"))
        .groupby(["recorder", "week"])[["time", "sure", "lot"]]
        .sum()
        .reset_index()
    )
    times = np.zeros((DRAWS, len(g)))
    for k in g.groupby("recorder").indices.values():
        times[:, k] = rng.multinomial(len(k), np.full(len(k), 1 / len(k)), DRAWS)
    lot, hit = x[x.why != "before"], x[x[kind] > 0]
    found = lot[lot[kind] > 0]
    each = (found[kind] * found.weight).mean() if len(found) else (hit[kind].mean() if len(hit) else 7.0) * (lot.weight.mean() if len(lot) else 0)
    missed = rng.gamma(0.5, 1, DRAWS) * (each if len(lot) else 0)
    return (times @ (g.sure + g.lot).to_numpy() + missed) / np.maximum(times @ g.time.to_numpy(), 1e-9) / area(near)


def limits(v, wide=95.0):
    v = v[np.isfinite(v)]
    return np.percentile(v, [50 - wide / 2, 50 + wide / 2]) if len(v) else (np.nan, np.nan)


def chart():
    return pd.read_csv(HERE / "map.csv").set_index(["place", "month"])[["density", "lower", "upper"]]


def on_map(x, m):
    """The map for the same months, each as long as it was recorded"""
    t = x.groupby(["place", "month"]).time.sum()
    return m.loc[t.index].mul(t, axis=0).sum() / t.sum()


def ratio(x, y, kind="near"):
    return rate(x, kind) / rate(y, kind) if rate(y, kind) > 0 else np.inf


def minutes(x):
    return (x.near * x.weight).sum()


def strongest_out(x):
    """Without the week that has most minutes of near whales"""
    w = (x.near * x.weight).groupby([x.recorder, x.week]).sum()
    r, k = w.idxmax()
    return x[~((x.recorder == r) & (x.week == k))]


def compare(s, m, rng, again=None, only=None):
    """The four comparisons. For each: what is shown and which of the conditions for "the map does not fit" are met"""
    out = []
    for name, one, other, part in COMPARE if only is None else [COMPARE[only]]:
        d = s if part == "recorder" else together(s, one[0], other[0])
        x, y = rows(d, one), rows(d, other)
        cx, cy = on_map(x, m), on_map(y, m)
        ours, value, span = ratio(x, y), cx.density / cy.density, (cx.lower / cy.upper, cx.upper / cy.lower)
        spread = lambda a, b: limits(draws(a, rng) / np.maximum(draws(b, rng), 1e-12), WIDE)
        far = lambda lo, hi: hi < span[0] or lo > span[1]
        low, high = spread(x, y)
        alone = {
            k: ratio(x[x[part] == k], y[y[part] == k])
            for k in sorted(set(x[part]) & set(y[part]))
            if minutes(x[x[part] == k]) + minutes(y[y[part] == k]) >= ENOUGH
        }
        side = np.sign(ours - value)
        less = (x, strongest_out(y)) if side < 0 else (strongest_out(x), y)
        met = {
            "outside the span of the map": far(low, high),
            "each alone on the same side": all(np.sign(v - value) == side for v in alone.values()),
            "without the strongest week": far(*spread(*less)),
        }
        pulsed = ratio(x, y, "pulsed")
        met["with clear pulses only"] = pulsed < span[0] if side < 0 else pulsed > span[1]
        if part == "year":  # two places may differ in how well distances are told
            most = rate(x, "maybe") / max(rate(y, "surely"), 1e-12) if side < 0 else rate(x, "surely") / max(rate(y, "maybe"), 1e-12)
            met["with all errors of distance against it"] = most < span[0] if side < 0 else most > span[1]
        if again is not None:
            f = np.mean([again[p, q] for p, q in again if p == other[0] and other[1] in (None, q)]) / np.mean(
                [again[p, q] for p, q in again if p == one[0] and one[1] in (None, q)]
            )
            met["put right for whales that are missed"] = far(low * f, high * f)
        out.append((name, ours, low, high, alone, value, span, pulsed, met))
    return out


def mixtures(folder):
    """Whales whose sound was added to drawn recordings: share of their minutes that is found again nearer than NEAR, by place and season, and the distances"""
    a = pd.read_csv(folder / "mixed.csv", dtype={"recorder": str})
    w = pd.read_csv(folder / "mixed-whales.csv.gz", dtype={"recorder": str}).rename(columns={"recording": "host"})
    heard = pd.read_csv(folder / "mixed-heard.csv.gz", dtype={"recorder": str}).rename(columns={"recording": "host"})
    a = a.merge(heard[["recorder", "host", "seconds"]], on=["recorder", "host"])
    lines = []
    for r in a.itertuples():
        start, stop = getattr(r, "_7"), min(r.to, r.seconds / 60 - 0.5)
        g = w[(w.recorder == r.recorder) & (w.host == r.host)]
        off = np.abs((g.bearing - r.bearing + 180) % 360 - 180)
        g = g[(off < 6) & (g["from"] <= stop) & (g["to"] >= start)]
        long = np.minimum(g["to"], stop) - np.maximum(g["from"], start) + 1
        if stop - start >= 2:
            lines.append(
                (
                    PLACE[r.recorder],
                    r.season,
                    stop - start + 1,
                    long.sum(),
                    long[g.distance < NEAR].sum(),
                    g.distance.min() / r.distance if g.distance.notna().any() else np.nan,
                )
            )
    return pd.DataFrame(lines, columns=["place", "season", "there", "followed", "near", "times"])


def returns(folder, w, s, rng):
    """How often is a whale that is there followed again? And how often does a whale stand at such a place on another day of the season?"""
    a = pd.read_csv(HERE / "again.csv", dtype={"recorder": str})
    heard = pd.read_csv(folder / "heard.csv.gz", dtype={"recorder": str})
    a = a.merge(heard.rename(columns={"recording": "other"})[["recorder", "other", "seconds"]], on=["recorder", "other"])
    first, by = w.set_index([*KEY, "whale"]), {k: g for k, g in w.groupby(KEY)}
    lots = {k: g.recording.to_numpy() for k, g in s[s.why != "before"].groupby(["recorder", "season"])}

    def there(x, recorder, other, lag):
        g = by.get((recorder, other))
        if g is None:
            return False
        b, c = np.radians(g.bearing), np.radians(x.bearing)
        apart = np.hypot(g.distance * np.sin(b) - x.distance * np.sin(c), g.distance * np.cos(b) - x.distance * np.cos(c))
        return bool((apart <= 2 * 60 * lag + 1500).any())  # 2 m/s, and the error of both distances

    seen, chance = [], []
    for r in a.itertuples():
        x, lag = first.loc[(r.recorder, r.recording, r.whale)], abs(r.lag)
        seen.append(there(x, r.recorder, r.other, lag))
        pool = lots.get((r.recorder, SUMMER if 6 <= int(r.recording[4:6]) <= 11 else WINTER), [])
        chance.append(np.mean([there(x, r.recorder, o, lag) for o in rng.choice(pool, min(40, len(pool)), replace=False)]) if len(pool) else np.nan)
    return a.assign(seen=seen, chance=chance, lag=a.lag.abs())


def say(found):
    for name, ours, low, high, alone, value, span, pulsed, met in found:
        print(f"  {name}: {ours:.3f} ({low:.3f} to {high:.3f}), with clear pulses {pulsed:.3f}; alone " + ", ".join(f"{k} {v:.3f}" for k, v in alone.items()))
        print(f"    on the map {value:.3f} (at most {span[0]:.3f} to {span[1]:.3f}). " + "; ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in met.items()))
        print("    " + ("THE MAP DOES NOT FIT" if all(met.values()) else "no contradiction shown"))


def if_right(s, m, rng, seas=200):
    """Seas in which the map is right. What was known before stays. For each comparison so many whales are added to the recordings that nobody had heard, on days by lot and several
    recordings in a row, that both sides together have the ratio of the map. Then the lot is drawn from them as it was. Only comparisons that the known whales contradict can be tested"""
    global DRAWS
    DRAWS, known = 600, s.assign(**{k: s[k].where(s.why == "before", 0.0) for k in KINDS})
    print(f"\nIf the map were right: how often do the rules say that it does not fit? {seas} seas each, whales in runs of 1 and of 6 recordings")
    for c, (name, one, other, part) in enumerate(COMPARE):
        d = known if part == "recorder" else together(known, one[0], other[0])
        x, y = rows(d, one), rows(d, other)
        cx, cy = on_map(x, m), on_map(y, m)
        want = cx.density / cy.density
        few = x if ratio(x, y) < want else y  # the side to which whales must be added
        need = want * minutes(y) * x.time.sum() / y.time.sum() - minutes(x) if few is x else minutes(x) * y.time.sum() / x.time.sum() / want - minutes(y)
        lot = few[few.why != "before"]
        wrong = []
        for run in (1, 6):
            count = 0
            for _ in range(seas):
                t = known.near.copy()
                added = 0.0
                while (
                    added < need
                ):  # a run of recordings, 7 minutes of a whale in each, in one block of six hours; the lot holds each of them with the chance 1 / weight
                    at = lot.index[rng.choice(len(lot), p=(lot.weight / lot.weight.sum()).to_numpy())]
                    added += 7.0 * run
                    if rng.random() < min(run / known.weight[at], 1.0):
                        t[at] = 7.0
                sea = known.assign(
                    near=t, surely=np.where(known.why == "before", known.surely, t), maybe=np.where(known.why == "before", known.maybe, t), pulsed=t
                )
                got = compare(sea, m, rng, only=c)[0][-1]
                count += all(got.values())
            wrong.append(count / seas)
        print(f"  {name}: {need / 60:.0f} more hours of whales needed; wrongly 'does not fit' in {wrong[0]:.1%} and {wrong[1]:.1%}")


if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(26), chart()
    w = whales(folder)
    s, lost = table(folder, w)
    if "--if-the-map-were-right" in sys.argv:
        if_right(s, m, rng)
        sys.exit()
    print(f"{len(s)} recordings, {lost} more could not be heard")
    for r, k in s.groupby("recorder", sort=False):
        d = k[k.why != "before"]
        print(
            f"  {r:13s} {k.time.sum() / 1440:5.0f} days of sound; near whales in {(k[k.why == 'before'].near > 0).sum():4d} of {(k.why == 'before').sum():5d} heard before"
            f" and in {(d.near > 0).sum():3d} of {len(d):5d} drawn"
        )
    mix = again = None
    if (folder / "mixed.csv").exists():
        mix = mixtures(folder)
        again = {k: g.near.sum() / g.there.sum() for k, g in mix.groupby(["place", "season"])}
        print(
            "\nReal near whales, their sound added to drawn recordings: share of their minutes followed again; followed and nearer than 5 km; distance over the true one; whales"
        )
        for k, g in mix.groupby(["place", "season"]):
            print(
                f"  {k[0]:13s} {k[1]:17s} {g.followed.sum() / g.there.sum():.2f} {g.near.sum() / g.there.sum():.2f} {g.times.median():.2f} ({g.times.quantile(0.25):.2f} to {g.times.quantile(0.75):.2f}) {len(g)}"
            )
    a = returns(folder, w, s, rng)
    print(
        "\nA lone whale nearer than 4 km is followed again, or another one at such a place: "
        + "; ".join(f"{k} minutes away {g.seen.mean():.0%} of {len(g)}, on other days {g.chance.mean():.1%}" for k, g in a.groupby("lag"))
    )
    back = a[a.lag == 20].seen.mean()

    print(
        "\nWhales per 100 km2. Followed: nearer than 5 km by the best distance (95% limits; by its upper limit; by its lower limit). Then the map (its limits), and by how much it is higher."
    )
    print(f"Last: the same if whales are silent, missed or gone as often as those looked for 20 minutes away ({back:.0%} found)")
    for place in PLACES:
        for season in (*SEASONS, None):
            x = rows(s, (place, season))
            v, c = rate(x), on_map(x, m)
            lo, hi = limits(draws(x, rng))
            print(
                f"  {place:13s} {season or 'all year':17s} {v:.4f} ({lo:.4f} to {hi:.4f}; {rate(x, 'surely'):.4f}; {rate(x, 'maybe'):.4f}) | map {c.density:.4f} ({c.lower:.4f} to {c.upper:.4f}),"
                f" {c.density / max(v, 1e-9):.1f} times | {c.density * back / max(v, 1e-9):.1f} times"
            )

    print(f"\nThe four comparisons, {WIDE}% limits. All conditions must be met")
    say(compare(s, m, rng, again))

    print("\nReadings without a vote")
    edges = [0, 2000, 3000, 4000, 5000, 6000, 8000, 10000]
    k = w.merge(s[[*KEY, "weight", "place", "season", "noise"]], on=KEY)
    for place in PLACES:
        q, t = k[k.place == place], s[s.place == place].time.sum()
        print(
            f"  {place}, per 100 km2 in rings: "
            + ", ".join(
                f"{a / 1000:.0f} to {b / 1000:.0f} km {(q.long * q.weight)[(q.distance >= a) & (q.distance < b)].sum() / t / (area(b) - area(a)):.4f}"
                for a, b in zip(edges, edges[1:])
            )
        )
    for near in (3000, 4000, 6000, 8000):
        z, _ = table(folder, measure(w, near))
        print(
            f"  circle of {near / 1000:.0f} km: "
            + "; ".join(
                f"{ratio(rows(d, one), rows(d, other)):.3f}"
                for _, one, other, part in COMPARE
                for d in (z if part == "recorder" else together(z, one[0], other[0]),)
            )
        )
    s.assign(minutes=s.near * s.weight).groupby(["place", "recorder", "year", "month"])[["time", "minutes"]].sum().reset_index().to_csv(
        folder / "months.csv", index=False
    )

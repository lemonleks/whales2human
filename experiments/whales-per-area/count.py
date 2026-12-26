"""How many sperm whales are there near three places, and does the map fit? python3 count.py FOLDER > count.txt

FOLDER holds heard.csv.gz and pulses.csv.gz (heard.py), whales.csv.gz (../whale-distances/table.py for all recordings of sample.csv.gz and again.csv), and mixed.csv, mixed-whales.csv.gz and
mixed-heard.csv.gz (mixed.py, then the same table and heard.py). The rules are in plan.md, their test on made-up tables in test_count.py.
python3 count.py FOLDER --if-the-map-were-right: how often would the rules say "does not fit" in seas where it does?
python3 count.py FOLDER --if-the-map-were-off: and in seas where it is wrong by a factor of 2, 4 or 8 either way?"""

import itertools
import pathlib
import sys

import numpy as np
import pandas as pd
from draw import STAY

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "whale-distances"))
from table import NO_WHALE  # noqa: E402  days of mechanical pulses, all tracks of them are dropped there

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


def season(recording):
    return np.where(recording.str[4:6].astype(int).between(6, 11), SUMMER, WINTER)


def block(s):
    return s.recorder + "." + s.recording.str[:8] + "." + (s.recording.str[9:11].astype(int) // 6).astype(str)


def noisy(recorder, recording):
    """Days on which nobody can say whether a whale was there"""
    return np.array([n[:8] in NO_WHALE.get(r, ()) for r, n in zip(recorder, recording)], bool)


def whales(folder):
    """Minutes of each whale nearer than NEAR, by the four ways to tell"""
    w = pd.read_csv(folder / "whales.csv.gz", dtype={"recorder": str})
    w["long"] = w["to"] - w["from"] + 1  # minutes, each window of the finder is one minute long
    w = w.merge(pd.read_csv(folder / "pulses.csv.gz", dtype={"recorder": str}), on=[*KEY, "whale"], how="left")
    return measure(w, NEAR)


def measure(w, near):
    return w.assign(
        near=w.long * (w.distance < near),
        surely=w.long * (w.high < near),
        maybe=w.long * ((w.low < near) | w.distance.isna()),
        pulsed=w.long * ((w.distance < near) & w.pulses.notna()),
    )


def table(folder, w, sample=HERE / "sample.csv.gz", noise_too=False):
    """One line for each recording that could be heard: how much time it stands for and the minutes of near whales in it. What is lost of a lot is stood for by the rest of its six hours.
    Noisy days count neither as time nor as sea without whales"""
    s = pd.read_csv(sample, dtype={"recorder": str}).merge(pd.read_csv(folder / "heard.csv.gz", dtype={"recorder": str}), on=KEY, how="left")
    s = s if noise_too else s[~noisy(s.recorder, s.recording)].reset_index(drop=True)
    lot, s["block"] = s.why != "before", block(s)
    have = s[lot].groupby("block").seconds
    s.loc[lot, "weight"] *= have.transform("size") / have.transform("count").replace(0, np.nan)
    lost, empty = s.seconds.isna(), int((have.count() == 0).sum())
    s = s[~lost].merge(w.groupby(KEY)[list(KINDS)].sum().reset_index(), on=KEY, how="left").fillna(dict.fromkeys(KINDS, 0.0))
    s["day"] = pd.to_datetime(s.recording.str[:8])
    s["place"], s["month"], s["year"], s["season"] = s.recorder.map(PLACE), s.day.dt.month, s.day.dt.year, season(s.recording)
    s["week"] = (s.day - s.recorder.map({r: pd.Timestamp(a) for r, (_, a, _) in STAY.items()})).dt.days // 7
    s["time"] = s.weight * s.seconds / 60
    return s, int(lost.sum()), empty


def together(s, a, b, noise_too=False):
    """The days on which both places had a recorder on the floor that could tell"""
    out = {} if noise_too else NO_WHALE
    days = [set().union(*(set(pd.date_range(*STAY[r][1:])) - set(map(pd.Timestamp, out.get(r, ()))) for r, p in PLACE.items() if p == q)) for q in (a, b)]
    return s[s.day.isin(days[0] & days[1])]


def rows(s, which):
    place, when = which
    return s[(s.place == place) & ((s.season == when) if when else True)]


def minutes(x, kind="near"):
    return (x[kind] * x.weight).sum()


def rate(x, kind="near", near=NEAR):
    return minutes(x, kind) / x.time.sum() / area(near)


def draws(x, rng, kind="near", near=NEAR):
    """The density DRAWS times. Weeks are drawn again within their recorder. A lot in which k recordings with near whales were found could as well have had another number of them: a number
    drawn from a gamma distribution of k + 1/2 takes the place of k. If k is 0, each is taken to be as long as such whales are in x"""
    lot, hit = x.why != "before", x[kind] > 0
    g = (
        x.assign(known=x[kind] * ~lot, drawn=x[kind] * x.weight * lot, found=1.0 * (lot & hit))
        .groupby(["recorder", "week"])[["time", "known", "drawn", "found"]]
        .sum()
        .reset_index()
    )
    times = np.zeros((DRAWS, len(g)))
    for k in g.groupby("recorder").indices.values():
        times[:, k] = rng.multinomial(len(k), np.full(len(k), 1 / len(k)), DRAWS)
    drawn, k = times @ g.drawn.to_numpy(), times @ g.found.to_numpy()
    each = (
        (x[kind] * x.weight)[lot & hit].mean()
        if (lot & hit).any()
        else (x[kind][hit].mean() if hit.any() else 7.0) * x.weight[lot].mean()
        if lot.any()
        else 0.0
    )
    drawn = np.where(k > 0, drawn / np.maximum(k, 1), each) * rng.gamma(k + 0.5)
    return (times @ g.known.to_numpy() + drawn) / np.maximum(times @ g.time.to_numpy(), 1e-9) / area(near)


def righted(x, share, rng):
    """The same, each season put right by the share of whales that is found again, with the error of this share. A share of nothing leaves room for any number"""
    with np.errstate(divide="ignore", invalid="ignore"):
        return sum(draws(q, rng) * q.time.sum() / x.time.sum() / share[k] for k, q in x.groupby(["place", "season"]))


def limits(v, wide=95.0):
    """Draws without bound stay in, and one that cannot be told counts at both ends"""
    unknown, k = np.isnan(v), int(len(v) * (50 - wide / 2) / 100)
    return (np.nan, np.nan) if unknown.all() else (np.sort(np.where(unknown, 0.0, v))[k], np.sort(np.where(unknown, np.inf, v))[-1 - k])


def chart():
    return pd.read_csv(HERE / "map.csv").set_index(["place", "month"])[["density", "lower", "upper"]]


def on_map(x, m):
    """The map for the same months, each as long as it was recorded"""
    t = x.groupby(["place", "month"]).time.sum()
    return m.loc[t.index].mul(t, axis=0).sum() / t.sum()


def over(a, b):
    return a / b if b > 0 else np.inf if a > 0 else np.nan


def ratio(x, y, kind="near"):
    return over(rate(x, kind), rate(y, kind)) if len(x) and len(y) else np.nan


def strongest(x):
    """The days of the week that has most minutes of near whales"""
    r, k = (x.near * x.weight).groupby([x.recorder, x.week]).sum().idxmax()
    return x.day[(x.recorder == r) & (x.week == k)].unique()


def map_ratio(x, y, m):
    """What the map says for the months of x over those of y, and its span"""
    a, b = on_map(x, m), on_map(y, m)
    return a.density / b.density, (a.lower / b.upper, a.upper / b.lower)


def compare(s, m, rng, share=None, only=None):
    """The four comparisons. For each: what is shown, and which of the conditions for "the map does not fit" are met. None: this condition could not be looked at"""
    out = []
    for name, one, other, part in COMPARE if only is None else [COMPARE[only]]:
        d = s if part == "recorder" else together(s, one[0], other[0])
        x, y = rows(d, one), rows(d, other)
        ours, (value, span) = ratio(x, y), map_ratio(x, y, m)
        side = np.sign(ours - value)

        def beyond(low, high, side=side, span=span):  # outside the span, and on the side on which the count is
            return bool(high < span[0] if side < 0 else low > span[1])

        def spread(a, b):
            with np.errstate(invalid="ignore"):
                return limits(a / np.maximum(b, 1e-12), WIDE)

        low, high = spread(draws(x, rng), draws(y, rng))
        alone = {}
        for k in sorted(set(x[part]) & set(y[part])):
            a, b = x[x[part] == k], y[y[part] == k]
            if minutes(a) + minutes(b) >= ENOUGH:
                alone[k] = ratio(a, b), on_map(a, m).density / on_map(b, m).density  # the map for just these months
        gone = strongest(y if side < 0 else x)  # these days go at both places, and the map is taken for what is left
        less = [q[~q.day.isin(gone)] for q in (x, y)]
        pulsed = ratio(x, y, "pulsed")
        met = {
            "outside the span of the map": beyond(low, high),
            "each alone on the same side": all(np.sign(v - c) == side for v, c in alone.values()) if alone else None,
            "without the strongest week": beyond(*spread(*(draws(q, rng) for q in less)), span=map_ratio(*less, m)[1]) if all(map(len, less)) else None,
            "with clear pulses only": beyond(pulsed, pulsed) if np.isfinite(pulsed) else None,
        }
        most = over(rate(x, "maybe"), rate(y, "surely")) if side < 0 else over(rate(x, "surely"), rate(y, "maybe"))
        if part == "year":  # two places may differ in how well distances are told, two seasons of one place less: there it is shown and has no vote
            met["with all errors of distance against it"] = beyond(most, most) if not np.isnan(most) else None
        right = (np.nan, np.nan)
        if share is not None:
            have = all(k in share and np.median(share[k]) > 0 for q in (x, y) for k in q.groupby(["place", "season"]).groups)
            right = spread(righted(x, share, rng), righted(y, share, rng)) if have else right
            met["put right for whales that are missed"] = beyond(*right) if have else None
        out.append((name, ours, low, high, alone, value, span, pulsed, right, most, met))
    return out


def verdict(met):
    if any(v is None for v in met.values()):
        return "CANNOT BE JUDGED: " + ", ".join(k for k, v in met.items() if v is None)
    return "THE MAP DOES NOT FIT" if all(met.values()) else "no contradiction shown"


def union(spans):
    """Minutes that are covered by one or more of these stretches"""
    out, end = 0.0, -np.inf
    for a, b in sorted(spans):
        out += max(b - max(a, end), 0.0)
        end = max(end, b)
    return out


def mixtures(folder):
    """Whales whose sound was added to drawn recordings: minutes there, minutes followed again, those nearer than NEAR, and the distance over the true one"""
    a = pd.read_csv(folder / "mixed.csv", dtype={"recorder": str})
    a = a[~noisy(a.recorder, a.host)]
    w = pd.read_csv(folder / "mixed-whales.csv.gz", dtype={"recorder": str})
    heard = pd.read_csv(folder / "mixed-heard.csv.gz", dtype={"recorder": str}).rename(columns={"recording": "host"})
    a = a.merge(heard[["recorder", "host", "seconds"]], on=["recorder", "host"]).rename(columns={"from": "start", "to": "stop"})
    by, lines = dict(tuple(w.groupby(KEY))), []
    for r in a.itertuples():
        a0, a1 = r.start - 0.5, min(r.stop + 0.5, r.seconds / 60)  # the windows are one minute long
        if a1 - a0 < 3:
            continue
        g = by.get((r.recorder, r.host), w.iloc[:0])
        g = g[abs((g.bearing - r.bearing + 180) % 360 - 180) < 6]
        spans = [(max(f - 0.5, a0), min(t + 0.5, a1), d) for f, t, d in zip(g["from"], g["to"], g.distance) if f - 0.5 < a1 and t + 0.5 > a0]
        far = [d for *_, d in spans if np.isfinite(d)]
        lines.append(
            (
                PLACE[r.recorder],
                r.season,
                a1 - a0,
                union([q[:2] for q in spans]),
                union([q[:2] for q in spans if q[2] < NEAR]),
                min(far) / r.distance if far else np.nan,
            )
        )
    return pd.DataFrame(lines, columns=["place", "season", "there", "followed", "near", "times"])


def shares(mix, rng):
    """Share of the minutes that is found again nearer than NEAR, DRAWS times with the whales drawn again"""
    out = {}
    for k, g in mix.groupby(["place", "season"]):
        n = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), DRAWS)
        out[k] = (n @ g.near.to_numpy()) / (n @ g.there.to_numpy())
    return out


def returns(folder, w, s, rng):
    """How often is a whale that is there followed again? And how often does a whale stand at such a place on another day of the season?"""
    a = pd.read_csv(HERE / "again.csv", dtype={"recorder": str})
    a = a[~noisy(a.recorder, a.other)]
    heard = pd.read_csv(folder / "heard.csv.gz", dtype={"recorder": str})
    a = a.merge(heard.rename(columns={"recording": "other"})[["recorder", "other", "seconds"]], on=["recorder", "other"])
    first, by = w.set_index([*KEY, "whale"]), dict(tuple(w.groupby(KEY)))
    lots = {k: g for k, g in s[s.why != "before"].groupby(["recorder", "season"])}

    def there(x, recorder, other, lag):
        g = by.get((recorder, other))
        if g is None:
            return False
        b, c = np.radians(g.bearing), np.radians(x.bearing)
        apart = np.hypot(g.distance * np.sin(b) - x.distance * np.sin(c), g.distance * np.cos(b) - x.distance * np.cos(c))
        return bool((apart <= 2 * 60 * lag + 1500).any())  # 2 m/s, and the error of both distances

    seen, chance = [], []
    for r, when in zip(a.itertuples(), season(a.recording)):
        x, lag = first.loc[(r.recorder, r.recording, r.whale)], abs(r.lag)
        seen.append(there(x, r.recorder, r.other, lag))
        g = lots.get((r.recorder, when))
        pool = g[abs(g.day - pd.Timestamp(r.recording[:8])).dt.days > 3].recording.to_numpy() if g is not None else []
        chance.append(np.mean([there(x, r.recorder, o, lag) for o in rng.choice(pool, min(40, len(pool)), replace=False)]) if len(pool) else np.nan)
    return a.assign(seen=seen, chance=chance, lag=a.lag.abs())


def say(found):
    for name, ours, low, high, alone, value, span, pulsed, right, most, met in found:
        print(
            f"  {name}: {ours:.3f} ({low:.3f} to {high:.3f}), with clear pulses {pulsed:.3f}, put right for whales that are missed {right[0]:.3f} to {right[1]:.3f},"
            f" with all errors of distance against it {most:.3f}"
        )
        print(
            f"    on the map {value:.3f} (at most {span[0]:.3f} to {span[1]:.3f}). Alone, and the map for it: "
            + ", ".join(f"{k} {v:.3f} ({c:.3f})" for k, (v, c) in alone.items())
        )
        print("    " + "; ".join(f"{k}: {'?' if v is None else 'yes' if v else 'NO'}" for k, v in met.items()))
        print("    " + verdict(met))


def made(known, few, need, run, rng, long=7.0):
    """A sea with need more whale-minutes on the side few. A whale is there for run recordings in a row of a block of six hours, long minutes in each, on days by lot. Then the lot is drawn
    from the block as it was: so many of all its recordings that nobody had heard"""
    lot = few[few.why != "before"]
    b = lot.groupby("block").agg(all=("weight", "sum"), drawn=("weight", "size"))
    size, taken, full = b["all"].round().astype(int).to_numpy(), b.drawn.to_numpy(), np.zeros(len(b), int)
    put = 0.0
    while put < need:
        at = rng.choice(len(b), p=size / size.sum())
        more = min(run, size[at] - full[at])
        full[at] += more
        put += long * more
        if full.sum() >= size.sum():
            break
    hits = dict(zip(b.index, rng.hypergeometric(full, size - full, taken)))
    order = lot.groupby("block").cumcount()
    near = known.near.copy()
    near.loc[lot.index] = np.where(order < lot.block.map(hits), long, 0.0)
    before = known.why == "before"
    return known.assign(near=near, surely=known.surely.where(before, near), maybe=known.maybe.where(before, near), pulsed=known.pulsed.where(before, near))


def if_right(s, m, rng, seas=int((sys.argv[3:] or [200])[0]), off=1.0):
    """Seas in which the map is right, or wrong by a factor. What was known before stays. For each comparison so many whales are added to the recordings that nobody had heard that both sides
    together have the ratio of the map (times off). Then the lot is drawn from them as it was, and the rules are asked"""
    known = s.assign(**{k: s[k].where(s.why == "before", 0.0) for k in KINDS})
    what = "right" if off == 1 else f"wrong and the true ratio {off:g} times that of the map"
    print(f"If the map were {what}: how often do the rules say that it does not fit? {seas} seas each, whales in runs of 1 and of 6 recordings")
    for c, (name, one, other, part) in enumerate(COMPARE):
        d = known if part == "recorder" else together(known, one[0], other[0])
        x, y = rows(d, one), rows(d, other)
        want = off * on_map(x, m).density / on_map(y, m).density
        few = x if ratio(x, y) < want else y  # the side to which whales must be added
        need = want * minutes(y) * x.time.sum() / y.time.sum() - minutes(x) if few is x else minutes(x) * y.time.sum() / x.time.sum() / want - minutes(y)
        wrong, first = [], []
        for run in (1, 6):
            got = [compare(made(known, few, need, run, rng), m, rng, only=c)[0][-1] for _ in range(seas)]
            wrong.append(np.mean([all(v is not False for v in g.values()) for g in got]))
            first.append(np.mean([g["outside the span of the map"] for g in got]))
        print(
            f"  {name}: {need / 60:.0f} more hours of whales needed; 'does not fit' in {wrong[0]:.1%} and {wrong[1]:.1%}, by the limits alone {first[0]:.1%} and {first[1]:.1%}"
        )


if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(26), chart()
    w = whales(folder)
    s, lost, empty = table(folder, w)
    if "--if-the-map-were-right" in sys.argv:
        if_right(s, m, rng)
        sys.exit()
    if "--if-the-map-were-off" in sys.argv:
        for off in (1 / 8, 1 / 4, 1 / 2, 2, 4, 8):
            if_right(s, m, rng, off=off)
        sys.exit()
    print(f"{len(s)} recordings, {lost} more could not be heard, {empty} times six hours for which nothing stands")
    for r, k in s.groupby("recorder", sort=False):
        d = k[k.why != "before"]
        print(
            f"  {r:13s} {k.time.sum() / 1440:5.0f} days of sound; near whales in {(k[k.why == 'before'].near > 0).sum():4d} of {(k.why == 'before').sum():5d} heard before"
            f" and in {(d.near > 0).sum():3d} of {len(d):5d} drawn"
        )
    share = {}
    if (folder / "mixed.csv").exists():
        mix = mixtures(folder)
        share = shares(mix, rng)
        print(
            "\nReal near whales, their sound added to drawn recordings: share of their minutes followed again; followed and nearer than 5 km (95% limits); distance over the one estimated in the original recording; whales"
        )
        for k, g in mix.groupby(["place", "season"]):
            lo, hi = limits(share[k])
            print(
                f"  {k[0]:13s} {k[1]:17s} {g.followed.sum() / g.there.sum():.2f} {g.near.sum() / g.there.sum():.2f} ({lo:.2f} to {hi:.2f})"
                f" {g.times.median():.2f} ({g.times.quantile(0.25):.2f} to {g.times.quantile(0.75):.2f}) {len(g)}"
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
        for when in (*SEASONS, None):
            x = rows(s, (place, when))
            v, c = rate(x), on_map(x, m)
            lo, hi = limits(draws(x, rng))
            print(
                f"  {place:13s} {when or 'all year':17s} {v:.4f} ({lo:.4f} to {hi:.4f}; {rate(x, 'surely'):.4f}; {rate(x, 'maybe'):.4f}) | map {c.density:.4f} ({c.lower:.4f} to {c.upper:.4f}),"
                f" {over(c.density, v):.1f} times | {over(c.density * back, v):.1f} times"
            )

    print(f"\nThe four comparisons, {WIDE}% limits. All conditions must be met")
    say(compare(s, m, rng, share))

    print("\nReadings without a vote")
    z = table(folder, w, noise_too=True)[0]
    print(
        "  the nine noisy days taken as days without whales: "
        + "; ".join(f"{ratio(rows(d, one), rows(d, other)):.3f}" for _, one, other, part in COMPARE for d in (z if part == "recorder" else together(z, one[0], other[0], noise_too=True),))
    )
    edges = [0, 2000, 3000, 4000, 5000, 6000, 8000, 10000]
    k = w.merge(s[[*KEY, "weight", "place", "season", "noise"]], on=KEY)
    for place in PLACES:
        q, t = k[k.place == place], s[s.place == place].time.sum()
        print(
            f"  {place}, per 100 km2 in rings: "
            + ", ".join(
                f"{a / 1000:.0f} to {b / 1000:.0f} km {minutes(q[(q.distance >= a) & (q.distance < b)], 'long') / t / (area(b) - area(a)):.4f}"
                for a, b in itertools.pairwise(edges)
            )
        )
    for near in (3000, 4000, 6000, 8000):
        z = table(folder, measure(w, near))[0]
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

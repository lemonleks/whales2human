"""Looked at after the count, so no test: what is behind the shorter spacings, and what they hang on

python3 after.py > after.txt
"""

import numpy as np
import pandas as pd

# isort: split
import sizes

CLASSES = {"under 5 ms": (sizes.spacings.LONG, 5), "5 to 6.5 ms": (5, 6.5), "over 6.5 ms": (6.5, 9)}
PERIODS = {"April and May": (4, 5), "June and July": (6, 7), "August and September": (8, 9), "October": (10,), "November and December": (11, 12)}


def both(k):
    out = []
    for c in sizes.READINGS:
        d, low, _ = sizes.together(sizes.read(k, c))
        out.append(f"{d:+.2f} ms, {100 * low:.1f}% of the turns" if np.isfinite(d) else "too few weeks")
    return " | ".join(out)


def without_weeks(g, column, months):
    """sizes.turned without the weeks whose middle day lies in these months"""
    whole = sizes.weeks

    def some(day, ms, start):
        v, middle = whole(day, ms, start)
        k = ~pd.to_datetime(middle, unit="D").month.isin(months)
        return v[k], middle[k]

    sizes.weeks = some
    try:
        return sizes.turned(g.day.to_numpy(), g[column].to_numpy())
    finally:
        sizes.weeks = whole


def main():
    k = sizes.tracks()
    k["month"] = k.recording.str[4:6].astype(int)
    noise = pd.concat([pd.read_csv(sizes.HERE.parent / "whale-minutes/recordings" / f"{r}.csv.gz", dtype=dict(recording=str)).assign(recorder=r) for r in sizes.SEASONS])
    k = k.merge(noise[["recorder", "recording", "noise"]], on=["recorder", "recording"], how="left")
    hours = pd.concat([pd.read_csv(sizes.HERE.parent / "whale-minutes/hours" / f"{r}.csv.gz", dtype=dict(hour=str)).assign(recorder=r) for r in sizes.SEASONS])
    test = k[k.recorder != "2022"]
    print("Which sizes? Of the tallest good peaks from 4.3 ms on, April to December of each year: the share of the tracks, and the mean of the shares of the days, where a day with many tracks counts no more than one with few")
    for r, g in k[k.recording.str[:4] == k.recorder].groupby("recorder"):
        for title, months in PERIODS.items():
            q = g[g.month.isin(months)]
            t = q.dropna(subset=["tallest"])
            size = {name: (t.tallest > a) & (t.tallest <= b) for name, (a, b) in CLASSES.items()}
            tracks = ", ".join(f"{name} {100 * v.mean():.0f}%" for name, v in size.items())
            days = ", ".join(f"{100 * v.groupby(t.day).mean().mean():.0f}%" for v in size.values())
            some = ", ".join(f"{t.day[v].nunique()}" for v in size.values())
            h = hours[(hours.recorder == r) & (hours.hour.str[:4] == r) & hours.hour.str[4:6].astype(int).isin(months)]
            heard = h[h.listened > 0]
            print(
                f"  {r}, {title}: {len(t)} tracks, middle {t.tallest.median():.1f} ms. {tracks} | by days {days} | {some} of {t.day.nunique()} days have one. Listened to {len(heard):,} of {len(h):,} hours, on {heard.hour.str[:8].nunique()} of {h.hour.str[:8].nunique()} days"
            )
    print("Which months carry it? 2023 and 2024 without one month, the two readings")
    for m in range(4, 13):
        print(f"  without month {m}: {both(test[test.month != m])}")
    print("  The same by the middle day of the week, as @cheack asked in #5152, with the two seasons apart")
    for title, months in (("without the weeks of April and May", (4, 5)), ("June to October alone", (1, 2, 3, 4, 5, 11, 12))):
        for c, name in sizes.READINGS.items():
            turns = [without_weeks(g.dropna(subset=[c]), c, months) for _, g in test.groupby("recorder")]
            d, low, _ = sizes.together(turns)
            print(f"  {title}, {name}: {d:+.2f} ms ({', '.join(f'{t[0]:+.2f}' for t in turns)}), {100 * low:.1f}% of the turns")
    print("Which sizes carry it?")
    for title, f in (("without all up to 5 ms", lambda v: v > 5), ("without all over 6.5 ms", lambda v: v <= 6.5)):
        q = test.copy()
        for c in sizes.READINGS:
            q[c] = q[c].where(f(q[c]))
        print(f"  {title}: {both(q)}")
    for title, by in (("recording", test.recording), ("hour", test.recording.str[:11])):
        print(f"One value for each {title}, the middle of its tracks")
        one = test.assign(by=by).groupby(["recorder", "by"], as_index=False).agg(day=("day", "first"), tallest=("tallest", "median"), by_2310=("by_2310", "median"))
        print(f"  {both(one)}")
    print("Without the longest visit of each season (days in a row with tracks)")
    longest = test.groupby(["recorder", "visit"]).size().groupby("recorder").idxmax()
    print(f"  {both(test[~test.visit.isin([v for _, v in longest])])}, left out {', '.join(v for _, v in longest)}")
    print("Without each single visit in its turn: how many of them leave more than 5% of the turns, by reading")
    for c, name in sizes.READINGS.items():
        out = []
        for v, g in test.dropna(subset=[c]).groupby("visit"):
            d, low, _ = sizes.together(sizes.read(test[test.visit != v], c))
            out.append((100 * low, d, pd.Timestamp(int(g.day.min()), unit="D"), pd.Timestamp(int(g.day.max()), unit="D"), len(g)))
        over = sorted((x for x in out if x[0] > 5), reverse=True)
        print(f"  {name}: {len(over)} of {len(out)} visits. " + "; ".join(f"without {a:%d %B %Y} to {b:%d %B} ({n} tracks) {d:+.2f} ms, {low:.1f}%" for low, d, a, b, n in over))
    print("The noise, in the same weeks: tallest good peak, weeks with three tracks or more in the quieter and in the louder half")
    for r, g in k.dropna(subset=["tallest"]).groupby("recorder"):
        g = g.assign(week=g.day // 7, loud_half=g.noise > g.drop_duplicates("recording").noise.median())
        w = g.groupby(["week", "loud_half"]).tallest.agg(["median", "size"]).query(f"size >= {sizes.LEAST}")["median"].unstack().dropna()
        late = sizes.inside(w.index.to_numpy() * 7 + 3)
        print(f"  {r}: {late.sum()} weeks of August to October and {(~late).sum()} others. Quieter half {w[False][late].mean() - w[False][~late].mean():+.2f} ms, louder half {w[True][late].mean() - w[True][~late].mean():+.2f} ms")
    print("The two readings take mostly the same tracks, so they are not two proofs. By the tallest good peak from 4.3 ms on, 2023 and 2024:")
    test = test.reset_index(drop=True)
    clear, near, far = test.by_2310.notna(), *sizes.spacings.back(test, "tallest")
    print(f"  of the {clear.sum():,} tracks that pass the rule of T-2310 {(clear & test.tallest.notna()).sum():,} are in the other reading too, {(clear & np.isclose(test.tallest, test.by_2310)).sum():,} with the same spacing")
    print(f"  of the {test.tallest.notna().sum():,} tracks of the other reading {test[test.tallest.notna()].pulses.isna().sum()} have no spacing in T-2986 and {(test[test.tallest.notna()].pulses <= sizes.spacings.LONG).sum()} one up to 4.3 ms")
    for title, some in (("tracks that pass the rule of T-2310", clear), ("tracks that do not", ~clear)):
        sizes.say(title, test[some], "tallest")
        k = some & np.isfinite(near) & np.isfinite(far)
        print(f"    of the tracks in other recordings within 3 hours {100 * near[k].mean():.1f}% have the same spacing in the mean, 5 and 7 days away {100 * far[k].mean():.1f}% ({k.sum():,} tracks)")
    print("As the words of the plan have it: the column `pulses` of T-2986 from 4.3 ms on, in place of the tallest good peak")
    sizes.say("pulses", test.assign(tallest=test.pulses.where(test.pulses > sizes.spacings.LONG)), "tallest")


if __name__ == "__main__":
    main()

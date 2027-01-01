"""For five months the large sperm whales off Monterey had one spacing. What must males do to make that?

python3 row.py                     what the table of trains says, and made-up years. Three minutes
python3 row.py picture             row.png
python3 row.py next TRAINS DAYS    the forecast of the page, once, on 1 March 2027 or later. TRAINS has a row for each train of 2 December 2026 to 28 February 2027 with date, begin_s and spacing_ms, as ../monterey-2026/replay.py writes them. DAYS has a row for each of these 89 dates with date and hours, 0 without sound

Read are ../monterey-lengths/trains.csv, ../monterey-2026/trains.csv.gz and ../monterey-2026/every-day.csv, no sound. A day is measured if a train on it has a spacing of 7 ms or more, and its spacing is the median of these trains.
"""

import math
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LARGE, BAND = 7, 0.5  # ms
BEGIN, END, LOW, HIGH = "2025-09-09", "2026-02-10", 8.5, 9.0  # the row. Chosen after we had seen the table
CHANGED = ["2017-06-13", "2025-04-10"]  # first day of the second and of the third hydrophone
HISTORIES = 4000
FIRST, LAST, LEAST, SHARE = "2026-12-02", "2027-02-28", 20, 0.7  # the forecast: days, measured days, share of them with a median from LOW to HIGH


def trains():
    q = pd.concat([pd.read_csv(HERE.parent / "monterey-lengths/trains.csv"), pd.read_csv(HERE.parent / "monterey-2026/trains.csv.gz")])
    return q[q.spacing_ms >= LARGE].sort_values(["date", "begin_s"], ignore_index=True)


def measured(q):
    d = q.groupby("date").spacing_ms.agg(ms="median", trains="size").reset_index()
    d["day"] = (pd.to_datetime(d.date) - pd.Timestamp("2015-08-01")).dt.days
    d["hydrophone"] = np.searchsorted(CHANGED, d.date.to_numpy().astype(str), "right") + 1
    return d


def together(ms):
    """How many of these days lie within one band of BAND ms, the best one"""
    ms = np.sort(ms)
    return int((np.searchsorted(ms, ms + BAND + 1e-9, "right") - np.arange(len(ms))).max())


def best_row(ms, hydrophone, length):
    """The same for the best of all rows of so many measured days on one hydrophone"""
    ok = np.flatnonzero(hydrophone[: len(ms) - length + 1] == hydrophone[length - 1 :])
    v = [together(ms[i : i + length]) for i in ok]
    return max(v), ok[int(np.argmax(v))]


def before(d):
    """What the years before the row give: one size for each visit, and how far a day wanders if the whale is the same, from days beside each other that differ by less than 0.4 ms"""
    old = d[d.date < BEGIN]
    x = np.diff(old.ms)[np.diff(old.day) == 1]
    sizes = old.groupby(np.cumsum(np.r_[True, np.diff(old.day) > 2])).ms.median().to_numpy()
    return sizes, float(np.sqrt(np.mean(x[np.abs(x) < 0.4] ** 2) / 2))


def alone(days, stay, sizes, r):
    """One large male is there at a time. Each stays for a random time, `stay` days on average, and the next one has the size of any visit"""
    come = np.cumsum(r.exponential(stay, max(20, int(4 * days[-1] / stay) + 20)))
    who = np.searchsorted(come, days + r.uniform(0, 1))
    return r.choice(sizes, len(come) + 1)[who], who


def company(days, last, share, sizes, r):
    """Another male every day. For `last` days on average, and `share` of all days, only males of one size come: within 0.15 ms of a visit that is drawn"""
    on, out, t = r.random() < share, r.choice(sizes, len(days)), 0.0
    while t < days[-1]:
        end = t + r.exponential(last if on else last * (1 - share) / share)
        if on:
            k = np.flatnonzero((days >= t) & (days < end))
            out[k] = r.choice(sizes[np.abs(sizes - r.choice(sizes)) <= 0.15], len(k))
        on, t = not on, end
    return out


def tell():
    q = trains()
    d, days = measured(q), pd.read_csv(HERE.parent / "monterey-2026/every-day.csv")
    days = days[days.sound == "counted"]
    row, inside = d[d.date.between(BEGIN, END)], days[days.date.between(BEGIN, END)]
    n, hit = len(row), together(row.ms)
    print(f"{BEGIN} to {END}: {len(inside)} days with sound, {int(inside.whales.sum())} with whales, {n} measured. The spacings of {hit} of them lie within {BAND} ms, and {int(row.ms.between(LOW, HIGH).sum())} are {LOW} to {HIGH} ms")
    for m, g in row.groupby(row.date.str[:7]):
        print(f"   {m}: {len(g)} measured days, middle {g.ms.median():.2f} ms")
    old = d[d.date < BEGIN]
    windows = [g for x in old.day if len(g := old[(old.day >= x) & (old.day < x + len(inside)) & (old.hydrophone == old.hydrophone[old.day == x].iloc[0])]) >= LEAST]
    print(
        f"earlier times of {len(inside)} days: at most {max(map(len, windows))} measured days. Of those with {LEAST} or more the best has {max((together(g.ms) / len(g), together(g.ms), len(g)) for g in windows)[1:]} within {BAND} ms, from {max(windows, key=lambda g: together(g.ms) / len(g)).date.iloc[0]}"
    )
    band = old.ms.between(LOW, HIGH)
    runs = [g for _, g in old[band].groupby((~band).cumsum()[band])]  # measured days one after the other
    longest, now = max(runs, key=len), max((g for _, g in row[row.ms.between(LOW, HIGH)].groupby((~row.ms.between(LOW, HIGH)).cumsum()[row.ms.between(LOW, HIGH)])), key=len)
    print(f"{LOW} to {HIGH} ms is no new size: {int(band.sum())} of {len(old)} measured days before had it, " + ", ".join(f"on hydrophone {h} {int(g.sum())} of {len(g)}" for h, g in band.groupby(old.hydrophone)))
    print(f"   most measured days one after the other with it: {len(longest)} before, {longest.date.iloc[0]} to {longest.date.iloc[-1]}, and {len(now)} in the row, {now.date.iloc[0]} to {now.date.iloc[-1]}")
    visits = before(d)[0]
    print(f"   from one visit to the next the spacing changed by more than 0.25 ms in {100 * np.mean(np.abs(np.diff(visits)) > 0.25):.0f}% of {len(visits) - 1} cases")
    late = d[(d.date >= "2026-09-01") & (d.date <= "2026-11-30")]
    print(f"September to November 2026: {len(late)} measured days, {int(late.ms.between(LOW, HIGH).sum())} with {LOW} to {HIGH} ms")
    june = d[d.date.between("2026-06-11", "2026-06-25")]
    print(f"11 to 25 June 2026: {len(june)} measured days, {int(june.ms.between(7.4, 8.0).sum())} with 7.4 to 8.0 ms")
    print(f"{int((q.spacing_ms > 9.6).sum())} of {len(q):,} trains are over 9.6 ms, outside of the picture")
    x = row.ms.median()
    print(f"the middle of the row, {x:.2f} ms, is a whale of {5.736 + 1.258 * x:.1f} or {8.593 + 0.9016 * x:.1f} m by the two formulas of ../monterey-lengths/lengths.py")
    full = days[days.date.between("2025-10-01", "2026-01-31")]
    ms = d.set_index("date").ms.reindex(full.date[full.whales == 1])
    print(f"October 2025 to January 2026: {len(full)} days with sound, {len(ms)} with whales. Of these {int(ms.between(LOW, HIGH).sum())} have the band, {int((ms.notna() & ~ms.between(LOW, HIGH)).sum())} another large spacing and {int(ms.isna().sum())} none")
    sizes, wander = before(d)
    print(
        f"made-up years: {len(sizes)} visits before the row give the sizes, {100 * np.mean((sizes >= LOW) & (sizes <= HIGH)):.0f}% of them {LOW} to {HIGH} ms. A day wanders by {wander:.2f} ms. A row like this is one of {n} measured days on one hydrophone with {hit} within {BAND} ms, anywhere in the eleven years"
    )
    r, day, h = np.random.default_rng(1230), d.day.to_numpy(), d.hydrophone.to_numpy()
    print("   one male at a time, sizes that have nothing to do with each other")
    for stay in (2, 7, 14, 21, 30, 60, 120):
        found, one = 0, []
        for _ in range(HISTORIES):
            ms, who = alone(day, stay, sizes, r)
            v, i = best_row(ms + r.normal(0, wander, len(d)), h, n)
            if v >= hit:
                found += 1
                one.append(np.unique(who[i : i + n], return_counts=True)[1].max())
        print(f"      stay {stay:3d} days on average: {100 * found / HISTORIES:4.1f}% of {HISTORIES:,} histories" + (f". In 19 of 20 of these one male makes {np.percentile(one, 5):.0f} or more of the {n} days" if found >= 100 else ""))
    print("   another male every day, but at times only males of one size")
    for last in (30, 60, 120):
        for share in (0.1, 0.2):
            found = sum(best_row(company(day, last, share, sizes, r) + r.normal(0, wander, len(d)), h, n)[0] >= hit for _ in range(HISTORIES))
            print(f"      such times last {last:3d} days on average and make {100 * share:.0f}% of all days: {100 * found / HISTORIES:4.1f}%")
    print("the forecast for 2 December to 28 February, tried on the winters that we have:")
    for y in range(2015, 2026):
        g = d[d.date.between(f"{y}-12-02", f"{y + 1}-02-29")]
        print(f"   {y} to {y + 1}: {verdict(g, d)}")


def verdict(g, d):
    """The band fills the winter if 70% of the measured days have it, and more of them than in 95 of 100 made-up winters with the same measured days, in which one male at a time stays for a week on average"""
    if len(g) < LEAST:
        return f"{len(g)} measured days, no answer"
    sizes, wander = before(d)
    r, day = np.random.default_rng(1230), g.day.to_numpy() - g.day.min()
    hits = np.sort([(((ms := alone(day, 7, sizes, r)[0] + r.normal(0, wander, len(g))) >= LOW) & (ms <= HIGH)).sum() for _ in range(10000)])
    need, have = max(math.ceil(SHARE * len(g) - 1e-9), int(hits[9499]) + 1), int(g.ms.between(LOW, HIGH).sum())
    return f"{len(g)} measured days, {have} with {LOW} to {HIGH} ms, {need} needed. {'The band fills the winter' if have >= need else 'The band does not fill the winter'}"


def forecast(file, days):
    q, c = pd.read_csv(file), pd.read_csv(days)
    if sorted(c.date) != pd.date_range(FIRST, LAST).strftime("%Y-%m-%d").tolist() or c.hours.isna().any():
        raise SystemExit(f"DAYS must have each date from {FIRST} to {LAST} once, with its hours")
    if q.duplicated(["date", "begin_s"]).any() or not q.date.isin(c.date[c.hours > 0]).all():
        raise SystemExit("a train stands there twice, or on a day without sound")
    print("BY THE RULE:", verdict(measured(q[q.spacing_ms >= LARGE]), measured(trains())))


def picture():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt

    q, day = trains(), pd.Timestamp
    q["at"] = pd.to_datetime(q.date) + pd.to_timedelta(q.begin_s, unit="s")
    f, axes = plt.subplots(12, 1, figsize=(10, 11), sharey=True, gridspec_kw=dict(hspace=0.12))
    for a, y in zip(axes, range(2015, 2027)):
        k = q[(q["at"] >= f"{y}-07-01") & (q["at"] < f"{y + 1}-07-01")]
        a.plot(k["at"], k.spacing_ms, ".", ms=4, alpha=0.55, color="#1f4e79", mew=0)
        a.set(ylim=(6.9, 9.6), yticks=[7, 8, 9])
        a.set_ylabel(f"{y} to\n{y + 1}", rotation=0, ha="right", va="center", fontsize=10)
        a.xaxis.set_major_locator(md.MonthLocator())
        a.grid(axis="both", color="#dddddd", lw=0.6)
        a.set_axisbelow(True)
        a.tick_params(length=0, labelbottom=False, labelsize=9)
        for s in a.spines.values():
            s.set_visible(False)
        for b, e in (("2015-07-01", "2015-08-01"), ("2024-08-07", "2025-04-10"), ("2026-12-02", "2027-07-01")):
            a.axvspan(day(b), day(e), color="#eeeeee", lw=0)
        a.set_xlim(day(f"{y}-07-01"), day(f"{y + 1}-07-01"))
    axes[-2].axvspan(day(BEGIN), day(END), (LOW - 6.9) / 2.7, (HIGH - 6.9) / 2.7, color="#f2a65a", alpha=0.35, lw=0)
    axes[-1].tick_params(labelbottom=True)
    axes[-1].xaxis.set_major_formatter(md.DateFormatter("        %b"))
    axes[-1].get_xticklabels()[-1].set_visible(False)
    f.supylabel("time between the pulses, ms", fontsize=10)
    f.subplots_adjust(left=0.13, right=0.99, top=0.99, bottom=0.03)
    f.savefig(HERE / "row.png", dpi=100)
    print(f"row.png. {int((q.spacing_ms > 9.6).sum())} trains over 9.6 ms are not in it")


if __name__ == "__main__":
    {"": tell, "picture": picture, "next": forecast}["".join(sys.argv[1:2])](*sys.argv[2:])

"""For five months the large sperm whales off Monterey had one spacing. How long must a male stay for that?

python3 row.py              what the table of trains says, and made-up years in which males stay for a given time. Three minutes
python3 row.py picture      row.png
python3 row.py next FILE    the test of the page, once, on or after 1 March 2027: FILE has a row for each train from 2 December 2026 to 28 February 2027, with the columns date and spacing_ms, as ../monterey-2026/replay.py writes them

Read are ../monterey-lengths/trains.csv, ../monterey-2026/trains.csv.gz and ../monterey-2026/every-day.csv, no sound. A day is measured if a train on it has a spacing of 7 ms or more. Its spacing is the median of these trains.
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LARGE, BAND = 7, 0.5  # ms
BEGIN, END, LOW, HIGH = "2025-09-09", "2026-02-10", 8.5, 9.0  # the row. Chosen after we had seen the table
CHANGED = ["2017-06-13", "2025-04-10"]  # first day of the second and of the third hydrophone
STAYS = 2, 4, 7, 14, 21, 30, 45, 60, 90, 120, 180  # days
HISTORIES = 4000
NEXT, LEAST, SHARE = ("2026-12-02", "2027-02-28"), 20, 0.7  # the test: days, measured days, share of them with a median from LOW to HIGH


def trains():
    q = pd.concat([pd.read_csv(HERE.parent / "monterey-lengths/trains.csv"), pd.read_csv(HERE.parent / "monterey-2026/trains.csv.gz")])
    return q[q.spacing_ms >= LARGE].sort_values(["date", "begin_s"], ignore_index=True)


def measured(q):
    d = q.groupby("date").spacing_ms.agg(ms="median", trains="size").reset_index()
    d["day"] = (pd.to_datetime(d.date) - pd.Timestamp("2015-08-01")).dt.days
    d["hydrophone"] = np.searchsorted(CHANGED, d.date.to_numpy().astype(str), "right") + 1
    return d


def together(ms, width=BAND):
    """How many of these days lie within one band, the best one"""
    ms = np.sort(ms)
    return int((np.searchsorted(ms, ms + width + 1e-9, "right") - np.arange(len(ms))).max())


def rows(ms, hydrophone, length):
    """The same for every row of so many measured days on one hydrophone"""
    ok = np.flatnonzero(hydrophone[: len(ms) - length + 1] == hydrophone[length - 1 :])
    return np.array([together(ms[i : i + length]) for i in ok]), ok


def visits(d):
    """One number for each visit before the row: the median of its measured days. A visit ends when two days pass without one"""
    old = d[d.date < BEGIN]
    return old.groupby(np.cumsum(np.r_[True, np.diff(old.day) > 2])).ms.median().to_numpy()


def scatter(d):
    """How far two measured days beside each other lie apart, as the standard deviation of one day, if both have the same whale: from pairs under 0.4 ms"""
    old = d[d.date < BEGIN]
    x = np.diff(old.ms)[np.diff(old.day) == 1]
    return float(np.sqrt(np.mean(x[np.abs(x) < 0.4] ** 2) / 2))


def made_up(d, stay, pool, wander, length, r):
    """Our eleven years again, with the same measured days. One large male is there at a time, stays for a random time, `stay` days on average, and the next one comes at once. His spacing is that of a visit before the row. Returns the best row, and how many of its days are of one male"""
    last = d.day.iloc[-1] + 1
    come = np.cumsum(r.exponential(stay, max(20, int(4 * last / stay) + 20)))
    who = np.searchsorted(come, d.day.to_numpy() + r.uniform(0, 1))
    v, at = rows(r.choice(pool, len(come) + 1)[who] + r.normal(0, wander, len(d)), d.hydrophone.to_numpy(), length)
    i = at[v.argmax()]
    return v.max(), np.unique(who[i : i + length], return_counts=True)[1].max()


def tell():
    q = trains()
    d, days = measured(q), pd.read_csv(HERE.parent / "monterey-2026/every-day.csv")
    row, all_days = d[d.date.between(BEGIN, END)], days[days.date.between(BEGIN, END) & (days.sound == "counted")]
    t = q[q.date.between(BEGIN, END)]
    inside = t.spacing_ms.between(LOW, HIGH)
    print(f"{BEGIN} to {END}: {len(all_days)} days with sound, {int(all_days.whales.sum())} with whales, {len(row)} measured. On {t.date[inside].nunique()} of these a train has {LOW} to {HIGH} ms, and {int(inside.sum())} of the {len(t)} large trains do")
    n = len(row)
    print(f"the medians of {together(row.ms)} of these {n} days lie within {BAND} ms of each other")
    for m, g in row.groupby(row.date.str[:7]):
        print(f"   {m}: {len(g)} measured days, middle {g.ms.median():.2f} ms")
    v, at = rows(d.ms.to_numpy(), d.hydrophone.to_numpy(), n)
    before = v[d.date.to_numpy()[at + n - 1] < BEGIN]
    print(f"before it, the best row of {n} measured days in ten years has {before.max()} within {BAND} ms")
    pool, wander = visits(d), scatter(d)
    print(f"made-up years: {len(pool)} visits before the row give the spacings, {100 * np.mean((pool >= LOW) & (pool <= HIGH)):.0f}% of them {LOW} to {HIGH} ms. A day wanders by {wander:.2f} ms")
    r = np.random.default_rng(1230)
    for stay in STAYS:
        best, one = np.array([made_up(d, stay, pool, wander, n, r) for _ in range(HISTORIES)]).T
        hit = int((best >= together(row.ms)).sum())
        print(
            f"   males stay {stay:3d} days on average: a row like this, anywhere in the eleven years, in {hit:,} of {HISTORIES:,} histories ({100 * hit / HISTORIES:.1f}%). The best row has {np.median(best):.0f} of {n} in the middle"
            + (f". In those histories one male makes {np.median(one[best >= together(row.ms)]):.0f} of the {n} days, in 19 of 20 of them {np.percentile(one[best >= together(row.ms)], 5):.0f} or more" if hit >= 100 else "")
        )


def verdict(d):
    if len(d) < LEAST:
        return "no answer"
    return "it came again" if d.ms.between(LOW, HIGH).mean() >= SHARE else "it did not come again"


def test(file):
    q = pd.read_csv(file)
    if q.date.min() < NEXT[0] or q.date.max() > NEXT[1]:
        raise SystemExit(f"only trains from {NEXT[0]} to {NEXT[1]}")
    d = q[q.spacing_ms >= LARGE].groupby("date").spacing_ms.median().rename("ms").reset_index()
    print(f"{len(d)} measured days, {int(d.ms.between(LOW, HIGH).sum())} with a median of {LOW} to {HIGH} ms. BY THE RULE: {verdict(d)}")


def chance():
    """How often does the rule say yes if males come and go?"""
    d = measured(trains())
    pool, wander, r = visits(d), scatter(d), np.random.default_rng(1230)
    length = (pd.Timestamp(NEXT[1]) - pd.Timestamp(NEXT[0])).days + 1
    for days in (LEAST, 30, 45):
        yes = []
        for stay in (2, 4, 7, 14):
            n = 0
            for _ in range(HISTORIES):
                day = np.sort(r.choice(length, days, replace=False))
                come = np.cumsum(r.exponential(stay, int(4 * length / stay) + 20))
                ms = r.choice(pool, len(come) + 1)[np.searchsorted(come, day + r.uniform(0, 1))] + r.normal(0, wander, days)
                n += verdict(pd.DataFrame({"ms": ms})) == "it came again"
            yes.append(f"{100 * n / HISTORIES:.1f}% ({stay} days)")
        print(f"the test for 2027 with {days} measured days says yes by chance, if males stay for so long on average: " + ", ".join(yes))
    for y in range(2015, 2026):
        g = d[d.date.between(f"{y}-12-02", f"{y + 1}-02-29")]
        print(f"   {y} to {y + 1}: {len(g)} measured days, {int(g.ms.between(LOW, HIGH).sum())} with such a median, {verdict(g)}")


def picture():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt

    q = trains()
    q["at"] = pd.to_datetime(q.date) + pd.to_timedelta(q.begin_s, unit="s")
    f, axes = plt.subplots(12, 1, figsize=(10, 11), sharey=True, gridspec_kw=dict(hspace=0.12))
    for a, y in zip(axes, range(2015, 2027)):
        k = q[(q["at"] >= f"{y}-07-01") & (q["at"] < f"{y + 1}-07-01")]
        a.plot(k["at"], k.spacing_ms, ".", ms=4, alpha=0.55, color="#1f4e79", mew=0)
        a.set(xlim=(pd.Timestamp(f"{y}-07-01"), pd.Timestamp(f"{y + 1}-07-01")), ylim=(6.9, 9.6), yticks=[7, 8, 9])
        a.set_ylabel(f"{y} to\n{y + 1}", rotation=0, ha="right", va="center", fontsize=10)
        a.xaxis.set_major_locator(md.MonthLocator())
        a.grid(axis="both", color="#dddddd", lw=0.6)
        a.set_axisbelow(True)
        a.tick_params(length=0, labelbottom=False, labelsize=9)
        for s in a.spines.values():
            s.set_visible(False)
        off = [(b, e) for b, e in (("2015-07-01", "2015-08-01"), ("2024-08-07", "2025-04-10"), ("2026-12-02", "2027-07-01")) if pd.Timestamp(e) > a_lim(a)[0] and pd.Timestamp(b) < a_lim(a)[1]]
        for b, e in off:
            a.axvspan(pd.Timestamp(b), pd.Timestamp(e), color="#eeeeee", lw=0)
    axes[-2].axvspan(pd.Timestamp(BEGIN), pd.Timestamp(END), 0.59, 0.78, color="#f2a65a", alpha=0.3, lw=0)
    axes[-1].tick_params(labelbottom=True)
    axes[-1].xaxis.set_major_formatter(md.DateFormatter("        %b"))
    axes[-1].get_xticklabels()[-1].set_visible(False)
    f.supylabel("time between the pulses, ms", fontsize=10)
    f.subplots_adjust(left=0.13, right=0.99, top=0.99, bottom=0.03)
    f.savefig(HERE / "row.png", dpi=100)
    print("row.png")


def a_lim(a):
    import matplotlib.dates as md

    return [pd.Timestamp(md.num2date(x)).tz_localize(None) for x in a.get_xlim()]


if __name__ == "__main__":
    {"": lambda: (tell(), chance()), "picture": picture, "next": test}["".join(sys.argv[1:2])](*sys.argv[2:])

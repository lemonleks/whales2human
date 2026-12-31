"""Are sperm whales heard more from March to July than from September to February off Oregon, in years that we had not looked at? The plan is plan-season.md. The programs are those of ../oregon-seasons, with other lists and another rule

python3 season.py files ARCHIVE.csv             season.csv, the recordings of grid.csv of these years, and season-pilot.csv, the order in which others are tried for the test of hearing. ARCHIVE.csv is OOI's list of files as for grid.py
python3 season.py power                         how often would the rule hold on years made of the days that we know?
python3 season.py lay RAW2024 RAW OUT [K N]     as pilot.py lay, and season.py pilot OUT as pilot.py tell
python3 season.py run RAW OUT [K N]             one small table for each recording of season.csv. Prints no result. season.py table OUT writes season-files.csv
python3 season.py draw RAW OUT BLIND            pictures of all recordings with a whale and of 48 without, for two reviewers. The number stands in each picture
python3 season.py controls OUT A.csv B.csv      how many of the 48 each reviewer calls sperm whale, nothing else. season.py answers OUT A.csv B.csv writes season-judged.csv, if it is eight at most
python3 season.py count                         the rule, once
python3 season.py ranges                        the days drawn again, added after the count
python3 season.py beside PRESENCE.csv YEAR2016.csv BUOY OUT TRIED    what is told beside it. The two tables of ../oregon-seasons/monterey.py, the five files of WIND, OUT of run, and tried.txt in OUT of lay
RAW, RAW2024 and OUT lie outside the repository, as in ../oregon-seasons
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
OLD = HERE.parent / "oregon-seasons"
sys.path.insert(0, str(OLD))
import after  # noqa: E402
import days  # noqa: E402
import judges  # noqa: E402
import measure  # noqa: E402
import pilot  # noqa: E402
import tell  # noqa: E402
import weather  # noqa: E402
from fetch import save  # noqa: E402

import read  # noqa: E402

YEARS = {"2015 to 2016": ("2015-08-03", "2016-07-21"), "2017 to 2018": ("2017-08-10", "2018-06-24"), "2018 to 2019": ("2018-06-25", "2019-06-19")}  # each heard by one instrument
HIGH, LOW = (3, 4, 5, 6, 7), (9, 10, 11, 12, 1, 2)
UP, DOWN = "March to July", "September to February"
INSIDE = {"2016": "2015 to 2016", "2018": "2017 to 2018", "2019": "2018 to 2019"}  # January and February against March to July of one calendar year, and the instrument that heard both
MORE, WITHIN, SURE = 15, 12.5, 5  # points, for the three parts of the rule
EARS = (0.93, 0.97, 0.92, 0.94, 1.00, 0.86)  # what our six tests of hearing left of the better season, for power()
WRONG = 8  # of the 48 recordings without a whale. A reviewer who calls more of them sperm whale is asked again
CONFIRMED = 211 / 446  # of all recordings with a whale of the two counts both reviewers confirm so many
WIND = {  # NDBC 46050, Stonewall Bank, 46 km away, https://www.ndbc.noaa.gov/data/historical/stdmet/46050hYEAR.txt.gz. The buoy beside the station has no wind before October 2016 and gaps after it
    2015: "bf9974d21456b45c1af12c42a4cccf014b642026961d367205b1f284e66cb1d8",
    2016: "233dc196f08f3376a6320fab5668b2e46a602e067e31187de64d6a9b5035763d",
    2017: "63a615a917df4db51bb84fd133c44d28311a5b9dd078d5eb1934720d49110c58",
    2018: "b4fc80bb9a833311c1dbf5442986afc9e8e72ca695750817aa805089bf331420",
    2019: "f5e7b9332f0023142a7c358e3eb9803b234c4cad24db2abe4ae82010a86dafc6",
}
PAIRS = tuple((f"{y}, {DOWN}", f"{y}, {UP}") for y in YEARS)
pilot.LIST, pilot.GATE, pilot.MEND, pilot.PAIRS, tell.PAIRS = "../oregon-days/season-pilot", False, True, PAIRS, PAIRS
tell.SLOTS, tell.HOURS, tell.JUDGED = "../oregon-days/season", None, "../oregon-days/season-judged.csv"


def season(dates):
    """The name of the season of each day, August apart"""
    month = dates.str[5:7].astype(int)
    part = np.where(month.isin(HIGH), UP, np.where(month.isin(LOW), DOWN, "August"))
    year = pd.Series("", dates.index)
    for y, (first, last) in YEARS.items():
        year[dates.between(first, last)] = y
    return year + ", " + part


def files(archive):
    g = pd.read_csv(HERE / "grid.csv")
    q = pd.concat([g[g.date.between(*v)] for v in YEARS.values()])
    summers = set(pd.read_csv(HERE.parent / "oregon-summers" / "summers.csv").date)
    known = set(pd.concat([pd.read_csv(OLD / f"{f}.csv") for f in ("slots", "winter")]).date) | set(pd.read_csv(HERE.parent / "oregon-pair" / "files.csv").date)
    assert not set(q.date) & known, "a day that we know already"
    q = q.assign(season=season(q.date), beside=np.where(q.date.isin(summers), "a day of the five summers", np.where(q.date.str.startswith("2018-04"), "an analyst has marked this month", "")))
    q = q[(q.season.str[-6:] != "August") | (q.beside == "")]  # August is read for the comparison with Monterey alone
    save(q[["season", "beside", "date", "time", "file"]], "season.csv")
    print(q.assign(beside=q.beside.replace("", "-")).groupby(["season", "beside"]).agg(days=("date", "nunique"), files=("file", "size")).to_string())
    f, at = days.whole(archive), np.sort(pd.to_datetime(g.date + " " + g.time).to_numpy())
    k = np.searchsorted(at, f.index.to_numpy()).clip(1, len(at) - 1)
    near = np.minimum(np.abs(f.index.to_numpy() - at[k]), np.abs(f.index.to_numpy() - at[k - 1]))
    ping = pd.concat([pd.read_csv(x).file for x in (OLD / "period-inputs.csv", HERE.parent / "oregon-summers" / "period.csv", HERE / "period.csv")])  # opened before, for the rhythm of the ping
    f = f[(near >= np.timedelta64(60, "m")) & ~f.file.isin(ping) & f.date.isin(q.date[(q.beside == "") & (q.season.str[-6:] != "August")])]
    f = f.assign(season=season(f.date), hours=np.where((f.index.hour < 13) & (f.index.hour >= 3), "3 to 13", "others"))
    some, r = [], np.random.default_rng(528)
    for _, v in f.groupby(["season", "hours"]):
        v = v.sample(frac=1, random_state=int(r.integers(1 << 30)))
        v = v.assign(turn=v.groupby("date").cumcount()).sort_values("turn", kind="stable")  # a file of each day in random order, then another one of each
        some.append(v[v.turn < 3].assign(rank=range((v.turn < 3).sum())))
    save(pd.concat(some)[["season", "hours", "rank", "date", "time", "file"]], "season-pilot.csv")


def lay(raw24, raw, out, k=0, n=1):
    """Into recordings that would count, by the same rule as in the count"""
    pilot.lay(raw24, raw, out, k, n, lambda file, odd: not read.alone(*read.streams(file)) or read.state(odd) not in ("usable", "knocking"))


def heard():
    """The recordings of season.csv, each of them once, and those that count: five minutes of this hydrophone with the station's ping in them, on days that keep two. Knocking is no whale. Stops at any answer that is missing or does not fit"""
    q, s = pd.read_csv(HERE / "season-files.csv"), pd.read_csv(HERE / "season.csv").fillna({"beside": ""})
    q = q.merge(s, on=["season", "date", "time"], how="outer", validate="one_to_one", indicator=True)
    assert (q.pop("_merge") == "both").all() and len(q) == len(s), "not every recording is there once"
    assert q.state.isin(["usable", "knocking", "short", "ping not found", read.OTHER]).all(), "an unknown state"
    k = q[q.state != read.OTHER]
    assert k.train.isin([0, 1]).all() and k.knocks.isin([0, 1]).all() and np.isfinite(k[["seconds", "floor_db", "clicks", "trains"]]).all(axis=None), "an answer is missing"
    assert ((k.trains > 0) == (k.train == 1)).all() and k.state.eq([read.state(r) for r in k.to_dict("records")]).all(), "a state does not fit its answers"
    q["whole"] = q.state.isin(["usable", "knocking"])
    q["yes"] = ((q.state == "usable") & (q.train == 1)).astype(int)
    return q, q[q.whole & (q.groupby("date").whole.transform("sum") >= 2)]


HEARD, tell.heard = tell.heard, heard


def groups(d):
    """Which days each difference needs, March to July first. d: a row for each day with season and date"""
    month, out = d.date.str[5:7].astype(int), {}
    for y in YEARS:
        out[y] = d.season == f"{y}, {UP}", d.season == f"{y}, {DOWN}"
    for c, y in INSIDE.items():
        here = d.date.str.startswith(c) & d.season.str.startswith(y)
        out[c] = here & month.isin(HIGH), here & month.isin((1, 2))
    return {k: tuple(np.flatnonzero(v) for v in pair) for k, pair in out.items()}


def differences(share, g, w):
    """Points, March to July above the other days, each taken with the ears of September to February. share: a number for each day"""
    return {k: 100 * (w[INSIDE.get(k, k)] * share[a].mean() - share[b].mean()) for k, (a, b) in g.items()}


def verdict(a, b):
    """The three parts of the rule. a: the differences as the station hears it, b: with what both reviewers confirm"""
    year, inside, sure = [a[y] for y in YEARS], [a[c] for c in INSIDE], [b[y] for y in YEARS]
    return min(year) > 0 and np.mean(year) > MORE, np.mean(inside) > WITHIN, sum(v > 0 for v in sure) >= 2 and np.mean(sure) > SURE


def by_day(q):
    return q.groupby(["season", "date"]).agg(heard=("yes", "mean"), seen=("both", "mean")).reset_index()


def both_said(q):
    """The recordings that count, with a 1 where both reviewers say sperm whale. Stops if an answer is missing"""
    k = pd.read_csv(HERE / "season-judged.csv")
    whales, none = k[k.yes == 1], k[k.yes == 0].merge(q, on=["season", "date", "time"], suffixes=("", "_there"))
    assert k[["a", "b"]].isin(judges.ANSWERS).all(axis=None) and not k.duplicated(["date", "time"]).any(), "an answer of a reviewer is missing"
    assert sorted(zip(whales.date, whales.time)) == sorted(zip(q.date[q.yes == 1], q.time[q.yes == 1])), "not every recording with a whale was looked at"
    assert len(none) == (k.yes == 0).sum() == 48 and none.odd.sum() == 24 and (none.yes_there == 0).all() and (none.beside == "").all(), "not the 48 recordings without a whale"
    assert max((none[x] == judges.ANSWERS[0]).sum() for x in "ab") <= WRONG, "a reviewer has called too many of the 48 sperm whale"
    both = set(zip(*(whales[c][(whales.a == "sperm whale") & (whales.b == "sperm whale")] for c in ("date", "time"))))
    return q.assign(both=[int(v in both) for v in zip(q.date, q.time)])


def judged_days():
    """A row for each day of the plan"""
    q = both_said(heard()[1])
    return by_day(q[(q.beside == "") & (q.season.str[-6:] != "August")])


def count():
    """Once"""
    every, q = heard()
    q = both_said(q)
    print(every.groupby(["season", "state"]).size().unstack(fill_value=0).to_string())
    w = {b[: len("2015 to 2016")]: v for b, v in pilot.ears().items()}
    for title, k in (("the days of the plan", q[q.beside == ""]), ("with the days of the five summers and April 2018, no verdict", q)):
        d = by_day(k[k.season.str[-6:] != "August"])
        g = groups(d)
        print(f"\n{title}")
        print(d.groupby("season").agg(days=("date", "size"), heard=("heard", "mean"), seen=("seen", "mean")).assign(files=k.groupby("season").size(), whales=k.groupby("season").yes.sum(), both=k.groupby("season").both.sum()).round(3).to_string())
        for name, ears in (("as counted", dict.fromkeys(w, 1.0)), ("with the ears of September to February", w)):
            a, b = (differences(d[c].to_numpy(), g, ears) for c in ("heard", "seen"))
            print(name)
            print("  as the station hears it:", ", ".join(f"{n} {v:+.1f}" for n, v in a.items()), f"| mean of the three years {np.mean([a[y] for y in YEARS]):+.1f}, within a calendar year {np.mean([a[y] for y in INSIDE]):+.1f}")
            print("  what both reviewers confirm:", ", ".join(f"{n} {v:+.1f}" for n, v in b.items()), f"| {np.mean([b[y] for y in YEARS]):+.1f}, {np.mean([b[y] for y in INSIDE]):+.1f}")
        if title == "the days of the plan":
            held = verdict(a, b)
            print("THE RULE:", "holds" if all(held) else "open", dict(zip(("part 1", "part 2", "part 3"), map(bool, held))))
            one_visit(q, w)


def known():
    """The days of the two counts of ../oregon-seasons, all recordings with a whale looked at by both reviewers. A year is August to July"""
    import winter  # it changes the lists of tell and pilot

    b = winter.mended(HEARD()[1], lambda *_: None)[0]
    tell.SLOTS, tell.HOURS = "slots", "hours.csv"
    k = pd.concat([pd.read_csv(OLD / f"{f}.csv") for f in ("judged", "judged-rest", "winter-judged", "winter-judged-rest")])
    k = pd.concat([k[~k.date.between(*winter.FAULT)], pd.read_csv(OLD / "winter-judged-mended.csv")])
    k = k[k.yes == 1]
    assert not k.duplicated(["date", "time"]).any()
    both = set(zip(*(k[c][(k.a == "sperm whale") & (k.b == "sperm whale")] for c in ("date", "time"))))
    q = pd.concat([HEARD()[1], b])
    q = q.assign(both=[int(v in both) for v in zip(q.date, q.time)])
    assert (q.both <= q.yes).all()
    d = by_day(q.assign(season="known"))
    year, month = d.date.str[:4].astype(int), d.date.str[5:7].astype(int)
    d = d.assign(run=year - (month < 8), month=month, day=d.date.str[8:].astype(int))
    return d[d.run.isin((2016, 2021, 2022)) & ~((d.run == 2016) & (d.date < "2016-08"))]


def power(times=4000):
    """Each year of the test is filled with the days of a known year, a day with the day of the same month that is nearest to it, all of them moved by the same number of days"""
    d = known()
    runs = sorted(d.run.unique())
    look = np.zeros((len(runs), 12, 31), int)
    value = d[["heard", "seen"]].to_numpy()
    for a, u in enumerate(runs):
        for m in range(12):
            k = np.flatnonzero((d.run == u) & (d.month == m + 1))
            look[a, m] = [k[np.argmin(np.abs(d.day.to_numpy()[k] - v))] for v in range(1, 32)]
    up, down = d.month.isin(HIGH), d.month.isin(LOW)
    print("the known years,", ", ".join(f"{n}: heard {100 * d.heard[v].mean():.1f}%, confirmed {100 * d.seen[v].mean():.1f}%" for n, v in ((UP, up), (DOWN, down))))
    q = pd.read_csv(HERE / "season.csv").fillna({"beside": ""})
    q = q[(q.beside == "") & (q.season.str[-6:] != "August")]
    n = q.groupby("date").size()
    q = q.drop_duplicates("date")
    n = q.date.map(n).to_numpy()
    g, month, day = groups(q), q.date.str[5:7].astype(int).to_numpy() - 1, q.date.str[8:].astype(int).to_numpy() - 1
    year, calendar = (pd.factorize(v)[0] for v in (q.season.str[:12], q.date.str[:4]))
    r = np.random.default_rng(530)

    def made(kind):
        u, back = r.integers(3, size=3)[year], r.integers(31, size=3)[year]
        m = month
        if kind == "moved":
            m = (month + r.integers(12, size=3)[year]) % 12
        if kind == "calendar":
            size = calendar.max() + 1
            u, m, back = r.integers(3, size=size)[calendar], r.integers(12, size=size)[calendar], r.integers(31, size=len(q))
        if kind in ("months", "half"):
            at = pd.factorize(q.date.str[:7])[0]
            other = np.ones(at.max() + 1, bool) if kind == "months" else r.random(at.max() + 1) < 0.5
            m, u = np.where(other[at], r.integers(12, size=at.max() + 1)[at], m), np.where(other[at], r.integers(3, size=at.max() + 1)[at], u)
        if kind in ("years", "weeks"):  # GPT-6.3 Astra's: the two years that are both a good spring and the end of a bad winter
            good = q.date.str[:4].isin(["2016", "2018"]).to_numpy()
            p = np.where(good, 0.45, 0.05)
            if kind == "weeks":
                week = pd.factorize(q.season + q.date.str[:4] + ((pd.to_datetime(q.date).dt.dayofyear - 1) // 7).astype(str))[0]
                turn = r.integers(2, size=week.max() + 1)[week]
                p = np.where(good, np.where(turn, 0.7, 0.2), np.where(turn, 0.1, 0))
            yes = r.binomial(n, p)
            return np.c_[yes / n, r.binomial(yes, CONFIRMED) / n]
        return value[look[u, m, (day + back) % 31]]

    table = []
    for name, kind in (
        ("the season of a known year", "same"),
        ("half of the months as in a known year, the others like any month", "half"),
        ("no season: a known year that begins in any month", "moved"),
        ("no season: each calendar year is as one known month", "calendar"),
        ("no season: each month like any known month", "months"),
        ("no season: 2016 and 2018 are good years (45%), the others bad (5%)", "years"),
        ("the same, in weeks of 20 or 70% and of 0 or 10%", "weeks"),
    ):
        got = []
        for _ in range(times):
            v, w = made(kind), dict(zip(YEARS, r.choice(EARS, 3)))
            a, b = (differences(v[:, n], g, w) for n in (0, 1))
            got.append(verdict(a, b))
        got = np.array(got)
        table.append([name, *(100 * got.mean(0)), 100 * got.all(1).mean()])
    print(pd.DataFrame(table, columns=["if in truth", "part 1", "part 2", "part 3", "all three"]).round(1).to_string(index=False))


def ranges():
    """Added after the count: the days of each season drawn again in blocks of seven, as in ../oregon-seasons/after.py, for the three new years and for the three that gave the idea"""
    w = {b[: len("2015 to 2016")]: v for b, v in pilot.ears().items()}
    q, r, got = judged_days(), np.random.default_rng(533), {}
    new = {y: [q[q.season == f"{y}, {s}"] for s in (DOWN, UP)] for y in YEARS}
    d = known()
    old = {y: [d[(d.run == y) & d.month.isin(m)] for m in (LOW, HIGH)] for y in (2016, 2021, 2022)}
    for name, years, ears in (("new", new, dict.fromkeys(new, 1)), ("new, with the ears of September to February", new, w), ("known", old, dict.fromkeys(old, 1))):
        for column, what in (("heard", "as the station hears it"), ("seen", "what both reviewers confirm")):
            v = np.array([ears[y] * after.redrawn(r, up[column].to_numpy()) - after.redrawn(r, down[column].to_numpy()) for y, (down, up) in years.items()])
            got[name, what] = v.mean(0)
            print(f"{name}, {what}: mean {np.quantile(v.mean(0), 0.025):.1f} to {np.quantile(v.mean(0), 0.975):.1f} in 95% of the draws, above 0 in {np.mean(v.mean(0) > 0):.1%}")
    for what in ("as the station hears it", "what both reviewers confirm"):
        less = got["known", what] - got["new", what]
        print(f"known less new, {what}: {np.quantile(less, 0.025):.1f} to {np.quantile(less, 0.975):.1f} in 95% of the draws")


def draw(raw, out, blind):
    """All recordings with a whale, 24 without a train and 24 that the rule rejects although they knock or have many clicks: four of each season, and if one has fewer, the rest from all of them"""
    q = heard()[1]
    odd, r, some = (q.yes == 0) & ((q.knocks == 1) | (q.clicks >= pilot.DENSE)), np.random.default_rng(529), [q[q.yes == 1].assign(odd=0)]
    for k, mark in ((q[(q.trains == 0) & ~odd], 0), (q[odd], 1)):
        k = k[(k.season.str[-6:] != "August") & (k.beside == "")].sample(frac=1, random_state=int(r.integers(1 << 30)))
        turn = k.groupby("season").cumcount()
        some.append(pd.concat([k[turn < 4], k[turn >= 4]]).head(24).assign(odd=mark))
        assert len(some[-1]) == 24, "fewer than 24"
    judges.pictures(pd.concat(some).sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True), raw, out, blind, "key-season.csv")


def controls(out, *said):
    """How many of the 48 recordings without a whale does each reviewer call sperm whale? Prints nothing else"""
    key, wrong = pd.read_csv(out / "key-season.csv"), []
    none = key.number[key.yes == 0]
    for f in said:
        a = pd.read_csv(f).set_index("number").answer.str.strip()
        assert a.index.is_unique and set(a.index) == set(key.number) and a.isin(judges.ANSWERS).all(), "an answer is missing"
        wrong.append(int((none.map(a) == judges.ANSWERS[0]).sum()))
    print(f"of {len(none)} recordings without a whale called sperm whale:", ", ".join(map(str, wrong)))
    return len(none) == 48 and max(wrong) <= WRONG


def answers(out, a, b):
    if not controls(out, a, b):
        raise SystemExit("more than the plan allows. This reviewer looks at all pictures anew. Nothing else is told")
    judges.answers(out, a, b, "key-season.csv", "season-judged.csv")


def one_visit(q, w):
    """The rule without any seven days in a row, also those that begin on a day without sound: what is left of its three parts, and whether it still holds each time"""
    d = by_day(q[(q.beside == "") & (q.season.str[-6:] != "August")])
    at, rows = pd.to_datetime(d.date), []
    for first in pd.date_range(at.min() - pd.Timedelta(days=6), at.max()):
        k = d[~at.between(first, first + pd.Timedelta(days=6))].reset_index(drop=True)
        if len(k) == len(d):
            continue
        g = groups(k)
        a, b = (differences(k[c].to_numpy(), g, w) for c in ("heard", "seen"))
        rows.append((first.strftime("%Y-%m-%d"), np.mean([a[y] for y in YEARS]), np.mean([a[c] for c in INSIDE]), np.mean([b[y] for y in YEARS]), all(verdict(a, b))))
    t = pd.DataFrame(rows, columns=["first", "part 1", "part 2", "part 3", "holds"])
    low = "; ".join(f"{c} {t[c].min():+.1f} without the week from {t['first'][t[c].idxmin()]}" for c in ("part 1", "part 2", "part 3"))
    print(f"\nwithout any seven days in a row the rule holds in {int(t.holds.sum())} of {len(t)} ways. The least that is left: {low}")
    print("it does not hold without the weeks from:", ", ".join(t["first"][~t.holds].head(14)) or "none")


def other_minutes(tried):
    """The recordings of the test of hearing as they are, before anything is laid in: the first twelve of each season and half of the day were tried whatever they hold. They begin an hour or more from those of the count, most of them at other minutes"""
    q = pd.read_csv(tried)
    q = q[(q["rank"] < 12) & (q.passed != "short")]
    q = q.assign(whale=q.passed == "a whale", minute=np.where(q.time.str[3:5].isin(["00", "20", "40"]), "at 00, 20 or 40", "other minutes"))
    print("\nother recordings of the same days, tried for the test of hearing: with a whale, and all")
    print(q.groupby(["season", "minute"]).whale.agg(["sum", "size"]).unstack(fill_value=0).to_string())


def beside(presence, year, buoy, out, tried):
    """What the plan promises beside the count, without a verdict. tried: the table of all files of the test of hearing, tried.txt in its OUT"""
    import mirror

    every, q = (k.assign(sea=True) for k in heard())
    first, summer = every.beside == "", every.season.str[-6:] == "August"
    plan = q[(q.beside == "") & (q.season.str[-6:] != "August")]
    tell.beside(every[first & ~summer], plan)
    arm = plan[plan.season == f"2018 to 2019, {UP}"]
    for name, k in (("June and July 2018, before the winter, a young instrument", arm.date < "2019"), ("March 2019, after it", arm.date >= "2019")):
        v = arm[k].groupby("date").yes.mean()
        print(f"{name}: {100 * v.mean():.1f}% on {len(v)} days")
    minute = plan.time.str[3:5]
    for m in ("00", "20", "40"):
        c = tell.shares(plan[minute == m])
        print(f"only recordings that begin at minute {m}:", ", ".join(f"{c.get(y, np.nan) - c.get(x, np.nan):+.1f}" for x, y in PAIRS))
    other_minutes(tried)
    print("\nthe wind")
    weather.told(plan, pilot.laid_in(), weather.buoy(buoy, WIND, 46050))
    after.rhythm(out, name="season-strict.csv")
    old = pd.read_csv(OLD / "months.csv")
    for title, k in (("the days of the plan and August", q[q.beside == ""]), ("all days", q)):
        day = k.assign(month=k.date.str[:7]).groupby(["month", "date"]).agg(share=("yes", "mean"), files=("yes", "size"), whales=("yes", "sum")).reset_index()
        t = day.groupby("month").agg(days=("date", "size"), recordings=("files", "sum"), with_a_whale=("whales", "sum"), oregon_percent=("share", "mean")).reset_index()
        t["oregon_percent"] = (100 * t.oregon_percent).round(1)
        print(f"\n{title}, month by month\n{t.to_string(index=False)}\nand both places")
        mirror.main(presence, year, pd.concat([t, old[~old.month.isin(t.month)]]), (2015, 2017, 2018))


if __name__ == "__main__":
    todo = {
        "files": files,
        "power": power,
        "lay": lambda raw24, raw, out, k=0, n=1: lay(raw24, raw, out, str(k), str(n)),
        "pilot": lambda out: pilot.tell(out, "season-pilot-plants.csv"),
        "run": lambda raw, out, k=0, n=1: read.run(raw, out, str(k), str(n), "season.csv"),
    }
    todo |= {"table": lambda out: measure.table(HERE / "season.csv", out), "draw": draw, "controls": controls, "answers": answers, "count": count, "beside": beside, "ranges": ranges}
    todo[sys.argv[1]](*[pathlib.Path(a) for a in sys.argv[2:7]], *sys.argv[7:])

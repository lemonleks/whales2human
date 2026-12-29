"""The two questions of plan.md, from the tables of whales.py. No sound needed

python3 tell.py spring              the development: spring.csv, already looked at
python3 tell.py count               third.csv and autumn.csv, once
python3 tell.py after               what was seen after the count: the lengths of the summer stand in clumps
python3 tell.py power               made-up males that are heard for a known number of days, at the times of the slots: how often does the second rule hold?
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LARGE, SMALL, ALIKE = 7, 5, 0.15  # ms from pulse to pulse
NEAR, FAR, APART = (48, 120), 240, 48  # hours between two days: may be the same male, weeks apart, least distance of the days that we keep
SHUFFLES, SEED = 9999, 1230
PING = 2.76  # ms
DOUBTED = {  # files with whales in which T-1778 doubts the zero of its directions, named in its README
    *(("2024-06-16", "10:05"), ("2024-07-18", "23:10"), ("2024-07-19", "01:20"), ("2024-07-19", "03:30"), ("2024-07-19", "05:40"), ("2024-07-19", "07:50")),
    *(("2024-07-28", "10:40"), ("2024-08-02", "07:40"), ("2024-08-02", "12:00"), ("2024-08-09", "08:40")),
}
TITLES = {"spring": "April to June 2024", "third": "5 July to 13 August 2024", "autumn": "7 October to 30 December 2023"}


def slots(sample):
    """All files that were to be measured, and the trains. Stops if one is missing or stands there twice"""
    f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    f = f[(f["sample"] == sample) & (f.whale == 1) & (f.train_105 == 1)][["date", "time"]]
    q, there = pd.read_csv(HERE / f"{sample}.csv"), pd.read_csv(HERE / f"{sample}-files.csv")
    assert sorted(zip(f.date, f.time)) == sorted(zip(there.date, there.time)) and not there.duplicated(["date", "time"]).any(), "not every file is there once"
    assert not q.duplicated(["date", "time", "train"]).any(), "a train stands there twice"
    n = q.groupby(["date", "time"]).size()
    assert (there.set_index(["date", "time"]).trains[lambda x: x > 0].sort_index() == n.sort_index()).all() and there.trains.sum() == len(q), "the numbers of trains do not fit"
    five = q[["all_ms", "odd_ms", "even_ms", "first_ms", "second_ms"]]
    ok = (five.notna().all(axis=1)) & (five.max(axis=1) - five.min(axis=1) < 0.08) & (five.all_ms <= 10)
    assert (ok == q.spacing_ms.notna()).all() and (q.spacing_ms[ok] == q.all_ms[ok]).all() and (q.clean_clicks >= 16).all()
    return f, q


def who(sample):
    """Which spacings were measured, by slot, by day and by stay of T-1778"""
    f, q = slots(sample)
    stay = pd.read_csv(HERE.parent / "oregon-pair" / "dates.csv").set_index("date").stay
    m = q[q.spacing_ms.notna()]
    print(f"\n{TITLES[sample]}: {len(f)} slots with whales on {f.date.nunique()} days and in {f.date.map(stay).nunique()} stays. {len(q)} trains with 16 clean clicks or more, {len(m)} measured, in {len(set(zip(m.date, m.time)))} slots")
    sets = {}
    for name, k in ((f"{LARGE} ms and more", m.spacing_ms >= LARGE), (f"{SMALL} to {LARGE} ms", m.spacing_ms.between(SMALL, LARGE, inclusive="left")), (f"under {SMALL} ms", m.spacing_ms < SMALL)):
        g = m[k]
        sets[name] = set(g.date)
        print(
            f"   {name}: {len(g)} trains in {len(set(zip(g.date, g.time)))} slots, on {g.date.nunique()} days, in {weeks(g.date)} calendar weeks and {g.date.map(stay).nunique()} stays"
            + (f". {g.spacing_ms.min():.2f} to {g.spacing_ms.max():.2f} ms, middle {g.spacing_ms.median():.2f}" if len(g) else "")
        )
        if name.startswith(str(LARGE)):
            held = g.date.nunique() >= 3 and weeks(g.date) >= 2
    a, b = sets[f"{LARGE} ms and more"], sets[f"under {SMALL} ms"]
    print(f"   days with both the largest and the smallest {len(a & b)}, only the largest {len(a - b)}, only the smallest {len(b - a)}, nothing measured {len(set(f.date) - set(m.date))}")
    d = 5.736 + 1.258 * daily(q).spacing_ms  # metres, Growcott and others 2011
    if len(d):
        print(f"   THE LENGTH of the large ones, one train a day: {d.median():.1f} m in the middle of {len(d)} days, {d.min():.1f} to {d.max():.1f} m")
    print("   RULE 1, three days or more with a large spacing in two calendar weeks or more:", "held" if held else "open")
    return held


def daily(q):
    """For each day the large train with most clean clicks, and its hour"""
    q = q[q.spacing_ms >= LARGE].sort_values(["date", "clean_clicks", "time", "train"], ascending=[True, False, True, True]).drop_duplicates("date")
    return q.assign(hour=(pd.to_datetime(q.date + " " + q.time) - pd.Timestamp("2023-01-01")).dt.total_seconds() / 3600 + q.begin_s / 3600)


def weeks(dates):
    return len({pd.Timestamp(d).isocalendar()[:2] for d in dates})


def thin(hour, ms):
    """The first day, and then each at least 48 hours after the last kept"""
    keep, last = [], -np.inf
    for k in np.argsort(hour):
        if hour[k] - last >= APART:
            keep.append(k)
            last = hour[k]
    return hour[keep], ms[keep]


def excess(parts, spacings):
    """Alike share of pairs two to five days apart less that of pairs ten days and more apart, each season against itself, weighted by the near pairs. None if a season has near pairs and no far ones"""
    top = n = 0
    for (hour, _), ms in zip(parts, spacings):
        i, j = np.triu_indices(len(hour), 1)
        gap, same = np.abs(hour[j] - hour[i]), np.abs(ms[i] - ms[j]) < ALIKE
        near, far = (gap >= NEAR[0]) & (gap < NEAR[1]), gap >= FAR
        if near.any():
            if not far.any():
                return np.nan, 0
            top, n = top + near.sum() * (same[near].mean() - same[far].mean()), n + near.sum()
    return (top / n if n else np.nan), n


def test(parts, shuffles=SHUFFLES):
    r = np.random.default_rng(SEED)
    now, n = excess(parts, [ms for _, ms in parts])
    if not n:
        return now, n, np.nan
    more = sum(excess(parts, [r.permutation(ms) for _, ms in parts])[0] >= now - 1e-12 for _ in range(shuffles))
    return now, n, (1 + more) / (1 + shuffles)


def again(samples):
    """Is the large male of two to five days later the same more often than by chance?"""
    parts = [thin(d.hour.to_numpy(), d.spacing_ms.to_numpy()) for d in (daily(slots(s)[1]) for s in samples)]
    print("\nThe same length two to five days later? One large train a day, days at least 48 hours apart")
    stay = pd.read_csv(HERE.parent / "oregon-pair" / "dates.csv").set_index("date").stay
    for s, (hour, ms) in zip(samples, parts):
        i, j = np.triu_indices(len(hour), 1)
        of = (pd.Timestamp("2023-01-01") + pd.to_timedelta(hour, "h")).strftime("%Y-%m-%d").map(stay).to_numpy()
        gap, same = np.abs(hour[j] - hour[i]), np.abs(ms[i] - ms[j]) < ALIKE
        near, far = (gap >= NEAR[0]) & (gap < NEAR[1]), gap >= FAR
        print(
            f"   {TITLES[s]}: {len(ms)} days, {same[near].sum()} of {near.sum()} pairs within {ALIKE} ms two to five days apart, {same[far].sum()} of {far.sum()} ten days and more apart. Of the near pairs {same[near & (of[i] == of[j])].sum()} of {(near & (of[i] == of[j])).sum()} lie in one stay of T-1778, {same[near & (of[i] != of[j])].sum()} of {(near & (of[i] != of[j])).sum()} in two. In order: "
            + ", ".join(f"{v:.2f}" for v in ms)
        )
    now, n, p = test(parts)
    print(f"   together {n} near pairs, {100 * now:+.0f} points over chance, p = {p:.4f}" if n else "   no comparison")
    held = n >= 10 and now > 0 and p <= 0.05
    print("   RULE 2, ten near pairs or more, more alike than ten days apart, p at most 0.05:", "held" if held else "open")
    return held


def beside(samples):
    """No verdict: the same without the files whose directions T-1778 doubts, without those in which it heard the station knock, and without the trains at a multiple of its ping"""
    f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    knocking = set(zip(f.date[f.knocking == 1], f.time[f.knocking == 1]))
    print("\nBeside it, no verdict")
    for name, leave in (
        ("the files with a doubtful direction", lambda q: [x in DOUBTED for x in zip(q.date, q.time)]),
        ("the files with knocking", lambda q: [x in knocking for x in zip(q.date, q.time)]),
        (f"the trains within 0.08 ms of two or three times {PING} ms, as the ping of the station repeats itself", lambda q: [min(abs(v - 2 * PING), abs(v - 3 * PING)) < 0.08 for v in q.spacing_ms]),
    ):
        text, parts = [], []
        for s in samples:
            q = slots(s)[1]
            out = np.array(leave(q), bool)
            d = daily(q[~out])
            text.append(f"{TITLES[s]} {(q.spacing_ms[out] >= LARGE).sum()} large trains less, {len(d)} days with one, in {weeks(d.date)} calendar weeks")
            parts.append(thin(d.hour.to_numpy(), d.spacing_ms.to_numpy()))
        now, n, p = test(parts)
        print(f"   without {name}: " + "; ".join(text) + (f"; {n} near pairs, {100 * now:+.0f} points over chance, p = {p:.4f}" if n else "; no comparison"))


def after():
    """Not in the plan. The borders were chosen after the numbers had been seen"""
    stay = pd.read_csv(HERE.parent / "oregon-pair" / "dates.csv").set_index("date").stay
    q = {s: (lambda t: t[t.spacing_ms >= LARGE].assign(stay=lambda t: t.date.map(stay)))(slots(s)[1]) for s in TITLES}
    for name, low, high in (("within 0.10 ms of 8.43", 8.33, 8.53), ("from 8.09 to 8.31 ms", 8.09, 8.31)):
        for s in ("third", "spring", "autumn"):
            g = q[s][q[s].spacing_ms.between(low, high)]
            print(f"{name}, {TITLES[s]}: {len(g)} of {len(q[s])} large trains" + (f", in {len(set(zip(g.date, g.time)))} files on {g.date.nunique()} days, {g.date.min()} to {g.date.max()}" if len(g) else ""))
    five = q["third"][["all_ms", "odd_ms", "even_ms", "first_ms", "second_ms"]]
    g = q["third"][(q["third"].clean_clicks >= 48) & (five.max(axis=1) - five.min(axis=1) < 0.04)]
    k = g[g.spacing_ms.between(8.33, 8.53)]
    print(f"harder, 48 clean clicks and the five values within 0.04 ms: {len(k)} of {len(g)} within 0.10 ms of 8.43, {k.date.min()} to {k.date.max()}, and {g.spacing_ms.between(8.09, 8.31).sum()} from 8.09 to 8.31")
    a = q["third"]
    i, j = np.triu_indices(len(a), 1)
    other = a.stay.to_numpy()[i] != a.stay.to_numpy()[j]
    near = np.abs(a.spacing_ms.to_numpy()[i] - a.spacing_ms.to_numpy()[j]) < 0.05
    print(f"pairs of large trains within 0.05 ms: different stays of the summer {near[other].sum()} of {other.sum()} ({100 * near[other].mean():.1f}%)", end="")
    for s, name in (("autumn", "summer and the autumn before"), ("spring", "summer and spring")):
        d = np.abs(a.spacing_ms.to_numpy()[:, None] - q[s].spacing_ms.to_numpy()) < 0.05
        print(f"; {name} {d.sum()} of {d.size} ({100 * d.mean():.1f}%)", end="")
    print()


def power():
    """At the times of the slots of summer and autumn, 36% of them measured, males follow each other, each heard for the same number of days, lengths at random from 7.1 to 9.5 ms, and 0.055 ms of error"""
    r, times = np.random.default_rng(SEED), []
    for s in ("third", "autumn"):
        f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
        f = f[(f["sample"] == s) & (f.whale == 1) & (f.train_105 == 1)]
        times.append(((pd.to_datetime(f.date + " " + f.time) - pd.Timestamp("2023-01-01")).dt.total_seconds() / 3600).to_numpy())
    for days in (0.1, 1, 2, 3, 4, 5, 6, 8):
        held, pairs = 0, []
        for _ in range(300):
            parts = []
            for t in times:
                h = t[r.random(len(t)) < 22 / 61]
                who = np.floor((h / 24 + r.random() * days) / days).astype(int)
                own = dict(zip(np.unique(who), r.uniform(7.1, 9.5, len(np.unique(who)))))
                ms, day = np.array([own[w] for w in who]) + r.normal(0, 0.055, len(h)), np.floor(h / 24).astype(int)
                k = [r.choice(np.flatnonzero(day == d)) for d in np.unique(day)]
                parts.append(thin(h[k], ms[k]))
            now, n, p = test(parts, 199)
            pairs.append(n)
            held += n >= 10 and now > 0 and p <= 0.05
        print(f"each male heard for {days} days: {np.median(pairs):.0f} near pairs in the middle, rule 2 holds in {100 * held / 300:.0f}%", flush=True)


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "power":
        power()
    elif step == "after":
        after()
    elif step in ("spring", "count"):
        samples = ["spring"] if step == "spring" else ["third", "autumn"]
        first = [who(s) for s in samples]
        if step == "count":
            print("\nRULE 1 in both seasons:", "held" if all(first) else "open")
        again(samples)
        beside(samples)

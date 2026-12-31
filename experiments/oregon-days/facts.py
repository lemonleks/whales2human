"""python3 facts.py: the main numbers and the controls of README.md and controls.md, from the finished tables here and in the folders beside. Those of the planned season are in season.md, those against a person in ../oregon-seasons/analyst.md. Opens no sound, writes nothing. No plan asked for the part on the seasons"""

import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
SPRING, WINTER = (3, 4, 5, 6, 7), (9, 10, 11, 12, 1, 2)
WORD, MODELS = "sperm whale", ["gpt_6_3_astra", "claude_fable_5_2"]
LARGE, CLICKS, AGREE, WIDE = 5, 16, 0.08, 0.16  # ms, loud clicks that a train needs, ms, ms: ../oregon-seasons/pulses.py


def share(q, by, what):
    return q.groupby([by, "half"], observed=True)[what].agg(["sum", "size"]).unstack().fillna(0).astype(int).to_string()


def main():
    t, k, d = (pd.read_csv(HERE / f"{n}.csv") for n in ("recordings", "trains", "days"))
    t["both"] = ((t.marked == 1) & (t[MODELS] == WORD).all(axis=1)).astype(int)
    c, word = t[t.counts == 1].copy(), t[t[MODELS].notna().all(axis=1)]
    k_all, k = k, k[k.marked == 1].copy()
    k["spaced"] = k.spacing_ms >= LARGE

    print(f"---- how much\nread {len(t)}, count {len(c)}, enter a day {t.included_in_day.sum()}, days with an answer {(d.state == 'answer').sum()}")
    for name, q in (("that count", c), ("that enter a day", t[t.included_in_day == 1])):
        print(f"of the recordings {name}: marked {q.marked.sum():.0f}, both models too {q.both.sum()}, with a spacing {q.with_spacing.sum():.0f}, both {(q.both * q.with_spacing).sum():.0f}")
    a = d[d.state == "answer"]
    print(f"days with a mark {(a.marked > 0).sum()}, with a spacing {(a.with_spacing > 0).sum()}, states {t.state.value_counts().to_dict()}")
    two = a[a.recordings_counted == 2]
    print(
        f"days with two that count {len(two)}: two scheduled {(two.recordings_scheduled == 2).sum()}, the third not in the archive {((two.recordings_scheduled == 3) & (two.recordings_read == 2)).sum()}, the third does not count {(two.recordings_read == 3).sum()}"
    )
    print(f"without the knocking recordings two or more are left on {(c[c.knocks == 0].groupby('date_utc').size() >= 2).sum()} days")
    n = k.groupby("begin_utc").agg(trains=("train", "size"), spaced=("spaced", "sum"), shown=("spacing_ms", lambda v: (v[k.shown_to_models[v.index] == 1] >= LARGE).any()))
    j = n.join(t.set_index("begin_utc")[["both"]])
    print(f"trains {len(k_all)}, marked recordings with more than one {(n.trains > 1).sum()} of {len(n)}. Of the {((j.both == 1) & (j.spaced > 0)).sum()} with both models and a spacing the train in the picture has it in {((j.both == 1) & j.shown).sum()}")
    print(
        f"0 although a train passes, because of the flag for knocking: {((c.marked == 0) & (c.trains > 0)).sum()}. Recordings with a spacing in trains.csv that are not marked: {len(set(k_all.begin_utc[k_all.spacing_ms >= LARGE]) - set(t.begin_utc[t.with_spacing == 1]))}"
    )
    dry = c[["wind_46050_m_s", "wind_46098_m_s"]].isna()
    print(f"of those that count no wind of one buoy or both {dry.any(axis=1).sum()}, of both {dry.all(axis=1).sum()}, not shown to the models {c[MODELS[0]].isna().sum()}")
    begin = pd.to_datetime(t.begin_utc)
    late = (pd.to_datetime(t.file.str.extract(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)")[0], utc=True) - begin).dt.total_seconds()
    light = (c.sun_deg > 0).groupby(c.date_utc.str[5:7]).mean()
    print(
        f"another date by the clock of Oregon {(t.oregon_date != t.date_utc).sum()}, clock times {t.begin_utc.str[11:16].nunique()}, begin 0.2 s late or more {(late >= 0.2).sum()}, the sun is up in June in {100 * light['06']:.0f}%, in December in {100 * light['12']:.0f}%"
    )

    print("\n---- the seasons, seen in the finished table")
    month = c.begin_utc.str[5:7].astype(int)
    c["half"] = np.where(month.isin(SPRING), "March to July", np.where(month.isin(WINTER), "September to February", "August"))
    c["loud"] = c.begin_utc.isin(k.begin_utc[k.loud_clicks >= CLICKS]).astype(int)
    five = np.ptp(k[[f"peak_{n}_ms" for n in ("all", "odd", "even", "first", "last")]], axis=1) < AGREE
    c["five_of_7_ms"] = c.begin_utc.isin(k.begin_utc[five & (k.spacing_ms >= 7)]).astype(int)
    left, big = [], k[k.spaced].assign(warm=lambda v: v.begin_utc.str[5:7].astype(int).isin(SPRING), month=lambda v: v.begin_utc.str[:7])
    for _, g in big[big.warm].groupby(["deployment", "month"]):  # an echo of the instrument would give its trains one spacing: leave out, only from March to July, the 0.16 ms that take away most recordings
        rest = [set(g.begin_utc[~g.spacing_ms.between(v, v + WIDE)]) for v in g.spacing_ms]
        left += min(rest, key=len)
    c["no_echo"] = np.where(c.half == "March to July", c.begin_utc.isin(left), c.with_spacing == 1).astype(int)
    kinds = ["marked", "both", "loud", "with_spacing", "five_of_7_ms", "no_echo"]
    c[kinds] = c[kinds].astype(int)
    g = c.groupby("half")[kinds]
    print(g.sum().join(c.half.value_counts().rename("recordings")).to_string() + "\nin percent\n" + (100 * g.mean()).round(1).to_string())
    q = c[c.half != "August"]
    q = q.assign(year=q.begin_utc.str[:4].astype(int) - month[q.index].isin((1, 2)), noise=pd.qcut(q.floor_db, 5))
    for by, name in (("deployment", "by deployment"), ("year", "by year, January and February with the year before"), ("noise", "by the level at 3 to 8 kHz in the first minute, dB, five parts of one size")):
        print(f"with a spacing, of all, {name}\n{share(q, by, 'with_spacing')}")

    print("\n---- how good is a mark")
    no = word[word.marked == 0]
    odd = (no.knocks == 1) | (no.clicks >= 1500)
    for name, q in (("marked", word[word.marked == 1]), ("marked, with a spacing", word[word.with_spacing == 1]), ("not marked, quiet", no[~odd]), ("not marked, knocking or many clicks", no[odd])):
        yes = (q[MODELS] == WORD).sum(axis=1)
        print(f"{name}: shown {len(q)}, both models say sperm whale {(yes == 2).sum()}, one {(yes == 1).sum()}")
    s = pd.read_csv(HERE / "alike.csv").merge(t[["begin_utc", *MODELS]], on="begin_utc", suffixes=("", "_first"), validate="1:1")
    assert (s.marked == s.begin_utc.map(t.set_index("begin_utc").marked)).all()
    for v in (1, 0):
        q = s[s.marked == v]
        yes, first = (q[MODELS] == WORD).sum(axis=1), (q[[m + "_first" for m in MODELS]] == WORD).all(axis=1)
        print(f"cut alike, {'marked' if v else 'not marked'} {len(q)}: both {(yes == 2).sum()}, one {(yes == 1).sum()}" + (f". On the first pictures of the same recordings both {first.sum()}" if v else ""))
    s = pd.read_csv(HERE / "knocks.csv")
    s = s[s.loud_clicks >= CLICKS]
    print(
        f"knocking: of 60 recordings {len(s)} have {CLICKS} loud sounds. Spacing under {LARGE} ms {(s.spacing_ms < LARGE).sum()} ({s.spacing_ms.min():.1f} to {s.spacing_ms[s.spacing_ms < LARGE].max():.1f}), none {s.spacing_ms.isna().sum()}, more {(s.spacing_ms >= LARGE).sum()} ({s.spacing_ms[s.spacing_ms >= LARGE].min():.1f} to {s.spacing_ms.max():.1f})"
    )
    assert len(pd.read_csv(HERE / "knocks.csv")) == 60 and pd.read_csv(HERE / "knocks.csv").begin_utc.map(t.set_index("begin_utc").state).eq("knocking").all()

    s = pd.read_csv(HERE / "between.csv")
    assert list(zip(s.begin_utc, s.train, s.spacing_ms)) == list(k[k.spaced].sort_values(["begin_utc", "train"])[["begin_utc", "train", "spacing_ms"]].itertuples(index=False, name=None))
    away = s[[c for c in s if c.startswith("peak_")]].to_numpy()
    match = (np.abs(away[:, None] - s.spacing_ms.to_numpy()[None, :, None]) < AGREE).any(axis=2)  # does train i have the spacing of train j away from its clicks?
    own, group = pd.Series(np.diag(match)), s.begin_utc.str[:7] + " " + s.begin_utc.map(t.set_index("begin_utc").deployment).astype(str)
    within = np.mean([match[n, group == g].mean() for n, g in enumerate(group)])
    print(
        f"the sound between the clicks: of {len(s)} trains with a spacing {own.sum()} ({100 * own.mean():.0f}%) have a peak within {AGREE} ms of it in one of five places or more, with the spacings of all trains mixed {100 * match.mean():.0f}%, of those of one instrument and month {100 * within:.0f}%. In none {(~own).sum()}, of these measured in all five {(~own & ~np.isnan(away).any(axis=1)).sum()}"
    )
    for name, left in (("with a train that has it in none", set(s.begin_utc[~own])), ("without any train that has it in one", set(s.begin_utc) - set(s.begin_utc[own]))):
        print(f"   recordings {name}: {c[c.begin_utc.isin(left)].half.value_counts().to_dict()}")

    p = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    p = p[p.knocking.notna()]  # both hydrophones were read
    mine = (p.train_105 == 1) & (p.knocking_105 == 0)
    more = p[~mine & (p.whale == 1)]
    print(f"two hydrophones (T-1778), {len(p)} slots: marked by one {mine.sum()}, of them by both together {(mine & (p.whale == 1)).sum()}, by both together alone {len(more)}, of these flagged as knocking by the one {(more.knocking_105 == 1).sum()}")
    q = pd.concat([pd.read_csv(HERE.parent / "oregon-lengths" / f"{n}.csv") for n in ("autumn", "spring", "third")])
    q["at"] = q.date + "T" + q.time + ":00Z"
    two = {b: v[v >= LARGE].to_numpy() for b, v in q.groupby("at").spacing_ms}
    here = k.assign(near=[b in two and np.isfinite(v) and (abs(two[b] - v) < AGREE).any() for b, v in zip(k.begin_utc, k.spacing_ms)])
    here = here[here.begin_utc.isin(two)].groupby("begin_utc").agg(spaced=("spaced", "any"), near=("near", "any"))
    pair = here.index.map(lambda b: len(two[b]) > 0)
    print(
        f"the spacing with two hydrophones (T-4927): {len(here)} marked recordings are in both, {here.spaced.sum()} have a spacing here, {(here.spaced & here.near).sum()} the same within {AGREE} ms there. {(pair & ~here.spaced).sum()} have one there and none here. Not the same: {', '.join(here.index[here.spaced & ~here.near])}"
    )

    s = pd.concat([pd.read_csv(HERE.parent / "oregon-seasons" / f"{n}-plants.csv") for n in ("pilot2", "winter-pilot")] + [pd.read_csv(HERE / "season-pilot-plants.csv")])
    mended = pd.read_csv(HERE.parent / "oregon-seasons" / "winter-mended-plants.csv")  # winter 2022 heard again after the fault of its files was mended
    s = pd.concat([s[s.season != "winter 2022"], mended[mended.season == "winter 2022"]])
    m = 100 * s.groupby(["season", "level"]).found.mean().unstack()
    every = 100 * s.groupby("season").found.mean()
    print(f"trains laid into the sound of {len(m)} parts of a year: found {every.min():.0f} to {every.max():.0f}% of all, " + ", ".join(f"{m[v].min():.0f} to {m[v].max():.0f}% at {v} dB" for v in m))


if __name__ == "__main__":
    main()

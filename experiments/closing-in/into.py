"""How do whales go into a buzz: do their clicks come faster and faster, or do they jump? Asked of the buzzes that a program heard on the sea floor (T-3287). plan.md

    python3 into.py try                                     made-up whales
    python3 into.py tags clall.txt ListOfTagsUsed.txt       tagged whales, heard as the sea floor would hear them
    python3 into.py stock OUT                               which buzzes can be asked. Says nothing about the last gaps. OUT: click lists of ../whale-minutes/listen.py
    python3 into.py count OUT into.csv                      the answer, once, after the plan is public"""

import csv
import pathlib
import sys
from collections import defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "whale-minutes"))

FIRST, LAST = 9, 8  # of the seventeen gaps before the buzz: the first give the usual one, the last are asked
SHORT = 0.35, 0.8  # a short gap lies between these shares of the usual one
HELD = 0.12  # s, listen.py drops a click that comes sooner after another
SMALL = 4.2  # ms between the pulses: a whale of 11 m


def last_gaps(t):
    """The clicks of a whale up to the last one before its buzz is on: the usual gap and how many of the last eight are short. None if the usual gaps are not steady"""
    gap = np.diff(t)[-FIRST - LAST :]
    if len(gap) < FIRST + LAST or gap.max() > 3:
        return None
    usual = np.median(gap[:FIRST])
    if not 0.3 < usual < 1.5 or np.mean(np.abs(np.log(gap[:FIRST] / usual)) < 0.25) < 0.7:
        return None
    return usual, int(np.sum((gap[-LAST:] >= SHORT[0] * usual) & (gap[-LAST:] < SHORT[1] * usual)))


def falls_silent(t, start, end):
    """The last click of a whale that falls silent where the buzz begins: from 1.5 s before the listed start to 1 s after it, then nothing for most of the buzz, and then it is heard again"""
    i = np.searchsorted(t, start + 1.0) - 1
    if i < 0 or t[i] < start - 1.5 or i + 1 >= len(t) or t[i + 1] - t[i] < max(1.5, 0.6 * (end - start)):
        return None
    return i


def earlier(t):
    """The same reading eight clicks earlier, away from the buzz: what echoes, lost clicks or a second whale make of usual clicks"""
    r = last_gaps(t[:-LAST])
    return r and r[1] >= 2


def heard(out):
    """The buzzes at whose start exactly one whale falls silent: the buzz, its recorder, the whale's clicks up to there, the spacing of its pulses in ms, its loudness in dB"""
    import listen
    import tables

    have = {".".join(p.name.split(".")[:2]): p for p in pathlib.Path(out).glob("*/*.npz") if p.parent.name[:3] in ("BLE", "SAV")}
    listed = defaultdict(list)
    for name in ("series.csv", "second/series.csv"):
        with open(HERE.parent / "buzz-ends-in-sound" / name) as f:
            for b in csv.DictReader(f):
                listed[b["recording"]].append(b)
    for name in sorted(listed.keys() & have.keys()):
        path = have[name]
        with np.load(path) as z:
            d = z["d"]
            whales = [np.unique(t) for *_, t in tables.alone(listen.whales(d, listen.array(path.parent.name, name.split(".")[1]), len(z["noise"])))]
            for b in listed[name]:
                silent = [(t, i) for t in whales if (i := falls_silent(t, float(b["start_s"]), float(b["end_s"]))) is not None]
                if len(silent) == 1:
                    t, i = silent[0]
                    yield b, path.parent.name, t[: i + 1], tables.pulses(z, t), np.median(d[np.searchsorted(d[:, 0], t.astype("f4")).clip(0, len(d) - 1), 1])


def share(rows, draw):
    """Share of the buzzes that were run into, two short gaps or more. Every day one vote, 95% by drawing days"""
    days = defaultdict(list)
    for day, ran in rows:
        days[day].append(ran)
    v = np.array([np.mean(x) for x in days.values()])
    if len(v) < 3:
        return None
    b = v[draw.integers(len(v), size=(10000, len(v)))].mean(1)
    return v.mean(), b, len(rows), len(v)


def say(name, s):
    if s is None:
        return print(f"{name}: fewer than three days")
    low, high = np.percentile(s[1], [2.5, 97.5])
    print(f"{name}: {s[2]} buzzes on {s[3]} days, run into {s[0]:.0%} ({low:.0%} to {high:.0%})")


GROUPS = (("under 11 m", lambda ms: ms < SMALL), ("11 m or longer", lambda ms: ms >= SMALL), ("length not read", np.isnan))


def stock(out):
    rows = [(b["date"], pulses, loud, *r[:1]) for b, _, t, pulses, loud in heard(out) if (r := last_gaps(t))]
    print(f"{len(rows)} buzzes can be asked, on {len({r[0] for r in rows})} days")
    for name, keep in GROUPS:
        g = [r for r in rows if keep(r[1])]
        print(f"   {name}: {len(g)} on {len({r[0] for r in g})} days, loud {np.median([r[2] for r in g]):.0f} dB ({np.percentile([r[2] for r in g], 25):.0f} to {np.percentile([r[2] for r in g], 75):.0f}), usual gap {np.median([r[3] for r in g]):.2f} s")


def count(out, target):
    draw, rows = np.random.default_rng(1), []
    with open(target, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id recorder date pulses loud usual short earlier".split())
        for b, recorder, t, pulses, loud in heard(out):
            if r := last_gaps(t):
                rows.append((b["date"], pulses, r[1] >= 2, b["station"], loud, earlier(t)))
                w.writerow([b["id"], recorder, b["date"], "" if np.isnan(pulses) else f"{pulses:.2f}", f"{loud:.0f}", f"{r[0]:.3f}", r[1], "" if rows[-1][5] is None else int(rows[-1][5])])
    got = {name: share([(r[0], r[2]) for r in rows if keep(r[1])], draw) for name, keep in GROUPS}
    say("all", share([(r[0], r[2]) for r in rows], draw))
    for name, s in got.items():
        say(name, s)
    say("under 11 m, the same reading eight clicks earlier", share([(r[0], r[5]) for r in rows if r[1] < SMALL and r[5] is not None], draw))
    large, small = got["11 m or longer"], got["under 11 m"]
    if large and small:
        low, high = np.percentile(large[1] - small[1], [2.5, 97.5])
        print(f"11 m or longer less under 11 m: {100 * (large[0] - small[0]):+.0f} points ({100 * low:+.0f} to {100 * high:+.0f})")
    for station in sorted({r[3] for r in rows}):
        say(f"under 11 m, {station}", share([(r[0], r[2]) for r in rows if r[1] < SMALL and r[3] == station], draw))
    say("under 11 m, 25 dB or more", share([(r[0], r[2]) for r in rows if r[1] < SMALL and r[4] >= 25], draw))


def buzz_starts(t):
    """Fifteen gaps in a row under 0.12 s"""
    edge = np.flatnonzero(np.diff(np.r_[False, np.diff(t) < 0.12, False].astype(int)))
    long = edge[1::2] - edge[::2] >= 15
    return t[edge[::2][long]], t[edge[1::2][long]]


def as_heard(t, lost, draw):
    t = t[np.diff(t, prepend=-9) > HELD]
    return t[draw.random(len(t)) >= lost]


def one_tag(t, lost, draw):
    out, kept = [], as_heard(t, lost, draw)
    for start, end in zip(*buzz_starts(t)):
        i = falls_silent(kept, start, end)
        if i is not None and (r := last_gaps(kept[: i + 1])):
            out.append((r[1] >= 2, earlier(kept[: i + 1])))
    return out


def tags(clicks, names):
    import pandas as pd

    sex = pd.read_csv(names, sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
    table = pd.read_csv(clicks, sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
    lists = {tag: np.unique(g) for tag, g in table.groupby("tag").t if tag not in ("sw19_243a", "sw19_248a", "sw19_253c")}
    for lost in (0, 0.1, 0.25):
        draw, groups = np.random.default_rng(1), defaultdict(list)
        for tag, t in lists.items():
            if len(r := one_tag(t, lost, draw)) >= 8:
                groups[sex.place.get(tag, "Norway") if tag != "sw17_119c" else "Dominica, 13.7 m"].append((np.mean([x for x, _ in r]), len(r), np.mean([x for _, x in r if x is not None])))
        print(f"{lost:.0%} of the clicks lost")
        for place, v in sorted(groups.items()):
            r = [x[0] for x in v]
            print(f"   {place}: {len(v)} tags, {sum(x[1] for x in v)} buzzes, run into {np.mean(r):.0%} ({min(r):.0%} to {max(r):.0%}), eight clicks earlier {np.mean([x[2] for x in v]):.0%}")


def attempt():
    draw = np.random.default_rng(1)

    def made(shorten, first):
        t, now, buzzes = [], 0.0, []
        for _ in range(100):
            for _ in range(draw.integers(25, 60)):
                now += 0.5 * np.exp(draw.normal(0, 0.05))
                t.append(now)
            for f in shorten:
                now += 0.5 * f
                t.append(now)
            quick = now + first + np.arange(120) * 0.05
            t.extend(quick)
            now = quick[-1] + 6
            t.append(now)
        return np.unique(t)

    runs, jumps = ([x for x, _ in one_tag(made(*how), 0, draw)] for how in (((0.77, 0.62, 0.48), 0.2), ((1, 1, 1), 0.13)))
    print(f"made-up whales: {len(runs)} and {len(jumps)} buzzes of 100 can be asked, run into {np.mean(runs):.0%} and {np.mean(jumps):.0%}")
    assert len(runs) > 90 and len(jumps) > 90 and np.mean(runs) > 0.95 and np.mean(jumps) < 0.05


if __name__ == "__main__":
    mode, *given = sys.argv[1:] or [""]
    if mode not in ("try", "tags", "stock", "count"):
        sys.exit(__doc__)
    dict(tags=tags, stock=stock, count=count, **{"try": attempt})[mode](*given)

"""Beside the count of starts.py, written before it was made: how much would have to be wrong to turn the answer round, and how do the minutes go by?

python3 beside.py turn [development]      the share of the loud whales with shots that would have to be false, or missed, until the answer falls
python3 beside.py picture [development]   starts.png and starts-steps.csv: the share of the minutes with a whale for each 20 minutes round a start
python3 beside.py least                   after the count: the smallest loss that the same rule would rule out, with all corrections at once
python3 beside.py without                 after the count: the same with each week, station and season left out, by itself and with all corrections at once
python3 beside.py equal                   after the count: each station counts the same, whatever its number of starts
python3 beside.py second                  after the count: the second ear of wide.py at each station and in each season, and without it
python3 beside.py level                   after the count: the starts by how loud the shots are at the recorder, 40 to 160 Hz, in four quarters
python3 beside.py each                    starts-each.csv: one row for each of the 355 starts
python3 beside.py readers FILE            looks.csv of look.py: do the readers take a loud whale for one as often with shots as before? By single pictures and within weeks
"""

import csv
import datetime
import gzip
import itertools
import sys

import numpy as np

# isort: split
import starts as s


def sides(look):
    before, after, _, factor = s.strong(look)
    start = look.kind > 0
    return before[start], after[start], look.week[start], {k: 1 / x for k, x in factor.items()}


def turn(stations):
    look = s.Look(s.stretches(stations))
    before, after, week, like = sides(look)
    off, on = before.mean(axis=1), after.mean(axis=1)
    print(f"{round(before.sum() * 11)} minutes with a loud whale without shots and {round(after.sum() * 11)} with them, of {before.size * 11} each")
    for name, k, sign in (("a loss", 0, 1), ("no loss of a fifth", 1, -1)):
        for how, extra in (("by itself", None), ("with the laid whales", like)):
            if not s.says(off, on, week, extra)[k]:
                print(f"{name}, {how}: not said")
                continue
            x = next(x for x in np.arange(0, 1, 0.001) if not s.says(off, on * (1 + sign * x), week, extra)[k])
            print(f"{name}, {how}: falls if {x:.1%} of the minutes with shots are {'missed' if sign > 0 else 'false'}, {round(x * after.sum() * 11)} minutes")


def least():
    """The rule of `starts.py tell`, with every share in place of a fifth, 1 to 20%."""
    parts = s.stretches(s.STATIONS)
    look, w = s.Look(parts), s.whales(parts)
    before, after, week, like = sides(look)
    off, on = before.mean(axis=1), after.mean(axis=1)
    every = look.sides(w)[0][look.kind > 0].mean()
    shift = s.turned(look, w, np.random.default_rng(s.SEED), 4000)[:, 0].mean() * off.mean() / every
    for loss in np.arange(0.01, 0.205, 0.01):
        s.FIFTH = float(loss)
        plain, hard = s.says(off, on, week)[1], s.says(off, on, week, like, s.feigned()[4], shift)[1]
        print(f"a loss of {loss:3.0%}: {'ruled out' if plain else 'open'} by itself, {'ruled out' if hard else 'open'} with all corrections")


def laid(look):
    """Of the six whales laid into both sides of a start, how many count before it and after it. The starts in the order of `sides`."""
    at = {}
    with open(s.HERE / "laid.csv") as f:
        for r in csv.DictReader(f):
            row = [r[c] != "" and float(r[c]) >= float(r["sea"]) + s.LOUD for c in ("before", "after")]
            at.setdefault((r["station"], r["day"], int(r["clock"][:2]) * 3 + int(r["clock"][2:4]) // 20), []).append(row)
    out = []
    for i, k, b in zip(look.part, look.kind, look.b):
        if k > 0:
            p = look.parts[i]
            out.append(np.sum(at[p.station, datetime.date.fromordinal(p.day0 + int(b) // s.DAY).isoformat(), int(b) % s.DAY], axis=0))
    return np.array(out)


def above(off, on, week, like=None, false=(0.0, 0.0), shift=0.0):
    """The second half of the rule, `says` in starts.py, as a number: by how many errors the share with shots stands above 80% of the one without. It takes 2.24."""
    like = like or dict.fromkeys((None, *np.unique(week)), 1.0)
    left = np.array([like[w] for w in np.unique(week)]) * s.without(on, week) - (1 - s.FIFTH) * s.without(off, week)
    out = (like[None] * on.mean() - (1 - s.FIFTH) * off.mean() - false[1] - shift) / s.spread(left)
    assert (out > s.Z) == s.says(off, on, week, like, false, shift)[1]
    return out


def without():
    """The count without each week, station and season, by itself and with all corrections worked out again on the starts that are left."""
    look = s.Look(s.stretches(s.STATIONS))
    w, start, rng, false = s.whales(look.parts), look.kind > 0, np.random.default_rng(s.SEED), s.feigned()[4]
    before, after, week, known = sides(look)
    off, on, n, every = before.mean(axis=1), after.mean(axis=1), laid(look), look.sides(w)[0][start]
    days = np.array([np.subtract(*look.sides(w, s.turns(rng))[::-1])[start] for _ in range(4000)])  # the whales of other days, as in `turned`

    def stands(keep):
        """The errors above 80% by itself and with all corrections, and the answer if it must stand both ways."""
        like = {x: float(np.divide(*n[keep & (week != x)].sum(axis=0))) for x in np.unique(week[keep])} | {None: float(np.divide(*n[keep].sum(axis=0)))}
        shift = np.nanmean(days[:, keep], axis=1).mean() * off[keep].mean() / every[keep].mean()
        assert not keep.all() or all(abs(like[k] - known[k]) < 1e-12 for k in known)
        ways = [(off[keep], on[keep], week[keep], *more) for more in ((), (like, false, shift))]
        return *(above(*x) for x in ways), s.answer(*(all(x) for x in zip(*(s.says(*x) for x in ways))))

    tell = lambda x: f"{x[0]:.2f} errors by itself, {x[1]:.2f} with all corrections at once: {x[2]}"
    print(f"By how many errors the share with shots stands above 80% of the share without them. The rule asks for {s.Z}, both ways.")
    print("all starts:", tell(stands(np.full(len(off), True))))
    where = [look.parts[i] for i in look.part[start]]
    for name, group in (("week", week), ("station", np.array([p.station for p in where])), ("season", np.array([s.SEASONS[p.season][0][:4] for p in where]))):
        out = []
        for x in np.unique(group):
            label = f"that of {datetime.date.fromordinal(int(x) * 7)}" if name == "week" else str(x)
            out.append((100 * (on - off)[group != x].mean(), label, int((group == x).sum()), stands(group != x)))
        low, high = min(out), max(out)
        print(f"\nwithout one {name}: {low[0]:+.1f} (without {low[1]}, {low[2]} starts) to {high[0]:+.1f} points (without {high[1]}, {high[2]} starts)")
        for o in out if name != "week" else ():
            print(f"without {o[1]}, {o[2]} starts: {o[0]:+.1f} points, {tell(o[3])}")
        if name == "week":
            print(f"no loss of a fifth in {sum(o[3][2] == 'no loss of a fifth' for o in out)} of {len(out)}, at least {min(o[3][0] for o in out):.2f} errors by itself and {min(o[3][1] for o in out):.2f} with all corrections at once")


def equal():
    """@cheack asked: what if each station counts the same? In points, and as the geometric mean of the four relative changes."""
    look = s.Look(s.stretches(s.STATIONS))
    before, after, week, _ = sides(look)
    off, on = before.mean(axis=1), after.mean(axis=1)
    station = np.array([look.parts[i].station for i in look.part[look.kind > 0]])
    levels = lambda keep: np.array([[x[keep & (station == k)].mean() for k in s.STATIONS] for x in (off, on)])
    every, weeks = np.full(len(off), True), np.unique(week)
    a, b = levels(every).mean(axis=1)
    e = s.Z * s.spread(np.array([np.subtract(*levels(week != w).mean(axis=1)[::-1]) for w in weeks]))
    print(f"each station counts the same: {a:.1%} of the minutes without shots and {b:.1%} with them, {100 * (b - a):+.1f} points ({100 * (b - a - e):+.1f} to {100 * (b - a + e):+.1f})")
    change = lambda keep: np.log(np.divide(*levels(keep)[::-1])).mean()
    m, e = change(every), s.Z * s.spread(np.array([change(week != w) for w in weeks]))
    print(f"the geometric mean of the four relative changes: {np.exp(m) - 1:+.0%} ({np.exp(m - e) - 1:+.0%} to {np.exp(m + e) - 1:+.0%})")


def level():
    look = s.Look(s.stretches(s.STATIONS))
    before, after, week, _ = sides(look)
    start = look.kind > 0
    quiet, loud = (look.side([p.low for p in look.parts], begin, s.SIDE)[start] for begin in (look.a - s.SIDE, look.b))
    print(f"{np.isfinite(loud).sum()} of {len(loud)} starts have JASCO's levels for all six recordings with shots")
    edges = np.nanpercentile(loud, (0, 25, 50, 75, 100))
    for i in range(4):
        here = (loud >= edges[i]) & (loud < edges[i + 1] if i < 3 else loud <= edges[4])
        print(f"{edges[i]:.0f} to {edges[i + 1]:.0f} dB re 1 uPa with shots, {np.nanmedian((loud - quiet)[here]):+.0f} dB in the middle:", end=" ")
        s.one("loud whales", before[here].mean(axis=1), after[here].mean(axis=1), week[here])


def run(state, i, step):
    """How many recordings in a row from i on are in the same state"""
    n = i
    while state[n] == state[i]:
        n += step
        if not 0 <= n < len(state) or np.isnan(state[n]):
            raise SystemExit("a season begins or ends here, the true number could be larger")
    return abs(n - i)


def each():
    """The hours count recordings, one every 20 minutes. Up to two unclear ones between two of a kind count as that kind"""
    look = s.Look(s.stretches(s.STATIONS))
    before, after, _, _ = sides(look)
    start = np.flatnonzero(look.kind > 0)
    low = [look.side([p.low for p in look.parts], begin, s.SIDE)[start] for begin in (look.a - s.SIDE, look.b)]
    ear, clock = {}, {}
    with open(s.HERE / "wide.csv") as f:
        for r in csv.DictReader(f):
            ear.setdefault((r["station"], r["day"], r["clock"]), {})[int(r["place"])] = "" if r["clicks"] == "" else int(int(r["clicks"]) > 0)
    for station in s.STATIONS:
        with gzip.open(s.HERE / f"{station}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                number, season = s.slot(r["day"], r["clock"])
                clock[station, r["recorder"], season, number] = r["day"], r["clock"]
    with open(s.HERE / "starts-each.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("station recorder last_without first_with hours_without hours_with level_before level_with loud_before loud_with whale64_before whale64_with".split())
        for n, i in enumerate(start):
            p, a, b = look.parts[look.part[i]], look.a[i], look.b[i]
            when = [clock[p.station, p.recorder, p.season, p.first + k] for k in (a - 1, b)]
            e = [ear[p.station, *when[1]][k] for k in range(-s.SIDE, s.SIDE)]
            both = ["" if "" in side else sum(side) for side in (e[: s.SIDE], e[s.SIDE :])]
            level = ["" if np.isnan(x[n]) else f"{x[n]:.1f}" for x in low]
            w.writerow([p.station, p.recorder, *(f"{d}T{c[:2]}:{c[2:4]}:{c[4:]}" for d, c in when), f"{run(p.state, a - 1, -1) / 3:.1f}", f"{run(p.state, b, 1) / 3:.1f}", *level, round(before[n].sum() * 11), round(after[n].sum() * 11), *both])
    print(len(start), "starts")


def second():
    by = {}
    with open(s.HERE / "wide.csv") as f:
        for r in csv.DictReader(f):
            by.setdefault((r["station"], r["day"][:4], r["day"], r["clock"], int(r["week"])), {})[int(r["place"])] = float(int(r["clicks"]) > 0) if r["clicks"] else np.nan
    whole = {k: [v[p] for p in range(-s.SIDE, s.SIDE)] for k, v in sorted(by.items()) if np.isfinite(list(v.values())).all()}
    keys, v = list(whole), np.array(list(whole.values()))
    for i, name in ((0, "station"), (1, "season")):
        for x in sorted({k[i] for k in keys}):
            here = np.array([k[i] == x for k in keys])
            off, on, week = v[here, : s.SIDE].mean(axis=1), v[here, s.SIDE :].mean(axis=1), np.array([k[4] for k in keys])[here]
            m, e = s.error(on - off, week)
            print(f"{name} {x}: {here.sum()} starts, a whale in {off.mean():.1%} of the recordings before and {on.mean():.1%} with shots, {100 * m:+.1f} points ({100 * (m - s.Z * e):+.1f} to {100 * (m + s.Z * e):+.1f})")
            off, on, week = v[~here, : s.SIDE].mean(axis=1), v[~here, s.SIDE :].mean(axis=1), np.array([k[4] for k in keys])[~here]
            print(f"  without it {100 * (on - off).mean():+.1f} points, {above(off, on, week):.2f} errors above 80%, {s.Z} are needed. By itself: {s.answer(*s.says(off, on, week))}")


def steps(look, values, begin, places, use):
    """For each place the mean over the starts, and the error from leaving out each week."""
    out = []
    for k in places:
        v = np.full(len(begin), np.nan)
        for i, p in enumerate(look.parts):
            here = np.flatnonzero((look.part == i) & use)
            at = begin[here] + k
            v[here] = np.where((at >= 0) & (at < len(values[i])), values[i][np.clip(at, 0, len(values[i]) - 1)], np.nan)
        ok = np.isfinite(v)
        out.append((k, int(ok.sum()), *s.error(v[ok], look.week[ok])))
    return out


def picture(stations, name):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    look = s.Look(s.stretches(stations))
    start, w = look.kind > 0, s.whales(look.parts)
    long = np.array([k > 0 and np.all(look.parts[i].state[b : b + 18] == s.SHOTS) for i, k, b in zip(look.part, look.kind, look.b)])
    before, after, week, _ = sides(look)
    loud = [(k - s.SIDE, len(week), *s.error(before[:, k], week)) for k in range(s.SIDE)] + [(k, len(week), *s.error(after[:, k], week)) for k in range(s.SIDE)]
    every = steps(look, w, look.a, range(-s.SIDE, 0), long) + steps(look, w, look.b, range(18), long)
    with open(s.HERE / f"starts-steps{name}.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("whales place starts share error".split())
        for kind, rows in (("loud", loud), ("all, starts with six hours of shots", every)):
            out.writerows([kind, k, n, f"{m:.4f}", f"{e:.4f}"] for k, n, m, e in rows)
    fig, a = plt.subplots(1, 2, figsize=(11, 4), layout="constrained", gridspec_kw={"width_ratios": (1, 1.6)})
    for ax, rows, title in ((a[0], loud, f"Loud whales, all {int(start.sum())} starts"), (a[1], every, f"All whales found, the {int(long.sum())} starts with six hours of shots")):
        k, n, m, e = map(np.array, zip(*rows))
        x = (k + 0.5) / 3
        ax.axvspan(0, x[-1] + 0.3, color="#f59e0b", alpha=0.12, lw=0)
        ax.errorbar(x, 100 * m, 100 * s.Z * e, fmt="o", color="#0f172a", ms=4, lw=1.2)
        for side in (k < 0, k >= 0):
            ax.hlines(100 * m[side].mean(), x[side][0] - 0.17, x[side][-1] + 0.17, color="#0284c7", lw=2, alpha=0.8)
        ax.set(ylim=(0, None), title=title)
        ax.spines[["top", "right"]].set_visible(False)
    a[0].set_ylabel("minutes with a whale, %")
    fig.supxlabel("hours of recordings before and after regular shots begin", fontsize=10)
    a[1].text(0.15, 0.03, "regular shots", transform=a[1].get_xaxis_transform(), color="#b45309")
    fig.savefig(s.HERE / f"starts{name}.png", dpi=110)
    print(f"starts{name}.png")


def readers(path):
    rows = [r for r in csv.DictReader(open(path)) if r["mark"] == "1"]
    names = [c for c in rows[0] if c not in "number mark station day clock place minute from_s sea background whale file".split()]
    side = np.array([int(r["place"]) >= 0 for r in rows])
    week = np.array([np.datetime64(r["day"]).astype(int) // 7 for r in rows])
    rng = np.random.default_rng([s.SEED, 5])
    for name, good in [(n, np.array([r[n] == "row" for r in rows])) for n in names] + [("both", np.array([all(r[n] == "row" for n in names) for r in rows]))]:
        gap = lambda at: good[at].mean() - good[~at].mean()
        n, k, m = len(side), int(side.sum()), int(good.sum())
        whole = [gap(np.isin(np.arange(n), c)) for c in itertools.combinations(range(n), k)] if n <= 16 else [gap(rng.permutation(side)) for _ in range(20000)]
        within = []
        for _ in range(20000):
            at = side.copy()
            for w in np.unique(week):
                at[week == w] = rng.permutation(at[week == w])
            within.append(gap(at))
        share = lambda some: np.mean(np.abs(some) >= abs(gap(side)) - 1e-9)
        print(f"{name}: a row in {int(good[~side].sum())} of {n - k} before the shots and {int(good[side].sum())} of {k} with them, {m} in all. As far apart by chance: {share(whole):.3f}, within weeks {share(within):.3f}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    name = "-development" if rest == ["development"] else ""
    if step in ("turn", "picture") and rest in ([], ["development"]):
        stations = s.DEVELOPMENT if name else s.STATIONS
        turn(stations) if step == "turn" else picture(stations, name)
    elif step in ("least", "without", "equal", "level", "second", "each") and not rest:
        {"least": least, "without": without, "equal": equal, "level": level, "second": second, "each": each}[step]()
    elif step == "readers" and len(rest) == 1:
        readers(rest[0])
    else:
        raise SystemExit(__doc__)

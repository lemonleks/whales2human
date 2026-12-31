"""What plan.md tells beside the count, without a verdict, from half-minutes.csv.gz and read.csv

python3 beside.py [FOLDER]        FOLDER has the two tables, or it is this one. Blake Escarpment only
python3 beside.py after           looked at after the count and not in the plan: what the lander hears in each sixth of an octave, from spectra.csv.gz too
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import pitch as p


def limits(v, visit, n=2000):
    """95% limits of the median, whole visits drawn"""
    rng, parts = np.random.default_rng(2), [g.to_numpy() for _, g in v.groupby(visit.to_numpy())]
    return np.percentile([np.median(np.concatenate([parts[k] for k in rng.integers(len(parts), size=len(parts))])) for _ in range(n)], [2.5, 97.5])


def lost(q, done):
    """What drops out, one step after the other"""
    s = done[["tracks", "with_clicks", "with_clean_clicks", "with_clean_echoes"]].sum()
    print(f"What is left: {len(done)} recordings, {s.tracks} tracks. Their half minutes: {s.with_clicks} with 8 clicks or more, {s.with_clean_clicks} with 8 clean ones, {s.with_clean_echoes} with the height of 5 echoes too")
    w, _ = p.count(q)
    for name, way in p.WAYS.items():
        keep, said = pd.Series(True, q.index), []
        for step, m in {
            "in a regular train": q.usual == 1,
            "no copy of another track": q["copy"] < p.COPY,
            "two readings of the depth within 50 m": (q.depth - q.depth_echo).abs() < p.SAME,
            "nearer than 5 km": (q.distance < p.NEAR) & (q.distance > 0),
            **({"5 clean echoes 50 ms late": q.echo_loud.notna()} if way else {}),
            "loud enough": q[way + "loud"] >= (p.SURFACE if way else p.ENOUGH),
        }.items():
            keep &= m
            said.append(f"{step} {keep.sum()}")
        v = w[w.way == name]
        print(f"  {name}: " + ", ".join(said) + f". Tracks with four of them {len(v)}, that can be told from the angle {v.told.sum()}, with one half minute at each end {(v.half_minutes < 6).sum()}")


def squeezed(q):
    """10 m of water are one atmosphere"""
    print("Octaves for each doubling of the pressure, tracks that go 100 m down or up or more. Between 200 and 400 m the curves of the strongest tones in Zimmer and others 2005 rise by 0.43 and 0.48 for each doubling")
    w, _ = p.count(q)
    for name in p.WAYS:
        v = w[(w.way == name) & (w.told == 1) & (w.deeper.abs() >= p.STEP)]
        for title, z in (("all", v), ("that begin above 300 m", v[v.depth < 300]), ("that begin deeper", v[v.depth >= 300])):
            if len(z) >= 10:
                e = z.freed / z.doublings
                low, high = limits(e, z.visit)
                print(f"  {name}, {title}: {e.median():+.2f} ({low:+.2f} to {high:+.2f}), {len(z)} tracks in {z.visit.nunique()} visits")


def heights(q):
    """A bounce off the sea floor comes later the higher the hydrophone, so it would shape the upper one, half a metre above the other three, in another way at each angle"""
    print("The edge at the upper hydrophone against that at the lower ones in octaves, middle in each step of 5 degrees over the horizon with 20 half minutes or more")
    g = p.placed(q)
    for name, way in p.WAYS.items():
        t = g[g[way + "loud"] >= (p.SURFACE if way else p.ENOUGH)].dropna(subset=[way + "edge", way + "edge_upper"])
        for r, v in t.groupby("lander"):
            m = np.log2(v[way + "edge_upper"] / v[way + "edge"]).groupby(v[way + "up"] // 5 * 5).agg(["median", "size"])
            m = m["median"][m["size"] >= 20]
            if len(m):
                print(f"  {r}, {name}: {len(v)} half minutes, from {m.min():+.2f} to {m.max():+.2f}: " + ", ".join(f"{int(a)} to {int(a) + 5} {d:+.2f}" for a, d in m.items()))


def also(title, q, column="edge"):
    w, said = p.count(q, column, flips=p.FLIPS)
    print(title + (f" both ways together r = {said['both'][0]:+.2f}, p = {said['both'][1]:.5f}" if "both" in said else ""))
    for way in p.WAYS:
        v = w[(w.way == way) & (w.told == 1)]
        if way in said:
            deep = v.freed[v.deeper >= p.STEP]
            print(f"  {way}: {len(v)} tracks in {v.visit.nunique()} visits, r = {said[way][0]:+.2f}, p = {said[way][1]:.5f}. 100 m deeper or more: up in {(deep > 0).sum()} of {len(deep)}, middle {deep.median():+.2f} octaves")
        elif len(v):
            print(f"  {way}: {len(v)} tracks, too few")


DEPTHS = ((20, 120), (120, 220), (220, 320), (320, 450), (450, 600), (600, 868))  # m
BANDS = ((450, 1000), (1400, 3000), p.PART)  # Hz


def sixths(q, way):
    """The half minutes that count, with their power in dB in each sixth of an octave from 300 to 3,000 Hz, and the middle of each sixth in Hz"""
    s = pd.read_csv(p.HERE / "spectra.csv.gz", dtype=dict(recording=str))
    names = [c for c in s.columns if c.isdigit()]
    s = s[s.way == {"straight": "straight", "by way of the surface": "their echoes"}[way]].drop(columns="way")
    t = p.good(q).query("way == @way").merge(s, on=p.KEY, validate="one_to_one").sort_values(p.KEY, ignore_index=True)
    return t, t[names].to_numpy() / 10 + 10 * np.log10(np.diff(p.EDGES)), np.sqrt(p.EDGES[1:] * p.EDGES[:-1])


def between(db, low, high):
    """Power from `low` to `high` Hz in each half minute. A sixth that lies partly in counts for this part"""
    over = np.clip(np.minimum(p.EDGES[1:], high) - np.maximum(p.EDGES[:-1], low), 0, None) / np.diff(p.EDGES)
    return (10 ** (db / 10) * over).sum(-1)


def by_depth(q, way):
    """For each depth: the share of the power between 420 and 3,000 Hz in each sixth, and that under 1,000 Hz. The middle of each track, then the middle of the tracks"""
    t, db, hz = sixths(q, way)
    every = between(db, *p.PART)
    share = np.column_stack([10 ** (db / 10), between(db, p.PART[0], 1000)]) / every[:, None] * 100
    for a, b in DEPTHS:
        k = ((t.z >= a) & (t.z < b)).to_numpy()
        each = pd.DataFrame(share[k]).groupby([t[c].to_numpy()[k] for c in p.TRACK]).median()
        yield a, b, len(each), each.median().to_numpy()[:-1], each[share.shape[1] - 1].median(), hz


def weaker(q, way, n=2000):
    """How much louder or weaker each sixth and three wide bands are at the end of the tracks that go 100 m deeper or more, in dB, with 95% limits, whole visits drawn"""
    t, db, hz = sixths(q, way)
    db = np.column_stack([db] + [10 * np.log10(between(db, *band)) for band in BANDS])
    w, _ = p.count(q)
    w = w[(w.way == way) & (w.told == 1) & (w.deeper >= p.STEP)]
    parts, rng, visit = t.groupby(p.TRACK).indices, np.random.default_rng(3), w.visit.to_numpy()
    change = np.array([np.median(db[m[last]], 0) - np.median(db[m[first]], 0) for m in (parts[k] for k in zip(*(w[c] for c in p.TRACK))) for first, last in [p.thirds(len(m))]])
    each = [change[visit == v] for v in np.unique(visit)]
    drawn = [np.median(np.concatenate([each[k] for k in rng.integers(len(each), size=len(each))]), 0) for _ in range(n)]
    return w, hz, np.median(change, 0), *np.percentile(drawn, [2.5, 97.5], 0)


def after():
    q = pd.read_csv(p.HERE / "half-minutes.csv.gz", dtype=dict(recording=str))
    q = q[q.lander.isin(p.NEW[:2])]
    for way in p.WAYS:
        w, hz, change, low, high = weaker(q, way)
        t = p.good(q).query("way == @way").sort_values(p.KEY)
        ends = np.array([[np.median(g.tone.to_numpy()[k]) for k in p.thirds(len(g))] for key, g in t.groupby(p.TRACK) if key in set(zip(*(w[c] for c in p.TRACK)))])
        print(
            f"{way}: {len(w)} tracks that go 100 m deeper or more, {w.deeper.median():.0f} m in the middle, {(w['last'] - w['first'] + p.WIDE).median() / 60:.1f} minutes long. Lower edge at the beginning {2 ** np.median(ends[:, 0]):.0f} Hz, at the end {2 ** np.median(ends[:, 1]):.0f} Hz"
        )
        name = [f"{a:,} to {b:,} Hz" for a, b in BANDS] + [f"{f:.0f} Hz" for f in hz]
        order = [*range(len(hz), len(change)), *range(len(hz))]
        print("  at the lander, end less beginning in dB: " + ", ".join(f"{f} {change[k]:+.1f} ({low[k]:+.1f} to {high[k]:+.1f})" for f, k in zip(name, order)))
        for a, b, n, share, under, _ in by_depth(q, way):
            print(f"  {a} to {b} m, {n} tracks: strongest near {hz[share.argmax()]:.0f} Hz, {under:.0f}% of the power between 420 and 3,000 Hz lies under 1,000 Hz")
    drift(q)


def drift(q):
    """Is it the time in place of the depth? First counted by @raphaelorlev in #5133"""
    w, g, rng = p.count(q)[0], p.good(q), np.random.default_rng(0)
    w["length"] = w["last"] - w["first"]
    for way in p.WAYS:
        v = w[(w.way == way) & (w.told == 1)]
        r = lambda *more: p.together(v, v.freed, ("louder", *more))[0]
        down, still = v[v.deeper >= p.STEP], v[v.deeper.abs() < p.STILL]
        long, each = still[still.length + p.WIDE >= 240], down.groupby("visit").freed.median()
        t = g[g.way == way]
        y, z, at = (t[c].to_numpy() - t.groupby(p.TRACK)[c].transform("mean").to_numpy() for c in ("tone", "z", "second"))
        z, rows = z / 100, [np.flatnonzero(t.visit == k) for k in t.visit.unique()]
        slope = lambda k: ((y[k] * z[k]).sum() / (z[k] ** 2).sum(), np.linalg.lstsq(np.column_stack([z[k], at[k]]), y[k], rcond=None)[0][0])
        one, two = slope(slice(None))
        low, high = np.percentile([slope(np.concatenate([rows[i] for i in rng.integers(0, len(rows), len(rows))])) for _ in range(2000)], [2.5, 97.5], axis=0)
        print(
            f"{way}: tracks that stay for 4 minutes or more {len(long)}, middle change {long.freed.median():+.2f} | inside the tracks {one:+.2f} octaves for each 100 m ({low[0]:+.2f} to {high[0]:+.2f}), with the time held {two:+.2f} ({low[1]:+.2f} to {high[1]:+.2f}) | each visit once, up in {(each > 0).sum()} of {len(each)}"
        )
        print(
            f"  first third at {down.depth.median():.0f} m in tracks that go deeper, at {still.depth.median():.0f} m in those that stay. r {r():+.2f}, held too: the length {r('length'):+.2f}, the length, the first depth and the change of the angle {r('length', 'depth', 'higher'):+.2f}"
        )


def both(q, title):
    """Tracks that go 100 m deeper or more by both ways: does the pitch go up on both?"""
    w, _ = p.count(q)
    w = w[(w.told == 1) & (w.deeper >= p.STEP)].pivot(index=p.TRACK, columns="way", values="freed").dropna()
    print(f"{title}: {len(w)} tracks that go 100 m deeper or more by both ways, up on both in {(w > 0).all(axis=1).sum()}, on one in {((w > 0).sum(axis=1) == 1).sum()}, on none in {(w <= 0).all(axis=1).sum()}")


def main(folder=p.HERE):
    folder = pathlib.Path(folder)
    q, done = (pd.read_csv(folder / n, dtype=dict(recording=str)) for n in ("half-minutes.csv.gz", "read.csv"))
    if set(q.lander) - set(p.SEEN):
        q, done = q[q.lander.isin(p.NEW[:2])], done[done.lander.isin(p.NEW[:2])]
    lost(q, done)
    squeezed(q)
    heights(q)
    also("The longer window, which holds the whole click:", q, "edge_whole")
    also("The middle of the low part in place of its lower edge:", q, "middle")
    same = q[(q.pair_loud >= p.ENOUGH) & (q.echo_loud >= p.SURFACE)]
    same = same.assign(clicks=same.pairs, **{c: same["pair_" + c] for c in p.MEASURED})
    also("The same clicks both ways:", same)
    both(same, "The same clicks both ways")
    both(q, "All that count")
    also("The upper hydrophone:", q, "edge_upper")
    also("Without the rules for regular trains and copies:", q.assign(usual=1, copy=0.0))
    visit, least = p.visits(q.recording.str[:8]), {way: [] for way in p.WAYS}
    for d in np.unique(visit):
        _, said = p.count(q[visit != d])
        for way, r in least.items():
            r.append(said[way][0] if way in said else np.nan)
    print("Without each visit in turn, r at the least: " + ", ".join(f"{way} {min(r):+.2f}" for way, r in least.items()))


if __name__ == "__main__":
    after() if sys.argv[1:] == ["after"] else main(*sys.argv[1:])

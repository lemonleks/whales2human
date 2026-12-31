"""A second ear, after the count: the 64 s at 250,000 samples a second that the recorders take right after each long recording. See wide.md.

  python3 wide.py read OUT K N [development]   every Nth start from K on, a line for each (some 80 GB of sound in all, none is kept)
  python3 wide.py table OUT [development]      wide.csv from these lines
  python3 wide.py tell [development]           do these 64 s have a whale less often after the start? And does a loud whale of the last minute before them go on in them as often?

The finder is that of T-2184 (../air-gun-beat/air_gun_beat.py), unchanged: one whale with 25 clicks or more between 4 and 16 kHz, at least 8 dB stronger there than between 25 and 45 kHz.
"""

import csv
import datetime
import gzip
import io
import re
import sys
import zlib

import numpy as np

# isort: split
import loud
import starts as s

g = s.g
AFTER = datetime.timedelta(seconds=680)  # from the begin of a long recording to that of the wide one
MARGIN = 0.105  # so many of the loud minutes with shots would have to be false to turn the answer (turn.txt)


def begin(name):
    return datetime.datetime.strptime(re.search(r"\.(\d{8}T\d{6})Z\.flac$", name)[1], "%Y%m%dT%H%M%S")


def jobs(stations):
    """The starts of loud.py, each with the wide recordings that follow its twelve long ones. None if one is missing"""
    loud.donors = lambda folder: [()]  # no whale is laid here
    wide = {}
    for station in stations:
        for f in g.a.listing(f"jasco/audio/jasco-esrf/{station}/", True):
            if ".9.250000." in f:
                wide |= {(station, begin(n)): n for n in g.a.listing(f + "audio/") if n.endswith("Z.flac")}
    for name, (head, names, *_) in loud.jobs(stations, None):
        yield name, (head, [next((wide[k] for d in range(10) if (k := (head["station"], begin(n) + AFTER + datetime.timedelta(seconds=d))) in wide), None) for n in names])


def ear(name):
    """Clicks of the whale (0: none), how much stronger they are than between 25 and 45 kHz, how far the shots are heard between 4 and 16 kHz, and the background there. In dB"""
    import soundfile

    if name is None:
        return None
    x, rate = soundfile.read(io.BytesIO(g.a.fetch(name)), dtype="float32")
    if len(x) < 60 * rate:
        return None
    r, (_, env) = g.a.measure(x, rate, 1.0, zlib.crc32(name.split("/")[-1].encode()))
    return [len(r["tc"]) if g.a.is_whale(r) else 0, r.get("deep"), r["leak"], round(20 * np.log10(float(np.median(env))), 2)]


def start(job):
    head, names = job
    return head | {"wide": [ear(n) for n in names]}


def table(folder, name):
    rows = sorted(g.lines(folder), key=lambda r: r["job"])
    with open(s.HERE / f"wide{name}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("station day clock week place clicks deep leak background".split())
        for r in rows:
            w.writerows([r["station"], r["day"], r["clock"], r["week"], k - s.SIDE, *("" if v is None else v for v in e or [None] * 4)] for k, e in enumerate(r["wide"]))
    print(f"{len(rows)} starts")


def tell(name):
    """Sides: before and after the start. Each start counts the same, and the error comes from leaving out each calendar week"""
    with open(s.HERE / f"wide{name}.csv") as f:
        rows = list(csv.DictReader(f))
    with gzip.open(s.HERE / f"minutes{name}.csv.gz", "rt") as f:
        last = {(r["station"], r["day"], r["clock"], r["place"]): r["whale"] != "" and float(r["whale"]) >= float(r["sea"]) + s.LOUD for r in csv.DictReader(f) if r["minute"] == "10"}
    keys = sorted({(r["station"], r["day"], r["clock"], int(r["week"])) for r in rows})
    at, shape = {k[:3]: i for i, k in enumerate(keys)}, (len(keys), 2 * s.SIDE)
    here, sea, strong = np.full(shape, np.nan), np.full(shape, np.nan), np.zeros(shape, bool)
    for r in rows:
        k = at[r["station"], r["day"], r["clock"]], int(r["place"]) + s.SIDE
        strong[k] = last[r["station"], r["day"], r["clock"], r["place"]]
        if r["clicks"]:
            here[k], sea[k] = int(r["clicks"]) > 0, float(r["background"])
    week = np.array([k[3] for k in keys])
    print(f"{len(keys)} starts in {len(set(week))} weeks, {np.isfinite(here).sum()} recordings of 64 s, {np.isnan(here).sum()} missing")
    whole = np.isfinite(here).all(axis=1)
    off, on = here[whole, : s.SIDE].mean(axis=1), here[whole, s.SIDE :].mean(axis=1)
    v, e = s.error(on - off, week[whole])
    print(f"1. a whale in {off.mean():.1%} of them before and in {on.mean():.1%} with shots, {whole.sum()} starts with all twelve: {100 * v:+.1f} points ({100 * (v - s.Z * e):+.1f} to {100 * (v + s.Z * e):+.1f})")
    print("   by the rule of the count, by itself:", s.answer(*s.says(off, on, week[whole])))
    m, e = s.error((sea[whole, s.SIDE :].mean(axis=1) - sea[whole, : s.SIDE].mean(axis=1)), week[whole])
    print(f"   the background between 4 and 16 kHz: {m:+.2f} dB with shots, error {e:.2f}")
    for text, some in (("2. a loud whale in the last minute before them", strong), ("   no loud whale in it", ~strong)):
        sums = np.array([[(some & np.isfinite(here))[:, side].sum(axis=1), np.where(some, np.nan_to_num(here), 0)[:, side].sum(axis=1)] for side in (slice(s.SIDE), slice(s.SIDE, None))], float)

        def share(keep):
            (n0, m0), (n1, m1) = sums[:, :, keep].sum(axis=2)
            return m0 / n0, m1 / n1, (m1 / n1) / (m0 / n0)

        (before, after, ratio), left = share(np.ones(len(keys), bool)), np.array([share(week != w)[2] for w in np.unique(week)])
        low, high = ratio - s.Z * s.spread(left), ratio + s.Z * s.spread(left)
        n = sums[:, 0].sum(axis=1).astype(int)
        print(f"{text}: a whale in {before:.1%} of {n[0]} before and in {after:.1%} of {n[1]} with shots, {ratio:.3f} times as often ({low:.3f} to {high:.3f})")
        if some is strong:
            print(f"   so many more of the loud whales with shots could be false: {max(0, 1 - low):.1%} at the most. It takes {MARGIN:.1%} to turn the answer:", "they cannot" if 1 - low < MARGIN else "not shown")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    development = rest[-1:] == ["development"]
    rest = rest[:-1] if development else rest
    name = "-development" if development else ""
    if step == "read" and len(rest) == 3:
        g.each(start, list(jobs(s.DEVELOPMENT if development else s.STATIONS))[int(rest[1]) :: int(rest[2])], rest[0])
    elif step == "table" and len(rest) == 1:
        table(rest[0], name)
    elif step == "tell" and not rest:
        tell(name)
    else:
        sys.exit(__doc__)

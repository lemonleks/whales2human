"""How loud are the whales and the sea at each start? Reads the twelve recordings of every start, six before it and six after it.

  python3 loud.py read OUT DEVELOPMENT K N [development]    every Nth start from K on, a line for each (32 GB of sound in all, none is kept)
  python3 loud.py table OUT [development]                   minutes.csv.gz and laid.csv from these lines

DEVELOPMENT is the folder development/ of the branch data/air-gun-pause of lemonleks/whales2human: the clicks that are laid in come from recordings of stations 14
and 16 without shots, in which a whale clicks for more than four minutes.

For each minute: the background between 2 and 3.8 kHz, and the strength of the whale if the program of T-2565 finds one: the height that a tenth of its clicks exceed.
Both in dB of the recorder. The loudest background of the twelve recordings is the sea of this start. Then one real whale is laid into a minute, by lot, of each
recording, the same one before and after the start, as high over the sea of the start as it was found over its own. It counts as found if half of its clicks have
a click of the found row within 5 ms.
"""

import csv
import gzip
import io
import sys

import numpy as np

import starts as s

g = s.g
NEAR = 0.005  # s


def db(x):
    return 20 * np.log10(x)


def background(t, env):
    return float(np.median(g.a.height(t, env)[1]))


def strongest(q):
    return float(np.percentile(q, 90))


def donors(folder):
    """One minute of clicks each: times since the begin of the minute, and heights in dB over the background."""
    return [(np.array(p["tc"]) - 1.0 - i * g.PIECE, np.array(p["q"])) for r in g.lines(folder) if g.is_donor(r) for i, p in enumerate(r["pieces"]) if p]


def lay(t, env, tc, q, floor):
    """Clicks of 1 ms on top of the level, as strong as they would be over this background, whatever the real one is."""
    step = t[1] - t[0]
    power, k = np.asarray(env, float) ** 2, max(1, round(0.001 / step))
    for c, add in zip(tc, floor**2 * (10 ** (q / 10) - 1)):
        i = round((c - t[0]) / step - k / 2)
        if 0 <= i and i + k <= len(power):
            power[i : i + k] += add
    return np.sqrt(power)


def whale(t, env, seed):
    """The found row, with the same rounding as in T-2565."""
    at, q = g.a.clicks(t, env)
    return g.whale(np.round(at, 4), np.round(q, 1), seed)


def start(job):
    head, names, places, whales = job
    minutes, kept = [], []
    for name, place in zip(names, places + places):
        _, (t, env) = g.levels(*g.read(name))
        here = []
        for i, w in enumerate(g.pieces(t)):
            floor, found = background(t[w], env[w]), whale(t[w], env[w], g.number(name) + i)
            here.append([round(db(floor), 2), round(db(floor) + strongest(found[1]), 2) if found else None])
            if i == place:
                kept.append((t[w], env[w], floor))
        minutes.append(here)
    sea = max(float(np.median([m[0] for m in here])) for here in minutes)
    laid = []
    for k, (tc, q) in enumerate(whales):
        row = [round(strongest(q), 1)]
        for t, env, floor in (kept[k], kept[k + s.SIDE]):
            found = whale(t, lay(t, env, tc + t[0], q, 10 ** (sea / 20)), s.SEED + k)
            same = found and np.mean(np.abs(found[0][:, None] - tc - t[0]).min(axis=0) < NEAR) >= 0.5
            row.append(round(db(floor) + strongest(found[1]), 2) if same else None)
        laid.append(row)
    return head | {"sea": round(sea, 2), "minutes": minutes, "laid": laid}


def jobs(stations, folder):
    look, rng = s.Look(s.stretches(stations)), np.random.default_rng([s.SEED, 2])
    where, clock = {}, {}
    for station in stations:
        for f in g.a.listing(f"jasco/audio/jasco-esrf/{station}/", True):
            if ".1.8000." in f:
                where |= {(station, name.split("/")[-1]): name for name in g.a.listing(f + "audio/")}
        with gzip.open(s.HERE / f"{station}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                number, season = s.slot(r["day"], r["clock"])
                clock[station, r["recorder"], season, number] = r["day"], r["clock"]
    pool = donors(folder)
    order, out = rng.permutation(len(pool)), []
    for i, a, b, week in zip(*(x[look.kind > 0].tolist() for x in (look.part, look.a, look.b, look.week))):
        p = look.parts[i]
        when = [clock[p.station, p.recorder, p.season, p.first + n] for n in (*range(a - s.SIDE, a), *range(b, b + s.SIDE))]
        names = [where[p.station, f"{p.recorder}.1.{day.replace('-', '')}T{time}Z.flac"] for day, time in when]
        whales = [pool[order[(len(out) * s.SIDE + k) % len(pool)]] for k in range(s.SIDE)]
        out.append((names[s.SIDE], (dict(station=p.station, day=when[s.SIDE][0], clock=when[s.SIDE][1], week=week), names, rng.integers(11, size=s.SIDE).tolist(), whales)))
    return out


def table(folder, name):
    rows = sorted(g.lines(folder), key=lambda r: r["job"])
    with gzip.GzipFile(s.HERE / f"minutes{name}.csv.gz", "wb", mtime=0) as f, io.TextIOWrapper(f, newline="") as text:
        w = csv.writer(text, lineterminator="\n")
        w.writerow("station day clock week sea place minute background whale".split())
        for r in rows:
            for place, here in enumerate(r["minutes"]):
                w.writerows([r["station"], r["day"], r["clock"], r["week"], r["sea"], place - s.SIDE, i, *(["" if x is None else x for x in m])] for i, m in enumerate(here))
    with open(s.HERE / f"laid{name}.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("station day clock week sea place height before after".split())
        for r in rows:
            w.writerows([r["station"], r["day"], r["clock"], r["week"], r["sea"], k, *("" if x is None else x for x in m)] for k, m in enumerate(r["laid"]))
    print(f"{len(rows)} starts")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    development = rest[-1:] == ["development"]
    rest = rest[:-1] if development else rest
    if step == "read" and len(rest) == 4:
        g.each(start, jobs(s.DEVELOPMENT if development else s.STATIONS, rest[1])[int(rest[2]) :: int(rest[3])], rest[0])
    elif step == "table" and len(rest) == 1:
        table(rest[0], "-development" if development else "")
    else:
        sys.exit(__doc__)

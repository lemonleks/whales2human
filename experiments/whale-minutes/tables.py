"""From what listen.py kept to the tables, without any sound: python3 tables.py FILES.json OUT JOBS [CLICKS]

Each of the five folders hours, recordings, whales, minutes and slow gets one file for each recorder. The columns are explained in tools/whale-minutes.md.
With a folder CLICKS every single click is written there too, one Parquet file for each recorder, and the background by the minute in noise.parquet (needs pyarrow)."""

import gzip
import json
import multiprocessing
import pathlib
import sys

import listen
import numpy as np
import pace
import place
from listen import far, lander, length
from neighbours import copy_share

sys.path.append(str(listen.HERE.parent / "slow-listeners"))
import slow

COLUMNS = {
    "hours": "hour recordings listened".split(),
    "recordings": "recording seconds clicks fit whales noise".split() + [f"hz{c:.0f}" for c in listen.OCTAVES],
    "whales": "recording whale first last bearing turn height clicks interval steady uneven loud low pulses depth range".split(),
    "minutes": "recording whale minute clicks interval bearing height loud depth range".split(),
    "slow": "recording begin end clicks gap scatter bearing loud low".split(),
}
OUT = listen.HERE
MISS = 3  # degrees: a place that misses the heights by more is not believed


def cell(v, digits):
    """A number as text, nothing if there is none"""
    return f"{round(float(v), digits) + 0.0:.{digits}f}" if np.isfinite(v) else ""


def row(name, values, digits):
    return ",".join([name, *map(cell, values, digits)])


def compass(angle):
    """0 along the arm of hydrophone 2, 90 along the other level arm. lander.azel counts from the other arm"""
    return far.turn(angle + 90)


def fit(d, cal):
    """Share of the loud clicks, in %, whose delays belong to a wave from afar that passes this array. If it is low, something is wrong with the array or with the clicks"""
    loud = d[(d[:, 1] > 11.8) & (d[:, 7] > 0.4) & (d[:, 8] < far.KHZ)]
    return 100 * np.mean(abs(np.linalg.norm(loud[:, 2:5].astype(float) @ cal["T"].T, axis=1) - 1) < 0.12) if len(loud) >= 40 else np.nan


def middle(v):
    v = v[np.isfinite(v)]
    return np.median(v) if len(v) else np.nan


def uneven(t, usual):
    """By how much of the usual interval one interval differs from the one before, in %, the middle value, as in gulf-pace/dolphins.py: about 3 for a sperm whale, 17 for clicks at random"""
    i = np.diff(t)
    ok = (i > 0.7 * usual) & (i < 1.3 * usual)
    k = ok[1:] & ok[:-1]
    return 100 * np.median(abs(np.diff(i))[k]) / usual if k.sum() >= 10 else np.nan


def alone(whales):
    """Every whale once, an echo or a second track of the same whale is left out: first those with 60 steady intervals, as in #1978, then the others, the longest first"""
    kept = []
    for n, (*_, t) in sorted(enumerate(whales), key=lambda v: (len(pace.pace(v[1][2])[0]) < pace.LEAST, -len(v[1][2]))):
        if len(t) > 3 and not any(max(copy_share(t, x), copy_share(x, t)) >= 0.25 for x in (whales[k][2] for k in kept) if x[0] < t[-1] and t[0] < x[-1]):
            kept.append(n)
    return [whales[n] for n in sorted(kept)]


def places(trains, clicks, count, cal):
    """Depth and range of a whale in every minute with enough echoes. If its clicks lie in two trains, the longer one counts"""
    out = np.full((count, 2), np.nan)
    for m in range(count):
        best = max(((k, a, b, s) for t, a, b, s in trains if (k := (t // 60 == m) & np.isin(t, clicks)).any()), key=lambda v: v[0].sum(), default=None)
        if best and best[0].sum() >= place.LEAST:
            k, a, b, s = best
            low, high = (np.degrees(np.arcsin(np.clip(np.median(v[k] @ cal["up"]), -1, 1))) for v in (a, b))
            depth, distance, miss = place.fits([low], [high], [np.median(s[k])], cal["depth"])
            if np.sqrt((miss**2).mean()) < MISS and (low + high) / 2 >= place.LOWEST:
                out[m] = depth[0], distance[0]
    return out


def pulses(z, clicks):
    """The spacing of the pulses inside the clicks. listen.py has worked it out for nearly the same whales, so take the one that shares most clicks"""
    found = [(np.isin(clicks, own).sum() / max(len(clicks), len(own)), k) for k in z.files if k.startswith("clicks") for own in (z[k],)]
    share, k = max(found, default=(0, ""))
    if share < 0.7:
        return np.nan
    s, _, clear = length.spacing(z["pulses" + k[6:]].astype(float))
    return s if clear else np.nan


def one(job):
    recorder, name, path = job
    stamp = name.split(".")[1]
    cal = listen.array(recorder, stamp)
    out = {k: [] for k in COLUMNS}
    with np.load(path) as z:
        d, noise, back = z["d"], z["noise"], z["background"]
        whales = alone(listen.whales(d, cal, len(noise)))
        body = [pulses(z, t) for *_, t in whales]
    noise_by_second, noise = noise, noise[np.isfinite(noise)]
    sound = np.median(back, 0) if len(back) else np.full(len(listen.OCTAVES), np.nan)
    out["recordings"].append(row(stamp, [len(noise), len(d), fit(d, cal), len(whales), middle(noise), *sound], [0, 0, 0, 0, 1] + [0] * len(sound)))
    trains = list(place.echoes(d[d[:, 8] < far.KHZ], cal)) if whales else []
    for i, (s, g, t) in enumerate(whales):
        own = d[np.searchsorted(d[:, 0], t.astype("f4"))]
        height = np.degrees(np.arcsin(np.clip(lander.directions(own, cal, 0)[1] @ cal["up"], -1, 1)))
        steady, when = pace.pace(t)
        last = int((s[-1] + 30) // 60)
        where = places(trains, own[:, 0], last, cal)
        bearing = np.unwrap(lander.azel(g, cal["up"])[0], period=360)
        turn = np.polyfit(s / 60, bearing, 1)[0]
        v = [i, s[0], s[-1], compass(bearing.mean()), turn, np.median(height), len(t), middle(steady), len(steady), uneven(t, middle(steady))]
        v += [np.median(own[:, 1]), np.median(own[:, 9]), body[i], middle(where[:, 0]), middle(where[:, 1])]
        out["whales"].append(row(stamp, v, [0, 0, 0, 1, 2, 0, 0, 3, 0, 1, 1, 2, 2, 0, 0]))
        for m in range(int(max(s[0] - 30, 0) // 60), last):
            k, q = (t >= 60 * m) & (t < 60 * m + 60), (when >= 60 * m) & (when < 60 * m + 60)
            v = [i, m, k.sum(), np.median(steady[q]) if q.sum() >= 5 else np.nan, compass(np.interp(60 * m + 30, s, bearing))]
            v += [middle(height[k]), middle(own[k, 1]), *where[m]]
            out["minutes"].append(row(stamp, v, [0, 0, 0, 3, 1, 0, 1, 0, 0]))
    if len(d) >= 5:
        c, u = lander.directions(d, cal, 11.8)
        if len(c) >= 5:
            for v in slow.bouts(c[:, 0].astype(float), lander.azel(u, cal["up"])[0], c[:, 1], c[:, 9]):
                out["slow"].append(row(stamp, [*v[:5], compass(v[5]), *v[6:]], [1, 1, 0, 2, 3, 1, 1, 2]))
    return out, every_click(stamp, d, cal, whales), by_minute(stamp, noise_by_second, back)


def every_click(stamp, d, cal, whales):
    """Direction, loudness and owner of each click. x, y and up are the shares of the way along the three arms: together of length 1 if the delays fit the array"""
    v = d[:, 2:5].astype(float) @ cal["T"].T
    u = v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
    whale = np.full(len(d), -1, "i2")
    for i, (*_, t) in enumerate(whales):
        whale[np.searchsorted(d[:, 0], t.astype("f4"))] = i
    bearing, height = lander.azel(u, cal["up"]) if len(d) else (np.zeros(0),) * 2
    good = lambda x, digits: np.round(x, digits).astype("f4")
    echo = np.isin(d[:, 0], listen.echoes(d, cal)) if 60 <= len(d) <= listen.MOST else np.zeros(len(d), bool)
    return {
        "recording": np.full(len(d), stamp),
        "second": d[:, 0],
        "whale": whale,
        "echo": echo,
        "bearing": good(compass(bearing), 1),
        "height": good(height, 1),
        "loud": good(d[:, 1], 1),
        "low": good(d[:, 9], 2),
        "khz": good(d[:, 8], 2),
        "alike": good(d[:, 7], 2),
        **{k: good(v[:, i], 3) for i, k in enumerate(("x", "y", "up"))},
    }


def by_minute(stamp, noise, back):
    """The background of every full minute: where the clicks are, and in nine octaves"""
    n = min(len(back), len(noise) // 60)
    band = np.where(np.isfinite(noise[: 60 * n]), noise[: 60 * n], np.nan).reshape(n, 60)
    with np.errstate(all="ignore"):
        first = {
            "recording": np.full(n, stamp),
            "minute": np.arange(n, dtype="i2"),
            "noise": np.nanmedian(band, 1).round(1).astype("f4") if n else np.zeros(0, "f4"),
        }
    return first | {f"hz{c:.0f}": back[:n, i].round(1).astype("f4") for i, c in enumerate(listen.OCTAVES)}


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress("\n".join([",".join(header), *rows, ""]).encode(), 9, mtime=0))


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    lists, kept = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2])
    folder = pathlib.Path(sys.argv[4]) if len(sys.argv) == 5 else None
    total, quiet = dict.fromkeys(COLUMNS, 0) | {"clicks": 0}, []
    with multiprocessing.Pool(int(sys.argv[3])) as pool:
        for r in listen.ARRAYS:
            take, leave = ([j for j in lists[k] if j[0] == r] for k in ("take", "leave"))
            jobs = [(r, n, p) for _, n, _ in sorted(take) if (p := kept / r / f"{n}.npz").exists()]
            if not jobs:
                continue
            hours, done = {}, {n for _, n, _ in jobs}
            for _, n, *_ in take + leave:
                c = hours.setdefault(n.split(".")[1][:11], [0, 0])
                c[0] += 1
                c[1] += n in done
            every, clicks = {k: [] for k in COLUMNS} | {"hours": [f"{h},{a},{b}" for h, (a, b) in sorted(hours.items())]}, []
            for out, c, q in pool.imap(one, jobs, chunksize=20):
                for k, rows in out.items():
                    every[k] += rows
                if folder:
                    clicks.append(c)
                    quiet.append({"recorder": np.full(len(q["minute"]), r)} | q)
            for k, rows in every.items():
                write(OUT / k / f"{r}.csv.gz", COLUMNS[k], rows)
                total[k] += len(rows)
            if folder:
                import pyarrow as pa
                import pyarrow.parquet as pq

                folder.mkdir(exist_ok=True)
                table = pa.table({k: np.concatenate([c[k] for c in clicks]) for k in clicks[0]})
                table = table.set_column(0, "recording", table["recording"].dictionary_encode())
                pq.write_table(table, folder / f"{r}.parquet", compression="zstd", compression_level=9, row_group_size=200_000)
                total["clicks"] += len(table)
            print(
                r,
                len(jobs),
                "of",
                len(take),
                "recordings,",
                ", ".join(f"{len(v)} {k}" for k, v in every.items() if k not in ("hours", "recordings")),
                flush=True,
            )
    if folder:
        table = pa.table({k: np.concatenate([q[k] for q in quiet]) for k in quiet[0]})
        pq.write_table(table, folder / "noise.parquet", compression="zstd", compression_level=9)
    print(total)

"""What did the tracker know at the end of each minute? The tables `whales` and `minutes` once more, each time with the clicks up to then only.

  python3 known.py make FILES.json OUT JOBS [RECORDER ...]   known/ and known-minutes/, a file for each recorder, from what listen.py kept in OUT. No sound
  python3 known.py check                                     how much do the finished tables look ahead? Needs these tables only

A finished track looks ahead: it needs five windows of a minute, 30 s apart, and which click belongs to it is settled with all of them. So a forecast made at the end of a
minute must not take its tracks from `whales` or `minutes`. Here the clicks after that moment are taken away first, and then the same program (tables.py) follows the
whales anew. Three minutes are the least. See tools/whale-minutes.md#what-was-known-at-the-end-of-a-minute"""

import collections
import csv
import gzip
import io
import json
import multiprocessing
import pathlib
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

# isort: split
import tables
from tables import listen

lander = listen.lander
listen.ARRAYS["VAC2019-510"]["depth"] = 257.0  # tools/whale-minutes.md#one-sea-floor-was-wrong

HERE = pathlib.Path(__file__).resolve().parent
LEAST = 3  # minutes, before that no track can be complete
TRACK = tables.COLUMNS["whales"]
MINUTE = tables.COLUMNS["minutes"]
KNOWN = ["recording", "known", "whale", "later", *(c for c in TRACK[2:] if c != "pulses"), "fit"]
PAST = ["recording", "known", "whale", *MINUTE[2:]]


def running_median(x, k):
    """The same numbers as lander.runmed, 30 times faster."""
    n, h = len(x), k // 2
    if n <= 2 * h:
        return slow_median(x, k)
    middle = np.median(sliding_window_view(x, 2 * h + 1), axis=1)
    return np.concatenate([slow_median(x[: 3 * h], k)[:h], middle, slow_median(x[-3 * h :], k)[-h:]])


def echoes_once(d, cal):
    """tables.py asks twice for the echoes of the same clicks."""
    if last[0] is not d:
        last[:] = d, slow_echoes(d, cal)
    return last[1]


slow_median, slow_echoes, last = lander.runmed, listen.echoes, [None, None]
lander.runmed, listen.echoes = running_median, echoes_once


def until(z, minutes):
    """What was kept of a recording, as if it had ended after so many minutes."""
    out = io.BytesIO()
    d = z["d"]
    np.savez(out, d=d[d[:, 0] < 60 * minutes], noise=z["noise"][: 60 * minutes], background=z["background"][:minutes])
    out.seek(0)
    return out


def one(job):
    recorder, name, path = job
    known, past = [], []
    with np.load(path) as f:
        z = {k: f[k] for k in ("d", "noise", "background")}
    if len(z["d"]) < 60:
        return known, past
    owner = tables.one(job)[1]["whale"]
    for m in range(LEAST, len(z["noise"]) // 60 + 1):
        out, clicks, _ = tables.one((recorder, name, until(z, m)))
        fit = dict(zip(tables.COLUMNS["recordings"], out["recordings"][0].split(",")))["fit"]
        for row in out["whales"]:
            r = dict(zip(TRACK, row.split(",")))
            own = owner[: len(clicks["whale"])][clicks["whale"] == int(r["whale"])]
            number, count = np.unique(own[own >= 0], return_counts=True)
            r["later"] = str(number[count.argmax()]) if len(count) and count.max() >= len(own) / 2 else ""
            known.append(",".join([r["recording"], str(m - 1), r["whale"], r["later"], *(r[c] for c in KNOWN[4:-1]), fit]))
        for row in out["minutes"]:
            recording, whale, *rest = row.split(",")
            past.append(",".join([recording, str(m - 1), whale, *rest]))
    return known, past


def make(files, kept, jobs, *only):
    lists, kept = json.loads(pathlib.Path(files).read_text()), pathlib.Path(kept)
    by = collections.defaultdict(list)
    for r, n, _ in sorted(lists["take"]):
        if not only or r in only:
            by[r].append((r, n, kept / r / f"{n}.npz"))
    with multiprocessing.Pool(int(jobs)) as pool:
        for r, some in by.items():
            known, past = [], []
            for a, b in pool.imap(one, some, chunksize=20):
                known += a
                past += b
            tables.write(HERE / "known" / f"{r}.csv.gz", KNOWN, known)
            tables.write(HERE / "known-minutes" / f"{r}.csv.gz", PAST, past)
            print(r, len(some), "recordings", len(known), "tracks", len(past), "minutes", flush=True)


def rows(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def check():
    """Of each finished whale and minute: was it known at the end of that minute, and with the same pace? And of each known whale: was it alone, and what came next?"""
    tracks, lost, pace, turn, late, after, seen = 0, 0, [], [], collections.Counter(), collections.Counter(), []
    for path in sorted((HERE / "minutes").glob("*.csv.gz")):
        now, later = {}, {}
        for r in rows(HERE / "known" / path.name):
            tracks += 1
            lost += r["later"] == ""
            later[r["recording"], r["known"], r["whale"]] = r["later"]
            if r["later"]:
                now[r["recording"], r["later"], r["known"]] = r["whale"]
        then = {(r["recording"], r["whale"], r["minute"]): r for r in rows(HERE / "known-minutes" / path.name) if r["minute"] == r["known"]}
        seconds = {r["recording"]: int(r["seconds"]) for r in rows(HERE / "recordings" / path.name)}
        begin, full = {}, {k: n // 60 for k, n in seconds.items()}
        finished = {(r["recording"], r["whale"], int(r["minute"])): r["clicks"] != "0" for r in rows(path)}
        many = collections.Counter((recording, minute) for (recording, _, minute), clicks in finished.items() if clicks)
        clicking = [(recording, int(minute), later[recording, minute, whale]) for (recording, whale, minute), r in then.items() if r["clicks"] != "0"]
        for recording, minute, name in clicking:
            end = seconds[recording] < 60 * (minute + 2)
            after["the recording ends" if end else "in no finished track" if not name else {None: "not followed any more", False: "silent", True: "has a next minute"}[finished.get((recording, name, minute + 1))]] += 1
        seen += [(n, many[k]) for k, n in collections.Counter(c[:2] for c in clicking).items()]
        for r in rows(path):
            first = begin.setdefault((r["recording"], r["whale"]), int(r["minute"]))
            if r["clicks"] == "0" or int(r["minute"]) >= full[r["recording"]]:
                continue  # silent, or a minute that the recording cut short
            whale = now.get((r["recording"], r["whale"], r["minute"]))
            age = min(int(r["minute"]) - first, 5)
            late[age, "all"] += 1
            late[age, "known"] += whale is not None
            if whale is not None and (t := then.get((r["recording"], whale, r["minute"]))) and t["interval"] and r["interval"]:
                pace.append(abs(float(t["interval"]) / float(r["interval"]) - 1))
                turn.append(abs((float(t["bearing"]) - float(r["bearing"]) + 180) % 360 - 180))
    print(f"{tracks} times a whale was followed at the end of a minute, {lost / tracks:.1%} of them are in no finished track")
    for age in range(6):
        print(f"minute {age + 1}{' or later' if age == 5 else ''} of a finished track: known at its end in {late[age, 'known']} of {late[age, 'all']}, {late[age, 'known'] / late[age, 'all']:.1%}")
    pace, turn = np.array(pace), np.array(turn)
    print(f"{len(pace)} minutes with a pace then and in the finished table: the same in {np.mean(pace < 0.0005):.1%}, more than 5% apart in {np.mean(pace > 0.05):.1%}")
    print(f"their bearings: within 1 degree in {(turn <= 1).sum()} of them, {turn.max():.1f} apart at the most")
    known, there = np.array(seen).T
    print(f"{len(known)} moments with a whale that is known and clicking: in {np.mean(there > known):.0%} the finished table has more in that minute. Of {(known == 1).sum()} known alone {np.mean(there[known == 1] > 1):.0%} were not")
    print(f"{after.total()} times a whale was known and clicking, and the minute after: " + ", ".join(f"{k} {n}" for k, n in after.most_common()))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "make" and len(rest) >= 3:
        make(*rest)
    elif step == "check" and not rest:
        check()
    else:
        raise SystemExit(__doc__)

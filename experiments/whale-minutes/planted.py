"""Is a whale found again in a crowd, and does the tracker invent whales?

  python3 planted.py OUT > planted.txt     needs what listen.py kept in OUT, and the tables of this folder

Planted. The clicks of a whale that the tables follow alone in its recording are put among the clicks of another recording of the same recorder, up to four times. They keep their
times, directions and levels. Clicks that the background there would hide are left out, and of two within 8 ms the louder one stays, nearly as in the detector. The whale counts
as found if half of its remaining clicks or more are in one whale of the result, and half of the clicks of that one are its own. Only whales with 60 steady intervals count, as in
#1978. Beside it the way of #1978: whales told apart by the bearing alone.

Invented. The clicks of a recording keep their directions and get times drawn at random within blocks of 20 s, as if a school of dolphins clicked there. Whoever is followed then has no
beat of its own. How many of these does the column `uneven` tell?"""

import collections
import csv
import gzip
import multiprocessing
import pathlib
import sys

import listen
import numpy as np
import pace
import tables
from listen import far, lander
from neighbours import copy_share

HOSTS, MOST, EACH = 4, 150, 10  # recordings for each whale, whales for each recorder, every tenth recording for the invented ones
CROWD = (0, 1, 2, 3, 5, 8)
share = lambda t, of: np.isin(t.astype("f4"), of.astype("f4")).sum()


def read(kind, recorder):
    with gzip.open(listen.HERE / kind / f"{recorder}.csv.gz", "rt") as f:
        return list(csv.DictReader(f))


def load(out, recorder, amar, stamp):
    with np.load(pathlib.Path(out) / recorder / f"{amar}.{stamp}.npz") as z:
        return z["d"], z["noise"].astype(float)


def steady(t):
    return pace.pace(t)[0] if len(t) > 3 else []


def with_height(d, cal, seconds):
    """The whales of the tables: times of their clicks"""
    return [t for *_, t in tables.alone(listen.whales(d, cal, seconds)) if len(steady(t)) >= pace.LEAST]


def by_bearing(d, cal, seconds):
    """The whales of adeon/pace.py"""
    d, u = lander.directions(d, cal, 11.8)
    k = d[:, 8] < far.KHZ
    d, u = d[k], u[k]
    azimuth, kept = lander.azel(u, cal["up"])[0], []
    for t in sorted((pace.clicks(d, u, azimuth, np.array(w))[0] for w in far.tracks(d, cal, max(seconds, 300))), key=len, reverse=True):
        if len(steady(t)) >= pace.LEAST and not any(max(copy_share(t, x), copy_share(x, t)) >= 0.25 for x in kept if x[0] < t[-1] and t[0] < x[-1]):
            kept.append(t)
    return kept


def plant(job):
    out, recorder, amar, giver, host, others = job
    (d, noise), (e, back) = load(out, recorder, amar, giver), load(out, recorder, amar, host)
    cal = listen.array(recorder, giver)
    whales = with_height(d, cal, len(noise))
    if len(whales) != 1:
        return None
    own = d[np.isin(d[:, 0], whales[0].astype("f4")) | np.isin(d[:, 0], listen.echoes(d, cal))].copy()
    cal = listen.array(recorder, host)
    second = np.minimum(own[:, 0].astype(int), len(back) - 1)
    own[:, 1] += own[:, 5] - back[second]
    own[:, 5] = back[second]
    own = own[own[:, 1] >= cal.get("snr", 10 * np.log10(15))]
    both, mine = np.concatenate([own, e]), np.r_[np.ones(len(own), bool), np.zeros(len(e), bool)]
    o = np.argsort(both[:, 0], kind="stable")
    both, mine = both[o], mine[o]
    while len(close := np.flatnonzero(np.diff(both[:, 0]) < 0.008)):
        gone = np.where(both[close, 1] < both[close + 1, 1], close, close + 1)
        both, mine = np.delete(both, gone, 0), np.delete(mine, gone)
    left = whales[0][np.isin(whales[0].astype("f4"), both[mine, 0])]
    if len(steady(left)) < pace.LEAST:
        return recorder, giver, others, None
    found = []
    for way in with_height, by_bearing:
        best = max(way(both, cal, len(back)), key=lambda t: share(t, left), default=np.zeros(0))
        if len(best) and share(best, left) >= max(len(left), len(best)) / 2:
            true = steady(left[(left >= best[0]) & (left <= best[-1])])
            found.append(np.median(steady(best)) / np.median(true) - 1 if len(true) else np.nan)
        else:
            found.append(None)
    return recorder, giver, others, found


def invent(job):
    out, recorder, amar, stamp = job
    d, noise = load(out, recorder, amar, stamp)
    if not 60 <= len(d) <= listen.MOST:
        return None
    g, dealt, says = np.random.default_rng(int(stamp[9:15])), d.copy(), []
    dealt[:, 0] = np.minimum(d[:, 0] // 20 * 20 + g.uniform(0, 20, len(d)), len(noise) - 0.01)
    for x in d, dealt[np.argsort(dealt[:, 0])]:
        whales = [t for *_, t in tables.alone(listen.whales(x, listen.array(recorder, stamp), len(noise)))]
        says += [len(whales), sum(0.5 <= tables.uneven(t, np.median(s)) < 10 for t in whales if len(s := steady(t)) >= pace.LEAST)]
    return np.array(says)


def main(out):
    rng, jobs, more = np.random.default_rng(0), [], []
    with (listen.HERE / "days.csv").open() as f:
        other = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}
    for recorder, about in listen.recorders().items():
        recordings, whales = {r["recording"]: r for r in read("recordings", recorder)}, collections.defaultdict(list)
        more += [(out, recorder, about["amar"], k) for k in sorted(recordings)[::EACH]]
        for w in read("whales", recorder):
            whales[w["recording"]].append(w)
        clear = lambda k, w: int(w["steady"]) >= pace.LEAST and 0.5 <= float(w["uneven"] or 99) < 10 and float(recordings[k]["fit"] or 0) >= 70
        single = [k for k, v in whales.items() if len(v) == 1 and clear(k, v[0]) and (recorder, k[:8]) not in other]
        for giver in rng.permutation(single)[:MOST]:
            length = int(recordings[giver]["seconds"])
            there = [r for k, r in recordings.items() if k[:8] != giver[:8] and int(r["seconds"]) >= length and 60 <= int(r["clicks"]) <= listen.MOST]
            crowd = np.searchsorted(CROWD, [int(r["whales"]) for r in there], side="right")
            for k in rng.permutation(np.unique(crowd))[:HOSTS]:  # crowded recordings as often as empty ones
                host = there[rng.choice(np.flatnonzero(crowd == k))]
                jobs.append((out, recorder, about["amar"], giver, host["recording"], int(host["whales"])))
    with multiprocessing.Pool(listen.JOBS) as pool:
        rows = [r for r in pool.imap_unordered(plant, jobs, chunksize=8) if r]
        dealt = np.array([r for r in pool.imap_unordered(invent, more, chunksize=8) if r is not None])
    print(
        f"planted: {len({r[:2] for r in rows})} whales of {len({r[0] for r in rows})} recorders, {len(rows)} times. {sum(r[3] is None for r in rows)} times fewer than 60 steady intervals of it were left there"
    )
    print("whales there | times | in the way of the tables: found, pace within 2% if found, half within | by the bearing alone: the same")
    for a, b in zip(CROWD, (*CROWD[1:], 999)):
        some = [r[3] for r in rows if a <= r[2] < b and r[3]]
        if len(some) < 20:
            continue
        says = []
        for which in (0, 1):
            x = np.abs([r[which] for r in some if r[which] is not None])
            says.append(f"{len(x) / len(some):4.0%} {np.mean(x <= 0.02):4.0%} {np.nanmedian(x):5.1%}" if len(x) else "none")
        print(f"{f'{a} or more' if b == 999 else a if b == a + 1 else f'{a} to {b - 1}'!s:>12} | {len(some):5d} | {says[0]} | {says[1]}")
    whales, even, nobody, even_nobody = dealt.sum(0)
    print(
        f"invented: {len(dealt)} recordings with clicks at random times give {nobody} whales, {even_nobody} of them with 60 steady intervals and `uneven` under 10. As they are: {whales} and {even}"
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

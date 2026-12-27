"""What is in the pauses between the usual clicks of a sperm whale: a buzz, or nothing? plan-pauses.md

    python3 pauses.py tags marks.csv clall.txt     tagged males off Norway. marks.csv: tag, start, length of each buzz that people marked, first and last second of the record (S2648R),
                                                   clall.txt: every click of tagged whales (S429C, no license, so no row of it is here)
    python3 pauses.py find HEARD pauses.csv        the sea floor. HEARD: what hear.py keeps. One line for each pause
    python3 pauses.py count pauses.csv             the answer, once, after the plan is public

A pause: 5 to 40 s without a usual click, after eight or more in 20 s and before five or more in 20 s. Usual clicks are on tags those outside of the marked buzzes with no other click within 0.25 s,
on the sea floor those less than 8 dB under the middle one of the 20 s around. It holds a buzz if one begins in it, or within the second before"""

import csv
import pathlib
import sys
from collections import defaultdict

import numpy as np
import way

SHORT, LONG, AROUND, BEFORE, AFTER = 5, 40, 20, 8, 5  # s, s, s, clicks, clicks
UNDER, ALONE = 8, 0.25  # dB, s


def pauses(u):
    """u: times of the usual clicks. First and last second of each pause"""
    gap = np.diff(u)
    for i in np.flatnonzero((gap >= SHORT) & (gap < LONG)):
        if np.sum((u > u[i] - AROUND) & (u <= u[i])) >= BEFORE and np.sum((u >= u[i + 1]) & (u < u[i + 1] + AROUND)) >= AFTER:
            yield u[i], u[i + 1]


def tags(marks, clicks):
    import pandas as pd

    marked, rows, by_length = defaultdict(list), [], defaultdict(list)
    for r in csv.DictReader(open(marks)):
        marked[r["tag"]].append([float(r[k]) for k in ("start", "length", "first", "last")])
    table = pd.read_csv(clicks, sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
    for tag, t in table[table.tag.isin(marked)].groupby("tag").t:
        start, length, first, last = np.array(marked[tag]).T
        t = np.unique(t)
        t = t[(t >= first[0]) & (t <= last[0]) & ~((t[:, None] >= start) & (t[:, None] <= start + length)).any(1)]
        gap = np.diff(t)
        u = t[np.r_[True, gap > ALONE] & np.r_[gap > ALONE, True]]
        has = [(b - a, bool(np.any((start >= a - 1) & (start <= b)))) for a, b in pauses(u)]
        if len(has) >= 8:
            rows.append((len(has), np.mean([h for _, h in has])))
            for s, h in has:
                by_length[min(int(s // 5) * 5, 20)].append(h)
    n, share = np.array(rows).T
    print(f"{len(n)} tags off Norway, {n.sum():.0f} pauses of 5 to 40 s. With a buzz that people marked: {np.median(share):.0%} of them, middle of the tags, half of the tags {np.percentile(share, 25):.0%} to {np.percentile(share, 75):.0%}, all pauses together {(n * share).sum() / n.sum():.0%}")
    print("   by length: " + ", ".join(f"{k} s and more {np.mean(v):.0%} of {len(v)}" for k, v in sorted(by_length.items())))


def find(heard, target):
    rows = []
    for path in sorted(pathlib.Path(heard).glob("*/*.npz")):
        recorder, recording, here = path.parent.name, path.name.split(".")[1], []
        with np.load(path) as z:
            for k, (whale, side, first, last) in enumerate(z["aims"]):
                usual = z["clicks"][z["clicks"][:, 0] == whale, 1]
                at, loud = way.loudness(z, k, usual, first, last)
                if side or not np.isfinite(loud).any():
                    continue
                t, v, _ = way.beam(z, k, usual)
                level = np.interp(t, at[np.isfinite(loud)], loud[np.isfinite(loud)])
                start = np.array([t[i] for i, _ in way.buzzes(t)])
                keep = v >= level - UNDER
                for a, b in pauses(t[keep]):
                    here.append((level[np.searchsorted(t, a)], a, b, int(np.any((start >= a - 1) & (start <= b)))))
        kept = []  # a whale with two tracks: the pause of the louder beam
        for loud, a, b, has in sorted(here, reverse=True):
            if not any(abs(a - x) < 1 and abs(b - y) < 1 for x, y in kept):
                kept.append((a, b))
                rows.append([recorder, recording, f"{a:.1f}", f"{b - a:.1f}", f"{loud:.2f}", has])
    with open(target, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("recorder recording second seconds loud buzz".split())
        out.writerows(rows)
    print(len(rows), "pauses")


def say(name, rows, draw):
    days = defaultdict(lambda: np.zeros(2))
    for r in rows:
        days[r["recorder"], r["recording"][:8]] += int(r["buzz"]), 1
    if len(days) < 10:
        print(f"   {name}: {len(rows)} pauses, fewer than ten days")
        return np.nan, np.nan
    (n, of), b = way.drawn(days, draw)
    low, high = np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])
    print(f"   {name}: {of:.0f} pauses on {len(days)} days, a buzz heard in {n / of:.0%} ({low:.0%} to {high:.0%})")
    return low, high


def count(path):
    sys.path[:0] = [str(way.HERE), str(way.HERE.parent / "pace-and-size")]
    from silences import PLACES

    known, draw = way.used(), np.random.default_rng(1)
    rows = [r for r in csv.DictReader(open(path)) if (r["recorder"], r["recording"][:8]) not in known]
    loud = [r for r in rows if float(r["loud"]) >= way.LOUD]
    print(f"Pauses of 5 to 40 s in the usual clicks of whales with {way.LOUD} dB or more in the beam, on days that T-3287 has not used")
    low, high = say("all places", loud, draw)
    print(f"   VERDICT: {'most pauses hold a buzz' if low > 0.5 else 'most pauses hold no buzz that is heard' if high < 0.5 else 'cannot be told'}")
    for a, b in ((25, 30), (30, 33), (33, 36), (36, 39), (39, 42), (42, 99)):
        say(f"usual clicks of {a} to {b} dB", [r for r in rows if a <= float(r["loud"]) < b], draw)
    for a, b in ((5, 10), (10, 15), (15, 20), (20, 40)):
        say(f"loud ones, {a} to {b} s long", [r for r in loud if a <= float(r["seconds"]) < b], draw)
    for name, recorders in PLACES.items():
        say(name, [r for r in loud if r["recorder"] in recorders], draw)


if __name__ == "__main__":
    mode, *given = sys.argv[1:] or [""]
    if mode not in ("tags", "find", "count"):
        sys.exit(__doc__)
    dict(tags=tags, find=find, count=count)[mode](*given)

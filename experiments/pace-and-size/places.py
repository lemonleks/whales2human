"""Do large sperm whales click at another pace in Jordan Basin than at the entrance of the Gulf of Maine? The count of plan-places.md

    python3 places.py ROWS.csv RECORDINGS.csv.gz        rows from rows.py strict or not, and recordings-new.csv.gz of ../whale-distances/new, which says how each recording was chosen"""

import csv
import datetime
import gzip
import sys

import numpy as np

import count as C

PLACES = {"entrance": ("2022", "2023", "2024"), "jordan": ("AEON4-504", "AEON4JOB-929"), "second": ("AEON2-507", "AEON2ECS-507", "AE22023-705")}
FACTOR = 1.25


def days(rows, chosen, place):
    """One value for each recorder and day: the middle pace of the large whales in the recordings chosen that way"""
    out = {}
    for r in rows:
        if r["recorder"] in PLACES[place] and chosen.get((r["recorder"], r["recording"]), "") in SOURCES:
            try:
                v = [float(r[k]) for k in ("interval", "steady", "uneven", "pulses", "fit", "upper", "level", "beyond")]
            except ValueError:
                continue
            if v[4] >= 70 and v[1] >= 60 and 0.5 <= v[2] < 10 and v[3] >= C.LARGE and abs(v[5] - v[3]) <= 0.12 and abs(v[6] - v[3]) <= 0.08 and v[7] < 1:
                out.setdefault((r["recorder"], r["recording"][:8]), []).append(v[0])
    return {k: np.median(v) for k, v in sorted(out.items())}, sum(map(len, out.values()))


def week(key):
    return key[0], datetime.datetime.strptime(key[1], "%Y%m%d").timestamp() // 604800


def draws(d, n=10000):
    """Medians of n draws of whole weeks"""
    g = {}
    for k, v in d.items():
        g.setdefault(week(k), []).append(v)
    g, rng = list(g.values()), np.random.default_rng(27)
    return np.array([np.median(np.concatenate([g[i] for i in rng.integers(len(g), size=len(g))])) for _ in range(n)])


def say(rows, chosen, a, b):
    (x, n), (y, m) = days(rows, chosen, a), days(rows, chosen, b)
    print(f"  {a}: {n} large whales on {len(x)} days, middle {np.median(list(x.values())) if x else np.nan:.2f} s | {b}: {m} on {len(y)} days, {np.median(list(y.values())) if y else np.nan:.2f} s", end="")
    if min(len(x), len(y)) < 15:
        return print(" | fewer than 15 days at one place, no verdict")
    ratio = draws(y) / draws(x)
    low, high = np.percentile(ratio, [2.5, 97.5])
    said = "SLOWER THERE" if low > FACTOR else "not slower by a quarter" if high < FACTOR else "cannot tell"
    print(f" | times {np.median(list(y.values())) / np.median(list(x.values())):.2f} ({low:.2f} to {high:.2f}): {said}")


if __name__ == "__main__":
    rows = list(csv.DictReader(open(sys.argv[1])))
    chosen = {(r["recorder"], r["recording"]): r["source"] for r in csv.DictReader(gzip.open(sys.argv[2], "rt"))}
    for name, SOURCES in (("Drawn by lot, this has the vote", {"drawn by lot"}), ("Beside a known whale as well", {"drawn by lot", "20 to 60 minutes beside a known whale"})):
        print(name)
        say(rows, chosen, "entrance", "jordan")
        say(rows, chosen, "entrance", "second")
